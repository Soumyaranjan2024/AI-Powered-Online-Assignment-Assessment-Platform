"""ORM models.

Importing this package registers every table on ``Base.metadata`` so that
Alembic autogenerate and ``create_all`` see the full schema.
"""
from app.models.profile import StudentProfile, TeacherProfile
from app.models.role import (
    ROLE_ADMIN,
    ROLE_NAMES,
    ROLE_STUDENT,
    ROLE_TEACHER,
    Role,
)
from app.models.user import User

__all__ = [
    "Role",
    "User",
    "TeacherProfile",
    "StudentProfile",
    "ROLE_TEACHER",
    "ROLE_STUDENT",
    "ROLE_ADMIN",
    "ROLE_NAMES",
]
