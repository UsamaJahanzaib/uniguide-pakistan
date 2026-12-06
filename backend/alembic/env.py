"""Alembic environment configuration using DATABASE_URL from app settings or env."""

from logging.config import fileConfig
import os

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import FORBIDDEN_STAGING_DBS, STAGING_REQUIRED_DB_NAME, extract_database_name, get_settings
from app.db.base import Base
import app.models  # noqa: F401  # Register all models on Base.metadata

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_url() -> str:
    url = os.environ.get("DATABASE_URL") or get_settings().database_url
    if os.environ.get("APP_ENV", "").strip().lower() == "staging":
        db_name = extract_database_name(url)
        if db_name in FORBIDDEN_STAGING_DBS or db_name != STAGING_REQUIRED_DB_NAME:
            raise RuntimeError(
                f"Staging Alembic migration rejected: target DB must be '{STAGING_REQUIRED_DB_NAME}' (got '{db_name or '<unset>'}')."
            )
    return url


def run_migrations_offline() -> None:
    context.configure(
        url=get_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    cfg = config.get_section(config.config_ini_section, {})
    cfg["sqlalchemy.url"] = get_url()
    connectable = engine_from_config(cfg, prefix="sqlalchemy.", poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
