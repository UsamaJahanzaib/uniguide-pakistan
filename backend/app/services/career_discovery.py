"""Shared, pure discovery helpers for Career Guidance v2.

Single home for the small, explicit tables the audit asked for:

- ``DEGREE_ALIASES`` — abbreviation/acronym expansion (BSCS, AI, MBBS, ...).
  Modest and tested; no per-degree hacks beyond this map.
- ``JUNK_TITLE_PATTERNS`` — query-layer-only junk exclusion. These titles are
  never deleted or unpublished here; they are simply not returned by degree
  discovery. Quarantine in the database is governed data work, out of scope.
- ``canonical_degree_key`` — derived grouping key (award family + core
  discipline) used to show near-identical titles together while preserving
  official titles. BS CS vs BS SE stay distinct; distinct awards (BS vs ADP)
  stay distinct.
- ``CATEGORY_KEYWORDS`` / ``derive_category`` — derived field categories
  from title keywords + ``discipline_broad`` where present (that column is
  64% NULL and inconsistent, so it is only a fallback, never the source).
- ``explore_suggestions`` — the undecided-student rule table mapping
  subject/interest signals to categories + explanations. Suggestions only;
  no deterministic claims about admission or aptitude.
"""

from __future__ import annotations

import re

# ---------------------------------------------------------------------------
# Abbreviation / acronym expansion
# ---------------------------------------------------------------------------

DEGREE_ALIASES: dict[str, str] = {
    "bscs": "computer science",
    "bs cs": "computer science",
    "cs": "computer science",
    "bsai": "artificial intelligence",
    "bs ai": "artificial intelligence",
    "ai": "artificial intelligence",
    "bsds": "data science",
    "bs ds": "data science",
    "bsit": "information technology",
    "bs it": "information technology",
    "it": "information technology",
    "bsse": "software engineering",
    "bs se": "software engineering",
    "se": "software engineering",
    "bba": "business administration",
    "mba": "business administration",
    "bcom": "commerce",
    "mbbs": "mbbs",
    "bds": "dental surgery",
    "dpt": "physiotherapy",
    "dvm": "veterinary medicine",
    "llb": "law",
    "pharm d": "pharmacy",
    "pharm-d": "pharmacy",
    "pharmd": "pharmacy",
    "bed": "education",
    "b.ed": "education",
}

# ---------------------------------------------------------------------------
# Junk-title exclusion (query layer only)
# ---------------------------------------------------------------------------

JUNK_TITLE_PATTERNS: tuple[str, ...] = (
    "fee structure",
    "merit list",
    "prospectus",
    "view details",
    "admission portal",
)

# A bare word "fee" anywhere in the title is a scrape artefact (e.g.
# "BS Computer Science (Fifth Semester Induction) (Morning) Fee").
# No legitimate program title contains the standalone word "fee".
_FEE_WORD_RE = re.compile(r"\bfee\b")


def is_junk_title(title: str | None) -> bool:
    """True when a title is clearly a non-program artefact (fee/merit/prospectus)."""
    if not title:
        return False
    lowered = title.lower()
    return any(p in lowered for p in JUNK_TITLE_PATTERNS) or bool(
        _FEE_WORD_RE.search(lowered)
    )


# ---------------------------------------------------------------------------
# Canonical degree key (award family + core discipline)
# ---------------------------------------------------------------------------

# Parentheticals that are award/abbreviation/shift qualifiers, not the
# discipline itself. "(Electrical Engineering)" is NOT stripped: it *is* the
# discipline. Stripping happens before punctuation is removed.
_QUALIFIER_PAREN_RE = re.compile(
    r"\((?:bs\s*cs|bscs|bs\s*se|bsse|bs\s*it|bsit|bs\s*ai|bsai|bs\s*ds|bsds"
    r"|b\.?\s*sc\.?|hons\.?|honours|4\s*years?|5th\s*semester|morning|evening)\)",
    re.I,
)

