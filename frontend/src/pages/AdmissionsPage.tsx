import { useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Building2, CalendarClock, Eye, Info } from 'lucide-react';
import { normalizeApiError } from '@/api/errors';
import { CaveatList } from '@/components/governance/CaveatList';
import { ProvenanceNote } from '@/components/governance/ProvenanceNote';
import { Badge, type BadgeVariant } from '@/components/ui/Badge';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Modal } from '@/components/ui/Modal';
import { Pagination } from '@/components/ui/Pagination';
import { Select } from '@/components/ui/Select';
import { EmptyState, ErrorState, Skeleton } from '@/components/ui/States';
import { useAdmissionsQuery, useAllPublishedUniversitiesQuery } from '@/hooks/usePublicQueries';
import { admissionSearchSchema, type AdmissionSearchParams } from '@/schemas/search';
import type { PublicAdmissionOut } from '@/types/api';
import { formatDate } from '@/utilities/format';

const SCOPE_OPTIONS = [
  { value: 'current', label: 'Currently Open (published_current_admissions)' },
  { value: 'historical', label: 'Historical / Upcoming / Stale (published_historical_admissions)' },
  { value: 'all', label: 'All Published Cycles' },
];

function admissionStateBadge(state: string): { variant: BadgeVariant; label: string } {
  switch (state) {
    case 'currently_open':
      return { variant: 'hec_recognized', label: 'Currently Open' };
    case 'upcoming':
      return { variant: 'program_accredited', label: 'Upcoming' };
    case 'closed':
      return { variant: 'historical', label: 'Closed' };
    case 'stale_open_claim':
      return { variant: 'conditional', label: 'Stale Open Claim' };
    case 'unknown_undated':
      return { variant: 'unverified', label: 'Unknown / Undated' };
    case 'not_announced_or_stale':
      return { variant: 'historical', label: 'Not Announced / Stale' };
    default:
      return { variant: 'neutral', label: state.replaceAll('_', ' ') };
  }
}

function parseAdmissionParams(searchParams: URLSearchParams): {
  params: AdmissionSearchParams;
  hasInvalidParams: boolean;
} {
  const rawPage = Number.parseInt(searchParams.get('page') ?? '1', 10);
  const candidate = {
    scope: searchParams.get('scope') || 'current',
    institution_id: searchParams.get('institution_id') || undefined,
    page: Number.isFinite(rawPage) && rawPage > 0 ? rawPage : 1,
    page_size: 12,
  };

  const parsed = admissionSearchSchema.safeParse(candidate);
  if (parsed.success) {
    return { params: parsed.data, hasInvalidParams: false };
  }
  return {
    params: { scope: 'current', page: 1, page_size: 12 },
    hasInvalidParams: true,
  };
}

