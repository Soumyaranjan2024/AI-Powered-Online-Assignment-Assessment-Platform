"""Shared ORM building blocks: a portable PK type and timestamp columns."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Integer, SmallInteger, func
from sqlalchemy.orm import Mapped, mapped_column

# PostgreSQL uses BIGSERIAL / SMALLSERIAL; those integer primary keys do not
# autoincrement on SQLite (they are not a rowid alias), so fall back to INTEGER
# there to keep the test suite portable.
BigIntPk = BigInteger().with_variant(Integer, "sqlite")
SmallIntPk = SmallInteger().with_variant(Integer, "sqlite")


class TimestampMixin:
    """Adds database-managed ``created_at`` / ``updated_at`` columns."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
