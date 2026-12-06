# Stage 6A.1 — Refined API Contracts (Mandatory Provenance & Caveats)

**Supersedes:** Provenance/caveat rules in `STAGE_6A_API_CONTRACTS.md` (specification only; no endpoints implemented yet).

---

## 1. Mandatory Provenance Sub-Object (`ProvenanceRef`)
Every factual object and **every nested factual sub-object** (`offerings[]`, `accreditations[]`, `fee_schedules[]`, `admission_cycles[]`, `scholarships[]`, `eligibility_rules[]`) **must** include:
```json
{
  "source_url": "https://... | null",
  "retrieved_at": "2026-12-01T22:15:00Z | null",
  "provenance_status": "verified | source_unavailable | source_inaccessible"
}
```
*(Never fabricate a URL or timestamp; if missing, `source_url` is `null` and `provenance_status` explains why.)*

## 2. Mandatory `caveats[]` on `POST /public/compare`
Each compared university or program item in `POST /public/compare` **must** return:
```json
{
  "entity_id": "uuid",
  "caveats": [
    {
      "code": "CLASSIFICATION_PENDING | UNRESOLVED_CAMPUS | ACCREDITATION_UNDATED | STALE_ADMISSION | HISTORICAL_FEE | SOURCE_INACCESSIBLE | ELIGIBILITY_UNVERIFIED",
      "severity": "info | warning",
      "message": "Human-readable disclaimer"
    }
  ]
}
```

## 3. Degraded / Uncertain Provenance Matrix

| Condition | `source_url` / `retrieved_at` | `provenance_status` | Caveat Code & Required API Behavior |
| :--- | :--- | :--- | :--- |
| **Source URL unavailable** (e.g., NUST nulled URLs `372a853c`, `482882b0`) | `source_url: null`, `retrieved_at` preserved | `source_unavailable` | Emit `SOURCE_UNAVAILABLE` caveat; never synthesize or guess URL. |
| **Source inaccessible** (e.g., P20 MUET Cloudflare 403, P06 UoB DNS, NCH 403) | Official root URL if known, `retrieved_at` preserved | `source_inaccessible` | Emit `SOURCE_INACCESSIBLE` / `ELIGIBILITY_UNVERIFIED` caveat; return `eligibility_status: "unverified"`. |
| **Information is stale** (`stale_open_claim` or pre-2026 fee/accreditation) | Preserved | `verified` | Excluded from `/public/admissions?state=currently_open` and `/public/fees?current_only=true`; if queried via historical endpoints, emit `STALE_ADMISSION` or `HISTORICAL_FEE`. |
| **Classification pending** (`51` active official HEIs) | Preserved | `verified` | `has_classification_caveat: true` + `CLASSIFICATION_PENDING` caveat. |
| **Campus identity unresolved** (`20` offerings) | Preserved | `verified` | `campus_id: null`, `is_campus_unresolved: true`, `raw_campus_name` preserved + `UNRESOLVED_CAMPUS` caveat. |
| **Accreditation dates missing** (`3,478` rows) | Preserved | `verified` | `publication_accreditation_tier: "accredited_undated_caution"` + `ACCREDITATION_UNDATED` caveat. |
