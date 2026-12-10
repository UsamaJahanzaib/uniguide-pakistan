"""Canonical, auditable degree/program matching for Stage 17.4.3 Career Guidance.

Prevents generic prefixes ('bachelor', 'of', 'science', 'bs', 'be') from matching
unrelated disciplines (e.g. Psychology or Design) and keeps distinct degrees
(e.g. BS Computer Science vs BS Software Engineering) strictly separated.
"""

from dataclasses import dataclass
import re

GENERIC_DEGREE_STOPWORDS = frozenset({
    "bachelor",
    "bachelors",
    "bachelor's",
    "bs",
    "bsc",
    "b.sc",
    "be",
    "b.e",
    "bba",
    "of",
    "in",
    "the",
    "and",
    "with",
    "science",
    "sciences",
    "engineering",
    "technology",
    "honours",
    "hons",
    "degree",
    "program",
    "4-year",
    "4",
    "years",
})

# Tokens that must NOT be treated as standalone matches; core discipline phrases are checked explicitly.
PREFIX_STRIP_RE = re.compile(
    r"^(?:bachelor(?:'s|s)?\s+of\s+science(?:\s+in)?|bachelor(?:'s|s)?\s+of|b\.?\s*sc\.?\s*(?:\(hons\.?\))?\s*(?:in)?|bs|be|b\.e)\s+",
    re.I,
)
# Award/abbreviation parentheticals that qualify a title without being the
# discipline itself, e.g. "BS Computer Science (BS CS)". A parenthetical
# that *is* the discipline, e.g. "Bachelor of Science (Electrical
# Engineering)", is never stripped (see DEF-17.4.4-01 tests).
PAREN_QUALIFIER_RE = re.compile(
    r"\((?:pec|non-pec|non\s*engineering|bsse|bs\s*se|bscs|bs\s*cs|bsai|bs\s*ai"
    r"|bsds|bs\s*ds|bsit|bs\s*it|b\.?\s*sc\.?|hons\.?|honours|morning|evening"
    r"|4\s*years?|5th\s*semester)\)",
    re.I,
)


@dataclass(frozen=True)
class CanonicalProgramSpec:
    canonical_id: str
    canonical_title: str
    level: str
    approved_aliases: tuple[str, ...]
    excluded_substrings: tuple[str, ...] = ("post adp", "post-adp", "associate degree")


