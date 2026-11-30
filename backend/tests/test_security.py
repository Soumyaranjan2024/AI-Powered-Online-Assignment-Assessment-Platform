"""Unit tests for password hashing and JWT helpers."""
import pytest
from jose import JWTError

from app.core.security import (
    TOKEN_TYPE_ACCESS,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_password_hash_round_trip() -> None:
    hashed = hash_password("s3cret-password")
    assert hashed != "s3cret-password"
    assert verify_password("s3cret-password", hashed)
    assert not verify_password("wrong-password", hashed)


def test_access_token_round_trip() -> None:
    payload = decode_token(create_access_token("42"), expected_type=TOKEN_TYPE_ACCESS)
    assert payload["sub"] == "42"


def test_refresh_token_cannot_be_used_as_access_token() -> None:
    token = create_refresh_token("42")
    with pytest.raises(JWTError):
        decode_token(token, expected_type=TOKEN_TYPE_ACCESS)