# Award prefixes, longest first. The award is part of the key so that e.g.
# "BS Computer Science" and "ADP Computer Science" never merge.
_AWARD_PREFIXES: tuple[tuple[str, str], ...] = (
    ("bachelor of science in", "bs"),
    ("bachelors of science in", "bs"),
    ("bachelor of science", "bs"),
    ("bachelors of science", "bs"),
    ("bachelor of business administration", "bba"),
    ("bachelor of laws", "llb"),
    ("bachelor of arts in", "ba"),
    ("bachelor of arts", "ba"),
    ("bachelor of", "bachelor"),
    ("bachelors of", "bachelor"),
    ("bachelor", "bachelor"),
    ("doctor of physiotherapy", "dpt"),
    ("doctor of pharmacy", "pharmd"),
    ("doctor of veterinary medicine", "dvm"),
    ("associate degree in", "adp"),
    ("associate degree program", "adp"),
    ("associate degree", "adp"),
    ("bs in", "bs"),
    ("bsc in", "bs"),
    ("b sc in", "bs"),
    ("be in", "be"),
    ("ms in", "ms"),
    ("ma in", "ma"),
    ("bs", "bs"),
    ("bsc", "bs"),
    ("b sc", "bs"),
    ("be", "be"),
    ("bba", "bba"),
    ("mbbs", "mbbs"),
    ("dpt", "dpt"),
    ("dvm", "dvm"),
    ("bds", "bds"),
    ("llb", "llb"),
    ("adp", "adp"),
    ("ms", "ms"),
    ("ma", "ma"),
    ("mba", "mba"),
    ("mphil", "mphil"),
    ("m phil", "mphil"),
    ("phd", "phd"),
    ("ph d", "phd"),
)

_TRAILING_QUALIFIER_RE = re.compile(
    r"\s+(hons|honours|4\s*years?|4\s*year|8\s*semesters?)$"
)