CANONICAL_PROGRAMS: tuple[CanonicalProgramSpec, ...] = (
    CanonicalProgramSpec(
        canonical_id="bs_software_engineering",
        canonical_title="Bachelor of Software Engineering",
        level="undergraduate",
        approved_aliases=(
            "software engineering",
            "bsse",
            "bachelor of software engineering",
            "bs software engineering",
            "bachelor of science in software engineering",
            "bachelors of science in software engineering",
            "be software engineering",
            "b.e software engineering",
            "b.sc. software engineering",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_computer_science",
        canonical_title="BS Computer Science",
        level="undergraduate",
        approved_aliases=(
            "computer science",
            "bscs",
            "bs computer science",
            "bachelor of computer science",
            "bachelor of science in computer science",
            "bachelors of computer science",
            "bachelors of science in computer science",
            "b.sc. computer science",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_artificial_intelligence",
        canonical_title="BS Artificial Intelligence",
        level="undergraduate",
        approved_aliases=(
            "artificial intelligence",
            "bsai",
            "bs artificial intelligence",
            "bachelor of science in artificial intelligence",
            "bachelor of artificial intelligence",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_data_science",
        canonical_title="BS Data Science",
        level="undergraduate",
        approved_aliases=(
            "data science",
            "bsds",
            "bs data science",
            "bachelor of science in data science",
            "bachelor of data science",
        ),
        excluded_substrings=("post adp", "post-adp", "associate degree", "economics with data science", "mathematics with data science"),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_cyber_security",
        canonical_title="BS Cyber Security",
        level="undergraduate",
        approved_aliases=(
            "cyber security",
            "cybersecurity",
            "bs cyber security",
            "bachelor of science in cyber security",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_information_technology",
        canonical_title="BS Information Technology",
        level="undergraduate",
        approved_aliases=(
            "information technology",
            "bsit",
            "bs information technology",
            "bachelor of science in information technology",
            "bachelor of information technology",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bba",
        canonical_title="Bachelor of Business Administration (BBA)",
        level="undergraduate",
        approved_aliases=(
            "bba",
            "business administration",
            "bachelor of business administration",
            "bs business administration",
        ),
        excluded_substrings=("post adp", "post-adp", "agribusiness"),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_electrical_engineering",
        canonical_title="BS / BE Electrical Engineering",
        level="undergraduate",
        approved_aliases=(
            "electrical engineering",
            "bs electrical engineering",
            "be electrical engineering",
            "b.sc. electrical engineering",
            "bachelor of electrical engineering",
            "bachelor of science in electrical engineering",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_computer_engineering",
        canonical_title="BS / BE Computer Engineering",
        level="undergraduate",
        approved_aliases=(
            "computer engineering",
            "bs computer engineering",
            "be computer engineering",
            "b.sc. computer engineering",
            "bachelor of computer engineering",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_civil_engineering",
        canonical_title="BS / BE Civil Engineering",
        level="undergraduate",
        approved_aliases=(
            "civil engineering",
            "bs civil engineering",
            "be civil engineering",
            "b.sc. civil engineering",
            "bachelor of civil engineering",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_mechanical_engineering",
        canonical_title="BS / BE Mechanical Engineering",
        level="undergraduate",
        approved_aliases=(
            "mechanical engineering",
            "bs mechanical engineering",
            "be mechanical engineering",
            "b.sc. mechanical engineering",
            "bachelor of mechanical engineering",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_psychology",
        canonical_title="BS Psychology",
        level="undergraduate",
        approved_aliases=(
            "psychology",
            "bs psychology",
            "bachelor of psychology",
            "bachelor of science in psychology",
        ),
    ),
    # Professional degrees (level "professional" in the catalog). These were
    # structurally unreachable before: the matcher only knew undergraduate
    # degrees. Aliases are degree-specific forms only, so a bare discipline
    # phrase such as "BS Physiotherapy" still falls through to the strict
    # core-phrase match instead of being forced into a professional degree.
    CanonicalProgramSpec(
        canonical_id="mbbs",
        canonical_title="MBBS",
        level="professional",
        approved_aliases=(
            "mbbs",
            "bachelor of medicine bachelor of surgery",
            "bachelor of medicine and bachelor of surgery",
            "bachelor of medicine bachelor of surgery mbbs",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="dvm",
        canonical_title="Doctor of Veterinary Medicine (DVM)",
        level="professional",
        approved_aliases=(
            "dvm",
            "doctor of veterinary medicine",
            "doctor of veterinary medicine dvm",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="pharm_d",
        canonical_title="Doctor of Pharmacy (Pharm-D)",
        level="professional",
        approved_aliases=(
            "pharm d",
            "pharm-d",
            "pharmd",
            "doctor of pharmacy",
            "doctor of pharmacy pharm d",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="dpt",
        canonical_title="Doctor of Physiotherapy (DPT)",
        level="professional",
        approved_aliases=(
            "dpt",
            "doctor of physiotherapy",
            "doctor of physical therapy",
            "doctor of physiotherapy dpt",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bds",
        canonical_title="Bachelor of Dental Surgery (BDS)",
        level="professional",
        approved_aliases=(
            "bds",
            "bachelor of dental surgery",
            "bachelor of dental surgery bds",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="llb",
        canonical_title="Bachelor of Laws (LLB)",
        level="professional",
        approved_aliases=(
            "llb",
            "bachelor of laws",
            "bachelor of law",
            "bachelor of laws llb",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="bs_nursing",
        canonical_title="BS Nursing",
        level="undergraduate",
        approved_aliases=(
            "nursing",
            "bs nursing",
            "bachelor of science in nursing",
            "bsc nursing",
            "b.sc. nursing",
        ),
    ),
    CanonicalProgramSpec(
        canonical_id="b_arch",
        canonical_title="Bachelor of Architecture (B.Arch)",
        level="professional",
        approved_aliases=(
            "b.arch",
            "b arch",
            "bachelor of architecture",
            "bachelor of architecture b arch",
        ),
    ),
)


def normalize_program_text(value: str) -> str:
    """Shared normalisation: punctuation/case-insensitive, so
    "BS in Computer Science", "BS-Computer Sciences" and "BS Computer
    Science (BS CS)" all normalise to the same core form. "Sciences" is
    singularised so plural/singular title variants match; distinct
    disciplines are never merged by this step."""
    cleaned = PAREN_QUALIFIER_RE.sub(" ", value.lower())
    cleaned = re.sub(r"[^a-z0-9\s]+", " ", cleaned)
    cleaned = re.sub(r"\bsciences\b", "science", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def extract_core_discipline(value: str) -> str:
    norm = normalize_program_text(value)
    stripped = PREFIX_STRIP_RE.sub("", norm).strip()
    # "BS in Computer Science" -> prefix strip leaves "in computer science";
    # "in"/"of" are connectors, not part of the discipline.
    stripped = re.sub(r"^(?:in|of)\s+", "", stripped)
    return stripped


def resolve_canonical_program(query: str) -> CanonicalProgramSpec | None:
    """Resolve a user degree query to an explicit CanonicalProgramSpec if approved."""
    norm_q = normalize_program_text(query)
    core_q = extract_core_discipline(query)
    for spec in CANONICAL_PROGRAMS:
        norm_aliases = {normalize_program_text(a) for a in spec.approved_aliases}
        if norm_q in norm_aliases or core_q in norm_aliases:
            return spec
    return None


@dataclass(frozen=True)
class ProgramMatchResult:
    matched: bool
    match_type: str  # "canonical_exact" | "canonical_alias" | "core_phrase_exact" | "no_match"
    canonical_id: str | None
    canonical_title: str | None
    reason: str


def match_program_title(
    *,
    query: str,
    program_title: str,
    program_level: str,
    expected_level: str = "undergraduate",
) -> ProgramMatchResult:
    """Strictly evaluate whether a DB program title matches the student's requested degree.

    ``expected_level="all"`` (the discovery default) accepts any program
    level; any other value requires an exact level match. The strict guards
    are unchanged: post-ADP/lateral variants stay excluded unless explicitly
    allowed, and a query must match a canonical alias or the exact core
    discipline phrase — never a stopword or a substring of it.
    """
    if expected_level not in (None, "all") and program_level.lower() != expected_level.lower():
        return ProgramMatchResult(
            matched=False,
            match_type="no_match",
            canonical_id=None,
            canonical_title=None,
            reason=f"Program level '{program_level}' does not match '{expected_level}'.",
        )

    norm_title = normalize_program_text(program_title)
    core_title = extract_core_discipline(program_title)
    canonical = resolve_canonical_program(query)

    if canonical is not None:
        for excl in canonical.excluded_substrings:
            if excl in norm_title:
                return ProgramMatchResult(
                    matched=False,
                    match_type="no_match",
                    canonical_id=canonical.canonical_id,
                    canonical_title=canonical.canonical_title,
                    reason=f"Excluded lateral/specialized variant ('{excl}') for '{canonical.canonical_title}'.",
                )
        norm_aliases = {normalize_program_text(a) for a in canonical.approved_aliases}
        if norm_title in norm_aliases or core_title in norm_aliases:
            return ProgramMatchResult(
                matched=True,
                match_type="canonical_exact" if normalize_program_text(query) == norm_title else "canonical_alias",
                canonical_id=canonical.canonical_id,
                canonical_title=canonical.canonical_title,
                reason=f"Matched canonical degree '{canonical.canonical_title}'.",
            )
        return ProgramMatchResult(
            matched=False,
            match_type="no_match",
            canonical_id=canonical.canonical_id,
            canonical_title=canonical.canonical_title,
            reason=f"Program '{program_title}' does not match canonical degree '{canonical.canonical_title}'.",
        )

    # Unlisted custom query: require exact core discipline phrase match (never match stopwords like 'bachelor' or 'of')
    core_q = extract_core_discipline(query)
    meaningful_tokens = [t for t in core_q.split() if t not in GENERIC_DEGREE_STOPWORDS and len(t) >= 2]
    if not meaningful_tokens:
        return ProgramMatchResult(
            matched=False,
            match_type="no_match",
            canonical_id=None,
            canonical_title=None,
            reason=f"Query '{query}' contains no specific discipline terms.",
        )

    if core_q == core_title or core_q == norm_title:
        return ProgramMatchResult(
            matched=True,
            match_type="core_phrase_exact",
            canonical_id=None,
            canonical_title=None,
            reason=f"Exact core discipline match for '{core_q}'.",
        )

    return ProgramMatchResult(
        matched=False,
        match_type="no_match",
        canonical_id=None,
        canonical_title=None,
        reason=f"Program '{program_title}' does not match requested discipline '{core_q}'.",
    )
