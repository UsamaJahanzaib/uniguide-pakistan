"""Published BSCS minimums and standard local test routes for completed SSC/HSSC."""
from decimal import Decimal
from dataclasses import dataclass
import re

from app.schemas.career_guidance import AdmissionCheck, StudentGuidanceProfile
from app.services.career_discovery import canonical_degree_key

FAST = "national-university-of-computer-and-emerging-sciences"
NUST = "national-university-of-sciences-and-technology"
FAST_URL = "https://www.nu.edu.pk/Admissions/EligibilityCriteria"
NUST_BASE = "https://nust.edu.pk/admissions/undergraduates/"


CUST = "capital-university-of-science-and-technology"
GIKI = "ghulam-ishaq-khan-institute-of-engineering-sciences-and-technology"


@dataclass(frozen=True)
class Route:
    university: str
    hssc: int
    ssc: int | None
    test: str
    aliases: tuple[str, ...]
    weights: tuple[int, int, int]  # SSC, HSSC, admission test
    criteria: str
    merit: str | None = None


ROUTES = {
    FAST: Route("FAST-NUCES", 50, 60, "FAST-NUCES",
                ("fastnuces", "fastnucestest", "nutest", "fastnutest"), (10, 40, 50), FAST_URL),
    NUST: Route("NUST", 60, 60, "NET-Engineering", ("netengineering", "netengg", "nustnetengineering"),
                (10, 15, 75), NUST_BASE + "eligibility-criteria-for-ug-programmes/",
                NUST_BASE + "merit-criteria-for-admission-on-net-basis/"),
    CUST: Route("CUST", 50, None, "CUST Admission Test", ("cust", "custtest", "custadmissiontest"),
                (10, 50, 40), "https://cust.edu.pk/bs-computer-science/",
                "https://cust.edu.pk/merit-list-preparation/"),
    GIKI: Route("GIKI", 60, None, "GIKI Admission Test",
                ("giki", "gikitest", "gikiadmissiontest", "gikientrytest"), (15, 0, 85),
                "https://giki.edu.pk/admissions/admissions-undergraduates/eligibility-criteria/"),
}


def is_bscs(title: str | None) -> bool:
    return canonical_degree_key(title or "") in {"bs|computer science", "|bscs", "bs|cs"}


def percent(marks: float, total: float) -> Decimal:
    return Decimal(str(marks)) * 100 / Decimal(str(total))


def giki_subjects(profile: StudentGuidanceProfile) -> tuple[list[str], list[str]]:
    subjects = {s.lower().strip() for s in profile.subjects}
    below, missing = [], []
    for label, mark in [("Mathematics", profile.math_percent), ("Physics", profile.physics_percent)]:
        if label.lower() not in subjects or mark is None or profile.result_status != "completed":
            missing.append(f"Confirm final HSSC {label} marks. Minimum 60% in each subject.")
        elif mark < 60:
            below.append(f"{label} falls below 60%.")
    return below, missing


def check(profile: StudentGuidanceProfile, slug: str) -> AdmissionCheck | None:
    if slug not in ROUTES or profile.qualification not in {"fsc_pre_eng", "fsc_pre_med", "ics"}:
        return None
    policy = ROUTES[slug]
    floor = policy.hssc
    ssc_weight, hssc_weight, test_weight = policy.weights
    route = policy.test
    name = re.sub(r"[^a-z0-9]", "", (profile.entry_test_name or "").lower())
    supported = name in policy.aliases
    hssc = percent(profile.obtained_marks, profile.total_marks)
    ssc = (percent(profile.ssc_obtained_marks, profile.ssc_total_marks)
           if profile.ssc_total_marks is not None else None)
    issues, failed = [], []
    if ssc is None:
        issues.append("Add Matric marks to calculate your aggregate.")
    elif policy.ssc is not None and ssc < policy.ssc:
        failed.append("Matric marks fall below the published minimum.")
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
        if slug == FAST:
            issues.append("Confirm additional Mathematics passed or result pending with FAST.")
        elif slug == NUST:
            issues.append("Without additional Mathematics, complete six credit hours of deficiency courses within one year.")
        else:
            issues.append("Confirm the required HSSC Mathematics pathway with admissions.")
    elif not subjects.intersection({"math", "maths", "mathematics"}):
        issues.append("Confirm HSSC Mathematics in your subjects.")
    if slug == GIKI:
        below, missing = giki_subjects(profile)
        failed.extend(below)
        issues.extend(missing)
    score = profile.entry_test_score_percent
    if not (profile.entry_test_taken and supported and score is not None):
        issues.append(f"Enter your {route} percentage for this calculation.")
    aggregate = None
    if not failed and not issues:
        aggregate = float(round((ssc * ssc_weight + hssc * hssc_weight + Decimal(str(score)) * test_weight) / 100, 2))
    formula = " + ".join(f"{w}% {part}" for w, part in zip(policy.weights, ("Matric", "HSSC", route)) if w)
    return AdmissionCheck(
        institution=policy.university, minimum_ssc=policy.ssc,
        minimum_hssc=floor, failed=failed, pending=issues, aggregate=aggregate,
        formula=formula, source=policy.criteria, merit_source=policy.merit or policy.criteria,
    )


def compare(profile: StudentGuidanceProfile) -> list[AdmissionCheck]:
    if not is_bscs(profile.preferred_degree_query) or profile.level not in {"all", "undergraduate"}:
        return []
    return [item for slug in ROUTES if (item := check(profile, slug))]
