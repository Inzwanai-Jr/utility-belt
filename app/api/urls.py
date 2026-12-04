"""URL shortening API routes."""

from datetime import datetime, timedelta, timezone
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models.url import ClickAnalytics, URLMapping
from app.schemas.url import URLCreate, URLListResponse, URLResponse, URLStats

router = APIRouter(prefix="/api", tags=["urls"])


@router.post(
    "/shorten",
    response_model=URLResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a short URL",
    description="Create a short URL from a long URL. Optionally provide a custom alias and expiration.",
)
async def create_short_url(
    url_data: URLCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> URLResponse:
    """Create a new short URL."""
    settings = get_settings()

    # Check if custom alias is provided and available
    if url_data.custom_alias:
        result = await db.execute(
            select(URLMapping).where(URLMapping.custom_alias == url_data.custom_alias)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Custom alias already in use",
            )
        short_code = url_data.custom_alias
    else:
        # Generate unique short code
        from app.core.short_code import generate_unique_short_code
        short_code = await generate_unique_short_code(db)

    # Calculate expiration
    expires_at = None
    if url_data.expires_in_days:
        expires_at = datetime.now(timezone.utc) + timedelta(days=url_data.expires_in_days)

    # Create URL mapping
    url_mapping = URLMapping(
        short_code=short_code,
        original_url=str(url_data.original_url),
        custom_alias=url_data.custom_alias,
        expires_at=expires_at,
    )

    db.add(url_mapping)
    await db.commit()
    await db.refresh(url_mapping)

    # Build response
    short_url = f"{settings.base_url}/s/{short_code}"
    return URLResponse(
        id=url_mapping.id,
        short_code=url_mapping.short_code,
        short_url=short_url,
        original_url=url_mapping.original_url,
        custom_alias=url_mapping.custom_alias,
        click_count=url_mapping.click_count,
        expires_at=url_mapping.expires_at,
        is_active=url_mapping.is_active,
        created_at=url_mapping.created_at,
    )


@router.get(
    "/stats/{short_code}",
    response_model=URLStats,
    summary="Get URL statistics",
    description="Get click statistics for a short URL.",
)
async def get_url_stats(
    short_code: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> URLStats:
    """Get statistics for a short URL."""
    # Get URL mapping
    result = await db.execute(
        select(URLMapping).where(URLMapping.short_code == short_code)
    )
    url_mapping = result.scalar_one_or_none()

    if url_mapping is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found",
        )

    settings = get_settings()
    short_url = f"{settings.base_url}/s/{short_code}"

    # Get click statistics
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=now.weekday())
    month_start = today_start.replace(day=1)

    # Total clicks
    total_clicks_result = await db.execute(
        select(func.count(ClickAnalytics.id)).where(
            ClickAnalytics.url_mapping_id == url_mapping.id
        )
    )
    total_clicks = total_clicks_result.scalar() or 0

    # Clicks today
    clicks_today_result = await db.execute(
        select(func.count(ClickAnalytics.id)).where(
            ClickAnalytics.url_mapping_id == url_mapping.id,
            ClickAnalytics.created_at >= today_start,
        )
    )
    clicks_today = clicks_today_result.scalar() or 0

    # Clicks this week
    clicks_week_result = await db.execute(
        select(func.count(ClickAnalytics.id)).where(
            ClickAnalytics.url_mapping_id == url_mapping.id,
            ClickAnalytics.created_at >= week_start,
        )
    )
    clicks_this_week = clicks_week_result.scalar() or 0

    # Clicks this month
    clicks_month_result = await db.execute(
        select(func.count(ClickAnalytics.id)).where(
            ClickAnalytics.url_mapping_id == url_mapping.id,
            ClickAnalytics.created_at >= month_start,
        )
    )
    clicks_this_month = clicks_month_result.scalar() or 0

    # Recent clicks (last 10)
    recent_clicks_result = await db.execute(
        select(ClickAnalytics)
        .where(ClickAnalytics.url_mapping_id == url_mapping.id)
        .order_by(ClickAnalytics.created_at.desc())
        .limit(10)
    )
    recent_clicks = recent_clicks_result.scalars().all()

    recent_click_infos = [
        {
            "ip_address": click.ip_address,
            "user_agent": click.user_agent,
            "referer": click.referer,
            "country": click.country,
            "clicked_at": click.created_at,
        }
        for click in recent_clicks
    ]

    return URLStats(
        id=url_mapping.id,
        short_code=url_mapping.short_code,
        short_url=short_url,
        original_url=url_mapping.original_url,
        custom_alias=url_mapping.custom_alias,
        total_clicks=total_clicks,
        clicks_today=clicks_today,
        clicks_this_week=clicks_this_week,
        clicks_this_month=clicks_this_month,
        expires_at=url_mapping.expires_at,
        is_active=url_mapping.is_active,
        created_at=url_mapping.created_at,
        recent_clicks=recent_click_infos,
    )


@router.delete(
    "/{short_code}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a short URL",
    description="Delete a short URL (soft delete - marks as inactive).",
)
async def delete_short_url(
    short_code: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    """Delete (deactivate) a short URL."""
    result = await db.execute(
        select(URLMapping).where(URLMapping.short_code == short_code)
    )
    url_mapping = result.scalar_one_or_none()

    if url_mapping is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found",
        )

    url_mapping.is_active = False
    await db.commit()


@router.get(
    "/",
    response_model=URLListResponse,
    summary="List all short URLs",
    description="List all short URLs with pagination.",
)
async def list_short_urls(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = 1,
    page_size: int = 20,
) -> URLListResponse:
    """List all short URLs with pagination."""
    if page < 1:
        page = 1
    if page_size < 1 or page_size > 100:
        page_size = 20

    # Get total count
    total_result = await db.execute(select(func.count(URLMapping.id)))
    total = total_result.scalar() or 0

    # Get paginated results
    offset = (page - 1) * page_size
    result = await db.execute(
        select(URLMapping)
        .order_by(URLMapping.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    url_mappings = result.scalars().all()

    settings = get_settings()
    items = [
        URLResponse(
            id=url.id,
            short_code=url.short_code,
            short_url=f"{settings.base_url}/s/{url.short_code}",
            original_url=url.original_url,
            custom_alias=url.custom_alias,
            click_count=url.click_count,
            expires_at=url.expires_at,
            is_active=url.is_active,
            created_at=url.created_at,
        )
        for url in url_mappings
    ]

    total_pages = (total + page_size - 1) // page_size

    return URLListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )