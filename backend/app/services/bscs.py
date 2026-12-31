"""Published BSCS minimums and standard local test routes for completed SSC/HSSC."""
from decimal import Decimal
import re

from app.schemas.career_guidance import AdmissionCheck, StudentGuidanceProfile
from app.services.career_discovery import canonical_degree_key

FAST = "national-university-of-computer-and-emerging-sciences"
NUST = "national-university-of-sciences-and-technology"
FAST_URL = "https://www.nu.edu.pk/Admissions/EligibilityCriteria"
NUST_BASE = "https://nust.edu.pk/admissions/undergraduates/"


def is_bscs(title: str | None) -> bool:
    return canonical_degree_key(title or "") in {"bs|computer science", "|bscs", "bs|cs"}


def percent(marks: float, total: float) -> Decimal:
    return Decimal(str(marks)) * 100 / Decimal(str(total))


def check(profile: StudentGuidanceProfile, slug: str) -> AdmissionCheck | None:
    if slug not in {FAST, NUST} or profile.qualification not in {"fsc_pre_eng", "fsc_pre_med", "ics"}:
        return None
    fast = slug == FAST
    floor = 50 if fast else 60
    test_weight, hssc_weight = (50, 40) if fast else (75, 15)
    route = "FAST-NUCES" if fast else "NET-Engineering"
    name = re.sub(r"[^a-z0-9]", "", (profile.entry_test_name or "").lower())
    supported = name in ({"fastnuces", "fastnucestest", "nutest", "fastnutest"} if fast
                         else {"netengineering", "netengg", "nustnetengineering"})
    hssc = percent(profile.obtained_marks, profile.total_marks)
    ssc = (percent(profile.ssc_obtained_marks, profile.ssc_total_marks)
           if profile.ssc_total_marks is not None else None)
    issues, failed = [], []
    if ssc is None:
        issues.append("Add Matric marks to check the 60% minimum.")
    elif ssc < 60:
        failed.append("Matric marks fall below 60%.")
    if profile.result_status != "completed":
        issues.append("Recheck with final HSSC marks. Part I applicants should review provisional rules.")
    elif hssc < floor:
        failed.append(f"HSSC marks fall below {floor}%.")
    groups = {
        "fsc_pre_eng": {"pre_engineering"},
        "fsc_pre_med": {"pre_medical"},
        "ics": {"ics_math_physics", "ics_math_stats"},
    }
    if profile.subject_group not in groups[profile.qualification]:
        issues.append("Check that the subject group matches your qualification.")
    subjects = {s.lower().strip() for s in profile.subjects}
    if profile.qualification == "fsc_pre_med":
        if fast:
            issues.append("Confirm additional Mathematics passed or result pending with FAST.")
        else:
            issues.append("Without additional Mathematics, complete six credit hours of deficiency courses within one year.")
    elif not subjects.intersection({"math", "maths", "mathematics"}):
        issues.append("Confirm HSSC Mathematics in your subjects.")
    score = profile.entry_test_score_percent
    if not (profile.entry_test_taken and supported and score is not None):
        issues.append(f"Enter your {route} percentage for this calculation.")
    aggregate = None
    if not failed and not issues:
        aggregate = float(round((ssc * 10 + hssc * hssc_weight + Decimal(str(score)) * test_weight) / 100, 2))
    return AdmissionCheck(
        institution="FAST-NUCES" if fast else "NUST",
        minimum_hssc=floor, failed=failed, pending=issues, aggregate=aggregate,
        formula=f"10% Matric + {hssc_weight}% HSSC + {test_weight}% {route}",
        source=FAST_URL if fast else NUST_BASE + "eligibility-criteria-for-ug-programmes/",
        merit_source=FAST_URL if fast else NUST_BASE + "merit-criteria-for-admission-on-net-basis/",
    )


def compare(profile: StudentGuidanceProfile) -> list[AdmissionCheck]:
    if not is_bscs(profile.preferred_degree_query) or profile.level not in {"all", "undergraduate"}:
        return []
    return [item for slug in (FAST, NUST) if (item := check(profile, slug))]
