"""Shared pytest fixtures.

A throwaway in-memory SQLite database stands in for PostgreSQL so the auth
tests run without Docker. The production application targets PostgreSQL via
the Alembic migrations.
"""
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  (register tables on Base.metadata)
from app.core.database import Base, get_db
from app.main import app
from app.models.role import ROLE_NAMES, Role


@pytest.fixture()
def engine() -> Iterator[Engine]:
    """A fresh in-memory database with the fixed role set seeded."""
    eng = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    Base.metadata.create_all(eng)
    with Session(eng) as session:
        session.add_all(Role(name=name) for name in ROLE_NAMES)
        session.commit()
    yield eng
    Base.metadata.drop_all(eng)
    eng.dispose()


@pytest.fixture()
def session_factory(engine: Engine) -> sessionmaker:
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


@pytest.fixture()
def client(engine: Engine, session_factory: sessionmaker) -> Iterator[TestClient]:
    """TestClient wired to the in-memory database via a dependency override."""

    def override_get_db() -> Iterator[Session]:
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
