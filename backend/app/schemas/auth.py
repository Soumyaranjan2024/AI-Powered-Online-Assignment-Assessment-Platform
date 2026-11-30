"""Auth API request/response contracts (Pydantic v2)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, EmailStr, Field

if TYPE_CHECKING:
    from app.models.user import User

# Roles a visitor may self-register with (admin is provisioned internally).
PublicRole = Literal["teacher", "student"]


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)
    role: PublicRole


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str


class MeResponse(UserOut):
    profile: dict | None = None


def user_out(user: "User") -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role_name,
    )


def me_out(user: "User") -> MeResponse:
    profile: dict | None = None
    if user.teacher_profile is not None:
        profile = {
            "department": user.teacher_profile.department,
            "designation": user.teacher_profile.designation,
        }
    elif user.student_profile is not None:
        profile = {
            "roll_number": user.student_profile.roll_number,
            "batch": user.student_profile.batch,
            "program": user.student_profile.program,
        }
    return MeResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role_name,
        profile=profile,
    )
