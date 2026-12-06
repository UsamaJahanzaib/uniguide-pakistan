# Stage 8B — Publication Consistency Audit (`STAGE_8B_PUBLICATION_CONSISTENCY.md`)

**Date:** 2026-12-02  
**Target Environment:** Isolated PostgreSQL 16.6 (`uniguide_stage8b_disposable`, synthetic test entities)

---

## 1. Objective

Verify that public API responses reflect only the published revision state of each entity, preserve required provenance and caveat metadata, and maintain strict isolation between concurrent/separate entities.

---

## 2. Observed Results

| Verification Check | Observed Value | Status |
| --- | --- | --- |
| Published `uni_a` city reflected in public API | `uni_a_public_city: "Multan"` | **PASS** |
| Published `uni_a` caveats preserved | `uni_a_caveats: ["CLASSIFICATION_PENDING"]` | **PASS** |
| Published `uni_a` provenance URL preserved | `uni_a_provenance: "https://hec.gov.pk/a"` | **PASS** |
| Independent `uni_b` city isolated from `uni_a` | `uni_b_public_city: "Faisalabad"` | **PASS** |

---

## 3. Dataset Isolation Check (`uniguide_test_6b`)

Verified after all Stage 8B tests that the imported national dataset database `uniguide_test_6b` remained completely untouched:
- `institutions`: `285`
- `institutions_draft`: `285`
- `published_institutions_view`: `0`

---

## 4. Verdict

**PASS** — Public read endpoints serve consistent published entity states with intact caveats and provenance URLs, while all `285` imported real institutions remain in `draft` (`0` published).
