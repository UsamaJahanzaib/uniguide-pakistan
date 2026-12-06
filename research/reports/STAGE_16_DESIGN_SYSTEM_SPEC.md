# UniGuide Pakistan — Minimal & Clean UI Design System & Screen Specification

**Stage:** 16 (Design-First — Pre-Implementation Review)  
**Date:** 2026-12-05  
**Scope:** Design System + All 7 Core Student Screens (No code/API/DB modifications in this stage)

---

## 1. Design Philosophy

UniGuide Pakistan should feel like an **authoritative, calm, research-grade academic directory** — white and light surfaces, forest green as the single primary accent, crisp typography, generous whitespace, and progressive disclosure.

- **No clutter:** Replace heavy multi-badge cards, decorative gradients, and nested boxes with clean `1px` hairline borders, clear typographic hierarchy, and at most **1–2** restrained status indicators per row/card.
- **Honest governance:** Preserve every distinction (`official_listed` vs `needs_review`, `currently_open` vs `stale_open_claim` vs `closed`, `current` vs `historical`/`undated_uncertain` fees, `ongoing` vs `unknown` scholarships, unresolved campuses, and preview-mode disclaimers) without inventing statistics or ranking scores.

---

## 2. Design Tokens (`tokens.css` Target)

### 2.1 Color Palette

| Token | Hex | Usage |
| :--- | :--- | :--- |
| `--bg-canvas` | `#FFFFFF` | Primary page background |
| `--bg-subtle` | `#F8FAF9` | Secondary surfaces, table headers, expanded group headers |
| `--bg-hover` | `#F1F5F3` | Row/item hover states |
| `--green-900` | `#14532D` | Primary forest-green accent (primary CTA, active nav/tab, focus ring) |
| `--green-800` | `#166534` | Primary CTA hover |
| `--green-50` | `#F0FDF4` | Subtle verified/active/difference-highlight tint |
| `--green-200` | `#BBF7D0` | Subtle forest-green border |
| `--text-primary` | `#111827` | Headings, primary labels |
| `--text-secondary` | `#4B5563` | Body copy, metadata |
| `--text-muted` | `#6B7280` | Captions, provenance dates |
| `--border-subtle` | `#E5E7EB` | 1px card/table/section dividers |
| `--border-strong` | `#D1D5DB` | Input & select borders |
| `--amber-text` / `bg` | `#92400E` / `#FFFBEB` | Caution, historical, undated, needs review |
| `--red-text` / `bg` | `#991B1B` / `#FEF2F2` | Closed, restricted, suspended |

### 2.2 Typography & Layout

- **Font Family:** `'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif` (`tabular-nums` on counts, dates, percentages, fees).
- **Scale:** Hero H1 `36px/1.15`, Page H1 `28px/1.25`, Section H2 `20px/1.3`, Card Title `16px/1.4`, Body `15px/1.6`, Meta `13px/1.4`.
- **Container:** `max-width: 1200px`, `24px` desktop horizontal padding, `16px` mobile padding.
- **Border Radius:** `8px` cards/inputs, `6px` buttons, `9999px` restrained status pills.

---

## 3. Reusable Component Library

1. **`TopNav`:** Sticky white `64px` bar with `1px` bottom border, clean wordmark, 5–6 primary links (`Universities`, `Programs`, `Admissions`, `Fees`, `Scholarships`, `Compare` with live selection count), and mobile drawer. Secondary links (`Methodology`, `Career Guide`, `Privacy`, `Contact`) live cleanly in the minimal footer.
2. **`PreviewBanner`:** Slim `36px` amber-tinted strip shown only when `ENABLE_PREVIEW_MODE=true`.
3. **`SearchFilterBar`:** Single-row horizontal search input + inline dropdown filters + `Reset` link (collapses to a `Filters` drawer/stack on mobile).
4. **`DirectoryListRow / MinimalCard`:** Clean `1px`-bordered white card with `20px` padding, 3-line hierarchy (Title + single status pill, Location/Sector metadata, concise 1-line summary + action link).
5. **`StatusPill`:** Restrained `12px` pill (`Verified`, `Needs Review`, `Currently Open`, `Closed`, `Historical`, `Unknown`).
6. **`ExpandableSection` (Accordion):** Used on Program Details and Comparison Dashboard to keep long views scannable.
7. **`ProvenanceFooter`:** Compact 1-line source attribution (`Source URL` + `Retrieved date`) at the bottom of detail blocks.

