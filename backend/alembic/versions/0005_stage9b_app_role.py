"""Stage 9B: Create least-privilege uniguide_app runtime role with SELECT/INSERT/UPDATE only (no DDL, no DELETE).

Revision ID: 0005_stage9b_app_role
Revises: 0004_stage8a_entity_revisions
Create Date: 2026-12-03
"""

from typing import Sequence, Union
from alembic import op

revision: str = "0005_stage9b_app_role"
down_revision: Union[str, None] = "0004_stage8a_entity_revisions"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
    DO $$
    BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'uniguide_app') THEN
            CREATE ROLE uniguide_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
        END IF;
    END$$;

    REVOKE CREATE ON SCHEMA public FROM PUBLIC;
    REVOKE CREATE ON SCHEMA public FROM uniguide_app;
    GRANT USAGE ON SCHEMA public TO uniguide_app;

    REVOKE ALL ON ALL TABLES IN SCHEMA public FROM uniguide_app;
    REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM uniguide_app;

    GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO uniguide_app;
    REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON TABLE alembic_version FROM uniguide_app;
    GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO uniguide_app;

    -- Allow runtime role to switch into uniguide_public_ro via SET LOCAL ROLE in get_public_db()
    GRANT uniguide_public_ro TO uniguide_app;
    """)


def downgrade() -> None:
    op.execute("""
    DO $$
    BEGIN
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'uniguide_app') THEN
            -- Only revoke DB-local privileges; do not revoke cluster-wide role membership
            -- so other databases on the same PostgreSQL cluster are unaffected.
            REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM uniguide_app;
            REVOKE ALL ON ALL TABLES IN SCHEMA public FROM uniguide_app;
            REVOKE USAGE ON SCHEMA public FROM uniguide_app;
        END IF;
    END$$;
    """)
