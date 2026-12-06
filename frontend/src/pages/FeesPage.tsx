import { useEffect, useMemo, useState, type FormEvent } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Building2, Eye, Info } from 'lucide-react';
import { normalizeApiError } from '@/api/errors';
import { CaveatList } from '@/components/governance/CaveatList';
import { ProvenanceNote } from '@/components/governance/ProvenanceNote';
import { Badge, type BadgeVariant } from '@/components/ui/Badge';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { Modal } from '@/components/ui/Modal';
import { Pagination } from '@/components/ui/Pagination';
import { Select } from '@/components/ui/Select';
import { EmptyState, ErrorState, Skeleton } from '@/components/ui/States';
import { useAllPublishedUniversitiesQuery, useFeesQuery } from '@/hooks/usePublicQueries';
import { feeSearchSchema, type FeeSearchParams } from '@/schemas/search';
import type { PublicFeeScheduleOut } from '@/types/api';
import { formatCurrency } from '@/utilities/format';

const SCOPE_OPTIONS = [
  { value: 'current', label: 'Current Session (published_current_fee_schedules)' },
  { value: 'historical', label: 'Historical / Undated (published_historical_fee_schedules)' },
  { value: 'all', label: 'All Published Fee Schedules' },
];

const CURRENCY_OPTIONS = [
  { value: '', label: 'All currencies' },
  { value: 'PKR', label: 'PKR' },
  { value: 'USD', label: 'USD' },
];

function feeFreshnessBadge(fee: PublicFeeScheduleOut): { variant: BadgeVariant; label: string } {
  if (fee.is_current) {
    return { variant: 'hec_recognized', label: 'Current Session' };
  }
  if (fee.fee_freshness_label === 'undated_uncertain') {
    return { variant: 'unverified', label: 'Undated / Uncertain' };
  }
  return { variant: 'historical', label: fee.fee_freshness_label.replaceAll('_', ' ') };
}

function parseFeeParams(searchParams: URLSearchParams): {
  params: FeeSearchParams;
  hasInvalidParams: boolean;
} {
  const rawPage = Number.parseInt(searchParams.get('page') ?? '1', 10);
  const candidate = {
    scope: searchParams.get('scope') || 'current',
    institution_id: searchParams.get('institution_id') || undefined,
    offering_id: searchParams.get('offering_id') || undefined,
    currency: searchParams.get('currency') || undefined,
    page: Number.isFinite(rawPage) && rawPage > 0 ? rawPage : 1,
    page_size: 12,
  };

  const parsed = feeSearchSchema.safeParse(candidate);
  if (parsed.success) {
    return { params: parsed.data, hasInvalidParams: false };
  }
  return {
    params: { scope: 'current', page: 1, page_size: 12 },
    hasInvalidParams: true,
  };
}

