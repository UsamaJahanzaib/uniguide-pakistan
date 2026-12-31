export type ProvenanceStatus = 'verified' | 'source_unavailable' | 'source_inaccessible';
export type CaveatSeverity = 'info' | 'warning';

export interface ProvenanceRef {
  source_url: string | null;
  retrieved_at: string | null;
  provenance_status: ProvenanceStatus;
}

export interface CaveatItem {
  code: string;
  severity: CaveatSeverity;
  message: string;
}

export interface ApiErrorEnvelope {
  error: {
    code: string;
    message: string;
    request_id: string | null;
    details: unknown[];
  };
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface PublicUniversitySummary {
  institution_id: string;
  canonical_name: string;
  official_name_as_published: string;
  short_name: string | null;
  slug: string;
  sector: 'public' | 'private' | string;
  institution_type: string;
  has_classification_caveat: boolean;
  province_territory: string;
  city: string | null;
  official_website_url: string | null;
  provenance: ProvenanceRef;
  caveats: CaveatItem[];
}

export interface PublicCampusOut {
  campus_id: string;
  institution_id: string;
  official_name: string;
  normalized_name: string;
  campus_type: string;
  campus_record_origin: string;
  province_territory: string;
  city: string | null;
  hec_recognition_status: string;
  operational_status: string;
  is_main_campus: boolean;
  publication_campus_label: string;
  caveats: CaveatItem[];
}

export interface PublicUniversityDetail extends PublicUniversitySummary {
  chartered_by: string | null;
  operational_status: string;
  verification_status: string;
  campuses: PublicCampusOut[];
  program_counts_by_level: Record<string, number>;
}

export interface PublicOfferingOut {
  offering_id: string;
  program_id: string;
  campus_id: string | null;
  institution_id: string;
  raw_campus_name: string | null;
  campus_resolution_status: string;
  is_campus_unresolved: boolean;
  mode: string;
  study_shift: string | null;
  provenance: ProvenanceRef;
  caveats: CaveatItem[];
}

export interface PublicAccreditationOut {
  accreditation_id: string;
  authority_acronym: string;
  institution_id: string | null;
  campus_id: string | null;
  program_title: string | null;
  qualification_level: string | null;
  status_normalized: string;
  status_as_published: string | null;
  publication_accreditation_tier: string;
  valid_from_date: string | null;
  valid_to_date: string | null;
  validity_precision: string;
  batch_from: string | null;
  batch_to: string | null;
  session_start: string | null;
  session_end: string | null;
  provenance: ProvenanceRef;
  caveats: CaveatItem[];
}

export interface PublicProgramSummary {
  program_id: string;
  institution_id: string;
  official_title: string;
  normalized_title: string;
  award_title: string | null;
  discipline_broad: string | null;
  discipline_specific: string | null;
  level: string;
  mode: string;
  duration_years: number | null;
  credit_hours: number | null;
  provenance: ProvenanceRef;
  caveats: CaveatItem[];
}

export interface PublicProgramDetail extends PublicProgramSummary {
  offerings: PublicOfferingOut[];
  accreditations: PublicAccreditationOut[];
}

export interface PublicEligibilityRuleOut {
  rule_id: string;
  institution_id: string;
  offering_id: string | null;
  scope_type: string;
  academic_session: string | null;
  applicant_qualification: string | null;
  minimum_marks_percent: number | null;
  minimum_grade: string | null;
  entry_test_name: string | null;
  entry_test_minimum: number | null;
  entry_test_weight_percent: number | null;
  official_wording: string | null;
  structured_criteria: Record<string, unknown> | null;
  provenance: ProvenanceRef;
}

export interface PublicEligibilityResponse {
  program_id: string;
  eligibility_status: 'verified' | 'unverified';
  rules: PublicEligibilityRuleOut[];
  caveats: CaveatItem[];
}

export interface PublicAdmissionOut {
  cycle_id: string;
  institution_id: string;
  offering_id: string | null;
  academic_session: string | null;
  cycle_name: string;
  application_open_date: string | null;
  application_deadline_date: string | null;
  test_date: string | null;
  source_admission_status: string;
  effective_admission_state: string;
  is_current: boolean;
  provenance: ProvenanceRef;
  caveats: CaveatItem[];
}

export interface PublicFeeComponentOut {
  component_id: string;
  component_type: string;
  amount: number;
  currency: 'PKR' | 'USD' | string;
  is_refundable: boolean;
}

export interface PublicFeeScheduleOut {
  schedule_id: string;
  institution_id: string;
  offering_id: string | null;
  academic_session: string | null;
  session_start_year: number | null;
  session_end_year: number | null;
  applicant_category: string | null;
  currency: 'PKR' | 'USD' | string;
  billing_basis: string;
  is_current: boolean;
  fee_freshness_label: string;
  components: PublicFeeComponentOut[];
  provenance: ProvenanceRef;
  caveats: CaveatItem[];
}

export interface PublicScholarshipOut {
  scholarship_id: string;
  institution_id: string;
  name: string;
  scholarship_type: string;
  description: string | null;
  coverage_description: string | null;
  is_ongoing: boolean | null;
  availability_status: 'ongoing' | 'closed_or_one_time' | 'unknown';
  requires_portal_deadline_verification: boolean;
  provenance: ProvenanceRef;
  caveats: CaveatItem[];
}

export interface CompareRequest {
  institution_ids: string[];
  program_ids: string[];
}

export interface ComparedInstitutionItem {
  institution: PublicUniversityDetail;
  current_open_admissions_count: number;
  current_fee_schedules_count: number;
  caveats: CaveatItem[];
}

export interface ComparedProgramItem {
  program: PublicProgramDetail;
  caveats: CaveatItem[];
}

export interface CompareResponse {
  institutions: ComparedInstitutionItem[];
  programs: ComparedProgramItem[];
}

export type UserRole = 'researcher' | 'reviewer' | 'admin';

export type PublicationState =
  | 'draft'
  | 'submitted'
  | 'approved'
  | 'published'
  | 'rejected'
  | 'archived';

export interface TokenPairResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  role: UserRole;
}