def normalize_degree_text(value: str) -> str:
    """Lower-case, strip qualifier parentheticals, singularise 'sciences'."""
    cleaned = _QUALIFIER_PAREN_RE.sub(" ", value.lower())
    cleaned = re.sub(r"[^a-z0-9\s]+", " ", cleaned)
    cleaned = re.sub(r"\bsciences\b", "science", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def canonical_degree_key(title: str) -> str:
    """Derived grouping key: ``<award>|<core discipline>``.

    Award variants (BS/BSc/Bachelor of Science) collapse to one award;
    punctuation, parenthetical qualifiers, 'Hons' and 'in' are dropped.
    Distinct disciplines and distinct awards keep distinct keys.
    """
    norm = normalize_degree_text(title or "")
    # A degree abbreviation present as a word in the title is strong evidence
    # of the degree itself, e.g. "Bachelor of Medicine, Bachelor of Surgery
    # (MBBS)" groups with "MBBS", and "Doctor of Physiotherapy (DPT)" with
    # "DPT". This runs before award parsing so the two spellings share a key.
    words = norm.split()
    for abbrev, award in (
        ("mbbs", "mbbs"),
        ("dpt", "dpt"),
        ("dvm", "dvm"),
        ("bds", "bds"),
        ("llb", "llb"),
    ):
        if abbrev in words:
            return f"{award}|"
    if "pharm d" in norm:
        return "pharmd|"
    award = ""
    core = norm
    for prefix, code in _AWARD_PREFIXES:
        if norm == prefix or norm.startswith(prefix + " "):
            award = code
            core = norm[len(prefix):].strip()
            break
    core = re.sub(r"^(?:in|of)\s+", "", core)
    while True:
        stripped = _TRAILING_QUALIFIER_RE.sub("", core)
        if stripped == core:
            break
        core = stripped.strip()
    return f"{award}|{core}"


def expand_search_tokens(query: str) -> list[str]:
    """Expand a degree search query into search tokens via the alias map.

    Whole-phrase aliases first (``BSCS`` -> ``computer science``), then
    per-token expansion (``BS AI`` -> ``bs artificial intelligence``).
    Duplicates are removed, order preserved.
    """
    cleaned = (query or "").strip()
    if not cleaned:
        return []
    whole = re.sub(r"\s+", " ", cleaned.lower())
    if whole in DEGREE_ALIASES:
        return DEGREE_ALIASES[whole].split()
    expanded: list[str] = []
    for token in cleaned.split():
        key = token.strip().lower().strip(".,()")
        phrase = DEGREE_ALIASES.get(key)
        if phrase:
            expanded.extend(phrase.split())
        else:
            expanded.append(token)
    seen: set[str] = set()
    out: list[str] = []
    for token in expanded:
        lowered = token.lower()
        if lowered not in seen:
            seen.add(lowered)
            out.append(token)
    return out


# ---------------------------------------------------------------------------
# Derived categories
# ---------------------------------------------------------------------------

# (key, label, keywords) — checked in order; first match wins. Specific
# phrases come before generic words so "software engineering" lands in
# Computing and "computer engineering" lands in Engineering.
CATEGORIES: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("computing", "Computing", (
        "computer science", "software engineering", "artificial intelligence",
        "data science", "cyber security", "cybersecurity", "information technology",
        "information system", "informatics", "computing", "computer",
    )),
    ("engineering", "Engineering", (
        "computer engineering", "civil engineering", "electrical engineering",
        "mechanical engineering", "chemical engineering", "biomedical engineering",
        "aerospace engineering", "mechatronics", "engineering",
    )),
    ("medical_health", "Medical and Health", (
        "medicine", "mbbs", "nursing", "pharmacy", "pharm", "physiotherapy",
        "dental", "bds", "veterinary", "dvm", "medical", "health",
        "nutrition", "optometry", "radiology", "public health", "dpt",
    )),
    ("business", "Business", (
        "business administration", "business", "accounting", "finance",
        "marketing", "management", "commerce", "banking", "human resource",
        "bba", "mba", "bcom",
    )),
    ("law", "Law", ("law", "llb", "legal", "jurisprudence")),
    ("education", "Education", ("education", "teaching", "b.ed", "bed")),
    ("arts_design", "Arts and Design", (
        "fine arts", "graphic design", "fashion design", "textile design",
        "architecture", "arts", "design", "music",
    )),
    ("social_sciences", "Social Sciences", (
        "psychology", "sociology", "economics", "political science",
        "international relations", "social work", "anthropology",
        "mass communication", "media studies", "journalism", "geography",
        "social science",
    )),
    ("natural_sciences", "Natural Sciences", (
        "mathematics", "physics", "chemistry", "biology", "biotechnology",
        "botany", "zoology", "statistics", "environmental science",
        "geology", "microbiology", "natural science",
    )),
    ("agriculture", "Agriculture", (
        "agriculture", "agronomy", "horticulture", "animal science",
        "food science", "forestry", "fisheries", "agribusiness", "dairy",
    )),
    ("humanities", "Humanities", (
        "english", "urdu", "history", "philosophy", "islamic studies",
        "arabic", "linguistics", "literature", "religious studies",
    )),
)

CATEGORY_LABELS: dict[str, str] = {key: label for key, label, _ in CATEGORIES}

