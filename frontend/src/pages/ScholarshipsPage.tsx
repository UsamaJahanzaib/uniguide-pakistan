import { useEffect, useMemo, useState, type FormEvent } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Award, Building2, Info } from 'lucide-react';
import { normalizeApiError } from '@/api/errors';
import { CaveatList } from '@/components/governance/CaveatList';
import { ProvenanceNote } from '@/components/governance/ProvenanceNote';
import { Badge, type BadgeVariant } from '@/components/ui/Badge';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { Pagination } from '@/components/ui/Pagination';
import { Select } from '@/components/ui/Select';
import { EmptyState, ErrorState, Skeleton } from '@/components/ui/States';
import { ENV } from '@/constants/env';
import { useAllPublishedUniversitiesQuery, useScholarshipsQuery } from '@/hooks/usePublicQueries';
import { scholarshipSearchSchema, type ScholarshipSearchParams } from '@/schemas/search';

function scholarshipBadge(status: 'ongoing' | 'closed_or_one_time' | 'unknown'): {
  variant: BadgeVariant;
  label: string;
} {
  if (status === 'ongoing') return { variant: 'hec_recognized', label: 'Ongoing' };
  if (status === 'closed_or_one_time') return { variant: 'historical', label: 'Closed / One-Time' };
  return { variant: 'unverified', label: 'Availability Unknown' };
}

function parseScholarshipParams(searchParams: URLSearchParams): {
  params: ScholarshipSearchParams;
  hasInvalidParams: boolean;
} {
  const rawPage = Number.parseInt(searchParams.get('page') ?? '1', 10);
  const candidate = {
    institution_id: searchParams.get('institution_id') || undefined,
    scholarship_type: searchParams.get('scholarship_type') || undefined,
    page: Number.isFinite(rawPage) && rawPage > 0 ? rawPage : 1,
    page_size: 12,
  };

  const parsed = scholarshipSearchSchema.safeParse(candidate);
  if (parsed.success) {
    return { params: parsed.data, hasInvalidParams: false };
  }
  return {
    params: { page: 1, page_size: 12 },
    hasInvalidParams: true,
  };
}

export function ScholarshipsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { params, hasInvalidParams } = useMemo(() => parseScholarshipParams(searchParams), [searchParams]);
  const [draftType, setDraftType] = useState(params.scholarship_type ?? '');

  useEffect(() => {
    setDraftType(params.scholarship_type ?? '');
  }, [params.scholarship_type]);

  const scholarshipsQuery = useScholarshipsQuery(params);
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

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    updateFilters({ scholarship_type: draftType.trim() || undefined });
  }

  function resetAllFilters() {
    setDraftType('');
    setSearchParams(new URLSearchParams());
  }

  const { data, isLoading, isError, error, refetch } = scholarshipsQuery;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Scholarships' }]} />

      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-[#111827]">Scholarships & Financial Aid</h1>
        <p className="max-w-3xl text-sm text-[#4B5563]">
          Explore published institutional scholarship records using backend-supported filters (university
          and exact scholarship type).
        </p>
      </div>

      <div className="flex items-start gap-2 rounded-lg border border-[#C2DAE6] bg-[#EAF2F6] px-4 py-3 text-xs text-[#1D4E66]">
        <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
        <span>
          Application deadlines, numeric award amounts, structured eligibility criteria, and program-level
          applicability are not exposed by the current scholarships API. Always verify current intake
          deadlines on the official university portal.
        </span>
      </div>

      <Card>
        <form onSubmit={handleSubmit} className="grid gap-4 md:grid-cols-12">
          <div className="md:col-span-5">
            <Select
              label="University"
              id="sch-filter-university"
              value={params.institution_id ?? ''}
              onChange={(e) => updateFilters({ institution_id: e.target.value })}
              options={universityOptions}
            />
          </div>
          <div className="md:col-span-5">
            <Input
              label="Scholarship Type (exact backend value)"
              id="sch-filter-type"
              value={draftType}
              onChange={(e) => setDraftType(e.target.value)}
              placeholder="e.g., merit_and_need, need_based, merit"
            />
          </div>
          <div className="md:col-span-2 flex items-end gap-2">
            <Button type="submit" variant="secondary" className="w-full">
              Apply
            </Button>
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
        <div className="grid gap-4 md:grid-cols-2" aria-label="Loading scholarships">
          {Array.from({ length: 4 }).map((_, idx) => (
            <Card key={idx} className="space-y-3">
              <Skeleton className="h-5 w-2/3" />
              <Skeleton className="h-4 w-1/2" />
              <Skeleton className="h-16 w-full" />
            </Card>
          ))}
        </div>
      ) : isError ? (
        <ErrorState
          title="Unable to load scholarships"
          message={normalizeApiError(error).message}
          onRetry={() => refetch()}
        />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No published scholarships match your filters"
          description="Only published institutional scholarship records appear here. Try clearing active filters."
          action={
            <Button variant="outline" onClick={resetAllFilters}>
              Reset all filters
            </Button>
          }
        />
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <p className="tabular-nums text-sm text-[#4B5563]">
              Showing <span className="font-semibold text-[#111827]">{data.items.length}</span> of{' '}
              <span className="font-semibold text-[#111827]">{data.total}</span>{' '}
              {ENV.ENABLE_PREVIEW_MODE ? 'scholarships (preview)' : 'published scholarships'}
            </p>
            {(params.institution_id || params.scholarship_type) && (
              <Button variant="ghost" size="sm" onClick={resetAllFilters}>
                Clear filters
              </Button>
            )}
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            {data.items.map((sch) => {
              const uni = universityMap.get(sch.institution_id);
              const badge = scholarshipBadge(sch.availability_status);
              return (
                <Card key={sch.scholarship_id} className="flex flex-col justify-between gap-4">
                  <div className="space-y-3">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <Badge variant={badge.variant} label={badge.label} />
                      <Badge variant="neutral" label={sch.scholarship_type.replaceAll('_', ' ')} />
                    </div>

                    <div>
                      <h2 className="flex items-center gap-2 text-base font-semibold text-[#111827]">
                        <Award className="h-4 w-4 shrink-0 text-[#14532D]" aria-hidden="true" />
                        <span>{sch.name}</span>
                      </h2>
                      {uni && (
                        <p className="mt-1 flex items-center gap-1.5 text-sm font-medium text-[#14532D]">
                          <Building2 className="h-4 w-4 shrink-0" aria-hidden="true" />
                          <Link to={`/universities/${uni.slug}`} className="hover:underline">
                            {uni.canonical_name}
                          </Link>
                        </p>
                      )}
                    </div>

                    {sch.coverage_description ? (
                      <p className="text-sm text-[#111827]">{sch.coverage_description}</p>
                    ) : (
                      <p className="text-xs text-[#4B5563]">Coverage details not stated in published record.</p>
                    )}

                    {sch.description && <p className="text-xs leading-relaxed text-[#4B5563]">{sch.description}</p>}

                    <p className="text-xs text-[#4B5563]">
                      Applicability: Institution-level record (program-level applicability not modeled).
                    </p>

                    <CaveatList caveats={sch.caveats} />
                    <ProvenanceNote provenance={sch.provenance} />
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
    </div>
  );
}
