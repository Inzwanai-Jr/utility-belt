"""Pydantic schemas for URL operations."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl, ConfigDict
import uuid


class URLCreate(BaseModel):
    """Schema for creating a short URL."""

    original_url: HttpUrl = Field(
        ...,
        description="The original URL to shorten",
        examples=["https://example.com/very/long/url/path"],
    )
    custom_alias: Optional[str] = Field(
        default=None,
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="Optional custom alias for the short URL",
        examples=["my-custom-link"],
    )
    expires_in_days: Optional[int] = Field(
        default=None,
        ge=1,
        le=3650,
        description="Number of days until the short URL expires",
        examples=[30],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "original_url": "https://example.com/very/long/url/path",
                "custom_alias": "my-link",
                "expires_in_days": 30,
            }
        }
    )


class URLResponse(BaseModel):
    """Schema for URL creation response."""

    id: uuid.UUID
    short_code: str
    short_url: str
    original_url: str
    custom_alias: Optional[str] = None
    click_count: int = 0
    expires_at: Optional[datetime] = None
    is_active: bool = True
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class URLStats(BaseModel):
    """Schema for URL statistics."""

    id: uuid.UUID
    short_code: str
    short_url: str
    original_url: str
    custom_alias: Optional[str] = None
    total_clicks: int
    clicks_today: int
    clicks_this_week: int
    clicks_this_month: int
    expires_at: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    recent_clicks: list["ClickInfo"] = []

    model_config = ConfigDict(from_attributes=True)


class ClickInfo(BaseModel):
    """Schema for individual click information."""

    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    referer: Optional[str] = None
    country: Optional[str] = None
    clicked_at: datetime

    model_config = ConfigDict(from_attributes=True)


class URLListResponse(BaseModel):
    """Schema for paginated URL list response."""

    items: list[URLResponse]
    total: int
    page: int
    page_size: int
    total_pages: int