export function AdmissionsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { params, hasInvalidParams } = useMemo(() => parseAdmissionParams(searchParams), [searchParams]);
  const [selectedAdmission, setSelectedAdmission] = useState<PublicAdmissionOut | null>(null);

  const admissionsQuery = useAdmissionsQuery(params);
  const universitiesQuery = useAllPublishedUniversitiesQuery();

  const universityMap = useMemo(() => {
    const map = new Map<string, { canonical_name: string; slug: string }>();
    for (const u of universitiesQuery.data?.items ?? []) {
      map.set(u.institution_id, { canonical_name: u.canonical_name, slug: u.slug });
    }
    return map;
  }, [universitiesQuery.data]);

  const universityOptions = useMemo(() => {
    const base = [{ value: '', label: 'All published universities' }];
    for (const u of universitiesQuery.data?.items ?? []) {
      base.push({ value: u.institution_id, label: u.canonical_name });
    }
    return base;
  }, [universitiesQuery.data]);

  function updateFilters(patch: Record<string, string | number | undefined>) {
    const next = new URLSearchParams(searchParams);
    for (const [key, val] of Object.entries(patch)) {
      if (val === undefined || val === '') {
        next.delete(key);
      } else {
        next.set(key, String(val));
      }
    }
    if (!('page' in patch)) {
      next.delete('page');
    }
    setSearchParams(next);
  }

  function resetAllFilters() {
    setSearchParams(new URLSearchParams());
  }

  const { data, isLoading, isError, error, refetch } = admissionsQuery;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Admissions' }]} />

      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-[#111827]">Admissions & Deadlines</h1>
        <p className="max-w-3xl text-sm text-[#4B5563]">
          Filter by university or intake to find application dates.
          Only cycles verified as open with valid non-expired deadlines appear under Currently Open.
        </p>
      </div>

      <Link to="/merits" className="block rounded-xl bg-emerald-900 p-4 font-semibold text-white">Check published merits for Punjab University and University of Karachi →</Link>
      <div className="flex items-start gap-2 rounded-lg border border-[#C2DAE6] bg-[#EAF2F6] px-4 py-3 text-xs text-[#1D4E66]">
        <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
        <span>
          The current public API exposes application open dates, application deadlines, and entry test dates.
          Merit-list announcement dates and fee-submission deadlines are not published as separate fields and
          are never inferred from application deadlines.
        </span>
      </div>

      {/* Filter Bar */}
      <Card>
        <div className="grid gap-4 md:grid-cols-12">
          <div className="md:col-span-5">
            <Select
              label="Admission Scope"
              id="adm-filter-scope"
              value={params.scope}
              onChange={(e) => updateFilters({ scope: e.target.value })}
              options={SCOPE_OPTIONS}
            />
          </div>
          <div className="md:col-span-5">
            <Select
              label="University"
              id="adm-filter-university"
              value={params.institution_id ?? ''}
              onChange={(e) => updateFilters({ institution_id: e.target.value })}
              options={universityOptions}
            />
          </div>
          <div className="md:col-span-2 flex items-end">
            <Button variant="outline" onClick={resetAllFilters} className="w-full">
              Reset Filters
            </Button>
          </div>
        </div>
      </Card>

      {hasInvalidParams && (
        <div
          role="status"
          className="rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] px-4 py-2.5 text-xs text-[#8A5A00]"
        >
          Some URL filter parameters were invalid and were reset to default values.
        </div>
      )}

      {isLoading ? (
        <div className="grid gap-4 md:grid-cols-2" aria-label="Loading admissions">
          {Array.from({ length: 4 }).map((_, idx) => (
            <Card key={idx} className="space-y-3">
              <Skeleton className="h-5 w-2/3" />
              <Skeleton className="h-4 w-1/2" />
              <Skeleton className="h-14 w-full" />
            </Card>
          ))}
        </div>
      ) : isError ? (
        <ErrorState
          title="Unable to load admissions"
          message={normalizeApiError(error).message}
          onRetry={() => refetch()}
        />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No published admission cycles match your filters"
          description="Try switching Scope to 'All Published Cycles' or clearing the selected university filter."
          action={
            <Button variant="outline" onClick={resetAllFilters}>
              Reset all filters
            </Button>
          }
        />
      ) : (
        <div className="space-y-4">
          <p className="text-sm text-[#4B5563]">
            Showing <span className="font-semibold text-[#111827]">{data.items.length}</span> of{' '}
            <span className="font-semibold text-[#111827]">{data.total}</span> published admission cycles
          </p>

          <div className="grid gap-4 md:grid-cols-2">
            {data.items.map((adm) => {
              const uni = universityMap.get(adm.institution_id);
              const stateBadge = admissionStateBadge(adm.effective_admission_state);
              return (
                <Card key={adm.cycle_id} className="flex flex-col justify-between gap-4">
                  <div className="space-y-3">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <Badge variant={stateBadge.variant} label={stateBadge.label} />
                      <Badge
                        variant={adm.is_current ? 'hec_recognized' : 'historical'}
                        label={adm.is_current ? 'Current Cycle' : 'Historical View'}
                      />
                      {adm.academic_session && <Badge variant="neutral" label={adm.academic_session} />}
                    </div>

                    <div>
                      <h2 className="text-lg font-semibold text-[#111827]">{adm.cycle_name}</h2>
                      {uni && (
                        <p className="mt-1 inline-flex items-center gap-1.5 text-sm font-medium text-[#14532D]">
                          <Building2 className="h-4 w-4" aria-hidden="true" />
                          <Link to={`/universities/${uni.slug}`} className="hover:underline">
                            {uni.canonical_name}
                          </Link>
                        </p>
                      )}
                    </div>

                    <div className="grid gap-2 rounded-lg border border-[#E5E7EB] bg-[#F8FAF9] p-3 text-xs text-[#111827] sm:grid-cols-3">
                      <div>
                        <span className="block text-[#4B5563]">Application Open</span>
                        <span className="font-medium">{formatDate(adm.application_open_date)}</span>
                      </div>
                      <div>
                        <span className="block text-[#4B5563]">Application Deadline</span>
                        <span className="font-medium">{formatDate(adm.application_deadline_date)}</span>
                      </div>
                      <div>
                        <span className="block text-[#4B5563]">Entry Test Date</span>
                        <span className="font-medium">{formatDate(adm.test_date)}</span>
                      </div>
                    </div>

                    <p className="text-xs text-[#4B5563]">
                      Source status: <span className="font-medium text-[#111827]">{adm.source_admission_status}</span>
                      {' · '}
                      Scope: {adm.offering_id ? 'Offering-linked' : 'Institution-wide / offering unlinked'}
                    </p>

                    <CaveatList caveats={adm.caveats} />
                    <ProvenanceNote provenance={adm.provenance} />
                  </div>

                  <div className="flex items-center justify-between border-t border-[#E5E7EB] pt-3">
                    <Button variant="outline" size="sm" onClick={() => setSelectedAdmission(adm)}>
                      <Eye className="h-3.5 w-3.5" aria-hidden="true" />
                      View Admission Details
                    </Button>
                    {uni && (
                      <Link
                        to={`/programs?institution_id=${adm.institution_id}`}
                        className="inline-flex items-center gap-1 text-xs font-semibold text-[#14532D] hover:underline"
                      >
                        <CalendarClock className="h-3.5 w-3.5" aria-hidden="true" />
                        Browse University Programs
                      </Link>
                    )}
                  </div>
                </Card>
              );
            })}
          </div>

          <Pagination
            page={data.page}
            totalPages={data.total_pages}
            onPageChange={(nextPage) => updateFilters({ page: nextPage })}
          />
        </div>
      )}

      {/* Admission Details Modal */}
      <Modal
        open={Boolean(selectedAdmission)}
        title={selectedAdmission?.cycle_name ?? 'Admission Cycle Details'}
        onClose={() => setSelectedAdmission(null)}
      >
        {selectedAdmission && (
          <div className="space-y-4 text-sm">
            <div className="flex flex-wrap gap-1.5">
              <Badge
                variant={admissionStateBadge(selectedAdmission.effective_admission_state).variant}
                label={admissionStateBadge(selectedAdmission.effective_admission_state).label}
              />
              {selectedAdmission.academic_session && (
                <Badge variant="neutral" label={selectedAdmission.academic_session} />
              )}
            </div>

            <dl className="grid gap-2 rounded-lg border border-[#E5E7EB] bg-[#F8FAF9] p-3 text-xs">
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Institution:</dt>
                <dd className="font-medium text-[#111827]">
                  {universityMap.get(selectedAdmission.institution_id)?.canonical_name ??
                    selectedAdmission.institution_id}
                </dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Offering ID:</dt>
                <dd className="font-medium text-[#111827]">
                  {selectedAdmission.offering_id ?? 'Not linked to a specific offering'}
                </dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Application Open Date:</dt>
                <dd className="font-medium text-[#111827]">{formatDate(selectedAdmission.application_open_date)}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Application Deadline:</dt>
                <dd className="font-medium text-[#111827]">
                  {formatDate(selectedAdmission.application_deadline_date)}
                </dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Entry Test Date:</dt>
                <dd className="font-medium text-[#111827]">{formatDate(selectedAdmission.test_date)}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Merit-List Announcement Dates:</dt>
                <dd className="text-[#4B5563]">Not exposed by current API schema</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Fee-Submission Deadlines:</dt>
                <dd className="text-[#4B5563]">Not exposed by current API schema</dd>
              </div>
            </dl>

            <CaveatList caveats={selectedAdmission.caveats} />
            <ProvenanceNote provenance={selectedAdmission.provenance} />
          </div>
        )}
      </Modal>
    </div>
  );
}
