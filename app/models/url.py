"""URL mapping and click analytics models."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    String,
    Text,
    Integer,
    DateTime,
    ForeignKey,
    Index,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin


class URLMapping(Base, TimestampMixin):
    """Model for storing URL mappings."""

    __tablename__ = "url_mappings"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    short_code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        index=True,
        nullable=False,
    )
    original_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    custom_alias: Mapped[Optional[str]] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=True,
    )
    click_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
    )

    # Relationship to click analytics
    clicks: Mapped[list["ClickAnalytics"]] = relationship(
        "ClickAnalytics",
        back_populates="url_mapping",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # Indexes
    __table_args__ = (
        Index("ix_url_mappings_short_code_active", "short_code", "is_active"),
        Index("ix_url_mappings_expires_at", "expires_at"),
    )

    def __repr__(self) -> str:
        return f"<URLMapping(short_code='{self.short_code}', original_url='{self.original_url}')>"


class ClickAnalytics(Base, TimestampMixin):
    """Model for storing click analytics."""

    __tablename__ = "click_analytics"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    url_mapping_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("url_mappings.id", ondelete="CASCADE"),
        nullable=False,
    )
    ip_address: Mapped[Optional[str]] = mapped_column(
        String(45),  # IPv6 max length
        nullable=True,
    )
    user_agent: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    referer: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    country: Mapped[Optional[str]] = mapped_column(
        String(2),  # ISO country code
        nullable=True,
    )

    # Relationship
    url_mapping: Mapped["URLMapping"] = relationship(
        "URLMapping",
        back_populates="clicks",
    )

    # Indexes
    __table_args__ = (
        Index("ix_click_analytics_url_mapping_id", "url_mapping_id"),
        Index("ix_click_analytics_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<ClickAnalytics(url_mapping_id='{self.url_mapping_id}', ip='{self.ip_address}')>"