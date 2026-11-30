"""Idempotent database seeding.

Usage (from ``backend/`` with the venv active):

    python -m app.db.seed                       # roles only
    $env:SEED_DEMO_USERS="true"; python -m app.db.seed   # + demo users

Roles are also seeded by the initial migration, so ``seed_roles`` is a safe
no-op when they already exist.
"""
from __future__ import annotations

import os

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.role import ROLE_NAMES, Role
from app.services import auth as auth_service

DEMO_USERS = (
    ("teacher@example.com", "password123", "Demo Teacher", "teacher"),
    ("student@example.com", "password123", "Demo Student", "student"),
)


def seed_roles(db: Session) -> None:
    existing = set(db.scalars(select(Role.name)))
    for name in ROLE_NAMES:
        if name not in existing:
            db.add(Role(name=name))
    db.commit()


def seed_demo_users(db: Session) -> None:
    for email, password, full_name, role in DEMO_USERS:
        if auth_service.get_user_by_email(db, email) is None:
            auth_service.create_user(
                db, email=email, password=password, full_name=full_name, role=role
            )


def main() -> None:
    with SessionLocal() as db:
        seed_roles(db)
        if os.getenv("SEED_DEMO_USERS", "").lower() in {"1", "true", "yes"}:
            seed_demo_users(db)
    print("Seed complete.")


if __name__ == "__main__":
    main()
