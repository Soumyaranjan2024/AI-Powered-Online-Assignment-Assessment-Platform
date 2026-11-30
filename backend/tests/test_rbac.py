"""Tests for the RBAC role-guard dependency factory."""
import pytest
from fastapi import HTTPException

from app.api.deps import require_roles
from app.models.role import Role
from app.models.user import User


def _user(role_name: str) -> User:
    user = User(
        id=1,
        email="user@example.com",
        password_hash="not-used",
        full_name="Test User",
        role_id=1,
    )
    user.role = Role(id=1, name=role_name)
    return user


def test_require_roles_allows_a_listed_role() -> None:
    guard = require_roles("teacher", "admin")
    teacher = _user("teacher")
    assert guard(teacher) is teacher


def test_require_roles_denies_an_unlisted_role() -> None:
    guard = require_roles("teacher")
    with pytest.raises(HTTPException) as exc_info:
        guard(_user("student"))
    assert exc_info.value.status_code == 403
