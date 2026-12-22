from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, DateTime, Identity, MetaData, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# Deterministic constraint names, so Alembic migrations can refer to them.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    type_annotation_map = {str: Text, datetime: DateTime(timezone=True)}  # noqa: RUF012


class Posting(Base):
    """A job posting as published on one source. The same job may exist as several postings
    (reposts, agencies, other boards); deduplication groups them later."""

    __tablename__ = "postings"
    __table_args__ = (UniqueConstraint("source", "source_id"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    source: Mapped[str]  # where the posting was found, e.g. a job board's name
    source_id: Mapped[str]  # the posting's id on that source
    url: Mapped[str]
    title: Mapped[str]
    company: Mapped[str]
    company_url: Mapped[str | None]
    location: Mapped[str | None]
    apply_url: Mapped[str | None]  # employer's own application page, when known
    tags: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default="{}")  # e.g. "Full-time", "Hybrid"
    description: Mapped[str] = mapped_column(server_default="")
    attributes: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default="{}")  # anything else
    first_seen_at: Mapped[datetime]
    last_seen_at: Mapped[datetime]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())
