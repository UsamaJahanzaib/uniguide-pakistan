import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { ArrowRight, Building2, Check, ExternalLink, GitCompare, MapPin, SlidersHorizontal, X } from 'lucide-react';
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
import { useCompareSelection } from '@/hooks/useCompareSelection';
import { useUniversitiesQuery } from '@/hooks/usePublicQueries';
import { universitySearchSchema, type UniversitySearchParams } from '@/schemas/search';
import { formatProvinceTerritory } from '@/utilities/format';

const PROVINCE_OPTIONS = [
  { value: '', label: 'All provinces / territories' },
  { value: 'ICT', label: 'Islamabad Capital Territory' },
  { value: 'Punjab', label: 'Punjab' },
  { value: 'Sindh', label: 'Sindh' },
  { value: 'Khyber_Pakhtunkhwa', label: 'Khyber Pakhtunkhwa' },
  { value: 'Balochistan', label: 'Balochistan' },
  { value: 'Gilgit_Baltistan', label: 'Gilgit-Baltistan' },
  { value: 'AJK', label: 'Azad Jammu & Kashmir' },
];

const TYPE_OPTIONS = [
  { value: '', label: 'All institution types' },
  { value: 'university', label: 'University' },
  { value: 'degree_awarding_institute', label: 'Degree Awarding Institute (DAI)' },
];

const SORT_OPTIONS = [
  { value: 'canonical_name', label: 'Name (A–Z)' },
  { value: 'city', label: 'City (A–Z)' },
];

function parseSearchParams(searchParams: URLSearchParams): {
  params: UniversitySearchParams;
  hasInvalidParams: boolean;
} {
  const rawPage = Number.parseInt(searchParams.get('page') ?? '1', 10);
  const candidate = {
    q: searchParams.get('q') || undefined,
    sector: searchParams.get('sector') || undefined,
    province: searchParams.get('province') || undefined,
    city: searchParams.get('city') || undefined,
    institution_type: searchParams.get('institution_type') || undefined,
    sort: searchParams.get('sort') || 'canonical_name',
    page: Number.isFinite(rawPage) && rawPage > 0 ? rawPage : 1,
    page_size: 12,
  };

  const parsed = universitySearchSchema.safeParse(candidate);
  if (parsed.success) {
    return { params: parsed.data, hasInvalidParams: false };
  }
  return {
    params: { sort: 'canonical_name', page: 1, page_size: 12 },
    hasInvalidParams: true,
  };
}

