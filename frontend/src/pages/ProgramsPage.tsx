import { useEffect, useMemo, useState, type FormEvent } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { ArrowRight, Building2, GraduationCap, MapPin } from 'lucide-react';
import { normalizeApiError } from '@/api/errors';
import { CaveatList } from '@/components/governance/CaveatList';
import { ProvenanceNote } from '@/components/governance/ProvenanceNote';
import { Badge } from '@/components/ui/Badge';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { Pagination } from '@/components/ui/Pagination';
import { SearchField } from '@/components/ui/SearchField';
import { Select } from '@/components/ui/Select';
import { EmptyState, ErrorState, Skeleton } from '@/components/ui/States';
import { ENV } from '@/constants/env';
import { useAllPublishedUniversitiesQuery, useProgramsQuery } from '@/hooks/usePublicQueries';
import { programSearchSchema, type ProgramSearchParams } from '@/schemas/search';
import { formatProvinceTerritory } from '@/utilities/format';

function parseProgramParams(searchParams: URLSearchParams): {
  params: ProgramSearchParams;
  hasInvalidParams: boolean;
} {
  const rawPage = Number.parseInt(searchParams.get('page') ?? '1', 10);
  const candidate = {
    q: searchParams.get('q') || undefined,
    institution_id: searchParams.get('institution_id') || undefined,
    campus_id: searchParams.get('campus_id') || undefined,
    level: searchParams.get('level') || undefined,
    mode: searchParams.get('mode') || undefined,
    discipline_broad: searchParams.get('discipline_broad') || undefined,
    page: Number.isFinite(rawPage) && rawPage > 0 ? rawPage : 1,
    page_size: 12,
  };

  const parsed = programSearchSchema.safeParse(candidate);
  if (parsed.success) {
    return { params: parsed.data, hasInvalidParams: false };
  }
  return {
    params: { page: 1, page_size: 12 },
    hasInvalidParams: true,
  };
}

