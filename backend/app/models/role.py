"""Role lookup table."""
from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import SmallIntPk

if TYPE_CHECKING:
    from app.models.user import User

ROLE_TEACHER = "teacher"
ROLE_STUDENT = "student"
ROLE_ADMIN = "admin"
ROLE_NAMES = (ROLE_TEACHER, ROLE_STUDENT, ROLE_ADMIN)


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(SmallIntPk, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)

    users: Mapped[list["User"]] = relationship(back_populates="role")