# Generic example degree titles per category, used only as explore examples
# (field names, not claims that a specific institution offers them).
CATEGORY_DEGREE_EXAMPLES: dict[str, list[str]] = {
    "computing": ["BS Computer Science", "BS Software Engineering", "BS Artificial Intelligence", "BS Data Science"],
    "engineering": ["BS Civil Engineering", "BE Electrical Engineering", "BS Mechanical Engineering"],
    "medical_health": ["MBBS", "BS Nursing", "Doctor of Pharmacy (Pharm-D)", "Doctor of Physiotherapy (DPT)"],
    "business": ["BBA", "BS Accounting and Finance", "BS Marketing"],
    "law": ["LLB", "Bachelor of Laws"],
    "education": ["BEd", "BS Education"],
    "arts_design": ["BS Architecture", "Bachelor of Fine Arts", "BS Graphic Design"],
    "social_sciences": ["BS Psychology", "BS Sociology", "BS Economics", "BS International Relations"],
    "natural_sciences": ["BS Mathematics", "BS Physics", "BS Chemistry", "BS Biotechnology"],
    "agriculture": ["BSc Agriculture", "BS Food Science", "BS Forestry"],
    "humanities": ["BS English", "BS History", "BS Islamic Studies"],
}


def _keyword_match(text: str, keyword: str) -> bool:
    pattern = r"\b" + re.escape(keyword).replace(r"\ ", r"\s+") + r"\b"
    return re.search(pattern, text) is not None


def derive_category(title: str | None, discipline_broad: str | None = None) -> str | None:
    """Derive a category key from a title, falling back to discipline_broad."""
    for source in (title or "", discipline_broad or ""):
        text = normalize_degree_text(source)
        if not text:
            continue
        for key, _label, keywords in CATEGORIES:
            if any(_keyword_match(text, kw) for kw in keywords):
                return key
    return None


# ---------------------------------------------------------------------------
# Explore / undecided path
# ---------------------------------------------------------------------------

# (signal keywords, category key, explanation). A signal is a favourite
# subject or an interest flag, matched by substring against the lower-cased
# signal so "math" matches "Mathematics" and "mathematics" alike.
EXPLORE_RULES: tuple[tuple[tuple[str, ...], str, str], ...] = (
    (("math",), "computing", "Mathematics is the foundation of computing — programming, algorithms and data all build on it."),
    (("math",), "engineering", "Mathematics is core to engineering — design, structures and systems all rely on it."),
    (("math",), "natural_sciences", "Mathematics is itself a natural science, and underpins physics, statistics and research."),
    (("computer", "computing", "programming"), "computing", "An interest in computers points to computing degrees, from software to AI and data."),
    (("technology",), "computing", "An interest in technology fits computing degrees such as computer science, software engineering and IT."),
    (("technology",), "engineering", "An interest in technology also fits engineering, where technology is designed and built."),
    (("physics",), "engineering", "Physics is the basis of most engineering degrees — civil, electrical and mechanical."),
    (("physics",), "natural_sciences", "Physics is a core natural science, with degrees in physics, astrophysics and applied physics."),
    (("chemistry",), "natural_sciences", "Chemistry leads to natural-science degrees in chemistry, biochemistry and related fields."),
    (("chemistry",), "medical_health", "Chemistry is a foundation subject for medicine, pharmacy and other health degrees."),
    (("biology",), "medical_health", "Biology is the foundation subject for medicine, nursing, pharmacy and health sciences."),
    (("biology",), "natural_sciences", "Biology leads to natural-science degrees such as zoology, botany, biotechnology and microbiology."),
    (("biology",), "agriculture", "Biology also underpins agriculture, animal science and food science degrees."),
    (("english", "literature"), "humanities", "English and literature point to humanities degrees in language, literature and history."),
    (("history", "civics", "pakistan studies"), "humanities", "History and civics fit humanities degrees, and also social sciences and law."),
    (("history", "civics", "pakistan studies"), "social_sciences", "History and civics fit social-science degrees such as political science and sociology."),
    (("history", "civics"), "law", "An interest in civics and how society is governed is a natural starting point for law."),
    (("economics", "accounting", "business", "commerce"), "business", "Economics, accounting and commerce point to business degrees such as BBA, accounting and finance."),
    (("economics",), "social_sciences", "Economics is also a social science, studied alongside sociology and political science."),
    (("psychology",), "social_sciences", "Psychology is a social science — the study of behaviour, mind and society."),
    (("psychology",), "medical_health", "Psychology also connects to health, through clinical psychology and allied health fields."),
    (("art", "design", "drawing"), "arts_design", "An interest in art and design fits degrees in fine arts, graphic design, architecture and fashion."),
    (("creative",), "arts_design", "A creative interest fits arts and design degrees, from fine arts to graphic and fashion design."),
    (("creative",), "humanities", "Creativity also fits humanities degrees in literature, languages and media."),
    (("people", "helping", "community"), "medical_health", "Wanting to work with people fits health degrees — medicine, nursing and allied health."),
    (("people", "helping", "community"), "education", "Wanting to work with people also fits teaching and education degrees."),
    (("people", "helping", "community"), "social_sciences", "Wanting to work with people fits social sciences such as social work, sociology and psychology."),
    (("analytical", "problem-solving", "problem solving", "logical"), "computing", "Analytical, problem-solving thinking is central to computing — algorithms, data and systems."),
    (("analytical", "problem-solving", "problem solving", "logical"), "natural_sciences", "Analytical thinking fits the natural sciences, where evidence and reasoning decide answers."),
    (("analytical",), "business", "Analytical thinking is valued in business degrees such as finance, accounting and economics."),
    (("practical", "hands-on", "hands on", "building"), "engineering", "A practical, hands-on interest fits engineering, where things are designed, built and tested."),
    (("practical", "hands-on", "hands on"), "agriculture", "A practical interest fits agriculture and applied sciences, which are learned in the field as well as the classroom."),
    (("practical", "hands-on", "hands on"), "medical_health", "A practical interest fits health degrees, which combine study with clinical and laboratory work."),
    (("theoretical", "research"), "natural_sciences", "A theoretical, research-minded interest fits the natural sciences and mathematics."),
    (("theoretical", "research"), "humanities", "A theoretical interest also fits humanities degrees, which are built on reading, argument and ideas."),
    (("statistics",), "natural_sciences", "Statistics leads to degrees in mathematics, statistics and data-related sciences."),
    (("statistics",), "computing", "Statistics is also central to data science and computing degrees."),
    (("islamic", "arabic", "urdu"), "humanities", "Languages and Islamic studies fit humanities degrees in language, literature and religious studies."),
    (("geography",), "social_sciences", "Geography is a social science, alongside sociology, economics and political science."),
    (("geography",), "natural_sciences", "Geography also connects to the natural sciences through earth science and the environment."),
)