export interface UserSummary {
  user_id: string;
  email: string;
  role: UserRole;
  mfa_enabled: boolean;
}

export interface WorkflowTransitionResponse {
  entity_type: string;
  entity_id: string;
  publication_state: PublicationState;
  submitted_by: string | null;
  approved_by: string | null;
  approved_at: string | null;
  published_at: string | null;
}

export interface RevisionResponse {
  revision_id: string;
  entity_type: string;
  entity_id: string;
  proposed_changes: Record<string, unknown>;
  revision_state: 'submitted' | 'approved' | 'published' | 'rejected';
  submitted_by: string;
  approved_by: string | null;
  submitted_at: string;
  approved_at: string | null;
  published_at: string | null;
}

export interface HealthResponse {
  status: string;
  database: string;
}

export interface ReadinessResponse {
  status: 'ready' | 'degraded';
  checks: {
    database: string;
    redis: string;
  };
}

export interface QualificationOption {
  code: string;
  label: string;
  education_level: string;
}

export interface SubjectGroupOption {
  code: string;
  label: string;
}

export interface QualificationsMetadataResponse {
  qualifications: QualificationOption[];
  subject_groups: SubjectGroupOption[];
  provinces: string[];
}

export interface DegreeOptionItem {
  program_title: string;
  normalized_title: string;
  discipline_broad: string | null;
  level: string;
  offering_count: number;
  variant_count?: number;
}

export interface DegreeCategoryItem {
  key: string;
  label: string;
  count: number;
}

export interface ExploreSuggestion {
  category_key: string;
  category_label: string;
  why: string;
  degree_examples: string[];
}

export interface ExploreResponse {
  suggestions: ExploreSuggestion[];
}

export type EntryTestStatus = 'taken' | 'planned' | 'not_taken' | 'unknown';

export type RecommendationCategory =
  | 'strong_match'
  | 'suitable'
  | 'needs_more_information'
  | 'alternative_pathway'
  | 'ineligible_explained';

/** Verified current fee schedule summary returned with a recommendation, or null when no verified fee data exists. Never invented. Field names match the backend FeeSummary. */
export interface VerifiedFeeSummary {
  schedule_id?: string | null;
  academic_session?: string | null;
  currency?: string | null;
  billing_basis?: string | null;
  is_current?: boolean | null;
  tuition_per_semester?: number | null;
  total_per_semester?: number | null;
  /** Backend FeeSummary: sum of all components on the schedule (null when no components). */
  total_amount?: number | null;
  /** Backend FeeSummary: tuition component of the schedule. */
  tuition_amount?: number | null;
  /** Backend FeeSummary: official source URL of the fee schedule. */
  source_url?: string | null;
  applicant_category?: string | null;
}

export interface DegreeCategoriesResponse {
  categories: DegreeCategoryItem[];
  total_groups: number;
  data_visibility_scope: 'published' | 'preview';
}

export interface DegreesMetadataResponse {
  items: DegreeOptionItem[];
  total: number;
  data_visibility_scope: 'published' | 'preview';
}

export interface StudentGuidanceProfile {
  math_percent?: number | null;
  physics_percent?: number | null;
  qualification: string;
  subject_group: string;
  subjects: string[];
  obtained_marks: number;
  total_marks: number;
  ssc_obtained_marks?: number | null;
  ssc_total_marks?: number | null;
  result_status: 'completed' | 'awaiting_results' | 'expected_marks';
  ibcc_equivalence_available?: boolean | null;
  /** Nullable: undecided students submit without a preferred degree and receive field suggestions instead. */
  preferred_degree_query?: string | null;
  /** Up to 3 alternative degree interests. */
  alternative_degree_queries?: string[];
  preferred_sector: 'public' | 'private' | 'both';
  /** Degree level filter for discovery/recommendations ("all" = every level incl. professional). */
  level?: string;
  preferred_province?: string | null;
  preferred_city?: string | null;
  /** Up to 5 preferred cities. */
  preferred_cities?: string[];
  willing_to_relocate: boolean;
  entry_test_taken: boolean;
  entry_test_name?: string | null;
  entry_test_score_percent?: number | null;
  entry_test_status?: EntryTestStatus;
  entry_test_date?: string | null;
  completion_year?: number | null;
  board_or_university?: string | null;
  /** Optional CGPA (e.g. A-Level / graduate pathways). Sent when provided; the backend may ignore it until supported. */
  cgpa?: number | null;
  budget_pkr_per_semester?: number | null;
  hostel_required?: boolean;
  scholarship_required?: boolean;
  preferred_mode?: string | null;
}