export function UniversitiesPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { params, hasInvalidParams } = useMemo(() => parseSearchParams(searchParams), [searchParams]);

  const [draftQuery, setDraftQuery] = useState(params.q ?? '');
  const [draftCity, setDraftCity] = useState(params.city ?? '');
  const [showMoreFilters, setShowMoreFilters] = useState(
    Boolean(params.city || params.province || params.institution_type),
  );
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    setDraftQuery(params.q ?? '');
    setDraftCity(params.city ?? '');
  }, [params.q, params.city]);

  useEffect(() => {
    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
  }, []);

  const { isSelected, addInstitution, removeInstitution } = useCompareSelection();
  const { data, isLoading, isError, error, refetch } = useUniversitiesQuery(params);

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

  function handleQueryChange(val: string) {
    setDraftQuery(val);
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => {
      updateFilters({ q: val.trim() || undefined });
    }, 300);
  }

  function handleSearchSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (debounceRef.current) clearTimeout(debounceRef.current);
    updateFilters({
      q: draftQuery.trim() || undefined,
      city: draftCity.trim() || undefined,
    });
  }

  function resetAllFilters() {
    if (debounceRef.current) clearTimeout(debounceRef.current);
    setDraftQuery('');
    setDraftCity('');
    setSearchParams(new URLSearchParams());
  }

  const advancedFilterCount = [params.city, params.province, params.institution_type].filter(Boolean).length;
  const hasAnyFilter = Boolean(params.q || params.sector || advancedFilterCount > 0);

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Universities' }]} />

      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-[#111827]">Universities Directory</h1>
        <p className="max-w-3xl text-sm text-[#4B5563]">
          Search and filter Pakistani higher education institutions. Institution recognition does not automatically
          imply sub-campus recognition or professional program accreditation.
        </p>
      </div>

      {/* Search-First Discovery Bar */}
      <form onSubmit={handleSearchSubmit} className="space-y-3">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
          <SearchField
            id="uni-search-q"
            value={draftQuery}
            onChange={(e) => handleQueryChange(e.target.value)}
            onClear={() => {
              if (debounceRef.current) clearTimeout(debounceRef.current);
              setDraftQuery('');
              updateFilters({ q: undefined });
            }}
            placeholder="Search universities, cities or institutions..."
            aria-label="Search universities, cities or institutions"
            className="flex-1"
          />
          <Button type="submit" variant="primary" className="shrink-0">
            Search
          </Button>
        </div>

        {/* Compact Quick Filters & More Filters Toggle */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2" role="group" aria-label="Quick sector filters">
            {[
              { value: '', label: 'All Universities' },
              { value: 'public', label: 'Public' },
              { value: 'private', label: 'Private' },
            ].map((chip) => {
              const active = (params.sector ?? '') === chip.value;
              return (
                <button
                  key={chip.label}
                  type="button"
                  aria-pressed={active}
                  onClick={() => updateFilters({ sector: chip.value || undefined })}
                  className={
                    active
                      ? 'rounded-full border border-[#14532D] bg-[#14532D] px-3.5 py-1.5 text-xs font-medium text-white transition-colors'
                      : 'rounded-full border border-[#E5E7EB] bg-white px-3.5 py-1.5 text-xs font-medium text-[#4B5563] transition-colors hover:border-[#D1D5DB] hover:bg-[#F8FAF9] hover:text-[#111827]'
                  }
                >
                  {chip.label}
                </button>
              );
            })}

            <button
              type="button"
              aria-expanded={showMoreFilters}
              onClick={() => setShowMoreFilters((prev) => !prev)}
              className="inline-flex items-center gap-1.5 rounded-full border border-[#D1D5DB] bg-[#F8FAF9] px-3.5 py-1.5 text-xs font-medium text-[#111827] transition-colors hover:bg-[#F1F5F3]"
            >
              <SlidersHorizontal className="h-3.5 w-3.5 text-[#14532D]" aria-hidden="true" />
              <span>More Filters</span>
              {advancedFilterCount > 0 && (
                <span className="inline-flex h-4 min-w-4 items-center justify-center rounded-full bg-[#14532D] px-1 text-[10px] font-semibold text-white">
                  {advancedFilterCount}
                </span>
              )}
            </button>

            {hasAnyFilter && (
              <button
                type="button"
                onClick={resetAllFilters}
                className="inline-flex items-center gap-1 px-2 py-1 text-xs font-medium text-[#14532D] hover:underline"
              >
                <X className="h-3 w-3" aria-hidden="true" />
                Clear filters
              </button>
            )}
          </div>
        </div>

        {/* Collapsible Advanced Filters */}
        {showMoreFilters && (
          <div className="grid gap-3 rounded-lg border border-[#E5E7EB] bg-[#F8FAF9] p-4 sm:grid-cols-3">
            <Input
              label="City"
              id="uni-filter-city"
              value={draftCity}
              onChange={(e) => setDraftCity(e.target.value)}
              placeholder="e.g., Lahore, Karachi, Gilgit"
            />
            <Select
              label="Province / Territory"
              id="uni-filter-province"
              value={params.province ?? ''}
              onChange={(e) => updateFilters({ province: e.target.value })}
              options={PROVINCE_OPTIONS}
            />
            <Select
              label="Institution Type"
              id="uni-filter-type"
              value={params.institution_type ?? ''}
              onChange={(e) => updateFilters({ institution_type: e.target.value })}
              options={TYPE_OPTIONS}
            />
            <div className="flex items-end gap-2 sm:col-span-3">
              <Button type="submit" variant="outline" size="sm">
                Apply Advanced Filters
              </Button>
            </div>
          </div>
        )}
      </form>

      {hasInvalidParams && (
        <div
          role="status"
          className="rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] px-4 py-2.5 text-xs text-[#8A5A00]"
        >
          Some URL filter parameters were invalid and were reset to default values.
        </div>
      )}

      {/* Results Area */}
      {isLoading ? (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3" aria-label="Loading universities">
          {Array.from({ length: 6 }).map((_, idx) => (
            <Card key={idx} className="space-y-3">
              <Skeleton className="h-5 w-3/4" />
              <Skeleton className="h-4 w-1/2" />
              <Skeleton className="h-12 w-full" />
              <Skeleton className="h-4 w-1/3" />
            </Card>
          ))}
        </div>
      ) : isError ? (
        <ErrorState
          title="Unable to load universities"
          message={normalizeApiError(error).message}
          onRetry={() => refetch()}
        />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No published universities match your filters"
          description="Only published records appear in public search. Try broadening your query or clearing active filters."
          action={
            <Button variant="outline" onClick={resetAllFilters}>
              Reset all filters
            </Button>
          }
        />
      ) : (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-[#4B5563]">
            <p className="tabular-nums">
              Showing <span className="font-semibold text-[#111827]">{data.items.length}</span> of{' '}
              <span className="font-semibold text-[#111827]">{data.total}</span>{' '}
              {ENV.ENABLE_PREVIEW_MODE ? 'institutions (preview)' : 'published institutions'}
            </p>
            <div className="flex items-center gap-2">
              <label htmlFor="uni-sort" className="text-xs font-medium text-[#4B5563]">
                Sort:
              </label>
              <select
                id="uni-sort"
                value={params.sort ?? 'canonical_name'}
                onChange={(e) => updateFilters({ sort: e.target.value })}
                className="h-8 rounded-md border border-[#D1D5DB] bg-white px-2.5 text-xs font-medium text-[#111827] focus:border-[#14532D] focus:outline-none"
              >
                {SORT_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {data.items.map((uni) => (
              <Card key={uni.institution_id} className="flex flex-col justify-between gap-4 transition-colors hover:border-[#D1D5DB]">
                <div className="space-y-2.5">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <Badge variant="hec_recognized" label={uni.sector} />
                    <Badge variant="neutral" label={uni.institution_type.replaceAll('_', ' ')} />
                    {uni.has_classification_caveat && (
                      <Badge variant="conditional" label="Classification caveat" />
                    )}
                  </div>

                  <div>
                    <h2 className="text-base font-semibold text-[#111827]">
                      <Link to={`/universities/${uni.slug}`} className="hover:text-[#14532D] hover:underline">
                        {uni.canonical_name}
                      </Link>
                    </h2>
                    {uni.short_name && (
                      <p className="text-xs font-medium text-[#6B7280]">{uni.short_name}</p>
                    )}
                  </div>

                  <p className="inline-flex items-center gap-1.5 text-sm text-[#4B5563]">
                    <MapPin className="h-3.5 w-3.5 shrink-0 text-[#14532D]" aria-hidden="true" />
                    <span>{[uni.city, formatProvinceTerritory(uni.province_territory)].filter(Boolean).join(', ')}</span>
                  </p>

                  <CaveatList caveats={uni.caveats} />
                  <ProvenanceNote provenance={uni.provenance} />
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 border-t border-[#E5E7EB] pt-3">
                  <Link
                    to={`/universities/${uni.slug}`}
                    className="inline-flex items-center gap-1 text-sm font-medium text-[#14532D] hover:underline"
                  >
                    <Building2 className="h-4 w-4" aria-hidden="true" />
                    View Profile
                    <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                  </Link>
                  <div className="flex items-center gap-2">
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
                          <Check className="h-3.5 w-3.5" aria-hidden="true" />
                          In Compare
                        </>
                      ) : (
                        <>
                          <GitCompare className="h-3.5 w-3.5" aria-hidden="true" />
                          Add to Compare
                        </>
                      )}
                    </Button>
                    {uni.official_website_url && (
                      <a
                        href={uni.official_website_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 text-xs text-[#4B5563] hover:text-[#111827] hover:underline"
                      >
                        Website
                        <ExternalLink className="h-3 w-3" aria-hidden="true" />
                      </a>
                    )}
                  </div>
                </div>
              </Card>
            ))}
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
