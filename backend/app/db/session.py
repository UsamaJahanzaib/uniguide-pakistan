"""SQLAlchemy 2.0 synchronous engine & session factory for PostgreSQL + psycopg 3."""

from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    settings = get_settings()
    return create_engine(settings.database_url, pool_pre_ping=True, future=True)


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    db = get_session_factory()()
    try:
        yield db
    finally:
        db.close()


def get_public_db() -> Generator[Session, None, None]:
    """Read-only session restricted at the PostgreSQL permission level to uniguide_public_ro."""
    db = get_session_factory()()
    try:
        db.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
        yield db
    finally:
        db.rollback()
        db.close()


@lru_cache(maxsize=1)
def get_preview_engine() -> Engine:
    settings = get_settings()
    if settings.app_env.strip().lower() == "production" or not settings.enable_preview_mode or not settings.preview_database_url:
        raise RuntimeError("Preview database is disabled.")
    return create_engine(settings.preview_database_url, pool_pre_ping=True, future=True)


@lru_cache(maxsize=1)
def get_preview_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_preview_engine(), autoflush=False, autocommit=False, expire_on_commit=False)


def get_preview_db() -> Generator[Session, None, None]:
    """Read-only session against isolated preview DB, restricted to uniguide_public_ro."""
    settings = get_settings()
    if settings.app_env.strip().lower() == "production" or not settings.enable_preview_mode or not settings.preview_database_url:
        raise RuntimeError("Preview database is disabled.")
    db = get_preview_session_factory()()
    try:
        db.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
        yield db
    finally:
        db.rollback()
        db.close()