---

## 4. Seven Core Screens Specification

1. **Homepage (`/`):**
   - Calm hero on `#FFFFFF` with a single prominent **Unified Search Bar** (search universities or jump to programs), quick-filter chips (`Islamabad`, `Lahore`, `Karachi`, `Public`, `Private`), and a clean **4-column / 2x3 Exploration Grid** (`Universities`, `Academic Programs`, `Admissions`, `Tuition & Fees`, `Scholarships`, `Compare`) with generous whitespace. No fake stats.
2. **University Discovery & Search (`/universities`):**
   - Clean header + inline `SearchFilterBar` (`Search name`, `Province` with formatted labels `Islamabad (ICT)` / `Khyber Pakhtunkhwa` / `Gilgit-Baltistan` / `Azad Jammu & Kashmir`, `City`, `Sector`, `Type`, `Sort`).
   - 2-column desktop / 1-column mobile minimal cards with `+ Compare` toggle and clean pagination.
3. **University Profile (`/universities/:slug`):**
   - Crisp summary header (Name, City/Province, Sector, Verification Pill, Official Website link, `+ Compare` button) followed by a clean underline `TabBar` (`Campuses`, `Programs`, `Accreditations`, `Admissions`, `Fees`, `Scholarships`).
   - Progressive disclosure inside tabs (e.g., `Campuses` separates recognized/documented campuses from unverified placeholders; `Programs` groups by degree level).
4. **Programs & Program Details (`/programs`, `/programs/:id`):**
   - Discovery list with `Search`, `University`, `Degree Level`, `Study Mode`, `Discipline` filters.
   - Detail page: Clean 2-column desktop layout (Left: **Campus Offerings** + **Minimum Eligibility Criteria**; Right: **Program Metadata** + **Accreditation & Caveats** in collapsible rows). Unresolved campuses explicitly labeled.
5. **Admissions & Eligibility (`/admissions`):**
   - Segmented scope control (`Currently Open`, `Historical & Upcoming`, `All Cycles`) + `University` filter.
   - Each cycle shows exact `effective_admission_state` pill, deadline date, academic session, and source link. Stale open claims are visually separated and never labeled open.
6. **Fees & Scholarships (`/fees`, `/scholarships`):**
   - **Fees:** Segmented scope (`Current`, `Historical & Undated`, `All`) + `Currency` (`All`, `PKR`, `USD`) + `University`. Displays schedule header + expandable/clean component table (`Tuition`, `Admission`, `Lab`, etc.) without fabricating totals.
   - **Scholarships:** `University` + `Type` filters; clean list showing coverage summary, `Ongoing` / `Closed` / `Unknown` availability pill, and portal verification note.
7. **University Comparison Dashboard (`/compare`):**
   - **Selection Bar:** Up to 4 university slots (`Add University` combobox + quick `Remove` chips) + **`Highlight Differences Only`** toggle + `Clear All`.
   - **Sticky Table Header:** University name, city/province, and sector pinned at top on desktop/tablet; stacked comparison cards on mobile (`390px`).
   - **6 Expandable Grouped Sections:**
     1. *Overview & Recognition* (expanded)
     2. *Campuses & Recognition* (expanded)
     3. *Academic Programs by Level* (collapsible)
     4. *Admissions Snapshot* (collapsible)
     5. *Tuition & Fee Schedules* (collapsible, no total calculations)
     6. *Provenance & Governance Caveats* (collapsible)
   - Rows with differing values display a subtle `#14532D` left accent bar; identical rows soften when `Highlight Differences Only` is toggled. No rankings or scores.
