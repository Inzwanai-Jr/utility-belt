"""FastAPI dependencies."""

from typing import Annotated
from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models.url import URLMapping
from sqlalchemy import select


async def get_current_url_mapping(
    short_code: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> URLMapping:
    """
    Get URL mapping by short code.

    Args:
        short_code: The short code to look up
        db: Database session

    Returns:
        The URL mapping

    Raises:
        HTTPException: If URL mapping not found or inactive
    """
    result = await db.execute(
        select(URLMapping).where(
            URLMapping.short_code == short_code,
            URLMapping.is_active == True,
        )
    )
    url_mapping = result.scalar_one_or_none()

    if url_mapping is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found",
        )

    # Check expiration
    from datetime import datetime, timezone
    if url_mapping.expires_at and url_mapping.expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Short URL has expired",
        )

    return url_mapping


async def get_client_ip(request: Request) -> str:
    """Extract client IP address from request."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


async def get_user_agent(request: Request) -> str | None:
    """Extract user agent from request."""
    return request.headers.get("User-Agent")


async def get_referer(request: Request) -> str | None:
    """Extract referer from request."""
    return request.headers.get("Referer")


# Rate limiting dependency (simple in-memory for now)
# In production, use Redis or similar
class RateLimiter:
    """Simple in-memory rate limiter."""

    def __init__(self) -> None:
        self.requests: dict[str, list[float]] = {}

    async def check_rate_limit(
        self,
        identifier: str,
        limit: int = 60,
        window_seconds: int = 60,
    ) -> None:
        """Check if identifier has exceeded rate limit."""
        import time

        now = time.time()
        if identifier not in self.requests:
            self.requests[identifier] = []

        # Clean old requests
        self.requests[identifier] = [
            req_time
            for req_time in self.requests[identifier]
            if now - req_time < window_seconds
        ]

        if len(self.requests[identifier]) >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
            )

        self.requests[identifier].append(now)


rate_limiter = RateLimiter()


async def rate_limit_dependency(
    request: Request,
    settings=Depends(get_settings),
) -> None:
    """Rate limiting dependency."""
    client_ip = await get_client_ip(request)
    await rate_limiter.check_rate_limit(
        identifier=client_ip,
        limit=settings.rate_limit,
        window_seconds=60,
    )