export function ProgramsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { params, hasInvalidParams } = useMemo(() => parseProgramParams(searchParams), [searchParams]);

  const [draftQuery, setDraftQuery] = useState(params.q ?? '');
  const [draftLevel, setDraftLevel] = useState(params.level ?? '');
  const [draftMode, setDraftMode] = useState(params.mode ?? '');
  const [draftDiscipline, setDraftDiscipline] = useState(params.discipline_broad ?? '');

  useEffect(() => {
    setDraftQuery(params.q ?? '');
    setDraftLevel(params.level ?? '');
    setDraftMode(params.mode ?? '');
    setDraftDiscipline(params.discipline_broad ?? '');
  }, [params.q, params.level, params.mode, params.discipline_broad]);

  const programsQuery = useProgramsQuery(params);
  const universitiesQuery = useAllPublishedUniversitiesQuery();

  const universityMap = useMemo(() => {
    const map = new Map<string, { canonical_name: string; slug: string; city: string | null; province_territory: string }>();
    for (const u of universitiesQuery.data?.items ?? []) {
      map.set(u.institution_id, {
        canonical_name: u.canonical_name,
        slug: u.slug,
        city: u.city,
        province_territory: u.province_territory,
      });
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
    updateFilters({
      q: draftQuery.trim() || undefined,
      level: draftLevel.trim() || undefined,
      mode: draftMode.trim() || undefined,
      discipline_broad: draftDiscipline.trim() || undefined,
    });
  }

  function resetAllFilters() {
    setDraftQuery('');
    setDraftLevel('');
    setDraftMode('');
    setDraftDiscipline('');
    setSearchParams(new URLSearchParams());
  }

  const { data, isLoading, isError, error, refetch } = programsQuery;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Degrees & Programs' }]} />

      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-[#111827]">Degrees & Programs</h1>
        <p className="max-w-3xl text-sm text-[#4B5563]">
          Search published degree programs using backend-supported filters. A catalog listing does not
          imply that admissions are currently open or that all campuses are HEC-recognized.
        </p>
      </div>

      <Card>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid gap-3 md:grid-cols-12">
            <div className="md:col-span-5">
              <label htmlFor="prog-search-q" className="mb-1.5 block text-sm font-medium text-[#111827]">
                Program title or degree name
              </label>
              <SearchField
                id="prog-search-q"
                value={draftQuery}
                onChange={(e) => setDraftQuery(e.target.value)}
                onClear={() => {
                  setDraftQuery('');
                  updateFilters({ q: undefined });
                }}
                placeholder="e.g., BS Computer Science, MBBS, Electrical..."
              />
            </div>

            <div className="md:col-span-5">
              <Select
                label="University"
                id="prog-filter-university"
                value={params.institution_id ?? ''}
                onChange={(e) => updateFilters({ institution_id: e.target.value })}
                options={universityOptions}
              />
            </div>

            <div className="md:col-span-2 flex items-end">
              <Button type="submit" variant="secondary" className="w-full">
                Apply Filters
              </Button>
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-3">
            <Input
              label="Degree level"
              id="prog-filter-level"
              value={draftLevel}
              onChange={(e) => setDraftLevel(e.target.value)}
              placeholder="Backend value (e.g., bachelor, master)"
            />
            <Input
              label="Study mode"
              id="prog-filter-mode"
              value={draftMode}
              onChange={(e) => setDraftMode(e.target.value)}
              placeholder="Backend value (e.g., on_campus)"
            />
            <Input
              label="Discipline (broad)"
              id="prog-filter-discipline"
              value={draftDiscipline}
              onChange={(e) => setDraftDiscipline(e.target.value)}
              placeholder="Exact discipline from API"
            />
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
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3" aria-label="Loading programs">
          {Array.from({ length: 6 }).map((_, idx) => (
            <Card key={idx} className="space-y-3">
              <Skeleton className="h-5 w-3/4" />
              <Skeleton className="h-4 w-1/2" />
              <Skeleton className="h-12 w-full" />
            </Card>
          ))}
        </div>
      ) : isError ? (
        <ErrorState
          title="Unable to load programs"
          message={normalizeApiError(error).message}
          onRetry={() => refetch()}
        />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No published programs match your filters"
          description="Only published program records appear in public search. Try broadening your query or resetting filters."
          action={
            <Button variant="outline" onClick={resetAllFilters}>
              Reset all filters
            </Button>
          }
        />
      ) : (
        <div className="space-y-4">
          <p className="tabular-nums text-sm text-[#4B5563]">
            Showing <span className="font-semibold text-[#111827]">{data.items.length}</span> of{' '}
            <span className="font-semibold text-[#111827]">{data.total}</span>{' '}
            {ENV.ENABLE_PREVIEW_MODE ? 'programs (preview)' : 'published programs'}
          </p>

          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {data.items.map((prog) => {
              const uni = universityMap.get(prog.institution_id);
              return (
                <Card key={prog.program_id} className="flex flex-col justify-between gap-4 transition-colors hover:border-[#D1D5DB]">
                  <div className="space-y-2.5">
                    <div className="flex flex-wrap gap-1.5">
                      <Badge variant="neutral" label={prog.level} />
                      <Badge variant="neutral" label={prog.mode.replaceAll('_', ' ')} />
                      {prog.discipline_broad && <Badge variant="neutral" label={prog.discipline_broad} />}
                    </div>

                    <div>
                      <h2 className="text-base font-semibold text-[#111827]">
                        <Link to={`/programs/${prog.program_id}`} className="hover:text-[#14532D] hover:underline">
                          {prog.official_title}
                        </Link>
                      </h2>
                      {prog.award_title && (
                        <p className="text-xs font-medium text-[#6B7280]">{prog.award_title}</p>
                      )}
                    </div>

                    {uni && (
                      <div className="space-y-1 text-xs text-[#4B5563]">
                        <p className="inline-flex items-center gap-1.5 font-medium text-[#111827]">
                          <Building2 className="h-3.5 w-3.5 text-[#14532D]" aria-hidden="true" />
                          <Link to={`/universities/${uni.slug}`} className="hover:underline">
                            {uni.canonical_name}
                          </Link>
                        </p>
                        <p className="inline-flex items-center gap-1.5">
                          <MapPin className="h-3.5 w-3.5 text-[#14532D]" aria-hidden="true" />
                          <span>{[uni.city, formatProvinceTerritory(uni.province_territory)].filter(Boolean).join(', ')}</span>
                        </p>
                      </div>
                    )}

                    <p className="text-xs text-[#4B5563]">
                      {[
                        prog.discipline_specific,
                        prog.duration_years ? `${prog.duration_years} years` : null,
                        prog.credit_hours ? `${prog.credit_hours} credit hrs` : null,
                      ]
                        .filter(Boolean)
                        .join(' · ') || 'Duration and credit hours not stated'}
                    </p>

                    <CaveatList caveats={prog.caveats} />
                    <ProvenanceNote provenance={prog.provenance} />
                  </div>

                  <div className="border-t border-[#E5E7EB] pt-3">
                    <Link
                      to={`/programs/${prog.program_id}`}
                      className="inline-flex items-center gap-1 text-sm font-semibold text-[#14532D] hover:underline"
                    >
                      <GraduationCap className="h-4 w-4" aria-hidden="true" />
                      View Program Details
                      <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                    </Link>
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
