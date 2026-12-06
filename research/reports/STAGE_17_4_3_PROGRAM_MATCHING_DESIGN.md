# Stage 17.4.3 — Canonical Program Matching Design

**Implementation:** [program_matcher.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/program_matcher.py)

---

## 1. Design Principles
- **Stopword Immunity:** Generic prefixes/tokens (`bachelor`, `of`, `in`, `bs`, `be`, `bsc`, `science`, `honours`) never trigger a match.
- **Canonical Program Registry (`CANONICAL_PROGRAMS`):** Explicit, auditable alias sets for `bs_software_engineering`, `bs_computer_science`, `bs_artificial_intelligence`, `bs_data_science`, `bs_cyber_security`, `bs_information_technology`, `bba`, `bs_electrical_engineering`, `bs_computer_engineering`, `bs_civil_engineering`, `bs_mechanical_engineering`, and `bs_psychology`.
- **No Cross-Discipline Leakage:** `BS Computer Science` does not match `Bachelor of Software Engineering`; `Bachelor of Design` and `Psychology` never match `Software Engineering`.
- **Lateral Variant Exclusion:** `post adp`, `post-adp`, `associate degree` are excluded from standard HSSC BS matches.
- **Unlisted Custom Queries:** Strip generic degree prefixes (`PREFIX_STRIP_RE`) and require exact normalized core-discipline match; empty core terms (e.g. `"Bachelor of"`) return `0` candidates.