export function FeesPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { params, hasInvalidParams } = useMemo(() => parseFeeParams(searchParams), [searchParams]);
  const [draftOfferingId, setDraftOfferingId] = useState(params.offering_id ?? '');
  const [selectedFee, setSelectedFee] = useState<PublicFeeScheduleOut | null>(null);

  useEffect(() => {
    setDraftOfferingId(params.offering_id ?? '');
  }, [params.offering_id]);

  const feesQuery = useFeesQuery(params);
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

  function handleOfferingSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    updateFilters({ offering_id: draftOfferingId.trim() || undefined });
  }

  function resetAllFilters() {
    setDraftOfferingId('');
    setSearchParams(new URLSearchParams());
  }

  const { data, isLoading, isError, error, refetch } = feesQuery;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Tuition & Fees' }]} />

      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-[#111827]">Tuition & Fee Schedules</h1>
        <p className="max-w-3xl text-sm text-[#4B5563]">
          Inspect verified institutional and offering-level fee components using backend-supported filters
          (scope, university, offering ID, and currency).
        </p>
      </div>

      <div className="flex items-start gap-2 rounded-lg border border-[#C2DAE6] bg-[#EAF2F6] px-4 py-3 text-xs text-[#1D4E66]">
        <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
        <span>
          Individual fee components are displayed as published. Total fee sums are not calculated because
          the current schema does not distinguish one-time charges from recurring semester or annual fees.
        </span>
      </div>

      <Card>
        <form onSubmit={handleOfferingSubmit} className="space-y-4">
          <div className="grid gap-3 md:grid-cols-12">
            <div className="md:col-span-4">
              <Select
                label="Fee Scope"
                id="fee-filter-scope"
                value={params.scope}
                onChange={(e) => updateFilters({ scope: e.target.value })}
                options={SCOPE_OPTIONS}
              />
            </div>
            <div className="md:col-span-4">
              <Select
                label="University"
                id="fee-filter-university"
                value={params.institution_id ?? ''}
                onChange={(e) => updateFilters({ institution_id: e.target.value })}
                options={universityOptions}
              />
            </div>
            <div className="md:col-span-2">
              <Select
                label="Currency"
                id="fee-filter-currency"
                value={params.currency ?? ''}
                onChange={(e) => updateFilters({ currency: e.target.value })}
                options={CURRENCY_OPTIONS}
              />
            </div>
            <div className="md:col-span-2 flex items-end">
              <Button type="button" variant="outline" onClick={resetAllFilters} className="w-full">
                Reset Filters
              </Button>
            </div>
          </div>

          <div className="grid gap-3 md:grid-cols-12">
            <div className="md:col-span-10">
              <Input
                label="Program Offering ID (optional UUID)"
                id="fee-filter-offering"
                value={draftOfferingId}
                onChange={(e) => setDraftOfferingId(e.target.value)}
                placeholder="Exact offering UUID from a program detail record"
              />
            </div>
            <div className="md:col-span-2 flex items-end">
              <Button type="submit" variant="secondary" className="w-full">
                Apply Offering
              </Button>
            </div>
          </div>
        </form>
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
        <div className="grid gap-4 md:grid-cols-2" aria-label="Loading fee schedules">
          {Array.from({ length: 4 }).map((_, idx) => (
            <Card key={idx} className="space-y-3">
              <Skeleton className="h-5 w-2/3" />
              <Skeleton className="h-4 w-1/2" />
              <Skeleton className="h-20 w-full" />
            </Card>
          ))}
        </div>
      ) : isError ? (
        <ErrorState
          title="Unable to load fee schedules"
          message={normalizeApiError(error).message}
          onRetry={() => refetch()}
        />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No published fee schedules match your filters"
          description="Try switching Fee Scope to 'All Published Fee Schedules' or clearing active filters."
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
            <span className="font-semibold text-[#111827]">{data.total}</span> published fee schedules
          </p>

          <div className="grid gap-4 md:grid-cols-2">
            {data.items.map((fee) => {
              const uni = universityMap.get(fee.institution_id);
              const badge = feeFreshnessBadge(fee);
              return (
                <Card key={fee.schedule_id} className="flex flex-col justify-between gap-4">
                  <div className="space-y-3">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <Badge variant={badge.variant} label={badge.label} />
                      <Badge variant="neutral" label={fee.currency} />
                      <Badge variant="neutral" label={fee.billing_basis.replaceAll('_', ' ')} />
                    </div>

                    <div>
                      <h2 className="text-lg font-semibold text-[#111827]">
                        {fee.academic_session ?? 'Academic Session Unstated'}
                      </h2>
                      {uni && (
                        <p className="mt-1 inline-flex items-center gap-1.5 text-sm font-medium text-[#14532D]">
                          <Building2 className="h-4 w-4" aria-hidden="true" />
                          <Link to={`/universities/${uni.slug}`} className="hover:underline">
                            {uni.canonical_name}
                          </Link>
                        </p>
                      )}
                      <p className="mt-1 text-xs text-[#4B5563]">
                        {fee.applicant_category ? `Category: ${fee.applicant_category} · ` : ''}
                        Scope: {fee.offering_id ? 'Program offering-specific' : 'Institution-wide / offering unlinked'}
                      </p>
                    </div>

                    {fee.components.length === 0 ? (
                      <p className="rounded-lg border border-[#E5E7EB] bg-[#F8FAF9] px-3 py-2 text-xs text-[#4B5563]">
                        No itemized fee components published for this schedule.
                      </p>
                    ) : (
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
                  </div>

                  <div className="border-t border-[#E5E7EB] pt-3">
                    <Button variant="outline" size="sm" onClick={() => setSelectedFee(fee)}>
                      <Eye className="h-3.5 w-3.5" aria-hidden="true" />
                      View Schedule Details
                    </Button>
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

      <Modal
        open={Boolean(selectedFee)}
        title={selectedFee?.academic_session ?? 'Fee Schedule Details'}
        onClose={() => setSelectedFee(null)}
      >
        {selectedFee && (
          <div className="space-y-4 text-sm">
            <div className="flex flex-wrap gap-1.5">
              <Badge variant={feeFreshnessBadge(selectedFee).variant} label={feeFreshnessBadge(selectedFee).label} />
              <Badge variant="neutral" label={selectedFee.currency} />
            </div>

            <dl className="grid gap-2 rounded-lg border border-[#E5E7EB] bg-[#F8FAF9] p-3 text-xs">
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Institution:</dt>
                <dd className="font-medium text-[#111827]">
                  {universityMap.get(selectedFee.institution_id)?.canonical_name ?? selectedFee.institution_id}
                </dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Offering ID:</dt>
                <dd className="font-medium text-[#111827]">
                  {selectedFee.offering_id ?? 'Institution-wide / not linked'}
                </dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Session Years:</dt>
                <dd className="font-medium text-[#111827]">
                  {selectedFee.session_start_year && selectedFee.session_end_year
                    ? `${selectedFee.session_start_year}–${selectedFee.session_end_year}`
                    : 'Not stated'}
                </dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Billing Basis:</dt>
                <dd className="font-medium text-[#111827]">{selectedFee.billing_basis.replaceAll('_', ' ')}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-[#4B5563]">Total Fee Calculation:</dt>
                <dd className="text-[#4B5563]">Not computed (component recurrence not modeled)</dd>
              </div>
            </dl>

            <CaveatList caveats={selectedFee.caveats} />
            <ProvenanceNote provenance={selectedFee.provenance} />
          </div>
        )}
      </Modal>
    </div>
  );
}
