import { useMemo } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Building2, CheckCircle2, Info, MapPin, ShieldAlert } from 'lucide-react';
import { normalizeApiError } from '@/api/errors';
import { CaveatList } from '@/components/governance/CaveatList';
import { ProvenanceNote } from '@/components/governance/ProvenanceNote';
import { Badge, type BadgeVariant } from '@/components/ui/Badge';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Card } from '@/components/ui/Card';
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/States';
import {
  useAllPublishedUniversitiesQuery,
  useProgramDetailQuery,
  useProgramEligibilityQuery,
  useUniversityDetailQuery,
} from '@/hooks/usePublicQueries';
import { formatDate } from '@/utilities/format';

function accreditationBadgeVariant(tier: string): BadgeVariant {
  if (tier === 'accredited_current' || tier === 'accredited') return 'program_accredited';
  if (tier === 'listed_non_accredited') return 'neutral';
  if (tier.includes('historical')) return 'historical';
  return 'conditional';
}

export function ProgramDetailPage() {
  const { programId = '' } = useParams<{ programId: string }>();
  const detailQuery = useProgramDetailQuery(programId);
  const eligibilityQuery = useProgramEligibilityQuery(programId);
  const universitiesQuery = useAllPublishedUniversitiesQuery();

  const matchedUni = useMemo(() => {
    const iid = detailQuery.data?.institution_id;
    if (!iid) return undefined;
    return universitiesQuery.data?.items.find((u) => u.institution_id === iid);
  }, [detailQuery.data?.institution_id, universitiesQuery.data]);

  const uniDetailQuery = useUniversityDetailQuery(matchedUni?.slug ?? '');

  const campusMap = useMemo(() => {
    const map = new Map<string, { official_name: string; city: string | null; province_territory: string; hec_recognition_status: string }>();
    for (const c of uniDetailQuery.data?.campuses ?? []) {
      map.set(c.campus_id, {
        official_name: c.official_name,
        city: c.city,
        province_territory: c.province_territory,
        hec_recognition_status: c.hec_recognition_status,
      });
    }
    return map;
  }, [uniDetailQuery.data]);

  if (detailQuery.isLoading) {
    return <LoadingState message="Loading verified program details..." />;
  }

  if (detailQuery.isError || !detailQuery.data) {
    const err = normalizeApiError(detailQuery.error);
    return (
      <div className="space-y-4">
        <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Degrees & Programs', to: '/programs' }]} />
        <ErrorState
          title={err.status === 404 ? 'Program not found' : 'Unable to load program'}
          message={err.message}
          onRetry={() => detailQuery.refetch()}
        />
        <Link to="/programs" className="inline-block text-sm font-medium text-[#14532D] hover:underline">
          Return to Programs Directory
        </Link>
      </div>
    );
  }

  const prog = detailQuery.data;

  return (
    <div className="space-y-6">
      <Breadcrumbs
        items={[
          { label: 'Home', to: '/' },
          { label: 'Degrees & Programs', to: '/programs' },
          { label: prog.official_title },
        ]}
      />

      {/* Program Header */}
      <Card className="space-y-4">
        <div className="flex flex-wrap gap-2">
          <Badge variant="neutral" label={prog.level} />
          <Badge variant="neutral" label={prog.mode.replaceAll('_', ' ')} />
          {prog.discipline_broad && <Badge variant="neutral" label={prog.discipline_broad} />}
        </div>

        <div className="space-y-1">
          <h1 className="text-3xl font-bold text-[#111827]">{prog.official_title}</h1>
          {prog.award_title && <p className="text-sm text-[#4B5563]">Award title: {prog.award_title}</p>}
        </div>

        <div className="grid gap-3 text-sm text-[#111827] sm:grid-cols-3">
          <p className="inline-flex items-center gap-1.5">
            <Building2 className="h-4 w-4 text-[#14532D]" aria-hidden="true" />
            {matchedUni ? (
              <Link to={`/universities/${matchedUni.slug}`} className="font-medium text-[#14532D] hover:underline">
                {matchedUni.canonical_name}
              </Link>
            ) : (
              <span className="text-[#4B5563]">Institution ID: {prog.institution_id}</span>
            )}
          </p>
          <p>Discipline: {prog.discipline_specific ?? prog.discipline_broad ?? 'Not stated'}</p>
          <p>
            Duration / Credits:{' '}
            {[
              prog.duration_years ? `${prog.duration_years} years` : null,
              prog.credit_hours ? `${prog.credit_hours} credit hrs` : null,
            ]
              .filter(Boolean)
              .join(' · ') || 'Not stated'}
          </p>
        </div>

        <CaveatList caveats={prog.caveats} />
        <ProvenanceNote provenance={prog.provenance} />

        <div className="flex items-start gap-2 rounded-lg border border-[#C2DAE6] bg-[#EAF2F6] px-3.5 py-2.5 text-xs text-[#1D4E66]">
          <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <span>
            This catalog entry documents an academic program record. It does not confirm that admissions
            are currently open; check the institution&apos;s Admissions tab for verified cycle dates.
          </span>
        </div>
      </Card>

      {/* Offerings & Campus Relationships */}
      <section aria-labelledby="offerings-heading" className="space-y-3">
        <h2 id="offerings-heading" className="text-xl font-bold text-[#111827]">
          Campus Offerings ({prog.offerings.length})
        </h2>
        {prog.offerings.length === 0 ? (
          <EmptyState
            title="No published campus offerings"
            description="No verified campus offering rows are published for this program."
          />
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {prog.offerings.map((off) => {
              const verifiedCampus = !off.is_campus_unresolved && off.campus_id ? campusMap.get(off.campus_id) : undefined;
              return (
                <Card key={off.offering_id} className="space-y-2.5">
                  <div className="flex flex-wrap gap-1.5">
                    {off.is_campus_unresolved || !off.campus_id ? (
                      <Badge variant="conditional" label="Campus Unresolved" />
                    ) : (
                      <Badge
                        variant={verifiedCampus?.hec_recognition_status === 'recognized' ? 'hec_recognized' : 'conditional'}
                        label={verifiedCampus ? `Campus HEC: ${verifiedCampus.hec_recognition_status}` : 'Linked Campus'}
                      />
                    )}
                    <Badge variant="neutral" label={off.mode.replaceAll('_', ' ')} />
                    {off.study_shift && <Badge variant="neutral" label={off.study_shift} />}
                  </div>

                  <h3 className="text-base font-semibold text-[#111827]">
                    {verifiedCampus?.official_name ?? off.raw_campus_name ?? 'Campus not specified'}
                  </h3>

                  {verifiedCampus && (
                    <p className="inline-flex items-center gap-1 text-xs text-[#4B5563]">
                      <MapPin className="h-3.5 w-3.5 text-[#14532D]" aria-hidden="true" />
                      {[verifiedCampus.city, verifiedCampus.province_territory].filter(Boolean).join(', ')}
                    </p>
                  )}

                  <CaveatList caveats={off.caveats} />
                  <ProvenanceNote provenance={off.provenance} />
                </Card>
              );
            })}
          </div>
        )}
      </section>

      {/* Eligibility Requirements */}
      <section aria-labelledby="eligibility-heading" className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 id="eligibility-heading" className="text-xl font-bold text-[#111827]">
            Minimum Eligibility Criteria
          </h2>
          {eligibilityQuery.data && (
            <Badge
              variant={eligibilityQuery.data.eligibility_status === 'verified' ? 'hec_recognized' : 'unverified'}
              label={`Eligibility: ${eligibilityQuery.data.eligibility_status}`}
            />
          )}
        </div>

        <div className="flex items-start gap-2 rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] px-3.5 py-2.5 text-xs text-[#8A5A00]">
          <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <span>
            Minimum eligibility rules state baseline application thresholds only and do not guarantee
            admission or reflect competitive merit cutoffs.
          </span>
        </div>

        {eligibilityQuery.isLoading ? (
          <LoadingState message="Loading eligibility rules..." />
        ) : eligibilityQuery.isError ? (
          <ErrorState
            message={normalizeApiError(eligibilityQuery.error).message}
            onRetry={() => eligibilityQuery.refetch()}
          />
        ) : !eligibilityQuery.data || eligibilityQuery.data.rules.length === 0 ? (
          <div className="space-y-3">
            {eligibilityQuery.data && <CaveatList caveats={eligibilityQuery.data.caveats} />}
            <EmptyState
              title="No verified eligibility rules published"
              description="Consult the official university prospectus or admissions portal for current criteria."
            />
          </div>
        ) : (
          <div className="space-y-3">
            <CaveatList caveats={eligibilityQuery.data.caveats} />
            {eligibilityQuery.data.rules.map((rule) => (
              <Card key={rule.rule_id} className="space-y-2.5">
                <div className="flex flex-wrap gap-1.5">
                  <Badge variant="neutral" label={`Scope: ${rule.scope_type.replaceAll('_', ' ')}`} />
                  {rule.academic_session && <Badge variant="neutral" label={rule.academic_session} />}
                </div>

                {rule.applicant_qualification && (
                  <h3 className="text-base font-semibold text-[#111827]">
                    Qualification: {rule.applicant_qualification}
                  </h3>
                )}

                <div className="grid gap-2 text-xs text-[#111827] sm:grid-cols-3">
                  <p>Minimum marks: {rule.minimum_marks_percent !== null ? `${rule.minimum_marks_percent}%` : 'Not stated'}</p>
                  <p>Minimum grade: {rule.minimum_grade ?? 'Not stated'}</p>
                  <p>
                    Entry test: {rule.entry_test_name ?? 'Not stated'}
                    {rule.entry_test_minimum !== null ? ` (Min: ${rule.entry_test_minimum})` : ''}
                    {rule.entry_test_weight_percent !== null ? ` · Weight: ${rule.entry_test_weight_percent}%` : ''}
                  </p>
                </div>

                {rule.official_wording && (
                  <p className="rounded-lg bg-[#F8FAF9] p-3 text-xs leading-relaxed text-[#111827]">
                    {rule.official_wording}
                  </p>
                )}

                {rule.structured_criteria && Object.keys(rule.structured_criteria).length > 0 && (
                  <div className="rounded-lg border border-[#E5E7EB] bg-white p-3">
                    <p className="mb-1.5 text-xs font-semibold text-[#111827]">Structured Criteria</p>
                    <dl className="grid gap-1.5 text-xs sm:grid-cols-2">
                      {Object.entries(rule.structured_criteria).map(([key, val]) => (
                        <div key={key} className="flex gap-1.5">
                          <dt className="font-medium text-[#4B5563]">{key.replaceAll('_', ' ')}:</dt>
                          <dd className="text-[#111827]">
                            {Array.isArray(val) ? val.join(', ') : typeof val === 'object' && val !== null ? JSON.stringify(val) : String(val)}
                          </dd>
                        </div>
                      ))}
                    </dl>
                  </div>
                )}

                <ProvenanceNote provenance={rule.provenance} />
              </Card>
            ))}
          </div>
        )}
      </section>

      {/* Professional Accreditation */}
      <section aria-labelledby="accreditation-heading" className="space-y-3">
        <h2 id="accreditation-heading" className="text-xl font-bold text-[#111827]">
          Professional Accreditation ({prog.accreditations.length})
        </h2>

        <div className="flex items-start gap-2 rounded-lg border border-[#C2DAE6] bg-[#EAF2F6] px-3.5 py-2.5 text-xs text-[#1D4E66]">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <span>
            Professional council accreditation is independent of institution-level charter recognition
            and campus-level HEC recognition. Undated records should not be assumed currently valid.
          </span>
        </div>

        {prog.accreditations.length === 0 ? (
          <EmptyState
            title="No published accreditation records"
            description="Missing evidence does not imply non-recognition; verify directly with the statutory council."
          />
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {prog.accreditations.map((acc) => (
              <Card key={acc.accreditation_id} className="space-y-2.5">
                <div className="flex flex-wrap gap-1.5">
                  <Badge variant={accreditationBadgeVariant(acc.publication_accreditation_tier)} label={acc.authority_acronym} />
                  <Badge variant="neutral" label={acc.status_normalized.replaceAll('_', ' ')} />
                </div>
                <h3 className="text-base font-semibold text-[#111827]">
                  {acc.program_title ?? 'Institution / Program Accreditation'}
                </h3>
                <p className="text-xs text-[#4B5563]">
                  Validity: {acc.valid_from_date ? formatDate(acc.valid_from_date) : 'Unstated'} —{' '}
                  {acc.valid_to_date ? formatDate(acc.valid_to_date) : 'Unstated'} ({acc.validity_precision})
                </p>
                <CaveatList caveats={acc.caveats} />
                <ProvenanceNote provenance={acc.provenance} />
              </Card>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
