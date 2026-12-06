# University Data Schema — UniGuide Pakistan

## 1. Modeling principles
Use PostgreSQL with normalized relational entities. Do not store the whole university profile as one unstructured JSON blob. Keep source evidence and time-valid facts separate from public presentation.

Core distinctions:
- Institution ≠ campus.
- Campus ≠ affiliated college.
- Degree/qualification ≠ program offering at a campus.
- Institution recognition ≠ program accreditation.
- Program catalog entry ≠ active admission cycle.
- Current facts ≠ historical facts.
- Official ranking ≠ UniGuide recommendation score.

Use UUID primary keys. Store original source names alongside normalized names. Use `timestamptz` for timestamps, `date` for effective dates, and explicit currency codes (PKR by default only when source states it).

## 2. Core entities

### institutions
- id UUID PK
- canonical_name TEXT NOT NULL
- official_name TEXT NOT NULL
- short_name TEXT NULL
- slug TEXT UNIQUE NOT NULL
- institution_type ENUM: university, degree_awarding_institution, college, institute, professional_institute, other
- sector ENUM: public, private, other, unknown
- chartering_authority TEXT NULL
- charter_region TEXT NULL
- province_territory ENUM: ICT, Punjab, Sindh, Khyber_Pakhtunkhwa, Balochistan, AJK, Gilgit_Baltistan, other, unknown
- city TEXT NULL
- established_year SMALLINT NULL
- official_website_url TEXT NULL
- overview TEXT NULL
- operational_status ENUM: active, closed, merged, renamed, suspended, unknown
- created_at, updated_at TIMESTAMPTZ

### institution_aliases
- id UUID PK
- institution_id UUID FK
- alias TEXT
- source_id UUID FK NULL
- valid_from DATE NULL
- valid_to DATE NULL

### campuses
- id UUID PK
- institution_id UUID FK
- official_name TEXT
- normalized_name TEXT
- campus_code TEXT NULL
- city TEXT
- province_territory ENUM
- address TEXT NULL
- latitude NUMERIC NULL
- longitude NUMERIC NULL
- campus_type ENUM: main, sub_campus, constituent, teaching_site, study_center, other
- hec_recognition_status ENUM: recognized, not_listed, suspended, restricted, pending, not_applicable, unknown
- hec_recognition_reference TEXT NULL
- official_url TEXT NULL
- operational_status ENUM
- effective_from DATE NULL
- effective_to DATE NULL
- created_at, updated_at

### departments
- id UUID PK
- institution_id UUID FK
- campus_id UUID FK NULL
- name TEXT
- faculty_or_school TEXT NULL
- official_url TEXT NULL

### qualifications
- id UUID PK
- title_official TEXT
- title_normalized TEXT
- level ENUM: certificate, diploma, associate, undergraduate, postgraduate, doctoral, professional, other
- discipline_id UUID FK NULL
- nqf_or_pqf_level TEXT NULL
- duration_min_months SMALLINT NULL
- duration_max_months SMALLINT NULL
- credit_hours_min NUMERIC NULL
- credit_hours_max NUMERIC NULL
- pqr_status ENUM: listed, not_listed, not_checked, unavailable, not_applicable, disputed
- pqr_reference TEXT NULL

### disciplines
- id UUID PK
- parent_id UUID FK NULL
- name TEXT
- slug TEXT UNIQUE
- description TEXT NULL

### programs
- id UUID PK
- institution_id UUID FK
- department_id UUID FK NULL
- qualification_id UUID FK NULL
- official_title TEXT
- normalized_title TEXT
- award_title TEXT NULL
- discipline_id UUID FK
- level ENUM
- official_program_url TEXT NULL
- description TEXT NULL
- catalog_status ENUM: active, discontinued, suspended, unknown

### program_offerings
A program offering is the delivery of a program at a specific campus for a defined period/session.
- id UUID PK
- program_id UUID FK
- campus_id UUID FK
- department_id UUID FK NULL
- mode ENUM: on_campus, online, hybrid, distance, other, unknown
- study_shift TEXT NULL
- duration_months SMALLINT NULL
- intake_terms TEXT[] NULL
- first_offered_session TEXT NULL
- last_confirmed_session TEXT NULL
- current_offering_status ENUM: offered, not_offered, paused, unknown
- official_url TEXT NULL
- valid_from DATE NULL
- valid_to DATE NULL

### eligibility_rules
- id UUID PK
- program_offering_id UUID FK
- academic_session TEXT
- applicant_qualification TEXT
- accepted_subject_groups JSONB
- required_subjects JSONB
- minimum_marks_percent NUMERIC NULL
- minimum_grade TEXT NULL
- equivalence_required BOOLEAN NULL
- entry_test_name TEXT NULL
- entry_test_minimum NUMERIC NULL
- entry_test_weight_percent NUMERIC NULL
- interview_required BOOLEAN NULL
- portfolio_required BOOLEAN NULL
- additional_conditions TEXT NULL
- official_wording TEXT
- valid_from DATE NULL
- valid_to DATE NULL
- source_id UUID FK
- verification_status ENUM

Do not reduce complex criteria to one minimum percentage if the official rules include subject prerequisites, test requirements, quotas, equivalence or separate applicant categories.

### admission_cycles
- id UUID PK
- program_offering_id UUID FK
- academic_session TEXT
- intake_name TEXT
- application_open_at TIMESTAMPTZ NULL
- application_deadline_at TIMESTAMPTZ NULL
- test_date DATE NULL
- interview_date DATE NULL
- admission_status ENUM: announced, open, closed, postponed, cancelled, not_announced, unknown
- application_url TEXT NULL
- application_fee NUMERIC NULL
- currency CHAR(3) NULL
- source_id UUID FK
- verified_at TIMESTAMPTZ NULL

