"""Background job definitions for scheduled source freshness & link-rot checks.
Registered for worker execution; does not run external scraping during Stage 6B.
"""

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class BackgroundJobSpec:
    name: str
    schedule_cron: str
    description: str
    handler_name: str


REGISTERED_JOBS: tuple[BackgroundJobSpec, ...] = (
    BackgroundJobSpec(
        name="admission_deadline_freshness_sweep",
        schedule_cron="0 2 * * *",
        description="Flags open admission_cycles whose application_deadline_date < CURRENT_DATE in audit queue",
        handler_name="jobs.sweep_stale_admissions",
    ),
    BackgroundJobSpec(
        name="accreditation_validity_expiry_sweep",
        schedule_cron="0 3 * * 0",
        description="Flags accredited program_accreditations whose valid_to_date < CURRENT_DATE for reviewer check",
        handler_name="jobs.sweep_expired_accreditations",
    ),
    BackgroundJobSpec(
        name="expired_refresh_session_cleanup",
        schedule_cron="0 4 * * *",
        description="Purges expired/revoked user_sessions older than 30 days",
        handler_name="jobs.cleanup_old_sessions",
    ),
)


def list_registered_jobs() -> list[dict[str, str]]:
    return [
        {"name": j.name, "schedule_cron": j.schedule_cron, "description": j.description}
        for j in REGISTERED_JOBS
    ]
