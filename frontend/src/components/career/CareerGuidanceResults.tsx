import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowRight,
  Bookmark,
  BookmarkCheck,
  CheckCircle2,
  Compass,
  ExternalLink,
  HelpCircle,
  Scale,
  ShieldAlert,
  XCircle,
} from 'lucide-react';
import { Badge, type BadgeVariant } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { useCompareSelection } from '@/hooks/useCompareSelection';
import type {
  EligibilityOutcome,
  ExploreSuggestion,
  GuidanceRecommendationItem,
  GuidanceRecommendationResponse,
  RecommendationCategory,
  RequirementStatus,
  StudentGuidanceProfile,
  VerifiedFeeSummary,
} from '@/types/api';

interface CareerGuidanceResultsProps {
  result: GuidanceRecommendationResponse;
  submittedProfile?: StudentGuidanceProfile | null;
  onEditProfile: () => void;
  onReset: () => void;
  /** Called when the student picks a degree from an undecided-explore suggestion. */
  onPickSuggestedDegree?: (degreeTitle: string) => void;
}

const DIMENSION_LABELS: Record<string, string> = {
  qualification_compatibility: 'Qualification Compatibility',
  subject_group_compatibility: 'Subject Group Compatibility',
  required_subjects: 'Required Subjects',
  minimum_percentage: 'Minimum Marks Percentage',
  ssc_requirement: 'SSC (Matric) Requirement',
  hssc_requirement: 'HSSC (12-Year) Requirement',
  entry_test_requirement: 'Entry-Test Requirement',
  math_deficiency_remedial: 'Mathematics Deficiency / Remedial',
  offering_availability: 'Campus & Offering Availability',
  rule_verification_and_session: 'Rule Verification & Session',
};

const CATEGORY_META: Record<RecommendationCategory, { title: string; description: string }> = {
  strong_match: {
    title: 'Strong matches',
    description: 'Best fit on eligibility, degree match, location and preferences.',
  },
  suitable: {
    title: 'Other suitable options',
    description: 'Suitable options, usually with conditions to confirm or meet.',
  },
  needs_more_information: {
    title: 'Needs more information',
    description:
      'Eligibility could not be verified from published rules — confirm requirements in the official prospectus before applying.',
  },
  alternative_pathway: {
    title: 'Alternative pathways',
    description:
      'Related degrees or routes worth considering when the preferred degree has no qualifying option.',
  },
  ineligible_explained: {
    title: 'Ineligible — with reasons',
    description: 'Options that do not meet a published requirement, with the reason shown.',
  },
};

const CATEGORY_ORDER: RecommendationCategory[] = [
  'strong_match',
  'suitable',
  'needs_more_information',
  'alternative_pathway',
  'ineligible_explained',
];

/** Derive a category for responses from before the field existed. */
function deriveCategory(rec: GuidanceRecommendationItem): RecommendationCategory {
  if (rec.recommendation_category) return rec.recommendation_category;
  switch (rec.overall_status) {
    case 'ELIGIBLE':
      return 'strong_match';
    case 'CONDITIONALLY_ELIGIBLE':
      return 'suitable';
    case 'INSUFFICIENT_INFORMATION':
      return 'needs_more_information';
    case 'INELIGIBLE':
      return 'ineligible_explained';
  }
}

function outcomeBadge(status: EligibilityOutcome): { label: string; variant: BadgeVariant } {
  switch (status) {
    case 'ELIGIBLE':
      return { label: 'ELIGIBLE', variant: 'hec_recognized' };
    case 'CONDITIONALLY_ELIGIBLE':
      return { label: 'CONDITIONALLY ELIGIBLE', variant: 'conditional' };
    case 'INSUFFICIENT_INFORMATION':
      return { label: 'INSUFFICIENT INFORMATION (UNVERIFIED)', variant: 'unverified' };
    case 'INELIGIBLE':
      return { label: 'INELIGIBLE', variant: 'restricted' };
  }
}

function requirementStatusBadge(status: RequirementStatus): { label: string; variant: BadgeVariant } {
  switch (status) {
    case 'SATISFIED':
      return { label: 'SATISFIED', variant: 'hec_recognized' };
    case 'NOT_SATISFIED':
      return { label: 'NOT_SATISFIED', variant: 'restricted' };
    case 'CONDITIONAL':
      return { label: 'CONDITIONAL', variant: 'conditional' };
    case 'UNKNOWN':
      return { label: 'UNKNOWN', variant: 'unverified' };
    case 'NOT_APPLICABLE':
      return { label: 'NOT_APPLICABLE', variant: 'neutral' };
  }
}

