"""Stage 25: Add explicit governance_policy ('TWO_PERSON' | 'SINGLE_OWNER') with auditable constraint updates.

Revision ID: 0007_stage25_single_owner_governance
Revises: 0006_stage20_review_proposals
Create Date: 2026-12-06
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0007_stage25_single_owner"
down_revision: Union[str, None] = "0006_stage20_review_proposals"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

WORKFLOW_TABLES = [
    ("institutions", "chk_inst_two_person_approval"),
    ("campuses", "chk_camp_two_person_approval"),
    ("programs", "chk_prog_two_person_approval"),
    ("program_offerings", "chk_off_two_person_approval"),
    ("eligibility_rules", "chk_elig_two_person_approval"),
    ("admission_cycles", "chk_adm_two_person_approval"),
    ("fee_schedules", "chk_fee_two_person_approval"),
    ("scholarships", "chk_sch_two_person_approval"),
    ("institution_affiliations", "chk_affil_two_person_approval"),
    ("program_accreditations", "chk_acc_two_person_approval"),
    ("qualifications", "chk_qual_two_person_approval"),
]


def upgrade() -> None:
    # 1. review_proposals
    op.add_column(
        "review_proposals",
        sa.Column("governance_policy", sa.Text(), nullable=False, server_default="TWO_PERSON"),
    )
    op.create_check_constraint(
        "chk_rp_gov_policy", "review_proposals", "governance_policy IN ('TWO_PERSON', 'SINGLE_OWNER')"
    )
    op.drop_constraint("chk_rp_two_person_approval", "review_proposals", type_="check")
    op.create_check_constraint(
        "chk_rp_two_person_approval",
        "review_proposals",
        "governance_policy = 'SINGLE_OWNER' OR submitted_by <> approved_by",
    )

    # 2. entity_revisions
    op.add_column(
        "entity_revisions",
        sa.Column("governance_policy", sa.Text(), nullable=False, server_default="TWO_PERSON"),
    )
    op.create_check_constraint(
        "chk_rev_gov_policy", "entity_revisions", "governance_policy IN ('TWO_PERSON', 'SINGLE_OWNER')"
    )
    op.drop_constraint("chk_rev_two_person_approval", "entity_revisions", type_="check")
    op.create_check_constraint(
        "chk_rev_two_person_approval",
        "entity_revisions",
        "governance_policy = 'SINGLE_OWNER' OR submitted_by <> approved_by",
    )

    # 3. 11 publication workflow tables
    for tbl, conname in WORKFLOW_TABLES:
        op.add_column(
            tbl,
            sa.Column("governance_policy", sa.Text(), nullable=False, server_default="TWO_PERSON"),
        )
        op.create_check_constraint(
            f"chk_{tbl}_gov_policy", tbl, "governance_policy IN ('TWO_PERSON', 'SINGLE_OWNER')"
        )
        op.drop_constraint(conname, tbl, type_="check")
        op.create_check_constraint(
            conname,
            tbl,
            "governance_policy = 'SINGLE_OWNER' OR submitted_by IS NULL OR approved_by IS NULL OR submitted_by <> approved_by",
        )


def downgrade() -> None:
    for tbl, conname in reversed(WORKFLOW_TABLES):
        op.drop_constraint(conname, tbl, type_="check")
        op.create_check_constraint(
            conname, tbl, "submitted_by IS NULL OR approved_by IS NULL OR submitted_by <> approved_by"
        )
        op.drop_constraint(f"chk_{tbl}_gov_policy", tbl, type_="check")
        op.drop_column(tbl, "governance_policy")

    op.drop_constraint("chk_rev_two_person_approval", "entity_revisions", type_="check")
    op.create_check_constraint("chk_rev_two_person_approval", "entity_revisions", "submitted_by <> approved_by")
    op.drop_constraint("chk_rev_gov_policy", "entity_revisions", type_="check")
    op.drop_column("entity_revisions", "governance_policy")

    op.drop_constraint("chk_rp_two_person_approval", "review_proposals", type_="check")
    op.create_check_constraint("chk_rp_two_person_approval", "review_proposals", "submitted_by <> approved_by")
    op.drop_constraint("chk_rp_gov_policy", "review_proposals", type_="check")
    op.drop_column("review_proposals", "governance_policy")
