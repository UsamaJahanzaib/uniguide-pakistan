# Stage 6A.1 — National Expansion Models (Task 5)

## A. Affiliated Colleges (`institution_affiliations`)
Supports the `1,929` Stage 2 affiliated-college crosswalk records without promoting affiliated colleges into chartered universities:
```sql
CREATE TABLE institution_affiliations (
    affiliation_id UUID PRIMARY KEY,
    college_name TEXT NOT NULL,
    college_normalized_name TEXT NOT NULL,
    college_city TEXT,
    college_province_territory TEXT,
    affiliating_institution_id UUID NOT NULL REFERENCES institutions(record_id),
    affiliation_type TEXT NOT NULL CHECK (affiliation_type IN ('affiliated_college', 'constituent_college', 'sub_campus_college', 'recognized_center')),
    effective_from DATE,
    effective_to DATE,
    source_id UUID REFERENCES sources(source_id),
    source_url TEXT NOT NULL,
    verification_status TEXT NOT NULL CHECK (verification_status IN ('official_listed', 'needs_review', 'expired')),
    publication_state TEXT NOT NULL DEFAULT 'draft',
    retrieved_at TIMESTAMPTZ NOT NULL
);
CREATE INDEX idx_affiliations_parent ON institution_affiliations(affiliating_institution_id);
```

## B. Full HEC Pakistan Qualification Register (`qualifications`)
Extends `qualifications` beyond the Level 7–8 NOC PDF without assuming the `4,734` Level 7–8 rows are a full PQR export:
```sql
ALTER TABLE qualifications
    ADD COLUMN nqf_level SMALLINT CHECK (nqf_level BETWEEN 1 AND 8),
    ADD COLUMN pqr_code TEXT,
    ADD COLUMN qualification_scope TEXT NOT NULL DEFAULT 'hec_level_7_8_noc'
        CHECK (qualification_scope IN ('hec_level_7_8_noc', 'hec_pqr_full', 'regulatory_council_qualification')),
    ADD COLUMN source_id UUID REFERENCES sources(source_id),
    ADD COLUMN valid_from DATE,
    ADD COLUMN valid_to DATE;
```

## C. Structured Eligibility (`eligibility_rules`)
Adds optional structured JSONB alongside `official_wording` and provenance:
```sql
ALTER TABLE eligibility_rules
    ADD COLUMN structured_criteria JSONB;
```
**JSONB Schema Example:**
```json
{
  "required_certificates": ["HSSC Pre-Engineering", "ICS", "A-Level (Equivalence)"],
  "minimum_marks_percent": 60.0,
  "required_subjects": ["Mathematics", "Physics"],
  "entry_tests": [{"name": "NET", "minimum_score": null, "weight_percent": 75.0}],
  "academic_weights": {"ssc_percent": 10.0, "hssc_percent": 15.0}
}
```
*(Original `official_wording`, `source_url`, and `retrieved_at` remain mandatory and untouched.)*