function studentSuppliedForDimension(
  dimension: string,
  profile: StudentGuidanceProfile | null | undefined,
  result: GuidanceRecommendationResponse,
): string {
  if (!profile) return 'Provided in profile';
  switch (dimension) {
    case 'qualification_compatibility':
      return profile.qualification.replace(/_/g, ' ').toUpperCase();
    case 'subject_group_compatibility':
      return profile.subject_group.replace(/_/g, ' ');
    case 'required_subjects':
    case 'math_deficiency_remedial':
      return profile.subjects.length > 0 ? profile.subjects.join(', ') : `Group: ${profile.subject_group}`;
    case 'minimum_percentage':
    case 'hssc_requirement':
      return `${profile.obtained_marks}/${profile.total_marks} (${result.calculated_percentage.toFixed(2)}%)`;
    case 'ssc_requirement':
      return result.ssc_percentage !== null ? `${result.ssc_percentage.toFixed(2)}%` : 'Not provided';
    case 'entry_test_requirement':
      return profile.entry_test_taken
        ? `${profile.entry_test_name || 'Taken'}${profile.entry_test_score_percent != null ? ` (${profile.entry_test_score_percent}%)` : ''}`
        : profile.entry_test_status === 'planned'
          ? `Planned${profile.entry_test_name ? ` (${profile.entry_test_name})` : ''}`
          : 'Not taken / Unknown';
    case 'offering_availability':
      return (profile.preferred_cities && profile.preferred_cities.length > 0
        ? profile.preferred_cities.join(', ')
        : profile.preferred_city) ||
        profile.preferred_province?.replace(/_/g, ' ') ||
        'Any location';
    default:
      return profile.result_status.replace(/_/g, ' ');
  }
}

function deriveEvidenceReliability(rec: GuidanceRecommendationItem): {
  label: string;
  variant: BadgeVariant;
  warning: string | null;
} {
  const adm = (rec.admission_status || '').toLowerCase();
  const sess = (rec.rule_metadata.academic_session || '').trim();
  const yearPrefix = sess.slice(0, 4);
  const isHistorical = /^\d{4}$/.test(yearPrefix) && Number(yearPrefix) < 2025;
  const isUnresolvedCampus = rec.caveats.some((c) => c.code === 'CAMPUS_UNRESOLVED');

  if (isUnresolvedCampus) {
    return {
      label: 'Unresolved Campus',
      variant: 'conditional',
      warning: 'Campus assignment is unresolved in the catalog; confirm campus availability directly.',
    };
  }
  if (adm === 'stale_open_claim') {
    return {
      label: 'Stale Evidence',
      variant: 'conditional',
      warning: 'Admission deadline has passed while source still lists open; treat as stale and verify current dates.',
    };
  }
  if (isHistorical) {
    return {
      label: 'Historical Session',
      variant: 'historical',
      warning: `Rule references historical session (${sess}); confirm current-year prospectus updates.`,
    };
  }
  if (!rec.rule_metadata.provenance?.source_url || !rec.rule_metadata.structured_criteria_populated) {
    return {
      label: !rec.rule_metadata.provenance?.source_url ? 'Unavailable Source' : 'Unverified / Structured Criteria Pending',
      variant: 'unverified',
      warning: 'Structured criteria or source provenance is incomplete; verify official university prospectus.',
    };
  }
  if (adm === 'unknown_undated' || !sess) {
    return {
      label: 'Undated',
      variant: 'unverified',
      warning: 'Academic session or closing date is undated in source records.',
    };
  }
  return { label: 'Verified', variant: 'hec_recognized', warning: null };
}

function formatPkr(amount: number, currency?: string | null): string {
  return `${currency ?? 'PKR'} ${amount.toLocaleString('en-PK')}`;
}

function feeAmount(fees: VerifiedFeeSummary): number | null {
  for (const v of [fees.total_per_semester, fees.total_amount, fees.tuition_per_semester, fees.tuition_amount]) {
    if (typeof v === 'number' && Number.isFinite(v)) return v;
  }
  return null;
}

const SAVED_OPTIONS_KEY = 'uniguide-saved-career-options';

interface SavedOption {
  institution_id: string;
  institution_name: string;
  institution_slug: string;
  program_id: string;
  program_title: string;
  saved_at: string;
}