### fee_schedules
- id UUID PK
- program_offering_id UUID FK
- academic_session TEXT
- applicant_category TEXT NULL
- currency CHAR(3) NOT NULL
- effective_from DATE NULL
- effective_to DATE NULL
- source_id UUID FK
- verification_status ENUM

### fee_components
- id UUID PK
- fee_schedule_id UUID FK
- component_name TEXT
- amount NUMERIC(12,2)
- billing_basis ENUM: one_time, per_semester, per_credit_hour, annual, monthly, refundable_deposit, variable, other
- mandatory BOOLEAN
- refundable BOOLEAN NULL
- conditions TEXT NULL

### scholarships
- id UUID PK
- provider_institution_id UUID FK NULL
- name TEXT
- scholarship_type ENUM: merit, need_based, sports, disability, regional, external, other
- description TEXT
- coverage_description TEXT
- amount NUMERIC NULL
- currency CHAR(3) NULL
- eligibility_text TEXT
- renewal_conditions TEXT NULL
- application_url TEXT NULL
- source_id UUID FK
- valid_from DATE NULL
- valid_to DATE NULL
- status ENUM: open, closed, recurring, suspended, unknown

### scholarship_programs
- scholarship_id UUID FK
- program_offering_id UUID FK
- PRIMARY KEY (scholarship_id, program_offering_id)

### accreditation_bodies
- id UUID PK
- name TEXT
- acronym TEXT
- official_website_url TEXT
- scope_description TEXT

### program_accreditations
- id UUID PK
- accreditation_body_id UUID FK
- program_offering_id UUID FK
- status ENUM: accredited, reaccreditation, under_process, expired, suspended, not_accredited, not_applicable, unknown
- category_or_level TEXT NULL
- batch_from TEXT NULL
- batch_to TEXT NULL
- session_start DATE NULL
- session_end DATE NULL
- conditions TEXT NULL
- reference_number TEXT NULL
- source_id UUID FK
- verified_at TIMESTAMPTZ NULL

### recognition_records
- id UUID PK
- authority_name TEXT
- institution_id UUID FK NULL
- campus_id UUID FK NULL
- qualification_id UUID FK NULL
- status ENUM: recognized, not_listed, suspended, restricted, revoked, pending, unknown
- scope TEXT
- effective_from DATE NULL
- effective_to DATE NULL
- source_id UUID FK
- verified_at TIMESTAMPTZ NULL

### rankings
- id UUID PK
- publisher TEXT
- ranking_name TEXT
- edition_year SMALLINT
- subject_or_category TEXT
- institution_id UUID FK
- rank_value TEXT NULL
- score NUMERIC NULL
- methodology_url TEXT NULL
- source_id UUID FK
- notes TEXT NULL

### facilities
- id UUID PK
- campus_id UUID FK
- facility_type TEXT
- availability_status ENUM: available, unavailable, limited, unknown
- details TEXT NULL
- source_id UUID FK

### sources
- id UUID PK
- authority_or_publisher TEXT
- source_type ENUM: regulator, university, prospectus, official_notice, official_dataset, ranking_publisher, other
- title TEXT
- url TEXT
- publication_date DATE NULL
- retrieved_at TIMESTAMPTZ
- file_hash TEXT NULL
- local_evidence_path TEXT NULL
- access_notes TEXT NULL
- reliability_tier SMALLINT
- active BOOLEAN

### fact_verifications
- id UUID PK
- entity_type TEXT
- entity_id UUID
- field_name TEXT
- source_id UUID FK
- extracted_text TEXT
- normalized_value JSONB
- status ENUM: verified, official_listed, needs_review, unverified, disputed, expired
- reviewer TEXT NULL
- reviewed_at TIMESTAMPTZ NULL
- next_review_at TIMESTAMPTZ NULL
- notes TEXT NULL

### change_log
- id UUID PK
- entity_type TEXT
- entity_id UUID
- field_name TEXT
- old_value JSONB
- new_value JSONB
- changed_by TEXT
- changed_at TIMESTAMPTZ
- reason TEXT
- source_id UUID FK NULL

### users and saved lists
Implement only when needed:
- users
- student_profiles
- saved_institutions
- saved_program_offerings
- comparison_lists
- reminders
- user_corrections
- reviews (moderated, with disclosure and abuse controls)

## 3. Key constraints and indexes
- Unique normalized institution slug.
- Prevent duplicate campus within same parent institution using a reviewed normalized key.
- Unique source URL only where appropriate; pages may be reused for different facts.
- Index institution sector, province, city and institution_type.
- Index program discipline, level and normalized title.
- Index program_offerings by campus, program and current status.
- Index admission deadline and admission status.
- Index verification status and next_review_at.
- Use full-text search on institution, campus, program and discipline names.
- Add check constraints: percentages 0–100; fees non-negative; date ranges valid.
- Keep historical rows; do not overwrite previous academic sessions.

## 4. API response requirements
Public API responses for critical facts should include:
- value;
- display label;
- session/effective period;
- verification status;
- `last_verified_at`;
- source title and URL;
- caveat/notes.

Never return an unsupported value without its status and provenance.

## 5. Example eligibility result contract
```json
{
  "result": "conditional",
  "reasons": [
    {
      "rule": "Minimum intermediate percentage",
      "outcome": "meets",
      "required": "60%",
      "applicant_value": "68%",
      "source_url": "https://official.example/admissions"
    },
    {
      "rule": "Entry test",
      "outcome": "unknown",
      "required": "University test",
      "applicant_value": null
    }
  ],
  "disclaimer": "This is a check against published minimum criteria, not an admission offer or guarantee."
}
```
The URL above is a schema example only and must not be used as a real source.
