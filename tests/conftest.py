"""Pytest fixtures for isolated PostgreSQL 16.6 Stage 6B testing."""

import os
from pathlib import Path
import sys

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import psycopg
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

ALLOWED_DISPOSABLE_TEST_DBS = frozenset({"uniguide_pytest_isolated"})
TEST_DB_NAME = "uniguide_pytest_isolated"
ADMIN_DSN = "host=127.0.0.1 port=55432 dbname=postgres user=postgres"
TEST_DATABASE_URL = f"postgresql+psycopg://postgres@127.0.0.1:55432/{TEST_DB_NAME}"

if TEST_DB_NAME not in ALLOWED_DISPOSABLE_TEST_DBS or TEST_DB_NAME in ("uniguide_test_6b", "uniguide_preview_dev"):
    raise RuntimeError(f"Refusing to configure destructive test fixture against protected database: {TEST_DB_NAME}")

os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ["JWT_SECRET_KEY"] = "test-only-stage6b-secret-key-min-32-bytes-long"

from app.core.config import get_settings  # noqa: E402
from app.db.session import get_db, get_engine, get_public_db, get_session_factory  # noqa: E402
from app.main import create_app  # noqa: E402


def get_alembic_config() -> Config:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    cfg.set_main_option("sqlalchemy.url", TEST_DATABASE_URL)
    return cfg


@pytest.fixture(scope="session", autouse=True)
def isolated_test_database():
    if TEST_DB_NAME not in ALLOWED_DISPOSABLE_TEST_DBS or TEST_DB_NAME in ("uniguide_test_6b", "uniguide_preview_dev"):
        raise RuntimeError(f"Refusing destructive DROP DATABASE on non-isolated target: {TEST_DB_NAME}")

    get_settings.cache_clear()
    get_engine.cache_clear()
    get_session_factory.cache_clear()

    with psycopg.connect(ADMIN_DSN, autocommit=True) as conn:
        conn.execute(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = %s AND pid <> pg_backend_pid();",
            (TEST_DB_NAME,),
        )
        conn.execute(f"DROP DATABASE IF EXISTS {TEST_DB_NAME};")
        conn.execute(f"CREATE DATABASE {TEST_DB_NAME};")

    command.upgrade(get_alembic_config(), "head")
    yield

    get_engine().dispose()


@pytest.fixture()
def db_session():
    engine = create_engine(TEST_DATABASE_URL, future=True)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        engine.dispose()


@pytest.fixture()
def client(db_session):
    app = create_app()

    def _override_db():
        yield db_session

    def _override_public_db():
        db_session.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
        try:
            yield db_session
        finally:
            db_session.rollback()

    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[get_public_db] = _override_public_db
    with TestClient(app) as c:
        yield c
