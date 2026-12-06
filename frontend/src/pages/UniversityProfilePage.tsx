import { Link, useParams } from 'react-router-dom';
import { Check, ExternalLink, GitCompare, Globe, Landmark, MapPin, ShieldAlert } from 'lucide-react';
import { normalizeApiError } from '@/api/errors';
import { CaveatList } from '@/components/governance/CaveatList';
import { ProvenanceNote } from '@/components/governance/ProvenanceNote';
import { Badge, type BadgeVariant } from '@/components/ui/Badge';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/States';
import { Tabs, type TabItem } from '@/components/ui/Tabs';
import { formatProvinceTerritory } from '@/utilities/format';
import { useCompareSelection } from '@/hooks/useCompareSelection';
import {
  useInstitutionAccreditationsQuery,
  useInstitutionAdmissionsQuery,
  useInstitutionFeesQuery,
  useInstitutionScholarshipsQuery,
  useProgramsQuery,
  useUniversityDetailQuery,
} from '@/hooks/usePublicQueries';
import { formatCurrency, formatDate } from '@/utilities/format';

function accreditationBadgeVariant(tier: string): BadgeVariant {
  if (tier === 'accredited_current' || tier === 'accredited') return 'program_accredited';
  if (tier === 'listed_non_accredited') return 'neutral';
  if (tier.includes('historical')) return 'historical';
  return 'conditional';
}

