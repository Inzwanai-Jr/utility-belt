"""Tests for URL API endpoints."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from app.models.url import URLMapping, ClickAnalytics


class TestCreateShortURL:
    """Tests for POST /api/shorten endpoint."""

    @pytest.mark.asyncio
    async def test_create_short_url_basic(self, client: AsyncClient, sample_url_data: dict):
        """Test creating a basic short URL."""
        response = await client.post("/api/shorten", json=sample_url_data)

        assert response.status_code == 201
        data = response.json()
        assert "short_code" in data
        assert "short_url" in data
        assert data["original_url"] == sample_url_data["original_url"]
        assert data["click_count"] == 0
        assert data["is_active"] is True

    @pytest.mark.asyncio
    async def test_create_short_url_with_custom_alias(self, client: AsyncClient):
        """Test creating a short URL with custom alias."""
        url_data = {
            "original_url": "https://example.com/test",
            "custom_alias": "my-custom-link",
        }
        response = await client.post("/api/shorten", json=url_data)

        assert response.status_code == 201
        data = response.json()
        assert data["short_code"] == "my-custom-link"
        assert data["custom_alias"] == "my-custom-link"

    @pytest.mark.asyncio
    async def test_create_short_url_duplicate_custom_alias(self, client: AsyncClient):
        """Test that duplicate custom alias returns 409."""
        url_data = {
            "original_url": "https://example.com/test1",
            "custom_alias": "duplicate-alias",
        }
        # First request
        await client.post("/api/shorten", json=url_data)
        # Second request with same alias
        url_data["original_url"] = "https://example.com/test2"
        response = await client.post("/api/shorten", json=url_data)

        assert response.status_code == 409
        assert "already in use" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_create_short_url_invalid_url(self, client: AsyncClient):
        """Test that invalid URL returns 422."""
        url_data = {"original_url": "not-a-valid-url"}
        response = await client.post("/api/shorten", json=url_data)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_short_url_invalid_custom_alias(self, client: AsyncClient):
        """Test that invalid custom alias returns 422."""
        url_data = {
            "original_url": "https://example.com/test",
            "custom_alias": "invalid alias!",  # Contains space and special char
        }
        response = await client.post("/api/shorten", json=url_data)

        assert response.status_code == 422


class TestRedirectToOriginal:
    """Tests for GET /s/{short_code} endpoint."""

    @pytest.mark.asyncio
    async def test_redirect_to_original(self, client: AsyncClient, sample_url_data: dict):
        """Test redirecting to original URL."""
        # Create short URL
        create_response = await client.post("/api/shorten", json=sample_url_data)
        short_code = create_response.json()["short_code"]

        # Redirect
        response = await client.get(f"/s/{short_code}", follow_redirects=False)

        assert response.status_code == 307
        assert response.headers["location"] == sample_url_data["original_url"]

    @pytest.mark.asyncio
    async def test_redirect_increments_click_count(self, client: AsyncClient, test_db: AsyncSession, sample_url_data: dict):
        """Test that redirect increments click count."""
        # Create short URL
        create_response = await client.post("/api/shorten", json=sample_url_data)
        short_code = create_response.json()["short_code"]

        # Redirect multiple times
        await client.get(f"/s/{short_code}", follow_redirects=False)
        await client.get(f"/s/{short_code}", follow_redirects=False)
        await client.get(f"/s/{short_code}", follow_redirects=False)

        # Check click count in database
        result = await test_db.execute(
            select(URLMapping).where(URLMapping.short_code == short_code)
        )
        url_mapping = result.scalar_one()
        assert url_mapping.click_count == 3

    @pytest.mark.asyncio
    async def test_redirect_records_click_analytics(self, client: AsyncClient, test_db: AsyncSession, sample_url_data: dict):
        """Test that redirect records click analytics."""
        create_response = await client.post("/api/shorten", json=sample_url_data)
        short_code = create_response.json()["short_code"]
        url_id = UUID(create_response.json()["id"])

        await client.get(f"/s/{short_code}", follow_redirects=False)

        # Check click analytics recorded
        result = await test_db.execute(
            select(ClickAnalytics).where(ClickAnalytics.url_mapping_id == url_id)
        )
        clicks = result.scalars().all()
        assert len(clicks) == 1
        assert clicks[0].ip_address is not None

    @pytest.mark.asyncio
    async def test_redirect_not_found(self, client: AsyncClient):
        """Test redirect with non-existent short code."""
        response = await client.get("/s/nonexistent", follow_redirects=False)

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_redirect_inactive_url(self, client: AsyncClient, test_db: AsyncSession, sample_url_data: dict):
        """Test redirect with inactive URL."""
        create_response = await client.post("/api/shorten", json=sample_url_data)
        short_code = create_response.json()["short_code"]

        # Deactivate URL
        result = await test_db.execute(
            select(URLMapping).where(URLMapping.short_code == short_code)
        )
        url_mapping = result.scalar_one()
        url_mapping.is_active = False
        await test_db.commit()

        response = await client.get(f"/s/{short_code}", follow_redirects=False)
        assert response.status_code == 404


class TestGetURLStats:
    """Tests for GET /api/stats/{short_code} endpoint."""

    @pytest.mark.asyncio
    async def test_get_stats(self, client: AsyncClient, sample_url_data: dict):
        """Test getting URL statistics."""
        create_response = await client.post("/api/shorten", json=sample_url_data)
        short_code = create_response.json()["short_code"]

        response = await client.get(f"/api/stats/{short_code}")

        assert response.status_code == 200
        data = response.json()
        assert data["short_code"] == short_code
        assert data["total_clicks"] == 0
        assert "recent_clicks" in data

    @pytest.mark.asyncio
    async def test_get_stats_with_clicks(self, client: AsyncClient, sample_url_data: dict):
        """Test getting stats after clicks."""
        create_response = await client.post("/api/shorten", json=sample_url_data)
        short_code = create_response.json()["short_code"]

        # Generate some clicks
        await client.get(f"/s/{short_code}", follow_redirects=False)
        await client.get(f"/s/{short_code}", follow_redirects=False)

        response = await client.get(f"/api/stats/{short_code}")

        assert response.status_code == 200
        data = response.json()
        assert data["total_clicks"] == 2
        assert data["clicks_today"] == 2
        assert len(data["recent_clicks"]) == 2

    @pytest.mark.asyncio
    async def test_get_stats_not_found(self, client: AsyncClient):
        """Test getting stats for non-existent short code."""
        response = await client.get("/api/stats/nonexistent")

        assert response.status_code == 404


class TestDeleteShortURL:
    """Tests for DELETE /api/{short_code} endpoint."""

    @pytest.mark.asyncio
    async def test_delete_short_url(self, client: AsyncClient, test_db: AsyncSession, sample_url_data: dict):
        """Test deleting a short URL."""
        create_response = await client.post("/api/shorten", json=sample_url_data)
        short_code = create_response.json()["short_code"]

        response = await client.delete(f"/api/{short_code}")

        assert response.status_code == 204

        # Verify URL is inactive
        result = await test_db.execute(
            select(URLMapping).where(URLMapping.short_code == short_code)
        )
        url_mapping = result.scalar_one()
        assert url_mapping.is_active is False

    @pytest.mark.asyncio
    async def test_delete_not_found(self, client: AsyncClient):
        """Test deleting non-existent short URL."""
        response = await client.delete("/api/nonexistent")

        assert response.status_code == 404


class TestListShortURLs:
    """Tests for GET /api/ endpoint."""

    @pytest.mark.asyncio
    async def test_list_short_urls(self, client: AsyncClient):
        """Test listing short URLs."""
        # Create a few URLs
        for i in range(3):
            await client.post("/api/shorten", json={
                "original_url": f"https://example.com/test{i}",
            })

        response = await client.get("/api/")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3
        assert data["page"] == 1
        assert data["page_size"] == 20

    @pytest.mark.asyncio
    async def test_list_short_urls_pagination(self, client: AsyncClient):
        """Test pagination of short URLs list."""
        for i in range(5):
            await client.post("/api/shorten", json={
                "original_url": f"https://example.com/test{i}",
            })

        response = await client.get("/api/", params={"page": 1, "page_size": 2})

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert len(data["items"]) == 2
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert data["total_pages"] == 3


class TestHealthCheck:
    """Tests for health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient):
        """Test health check endpoint."""
        response = await client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data