def explore_suggestions(
    subjects: list[str] | None = None,
    interests: list[str] | None = None,
) -> list[dict]:
    """Map favourite subjects / interest flags to suggested fields.

    Returns at most 5 suggestions, ranked by how many signals pointed at
    each category. Each suggestion is a plain dict with category_key,
    category_label, why and degree_examples. No signal -> no suggestions
    (an empty list is honest; the caller can offer category browsing).
    """
    signals = [str(s).strip().lower() for s in list(subjects or []) + list(interests or [])]
    signals = [s for s in signals if s]
    if not signals:
        return []
    scores: dict[str, int] = {}
    whys: dict[str, list[str]] = {}
    first_seen: dict[str, int] = {}
    for signal in signals:
        for keywords, category, why in EXPLORE_RULES:
            if any(kw in signal for kw in keywords):
                if category not in scores:
                    first_seen[category] = len(first_seen)
                scores[category] = scores.get(category, 0) + 1
                if why not in whys.setdefault(category, []):
                    whys[category].append(why)
    # Rank by signal count, ties broken by the order categories first appeared
    # in the rule table (so Biology suggests Medical before Agriculture).
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], first_seen[kv[0]]))
    suggestions: list[dict] = []
    for category, _score in ranked[:5]:
        suggestions.append({
            "category_key": category,
            "category_label": CATEGORY_LABELS.get(category, category),
            "why": " ".join(whys[category][:2]),
            "degree_examples": list(CATEGORY_DEGREE_EXAMPLES.get(category, [])),
        })
    return suggestions