export interface ProfileValidationResponse {
  valid: boolean;
  calculated_percentage: number;
  ssc_percentage: number | null;
  warnings: string[];
}

export type RequirementStatus =
  | 'SATISFIED'
  | 'NOT_SATISFIED'
  | 'UNKNOWN'
  | 'NOT_APPLICABLE'
  | 'CONDITIONAL';

export type EligibilityOutcome =
  | 'ELIGIBLE'
  | 'CONDITIONALLY_ELIGIBLE'
  | 'INSUFFICIENT_INFORMATION'
  | 'INELIGIBLE';

export interface RequirementCheckResult {
  dimension: string;
  status: RequirementStatus;
  detail: string;
  evidence_field: string | null;
}

export interface RuleMetadataOut {
  rule_id: string | null;
  scope_type: string | null;
  academic_session: string | null;
  official_wording: string | null;
  structured_criteria_populated: boolean;
  provenance: ProvenanceRef | null;
}

export interface GuidanceRecommendationItem {
  institution_id: string;
  institution_name: string;
  institution_slug: string;
  sector: string;
  province_territory: string;
  city: string | null;
  program_id: string;
  program_title: string;
  level: string;
  offering_id: string | null;
  campus_id: string | null;
  campus_name: string | null;
  overall_status: EligibilityOutcome;
  /** Present on the new contract; absent on older responses — derive from overall_status when missing. */
  recommendation_category?: RecommendationCategory;
  /** Verified current fee schedule summary, or null when no verified fee data exists. Never invented. */
  fees?: VerifiedFeeSummary | null;
  scholarships_available?: boolean;
  scholarship_count?: number;
  dimension_checks: RequirementCheckResult[];
  satisfied_requirements: string[];
  unmet_requirements: string[];
  unknown_requirements: string[];
  conditional_requirements: string[];
  rule_metadata: RuleMetadataOut;
  caveats: CaveatItem[];
  ranking_score: number;
  score_breakdown: Record<string, number>;
  selection_reasons: string[];
  preference_matches: string[];
  preference_mismatches: string[];
  admission_status: string | null;
  alternative_campuses: string[];
  disclaimer: string;
}

export interface ExcludedCandidateSummary {
  institution_id: string;
  institution_name: string;
  program_title: string;
  exclusion_reason: string;
}

export interface GuidanceRecommendationResponse {
  admission_checks?: Array<{ institution: string; minimum_hssc: number; minimum_ssc?: number | null; failed: string[]; pending: string[]; aggregate: number | null; formula: string; source: string; merit_source: string }>;
  algorithm_version: string;
  scoring_version: string;
  data_visibility_scope: 'published' | 'preview';
  is_preview_data: boolean;
  calculated_percentage: number;
  ssc_percentage: number | null;
  total_candidates_evaluated: number;
  recommendations: GuidanceRecommendationItem[];
  excluded_candidates: ExcludedCandidateSummary[];
  insufficient_data_notice: string | null;
  governance_notice: string;
  /** True when the candidate pool was truncated before ranking (new contract). */
  candidates_truncated?: boolean;
  /** Up to 3 INELIGIBLE candidates, surfaced with their unmet requirements. Kept out of `recommendations` so the INELIGIBLE hard gate is preserved. */
  ineligible_explained?: GuidanceRecommendationItem[];
  /** Field suggestions returned instead of recommendations when no preferred degree was given (backend field name). */
  explore_suggestions?: ExploreSuggestion[];
  /** Legacy alias for explore_suggestions, kept as a fallback. */
  suggestions?: ExploreSuggestion[];
}

export interface GuidanceEvaluationItem {
  institution_id: string;
  institution_name: string;
  institution_slug: string;
  sector: string;
  province_territory: string;
  city: string | null;
  program_id: string;
  program_title: string;
  level: string;
  offering_id: string | null;
  campus_id: string | null;
  campus_name: string | null;
  overall_status: EligibilityOutcome;
  dimension_checks: RequirementCheckResult[];
  satisfied_requirements: string[];
  unmet_requirements: string[];
  unknown_requirements: string[];
  conditional_requirements: string[];
  rule_metadata: RuleMetadataOut;
  caveats: CaveatItem[];
}

export interface GuidanceEvaluateResponse {
  algorithm_version: string;
  data_visibility_scope: 'published' | 'preview';
  is_preview_data: boolean;
  calculated_percentage: number;
  ssc_percentage: number | null;
  evaluations: GuidanceEvaluationItem[];
  total_evaluated: number;
  candidates_truncated?: boolean;
  explore_hint?: string | null;
  governance_notice: string;
}
