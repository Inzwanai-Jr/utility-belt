"""Pytest configuration and fixtures."""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import create_app
from app.config import Settings
from app.database import Base, Database, get_db
from app.models.url import URLMapping, ClickAnalytics


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    """Test settings."""
    return Settings(
        debug=True,
        database_url="sqlite+aiosqlite:///:memory:",
        base_url="http://testserver",
    )


@pytest_asyncio.fixture(scope="function")
async def test_db(test_settings: Settings) -> AsyncSession:
    """Create a test database session."""
    engine = create_async_engine(
        test_settings.database_url,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def client(test_db: AsyncSession, test_settings: Settings) -> AsyncClient:
    """Create a test client with overridden dependencies."""
    app = create_app()

    # Override the database dependency
    async def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def sample_url_data() -> dict:
    """Sample URL data for testing."""
    return {
        "original_url": "https://example.com/very/long/url/path",
        "custom_alias": None,
        "expires_in_days": 30,
    }