function readSavedOptions(): SavedOption[] {
  try {
    const raw = localStorage.getItem(SAVED_OPTIONS_KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    return Array.isArray(parsed) ? (parsed as SavedOption[]) : [];
  } catch {
    return [];
  }
}

function savedKey(institutionId: string, programId: string): string {
  return `${institutionId}:${programId}`;
}

export function CareerGuidanceResults({
  result,
  submittedProfile,
  onEditProfile,
  onReset,
  onPickSuggestedDegree,
}: CareerGuidanceResultsProps) {
  const { items: compareItems, addInstitution, isSelected, notice: compareNotice } = useCompareSelection();
  const [savedOptions, setSavedOptions] = useState<SavedOption[]>(() => readSavedOptions());

  const savedKeys = useMemo(() => new Set(savedOptions.map((o) => savedKey(o.institution_id, o.program_id))), [savedOptions]);

  const toggleSaveOption = (rec: GuidanceRecommendationItem) => {
    const key = savedKey(rec.institution_id, rec.program_id);
    setSavedOptions((prev) => {
      const next = savedKeys.has(key)
        ? prev.filter((o) => savedKey(o.institution_id, o.program_id) !== key)
        : [
            ...prev,
            {
              institution_id: rec.institution_id,
              institution_name: rec.institution_name,
              institution_slug: rec.institution_slug,
              program_id: rec.program_id,
              program_title: rec.program_title,
              saved_at: new Date().toISOString(),
            },
          ];
      try {
        localStorage.setItem(SAVED_OPTIONS_KEY, JSON.stringify(next));
      } catch {
        // Storage unavailable (private mode, quota) — the in-memory state still reflects the tap.
      }
      return next;
    });
  };

  const grouped = useMemo(() => {
    const groups = new Map<RecommendationCategory, GuidanceRecommendationItem[]>();
    // INELIGIBLE items arrive in the separate `ineligible_explained` array
    // (kept out of `recommendations` so the hard gate is preserved); include
    // them here so the "Ineligible — with reasons" section can render.
    for (const rec of [...result.recommendations, ...(result.ineligible_explained ?? [])]) {
      const cat = deriveCategory(rec);
      const list = groups.get(cat) ?? [];
      list.push(rec);
      groups.set(cat, list);
    }
    return CATEGORY_ORDER.filter((cat) => (groups.get(cat)?.length ?? 0) > 0).map((cat) => ({
      category: cat,
      items: groups.get(cat) ?? [],
    }));
  }, [result.recommendations, result.ineligible_explained]);

  const totalRecommendations = result.recommendations.length + (result.ineligible_explained ?? []).length;
  const suggestions: ExploreSuggestion[] = result.explore_suggestions ?? result.suggestions ?? [];

  const renderRecommendationCard = (rec: GuidanceRecommendationItem, idx: number) => {
    const badge = outcomeBadge(rec.overall_status);
    const reliability = deriveEvidenceReliability(rec);
    const alreadyInCompare = isSelected(rec.institution_id);
    const isSaved = savedKeys.has(savedKey(rec.institution_id, rec.program_id));
    const retrievedDate = rec.rule_metadata.provenance?.retrieved_at
      ? new Date(rec.rule_metadata.provenance.retrieved_at).toLocaleDateString('en-PK', {
          year: 'numeric',
          month: 'short',
          day: 'numeric',
        })
      : 'Unavailable';
    const fees = rec.fees ?? null;
    const feeValue = fees ? feeAmount(fees) : null;

    return (
      <Card key={`${rec.institution_id}-${rec.program_id}`} className="space-y-4">
        {/* Top Header */}
        <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[var(--color-border)] pb-3">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex h-6 w-6 items-center justify-center rounded-full bg-[var(--color-primary)] text-xs font-bold text-white">
                {idx + 1}
              </span>
              <Link
                to={`/universities/${rec.institution_slug}`}
                className="text-lg font-bold text-[var(--color-primary)] hover:underline"
              >
                {rec.institution_name}
              </Link>
              <Badge variant={badge.variant} label={badge.label} />
              <Badge variant={reliability.variant} label={reliability.label} />
            </div>
            <p className="text-sm font-medium text-[var(--color-text-secondary)]">
              {rec.program_title} · <span className="capitalize">{rec.sector}</span> ·{' '}
              {rec.campus_name ?? rec.city ?? 'Campus unspecified'} ({rec.province_territory.replace(/_/g, ' ')})
            </p>
            {rec.alternative_campuses.length > 0 && (
              <p className="text-xs text-[var(--color-text-secondary)]">
                Also offered at: {rec.alternative_campuses.join(', ')}
              </p>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Button
              type="button"
              variant={alreadyInCompare ? 'secondary' : 'primary'}
              onClick={() =>
                addInstitution({
                  institution_id: rec.institution_id,
                  canonical_name: rec.institution_name,
                  slug: rec.institution_slug,
                })
              }
              disabled={alreadyInCompare || compareItems.length >= 3}
            >
              <Scale className="mr-1.5 h-4 w-4" aria-hidden="true" />
              {alreadyInCompare ? 'Added to Compare' : 'Add to Compare'}
            </Button>
            <Button type="button" variant="secondary" onClick={() => toggleSaveOption(rec)}>
              {isSaved ? (
                <BookmarkCheck className="mr-1.5 h-4 w-4" aria-hidden="true" />
              ) : (
                <Bookmark className="mr-1.5 h-4 w-4" aria-hidden="true" />
              )}
              {isSaved ? 'Saved' : 'Save option'}
            </Button>
            <Link
              to={`/universities/${rec.institution_slug}`}
              className="inline-flex h-10 items-center gap-1 rounded-lg border border-[var(--color-border)] px-3 text-xs font-semibold text-[var(--color-primary)] hover:bg-[#F7FAF8]"
            >
              View university
            </Link>
            <Link
              to={`/programs/${rec.program_id}`}
              className="inline-flex h-10 items-center gap-1 rounded-lg border border-[var(--color-border)] px-3 text-xs font-semibold text-[var(--color-primary)] hover:bg-[#F7FAF8]"
            >
              View program
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>
          </div>
        </div>

        {reliability.warning && (
          <div className="flex items-start gap-2 rounded-md border border-[#F3DCAB] bg-[#FEF6E6] px-3 py-2 text-xs text-[#8A5A00]">
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
            <span>{reliability.warning}</span>
          </div>
        )}

        {/* Fees & Scholarships — verified data only, honest "not available" otherwise */}
        <div className="grid gap-3 md:grid-cols-2">
          <div className="rounded-lg border border-[var(--color-border)] bg-[#FAFAFA] p-3 text-xs">
            <div className="mb-1 font-semibold text-[var(--color-primary)]">Verified fees</div>
            {fees && feeValue !== null ? (
              <div className="space-y-0.5 text-[var(--color-text-secondary)]">
                <p>
                  <span className="text-base font-bold text-[var(--color-primary)]">{formatPkr(feeValue, fees.currency)}</span>
                  {fees.billing_basis ? ` ${fees.billing_basis.replace(/_/g, ' ')}` : ' (billing period unconfirmed)'}
                </p>
                <p>
                  {fees.academic_session ? `Session: ${fees.academic_session} · ` : ''}
                  {fees.is_current === false ? 'Historical schedule — verify current fees. ' : 'Current verified schedule. '}
                  {fees.applicant_category ? `Category: ${fees.applicant_category}.` : ''}
                  {fees.source_url ? (
                    <>
                      {' '}
                      <a href={fees.source_url} target="_blank" rel="noreferrer" className="font-semibold text-[var(--color-accent-action)] hover:underline">
                        Fee source
                      </a>
                    </>
                  ) : null}
                </p>
              </div>
            ) : (
              <p className="text-[var(--color-text-secondary)]">
                Fee information not available for this program. Fees are only shown from verified current schedules —
                check the university&apos;s official fee structure before applying.
              </p>
            )}
            <Link
              to={`/fees?institution_id=${encodeURIComponent(rec.institution_id)}`}
              className="mt-2 inline-flex items-center gap-1 font-semibold text-[var(--color-accent-action)] hover:underline"
            >
              View fees
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>
          </div>
          <div className="rounded-lg border border-[var(--color-border)] bg-[#FAFAFA] p-3 text-xs">
            <div className="mb-1 font-semibold text-[var(--color-primary)]">Scholarships</div>
            {rec.scholarships_available === true ? (
              <p className="text-[var(--color-text-secondary)]">
                Scholarships available at this institution
                {typeof rec.scholarship_count === 'number' ? ` (${rec.scholarship_count} listed)` : ''}.
              </p>
            ) : rec.scholarships_available === false ? (
              <p className="text-[var(--color-text-secondary)]">No scholarships listed for this institution.</p>
            ) : (
              <p className="text-[var(--color-text-secondary)]">Scholarship information not listed.</p>
            )}
            <Link
              to={`/scholarships?institution_id=${encodeURIComponent(rec.institution_id)}`}
              className="mt-2 inline-flex items-center gap-1 font-semibold text-[var(--color-accent-action)] hover:underline"
            >
              View scholarships
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>
          </div>
        </div>

        {/* Why Recommended & Score Breakdown */}
        <div className="grid gap-4 md:grid-cols-2">
          <div className="space-y-1.5">
            <h3 className="text-xs font-semibold uppercase tracking-wide text-[var(--color-primary)]">
              How this option fits your profile
            </h3>
            <ul className="list-disc space-y-1 pl-4 text-xs text-[var(--color-text-secondary)]">
              {rec.selection_reasons.map((r) => (
                <li key={r}>{r}</li>
              ))}
              {rec.preference_matches.map((m) => (
                <li key={m}>{m}</li>
              ))}
              {rec.preference_mismatches.map((mm) => (
                <li key={mm} className="text-[#8A5A00]">
                  {mm}
                </li>
              ))}
            </ul>
          </div>

          {rec.overall_status === 'INSUFFICIENT_INFORMATION' ? (
            <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950">
              <h3 className="font-semibold">Eligibility unconfirmed</h3>
              <p className="mt-1">We need more information to assess this program. Check the missing requirements below against the current campus prospectus before applying.</p>
            </div>
          ) : (
          <div className="rounded-lg border border-[var(--color-border)] bg-[#FAFAFA] p-3 text-xs">
            <div className="flex items-center justify-between font-semibold text-[var(--color-primary)]">
              <span>Recommendation Match Score (Not Merit / Probability)</span>
              <span>{(rec.ranking_score * 100).toFixed(1)} / 100</span>
            </div>
            <p className="mt-1 text-[11px] text-[var(--color-text-secondary)]">
              Deterministic weighted fit across eligibility tier, degree match, campus location, sector, and admission cycle freshness.
            </p>
            <div className="mt-2 grid grid-cols-2 gap-x-4 gap-y-1 text-[11px] text-[var(--color-text-secondary)]">
              {Object.entries(rec.score_breakdown).map(([k, v]) => (
                <div key={k} className="flex justify-between">
                  <span className="capitalize">{k.replace(/_/g, ' ')}</span>
                  <span className="font-medium text-[var(--color-primary)]">+{(v * 100).toFixed(1)}</span>
                </div>
              ))}
            </div>
          </div>
          )}
        </div>

        {/* Summary Buckets */}
        <div className="grid gap-3 md:grid-cols-2">
          <div className="rounded-lg border border-[#C5DEC9] bg-[#F7FBF8] p-3 text-xs">
            <div className="mb-1.5 flex items-center gap-1.5 font-semibold text-[#1B5E3F]">
              <CheckCircle2 className="h-4 w-4 shrink-0" aria-hidden="true" />
              Satisfied Requirements ({rec.satisfied_requirements.length})
            </div>
            {rec.satisfied_requirements.length > 0 ? (
              <ul className="list-disc space-y-0.5 pl-4 text-[var(--color-text-secondary)]">
                {rec.satisfied_requirements.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ul>
            ) : (
              <p className="text-[var(--color-text-secondary)]">None verified yet.</p>
            )}
          </div>

          <div className="rounded-lg border border-[#E5E7EB] bg-[#F9FAFB] p-3 text-xs">
            <div className="mb-1.5 flex items-center gap-1.5 font-semibold text-[#374151]">
              <HelpCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
              Unknown / Unverified Requirements ({rec.unknown_requirements.length})
            </div>
            {rec.unknown_requirements.length > 0 ? (
              <ul className="list-disc space-y-0.5 pl-4 text-[var(--color-text-secondary)]">
                {rec.unknown_requirements.map((u) => (
                  <li key={u}>{u}</li>
                ))}
              </ul>
            ) : (
              <p className="text-[var(--color-text-secondary)]">No unknown mandatory requirements.</p>
            )}
          </div>

          {rec.conditional_requirements.length > 0 && (
            <div className="rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] p-3 text-xs">
              <div className="mb-1.5 flex items-center gap-1.5 font-semibold text-[#8A5A00]">
                <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" />
                Conditional / Remedial Requirements ({rec.conditional_requirements.length})
              </div>
              <ul className="list-disc space-y-0.5 pl-4 text-[#8A5A00]">
                {rec.conditional_requirements.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
            </div>
          )}

          {rec.unmet_requirements.length > 0 && (
            <div className="rounded-lg border border-[#F1B5B5] bg-[#FEF2F2] p-3 text-xs">
              <div className="mb-1.5 flex items-center gap-1.5 font-semibold text-[#991B1B]">
                <XCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
                Requirements Not Satisfied ({rec.unmet_requirements.length})
              </div>
              <ul className="list-disc space-y-0.5 pl-4 text-[#991B1B]">
                {rec.unmet_requirements.map((u) => (
                  <li key={u}>{u}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Detailed 10-Dimension Eligibility Table */}
        <details className="rounded-lg border border-[var(--color-border)] bg-white p-3 text-xs">
          <summary className="cursor-pointer font-semibold text-[var(--color-primary)]">
            Detailed Eligibility Breakdown ({rec.dimension_checks.length} Dimensions Evaluated)
          </summary>
          <div className="mt-3 overflow-x-auto">
            <table className="w-full min-w-[600px] border-collapse text-left text-xs">
              <thead>
                <tr className="border-b border-[var(--color-border)] text-[11px] uppercase text-[var(--color-text-secondary)]">
                  <th className="py-2 pr-3">Requirement</th>
                  <th className="py-2 pr-3">Your Info</th>
                  <th className="py-2 pr-3">Status</th>
                  <th className="py-2">Documented Explanation</th>
                </tr>
              </thead>
              <tbody>
                {rec.dimension_checks.map((chk) => {
                  const stBadge = requirementStatusBadge(chk.status);
                  return (
                    <tr key={chk.dimension} className="border-b border-[#F3F4F6] align-top">
                      <td className="py-2 pr-3 font-medium text-[var(--color-primary)]">
                        {DIMENSION_LABELS[chk.dimension] ?? chk.dimension}
                      </td>
                      <td className="py-2 pr-3 text-[var(--color-text-secondary)]">
                        {studentSuppliedForDimension(chk.dimension, submittedProfile, result)}
                      </td>
                      <td className="py-2 pr-3">
                        <Badge variant={stBadge.variant} label={stBadge.label} />
                      </td>
                      <td className="py-2 text-[var(--color-text-secondary)]">{chk.detail}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </details>

        {/* Provenance, Transparency, Next Steps, Disclaimer */}
        <div className="space-y-2 border-t border-[var(--color-border)] pt-3 text-xs text-[var(--color-text-secondary)]">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="space-y-0.5">
              <div>
                <span className="font-semibold text-[var(--color-primary)]">Session &amp; Admission State: </span>
                {rec.rule_metadata.academic_session ?? 'Undated / Unspecified'}
                {rec.admission_status ? ` · Admission Cycle: ${rec.admission_status.replace(/_/g, ' ')}` : ' · Admission Cycle: Unavailable'}
                {` · Last Retrieved: ${retrievedDate}`}
              </div>
              {rec.rule_metadata.official_wording && (
                <div>
                  <span className="font-semibold text-[var(--color-primary)]">Official Rule Wording: </span>
                  &ldquo;{rec.rule_metadata.official_wording}&rdquo;
                </div>
              )}
            </div>
            {rec.rule_metadata.provenance?.source_url ? (
              <a
                href={rec.rule_metadata.provenance.source_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 font-semibold text-[var(--color-accent-action)] hover:underline"
              >
                Official Source
                <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
              </a>
            ) : (
              <span className="text-[11px] italic text-[#92400E]">Official source URL unavailable</span>
            )}
          </div>
          <p>
            <strong className="text-[var(--color-primary)]">Next Steps:</strong> Verify the official university
            prospectus, confirm entry-test dates, and check merit cut-offs before applying. You can also{' '}
            <Link to={`/programs/${rec.program_id}`} className="font-semibold text-[var(--color-accent-action)] hover:underline">
              view the full eligibility rules for this program
            </Link>
            .
          </p>
          <p className="italic">{rec.disclaimer}</p>
        </div>
      </Card>
    );
  };

  return (
    <div className="space-y-6">
      {/* Preview / Governance Banner */}
      {result.is_preview_data && (
        <div className="flex items-start gap-2 rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] px-4 py-3 text-xs text-[#8A5A00]">
          <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <div>
            <span className="font-semibold">Development Preview Mode ({result.data_visibility_scope}): </span>
            {result.governance_notice}
          </div>
        </div>
      )}

      {/* Summary Header */}
      <Card className="flex flex-wrap items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="text-xl font-bold text-[var(--color-primary)]">
              {suggestions.length > 0 && totalRecommendations === 0
                ? 'Fields to explore'
                : `Recommendation Results (${totalRecommendations} option${totalRecommendations === 1 ? '' : 's'})`}
            </h2>
            <Badge
              variant="neutral"
              label={`HSSC: ${result.calculated_percentage.toFixed(2)}%${
                result.ssc_percentage !== null ? ` · SSC: ${result.ssc_percentage.toFixed(2)}%` : ''
              }`}
            />
          </div>
          <p className="text-xs text-[var(--color-text-secondary)]">
            Evaluated {result.total_candidates_evaluated} program offerings · Algorithm v{result.algorithm_version} ·
            Scoring v{result.scoring_version}
            {result.candidates_truncated ? ' · Candidate pool was truncated before ranking — some options may be missing.' : ''}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Button type="button" variant="secondary" onClick={onEditProfile}>
            Edit Profile
          </Button>
          <Button type="button" variant="ghost" onClick={onReset}>
            Start Over
          </Button>
          <Link
            to="/compare"
            className="inline-flex h-10 items-center gap-1.5 rounded-lg border border-[var(--color-border)] bg-white px-3 text-xs font-semibold text-[var(--color-primary)] hover:bg-[#F7FAF8]"
          >
            <Scale className="h-4 w-4 text-[var(--color-accent-action)]" aria-hidden="true" />
            Compare ({compareItems.length}/3)
          </Link>
        </div>
      </Card>

      {/* Profile summary */}
      {submittedProfile && (
        <Card className="space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-semibold text-[var(--color-primary)]">Your profile</h3>
            <Button type="button" variant="secondary" onClick={onEditProfile}>
              Edit
            </Button>
          </div>
          <p className="text-xs text-[var(--color-text-secondary)]">
            {submittedProfile.qualification.replace(/_/g, ' ')} · {submittedProfile.obtained_marks}/
            {submittedProfile.total_marks} ({result.calculated_percentage.toFixed(2)}%)
            {submittedProfile.completion_year ? ` · Completed ${submittedProfile.completion_year}` : ''}
            {submittedProfile.board_or_university ? ` · ${submittedProfile.board_or_university}` : ''}
          </p>
          <p className="text-xs text-[var(--color-text-secondary)]">
            Degree: {submittedProfile.preferred_degree_query ?? 'Undecided — exploring fields'}
            {submittedProfile.alternative_degree_queries && submittedProfile.alternative_degree_queries.length > 0
              ? ` · Alternatives: ${submittedProfile.alternative_degree_queries.join(', ')}`
              : ''}
          </p>
          <p className="text-xs text-[var(--color-text-secondary)]">
            Sector: {submittedProfile.preferred_sector} ·{' '}
            {submittedProfile.preferred_cities && submittedProfile.preferred_cities.length > 0
              ? `Cities: ${submittedProfile.preferred_cities.join(', ')}`
              : submittedProfile.preferred_city
                ? `City: ${submittedProfile.preferred_city}`
                : 'Any city'}
            {submittedProfile.preferred_province ? ` · ${submittedProfile.preferred_province.replace(/_/g, ' ')}` : ''}
            {submittedProfile.budget_pkr_per_semester != null
              ? ` · Budget: PKR ${submittedProfile.budget_pkr_per_semester.toLocaleString('en-PK')} / semester`
              : ''}
            {submittedProfile.hostel_required ? ' · Hostel needed' : ''}
            {submittedProfile.scholarship_required ? ' · Scholarship needed' : ''}
          </p>
        </Card>
      )}

      {!!result.admission_checks?.length && (
        <section aria-label="BSCS admission checks" className="space-y-3 rounded-2xl bg-emerald-950 p-5 text-white sm:p-7">
          <h2 className="text-xl font-bold">BS Computer Science · Academic checks</h2>
          <p className="text-sm text-emerald-100">
            Compare published minimums for selected test routes. These examples are independent of campus,
            budget and city filters. An aggregate cannot predict admission or the closing merit.
          </p>
          <div className="grid gap-3 md:grid-cols-2">
            {result.admission_checks.map(check => (
              <article key={check.institution} className="flex flex-col gap-3 rounded-xl bg-white p-5 text-sm text-slate-800">
                <h3 className="text-lg font-bold">{check.institution}</h3>
                <p>Minimum marks · {check.minimum_ssc != null && `Matric ${check.minimum_ssc}% · `}HSSC {check.minimum_hssc}%</p>
                <div className={check.failed.length ? 'rounded-lg bg-rose-50 p-3 text-rose-900' : 'rounded-lg bg-emerald-50 p-3 text-emerald-950'}>
                  <strong>{check.failed.length ? 'Below minimum' : check.aggregate == null ? 'More details needed' : `Estimated aggregate · ${check.aggregate.toFixed(2)}%`}</strong>
                  {[...check.failed, ...check.pending].map(note => <p className="mt-1" key={note}>{note}</p>)}
                </div>
                <p className="text-xs text-slate-600">{check.formula}</p>
                <div className="mt-auto flex flex-wrap gap-4 font-semibold text-emerald-800 underline">
                  <a href={check.source} target="_blank" rel="noreferrer">Official criteria</a>
                  {check.merit_source !== check.source && <a href={check.merit_source} target="_blank" rel="noreferrer">Merit formula</a>}
                </div>
              </article>
            ))}
          </div>
          <details className="rounded-xl bg-white/10 p-4 text-sm">
            <summary className="cursor-pointer font-semibold">ITU Lahore · BSCS 2026 entry requirements</summary>
            <p className="mt-3">For the 2026 session, ITU listed at least 50% in both Matric and Intermediate, plus 50% in its admission test or a qualifying exemption. Students without HSSC Mathematics had to pass six additional credit hours of foundation Mathematics in the first year.</p>
            <a href="https://itu.edu.pk/admissions/bs-computer-science/" target="_blank" rel="noreferrer" className="mt-2 inline-block underline">Check ITU subject groups and exemptions</a>
          </details>
          <Link className="mt-4 inline-block font-semibold text-white underline" to="/merits">Browse published merits for Punjab University and University of Karachi</Link>
        </section>
      )}

      {compareNotice && (
        <div className="rounded-lg border border-[#C5DEC9] bg-[#EEF5F0] px-4 py-2.5 text-xs text-[var(--color-primary)]">
          {compareNotice}
        </div>
      )}

      {result.insufficient_data_notice && (
        <div className="flex items-start gap-2 rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] px-4 py-3 text-xs text-[#8A5A00]">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <span>{result.insufficient_data_notice}</span>
        </div>
      )}

      {/* Undecided / explore suggestions */}
      {suggestions.length > 0 && (
        <div className="space-y-4">
          <Card className="space-y-2">
            <h3 className="inline-flex items-center gap-2 text-base font-semibold text-[var(--color-primary)]">
              <Compass className="h-4 w-4 text-[var(--color-accent-action)]" aria-hidden="true" />
              Fields that may suit you
            </h3>
            <p className="text-sm text-[var(--color-text-secondary)]">
              You did not pick a degree, so here are fields suggested from your subjects and interests. Pick a degree
              to get university recommendations for it.
            </p>
          </Card>
          {suggestions.map((s) => (
            <Card key={s.category_key} className="space-y-2">
              <h3 className="text-base font-semibold text-[var(--color-primary)]">{s.category_label}</h3>
              <p className="text-sm text-[var(--color-text-secondary)]">{s.why}</p>
              <div className="flex flex-wrap gap-2">
                {s.degree_examples.map((ex) => (
                  <Button
                    key={ex}
                    type="button"
                    variant="secondary"
                    onClick={() => onPickSuggestedDegree?.(ex)}
                  >
                    {ex}
                  </Button>
                ))}
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Zero Recommendations State */}
      {totalRecommendations === 0 && suggestions.length === 0 ? (
        <Card className="space-y-4">
          <h3 className="text-base font-semibold text-[var(--color-primary)]">
            No Qualifying University Recommendations Found
          </h3>
          <p className="text-sm text-[var(--color-text-secondary)]">
            Based on your academic profile, preferences, and verified institutional rules in the{' '}
            <strong>{result.data_visibility_scope}</strong> dataset, no universities qualified without unmet
            requirements or filter exclusions.
          </p>
          <div className="space-y-1 text-xs text-[var(--color-text-secondary)]">
            <p className="font-semibold text-[var(--color-primary)]">Suggested Next Steps:</p>
            <ul className="list-disc space-y-1 pl-5">
              <li>Try broadening your preferred province or enabling relocation.</li>
              <li>Try selecting &ldquo;Both Public &amp; Private&rdquo; sectors.</li>
              <li>Search for a broader degree title (e.g., &ldquo;Computer&rdquo; or &ldquo;Business&rdquo;).</li>
              <li>Browse all institutions in the Universities Directory.</li>
            </ul>
          </div>
        </Card>
      ) : (
        <div className="space-y-6">
          {grouped.map(({ category, items }) => (
            <section key={category} aria-label={CATEGORY_META[category].title} className="space-y-4">
              <div className="space-y-1">
                <h3 className="text-lg font-bold text-[var(--color-primary)]">
                  {CATEGORY_META[category].title} ({items.length})
                </h3>
                <p className="text-xs text-[var(--color-text-secondary)]">{CATEGORY_META[category].description}</p>
              </div>
              {items.map((rec, idx) => renderRecommendationCard(rec, idx))}
            </section>
          ))}
        </div>
      )}

      {/* Excluded Universities Explanation */}
      {result.excluded_candidates.length > 0 && (
        <Card className="space-y-3">
          <h3 className="text-sm font-semibold text-[var(--color-primary)]">
            Excluded Institutions ({result.excluded_candidates.length})
          </h3>
          <div className="max-h-56 space-y-2 overflow-y-auto pr-1 text-xs">
            {result.excluded_candidates.slice(0, 15).map((ex) => (
              <div
                key={`${ex.institution_id}-${ex.program_title}`}
                className="rounded border border-[var(--color-border)] bg-[#FAFAFA] px-3 py-2"
              >
                <span className="font-semibold text-[var(--color-primary)]">{ex.institution_name}</span> ({ex.program_title}):{' '}
                <span className="text-[var(--color-text-secondary)]">{ex.exclusion_reason}</span>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
}
