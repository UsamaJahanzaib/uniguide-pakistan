# Stage 18 — Program & Campus Offering Coverage Matrix

**Date:** 2026-12-06  
**Source:** Read-only SQL analysis of `programs` (`2,621` rows) and `program_offerings` (`3,152` rows).

---

## 1. National Program Coverage Gap
- **Institutions with `>= 1` Program:** **`20 / 285` (`7.0%`)**
- **Institutions with `0` Programs:** **`265 / 285` (`93.0%`)**
- **Programs `publication_state`:** `2,621 / 2,621` `draft` (`0` published).
- **Offerings `catalog_status`:** `3,152 / 3,152` `NULL` (current vs. historical/discontinued status is not yet populated on offerings).

### Degree-Level Breakdown (`2,621` Programs across `20` Institutions)
| Level | Count | Share |
|---|---:|---:|
| `undergraduate` | 1,164 | 44.4% |
| `postgraduate` | 913 | 34.8% |
| `doctoral` | 360 | 13.7% |
| `diploma` | 82 | 3.1% |
| `certificate` | 60 | 2.3% |
| `professional` | 42 | 1.6% |

### Offering Resolution & Mode (`3,152` Offerings)
- `verified_main_campus` (`on_campus`): `2,385` (+ `1` `online`)
- `verified_stage1_sub_campus` (`on_campus`): `575`
- `verified_city_site_of_main` (`on_campus`): `157`
- `unresolved_campus` (`on_campus`): `20`
- `virtual_online` (`online`): `14`

---

## 2. Institution-by-Institution Matrix for the `20` Populated Institutions

| # | Institution | Province | Campuses (Rec) | Programs | Offerings (Unres) |
|---:|---|---|---:|---:|---:|
| 5 | Aga Khan University | Sindh | 2 (1) | 21 | 21 (0) |
| 6 | Air University | ICT | 8 (7) | 100 | 100 (0) |
| 33 | COMSATS University, Islamabad | ICT | 7 (6) | 111 | 268 (0) |
| 100 | Karakurum International University | Gilgit_Baltistan | 4 (3) | 101 | 101 (0) |
| 105 | King Edward Medical University | Punjab | 1 (0) | 129 | 129 (0) |
| 118 | Mehran University of Engineering & Technology | Sindh | 2 (1) | 80 | 80 (0) |
| 140 | National University of Computer & Emerging Sciences | ICT | 6 (4) | 37 | 105 (0) |
| 142 | National University of Modern Languages | ICT | 10 (9) | 127 | 127 (0) |
| 144 | National University of Sciences & Technology | ICT | 2 (0) | 128 | 151 (0) |
| 170 | Quaid-i-Azam University | ICT | 1 (0) | 107 | 107 (0) |
| 175 | Riphah International University | ICT | 8 (2) | 186 | 275 (5) |
| 187 | Shaheed Benazir Bhutto Women University | Khyber_Pakhtunkhwa | 1 (0) | 77 | 77 (0) |
| 205 | The Azad Jammu & Kashmir University of Bhimber | AJK | 1 (0) | 21 | 21 (0) |
| 223 | University of Agriculture | Punjab | 4 (3) | 124 | 212 (2) |
| 226 | University of Balochistan | Balochistan | 3 (1) | 82 | 82 (0) |
| 229 | University of Central Punjab | Punjab | 1 (0) | 115 | 115 (0) |
| 235 | University of Engineering & Technology | Khyber_Pakhtunkhwa | 7 (4) | 71 | 71 (0) |
| 237 | University of Engineering & Technology, Lahore | Punjab | 5 (4) | 235 | 247 (9) |
| 249 | University of Karachi | Sindh | 1 (0) | 144 | 178 (0) |
| 277 | University of the Punjab | Punjab | 3 (2) | 625 | 685 (4) |

**Remaining `265` Institutions:** `0` programs and `0` offerings collected yet. Full national program coverage requires collecting official program catalogs for these `265` institutions.
