import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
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
  GuidanceRecommendationItem,
  GuidanceRecommendationResponse,
  RequirementStatus,
  StudentGuidanceProfile,
} from '@/types/api';

interface CareerGuidanceResultsProps {
  result: GuidanceRecommendationResponse;
  submittedProfile?: StudentGuidanceProfile | null;
  onEditProfile: () => void;
  onReset: () => void;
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
        : 'Not taken / Unknown';
    case 'offering_availability':
      return profile.preferred_city
        ? `${profile.preferred_city}${profile.preferred_province ? `, ${profile.preferred_province.replace(/_/g, ' ')}` : ''}`
        : profile.preferred_province?.replace(/_/g, ' ') || 'Any location';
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

export function CareerGuidanceResults({
  result,
  submittedProfile,
  onEditProfile,
  onReset,
}: CareerGuidanceResultsProps) {
  const { items: compareItems, addInstitution, isSelected, notice: compareNotice } = useCompareSelection();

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
              Recommendation Results ({result.recommendations.length} of up to 3)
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

      {/* Zero Recommendations State */}
      {result.recommendations.length === 0 ? (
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
        <div className="space-y-5">
          {result.recommendations.map((rec, idx) => {
            const badge = outcomeBadge(rec.overall_status);
            const reliability = deriveEvidenceReliability(rec);
            const alreadyInCompare = isSelected(rec.institution_id);
            const retrievedDate = rec.rule_metadata.provenance?.retrieved_at
              ? new Date(rec.rule_metadata.provenance.retrieved_at).toLocaleDateString('en-PK', {
                  year: 'numeric',
                  month: 'short',
                  day: 'numeric',
                })
              : 'Unavailable';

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
                    <Link
                      to={`/universities/${rec.institution_slug}`}
                      className="inline-flex h-10 items-center gap-1 rounded-lg border border-[var(--color-border)] px-3 text-xs font-semibold text-[var(--color-primary)] hover:bg-[#F7FAF8]"
                    >
                      University Profile
                    </Link>
                    <Link
                      to={`/programs/${rec.program_id}`}
                      className="inline-flex h-10 items-center gap-1 rounded-lg border border-[var(--color-border)] px-3 text-xs font-semibold text-[var(--color-primary)] hover:bg-[#F7FAF8]"
                    >
                      Program Details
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

                {/* Why Recommended & Score Breakdown */}
                <div className="grid gap-4 md:grid-cols-2">
                  <div className="space-y-1.5">
                    <h3 className="text-xs font-semibold uppercase tracking-wide text-[var(--color-primary)]">
                      Why This University Was Recommended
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
                    prospectus, confirm entry-test dates, and check merit cut-offs before applying.
                  </p>
                  <p className="italic">{rec.disclaimer}</p>
                </div>
              </Card>
            );
          })}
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