export function UniversityProfilePage() {
  const { slug = '' } = useParams<{ slug: string }>();
  const detailQuery = useUniversityDetailQuery(slug);
  const institutionId = detailQuery.data?.institution_id ?? '';

  const { isSelected, addInstitution, removeInstitution } = useCompareSelection();
  const programsQuery = useProgramsQuery({ institution_id: institutionId, page_size: 50 }, Boolean(institutionId));
  const accreditationsQuery = useInstitutionAccreditationsQuery(institutionId);
  const admissionsQuery = useInstitutionAdmissionsQuery(institutionId);
  const feesQuery = useInstitutionFeesQuery(institutionId);
  const scholarshipsQuery = useInstitutionScholarshipsQuery(institutionId);

  if (detailQuery.isLoading) {
    return <LoadingState message="Loading verified university profile..." />;
  }

  if (detailQuery.isError || !detailQuery.data) {
    const err = normalizeApiError(detailQuery.error);
    return (
      <div className="space-y-4">
        <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Universities', to: '/universities' }]} />
        <ErrorState
          title={err.status === 404 ? 'University not found' : 'Unable to load university profile'}
          message={err.message}
          onRetry={() => detailQuery.refetch()}
        />
        <Link to="/universities" className="inline-block text-sm font-medium text-[#14532D] hover:underline">
          Return to Universities Directory
        </Link>
      </div>
    );
  }

  const uni = detailQuery.data;

  const tabs: TabItem[] = [
    {
      id: 'campuses',
      label: `Campuses (${uni.campuses.length})`,
      content: uni.campuses.length === 0 ? (
        <EmptyState
          title="No published campus records"
          description="No verified campus records are currently published for this institution."
        />
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {uni.campuses.map((campus) => (
            <Card key={campus.campus_id} className="space-y-3">
              <div className="flex flex-wrap items-center gap-1.5">
                <Badge
                  variant={campus.hec_recognition_status === 'recognized' ? 'hec_recognized' : 'conditional'}
                  label={`HEC: ${campus.hec_recognition_status.replaceAll('_', ' ')}`}
                />
                {campus.is_main_campus && <Badge variant="neutral" label="Main Campus" />}
                <Badge variant="neutral" label={campus.campus_type.replaceAll('_', ' ')} />
              </div>
              <div>
                <h3 className="text-base font-semibold text-[#111827]">{campus.official_name}</h3>
                <p className="mt-1 inline-flex items-center gap-1 text-xs text-[#4B5563]">
                  <MapPin className="h-3.5 w-3.5 text-[#14532D]" aria-hidden="true" />
                  {[campus.city, formatProvinceTerritory(campus.province_territory)].filter(Boolean).join(', ')}
                </p>
              </div>
              <p className="text-xs text-[#4B5563]">
                Recognition basis: <span className="font-medium text-[#111827]">{campus.publication_campus_label.replaceAll('_', ' ')}</span>
              </p>
              <CaveatList caveats={campus.caveats} />
            </Card>
          ))}
        </div>
      ),
    },
    {
      id: 'programs',
      label: `Programs (${programsQuery.data?.total ?? 0})`,
      content: programsQuery.isLoading ? (
        <LoadingState message="Loading published programs..." />
      ) : programsQuery.isError ? (
        <ErrorState message={normalizeApiError(programsQuery.error).message} onRetry={() => programsQuery.refetch()} />
      ) : !programsQuery.data || programsQuery.data.items.length === 0 ? (
        <EmptyState
          title="No published programs"
          description="No degree program records are currently published for this institution."
        />
      ) : (
        <div className="space-y-4">
          {Object.keys(uni.program_counts_by_level).length > 0 && (
            <div className="flex flex-wrap gap-2">
              {Object.entries(uni.program_counts_by_level).map(([level, count]) => (
                <Badge key={level} variant="neutral" label={`${level}: ${count}`} />
              ))}
            </div>
          )}
          <div className="grid gap-4 md:grid-cols-2">
            {programsQuery.data.items.map((prog) => (
              <Card key={prog.program_id} className="space-y-2.5">
                <div className="flex flex-wrap gap-1.5">
                  <Badge variant="neutral" label={prog.level} />
                  <Badge variant="neutral" label={prog.mode} />
                </div>
                <h3 className="text-base font-semibold text-[#111827]">{prog.official_title}</h3>
                <p className="text-xs text-[#4B5563]">
                  {[
                    prog.discipline_broad,
                    prog.duration_years ? `${prog.duration_years} years` : null,
                    prog.credit_hours ? `${prog.credit_hours} credit hrs` : null,
                  ]
                    .filter(Boolean)
                    .join(' · ') || 'Catalog details not specified'}
                </p>
                <CaveatList caveats={prog.caveats} />
                <ProvenanceNote provenance={prog.provenance} />
              </Card>
            ))}
          </div>
        </div>
      ),
    },
    {
      id: 'accreditations',
      label: `Accreditations (${accreditationsQuery.data?.total ?? 0})`,
      content: accreditationsQuery.isLoading ? (
        <LoadingState message="Loading professional accreditations..." />
      ) : accreditationsQuery.isError ? (
        <ErrorState
          message={normalizeApiError(accreditationsQuery.error).message}
          onRetry={() => accreditationsQuery.refetch()}
        />
      ) : !accreditationsQuery.data || accreditationsQuery.data.items.length === 0 ? (
        <EmptyState
          title="No published accreditation records"
          description="Missing evidence does not imply non-recognition; verify directly with the relevant statutory council."
        />
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {accreditationsQuery.data.items.map((acc) => (
            <Card key={acc.accreditation_id} className="space-y-2.5">
              <div className="flex flex-wrap items-center gap-1.5">
                <Badge variant={accreditationBadgeVariant(acc.publication_accreditation_tier)} label={acc.authority_acronym} />
                <Badge variant="neutral" label={acc.status_normalized.replaceAll('_', ' ')} />
              </div>
              <h3 className="text-base font-semibold text-[#111827]">
                {acc.program_title ?? 'Institution / Program Listing'}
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
      ),
    },
    {
      id: 'admissions',
      label: `Admissions (${admissionsQuery.data?.total ?? 0})`,
      content: admissionsQuery.isLoading ? (
        <LoadingState message="Loading admission cycles..." />
      ) : admissionsQuery.isError ? (
        <ErrorState message={normalizeApiError(admissionsQuery.error).message} onRetry={() => admissionsQuery.refetch()} />
      ) : !admissionsQuery.data || admissionsQuery.data.items.length === 0 ? (
        <EmptyState
          title="No published admission cycles"
          description="No verified admission announcements are currently published for this university."
        />
      ) : (
        <div className="space-y-3">
          {admissionsQuery.data.items.map((adm) => (
            <Card key={adm.cycle_id} className="space-y-2.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-base font-semibold text-[#111827]">{adm.cycle_name}</h3>
                <div className="flex flex-wrap gap-1.5">
                  <Badge
                    variant={adm.is_current ? 'hec_recognized' : 'historical'}
                    label={adm.is_current ? 'Current Cycle' : 'Historical Cycle'}
                  />
                  <Badge variant="neutral" label={adm.effective_admission_state.replaceAll('_', ' ')} />
                </div>
              </div>
              <div className="grid gap-2 text-xs text-[#4B5563] sm:grid-cols-3">
                <p>Open: {formatDate(adm.application_open_date)}</p>
                <p>Deadline: {formatDate(adm.application_deadline_date)}</p>
                <p>Entry Test: {formatDate(adm.test_date)}</p>
              </div>
              <CaveatList caveats={adm.caveats} />
              <ProvenanceNote provenance={adm.provenance} />
            </Card>
          ))}
        </div>
      ),
    },
    {
      id: 'fees',
      label: `Fees (${feesQuery.data?.total ?? 0})`,
      content: feesQuery.isLoading ? (
        <LoadingState message="Loading fee schedules..." />
      ) : feesQuery.isError ? (
        <ErrorState message={normalizeApiError(feesQuery.error).message} onRetry={() => feesQuery.refetch()} />
      ) : !feesQuery.data || feesQuery.data.items.length === 0 ? (
        <EmptyState
          title="No published fee schedules"
          description="No verified fee schedules are currently published for this university."
        />
      ) : (
        <div className="space-y-4">
          {feesQuery.data.items.map((fee) => (
            <Card key={fee.schedule_id} className="space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h3 className="text-base font-semibold text-[#111827]">
                    {fee.academic_session ?? 'Academic Fee Schedule'} ({fee.billing_basis.replaceAll('_', ' ')})
                  </h3>
                  {fee.applicant_category && (
                    <p className="text-xs text-[#4B5563]">Applicant category: {fee.applicant_category}</p>
                  )}
                </div>
                <Badge
                  variant={
                    fee.is_current
                      ? 'hec_recognized'
                      : fee.fee_freshness_label === 'undated_uncertain'
                        ? 'unverified'
                        : 'historical'
                  }
                  label={fee.fee_freshness_label.replaceAll('_', ' ')}
                />
              </div>

              {fee.components.length > 0 && (
                <ul className="divide-y divide-[#E5E7EB] rounded-lg border border-[#E5E7EB]">
                  {fee.components.map((comp) => (
                    <li key={comp.component_id} className="flex items-center justify-between px-3 py-2 text-sm">
                      <span className="text-[#111827]">
                        {comp.component_type.replaceAll('_', ' ')}
                        {comp.is_refundable ? ' (Refundable)' : ''}
                      </span>
                      <span className="font-semibold text-[#111827]">
                        {formatCurrency(comp.amount, comp.currency)}
                      </span>
                    </li>
                  ))}
                </ul>
              )}

              <CaveatList caveats={fee.caveats} />
              <ProvenanceNote provenance={fee.provenance} />
            </Card>
          ))}
        </div>
      ),
    },
    {
      id: 'scholarships',
      label: `Scholarships (${scholarshipsQuery.data?.total ?? 0})`,
      content: scholarshipsQuery.isLoading ? (
        <LoadingState message="Loading scholarships..." />
      ) : scholarshipsQuery.isError ? (
        <ErrorState
          message={normalizeApiError(scholarshipsQuery.error).message}
          onRetry={() => scholarshipsQuery.refetch()}
        />
      ) : !scholarshipsQuery.data || scholarshipsQuery.data.items.length === 0 ? (
        <EmptyState
          title="No published scholarship records"
          description="No verified institutional scholarships are currently published for this university."
        />
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {scholarshipsQuery.data.items.map((sch) => (
            <Card key={sch.scholarship_id} className="space-y-2.5">
              <div className="flex flex-wrap gap-1.5">
                <Badge
                  variant={
                    sch.availability_status === 'ongoing'
                      ? 'hec_recognized'
                      : sch.availability_status === 'closed_or_one_time'
                        ? 'historical'
                        : 'unverified'
                  }
                  label={sch.availability_status.replaceAll('_', ' ')}
                />
                <Badge variant="neutral" label={sch.scholarship_type.replaceAll('_', ' ')} />
              </div>
              <h3 className="text-base font-semibold text-[#111827]">{sch.name}</h3>
              {sch.coverage_description && <p className="text-sm text-[#111827]">{sch.coverage_description}</p>}
              {sch.description && <p className="text-xs text-[#4B5563]">{sch.description}</p>}
              {sch.requires_portal_deadline_verification && (
                <p className="rounded-md border border-[#F3DCAB] bg-[#FEF6E6] px-2.5 py-1.5 text-xs text-[#8A5A00]">
                  Verify current application deadline on the official university financial aid portal.
                </p>
              )}
              <CaveatList caveats={sch.caveats} />
              <ProvenanceNote provenance={sch.provenance} />
            </Card>
          ))}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <Breadcrumbs
        items={[
          { label: 'Home', to: '/' },
          { label: 'Universities', to: '/universities' },
          { label: uni.canonical_name },
        ]}
      />

      <Card className="space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="hec_recognized" label={uni.sector} />
          <Badge variant="neutral" label={uni.institution_type.replaceAll('_', ' ')} />
          <Badge variant="neutral" label={`Status: ${uni.operational_status}`} />
          <Badge variant="neutral" label={`Verification: ${uni.verification_status.replaceAll('_', ' ')}`} />
          {uni.has_classification_caveat && <Badge variant="conditional" label="Classification caveat" />}
        </div>

        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="space-y-1">
            <h1 className="text-3xl font-bold text-[#111827]">{uni.canonical_name}</h1>
            {uni.official_name_as_published !== uni.canonical_name && (
              <p className="text-sm text-[#4B5563]">Official published name: {uni.official_name_as_published}</p>
            )}
          </div>
          <Button
            variant={isSelected(uni.institution_id) ? 'secondary' : 'outline'}
            size="sm"
            onClick={() =>
              isSelected(uni.institution_id)
                ? removeInstitution(uni.institution_id)
                : addInstitution({
                    institution_id: uni.institution_id,
                    canonical_name: uni.canonical_name,
                    slug: uni.slug,
                  })
            }
          >
            {isSelected(uni.institution_id) ? (
              <>
                <Check className="h-4 w-4" aria-hidden="true" />
                In Compare
              </>
            ) : (
              <>
                <GitCompare className="h-4 w-4" aria-hidden="true" />
                Add to Compare
              </>
            )}
          </Button>
        </div>

        <div className="grid gap-3 text-sm text-[#111827] sm:grid-cols-3">
          <p className="inline-flex items-center gap-1.5">
            <MapPin className="h-4 w-4 text-[#14532D]" aria-hidden="true" />
            <span>{[uni.city, formatProvinceTerritory(uni.province_territory)].filter(Boolean).join(', ')}</span>
          </p>
          <p className="inline-flex items-center gap-1.5">
            <Landmark className="h-4 w-4 text-[#14532D]" aria-hidden="true" />
            <span>Chartered by: {uni.chartered_by ?? 'Not stated'}</span>
          </p>
          <p className="inline-flex items-center gap-1.5">
            <Globe className="h-4 w-4 text-[#14532D]" aria-hidden="true" />
            {uni.official_website_url ? (
              <a
                href={uni.official_website_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1 font-medium text-[#14532D] hover:underline"
              >
                Official Website
                <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
              </a>
            ) : (
              <span className="text-[#4B5563]">Website not stated</span>
            )}
          </p>
        </div>

        <CaveatList caveats={uni.caveats} />
        <ProvenanceNote provenance={uni.provenance} />

        <div className="flex items-start gap-2 rounded-lg border border-[#C2DAE6] bg-[#EAF2F6] px-3.5 py-2.5 text-xs text-[#1D4E66]">
          <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <span>
            Institution-level charter status is separate from campus-level HEC recognition and
            regulator-specific program accreditation. Review each tab below for exact scope and caveats.
          </span>
        </div>
      </Card>

      <Tabs items={tabs} defaultTabId="campuses" />
    </div>
  );
}
