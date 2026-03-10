from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import TimestampMixin


class Source(Base, TimestampMixin):
    __tablename__ = 'sources'

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    type: Mapped[str] = mapped_column(String(50), default='page', nullable=False)
    scrape_mode: Mapped[str] = mapped_column(String(50), default='static_html', nullable=False)
    selector: Mapped[str | None] = mapped_column(String(255), nullable=True)
    schedule_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    user = relationship('User', back_populates='sources')
    runs = relationship('SourceRun', back_populates='source', cascade='all, delete-orphan')
    items = relationship('SourceItem', back_populates='source', cascade='all, delete-orphan')
