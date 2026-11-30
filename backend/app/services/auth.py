"""Authentication service: registration, credential checks and lookups."""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.profile import StudentProfile, TeacherProfile
from app.models.role import ROLE_STUDENT, ROLE_TEACHER, Role
from app.models.user import User


class EmailAlreadyRegisteredError(Exception):
    """Raised when registering with an email that already exists."""


def normalize_email(email: str) -> str:
    """Emails are stored lower-cased so lookups are case-insensitive."""
    return email.strip().lower()


def get_user_by_email(db: Session, email: str) -> User | None:
    normalized = normalize_email(email)
    return db.scalar(select(User).where(func.lower(User.email) == normalized))


def _get_role(db: Session, name: str) -> Role | None:
    return db.scalar(select(Role).where(Role.name == name))


def create_user(
    db: Session,
    *,
    email: str,
    password: str,
    full_name: str,
    role: str,
) -> User:
    """Create a user (and its role-specific profile) or raise."""
    normalized = normalize_email(email)
    if get_user_by_email(db, normalized) is not None:
        raise EmailAlreadyRegisteredError(normalized)

    role_row = _get_role(db, role)
    if role_row is None:
        # Roles are seeded by the migration; a missing row is a misconfiguration.
        raise RuntimeError(f"role '{role}' has not been seeded")

    user = User(
        email=normalized,
        password_hash=hash_password(password),
        full_name=full_name.strip(),
        role_id=role_row.id,
    )
    if role == ROLE_TEACHER:
        user.teacher_profile = TeacherProfile()
    elif role == ROLE_STUDENT:
        user.student_profile = StudentProfile()

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    """Return the user when the credentials are valid, otherwise ``None``."""
    user = get_user_by_email(db, email)
    if user is None or not verify_password(password, user.password_hash):
        return None
    return user
