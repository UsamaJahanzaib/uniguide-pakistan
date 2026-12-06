import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Check, ChevronDown, ChevronRight, ExternalLink, GitCompare, Info, Plus, Search, Trash2, X } from 'lucide-react';
import { normalizeApiError } from '@/api/errors';
import { CaveatList } from '@/components/governance/CaveatList';
import { ProvenanceNote } from '@/components/governance/ProvenanceNote';
import { Badge } from '@/components/ui/Badge';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { EmptyState, ErrorState, Skeleton } from '@/components/ui/States';
import { MAX_COMPARE_INSTITUTIONS } from '@/features/compare/compareContextDef';
import { useCompareSelection } from '@/hooks/useCompareSelection';
import { useAllPublishedUniversitiesQuery, useCompareQuery } from '@/hooks/usePublicQueries';
import { compareUuidSchema } from '@/schemas/search';
import { cn } from '@/utilities/cn';
import { formatProvinceTerritory } from '@/utilities/format';

function parseCompareIds(searchParams: URLSearchParams): {
  ids: string[];
  hasInvalid: boolean;
  hasOverflow: boolean;
} {
  const raw = searchParams.get('institutions');
  if (!raw) return { ids: [], hasInvalid: false, hasOverflow: false };

  const tokens = raw
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean);

  const valid: string[] = [];
  const seen = new Set<string>();
  let hasInvalid = false;
  let hasOverflow = false;

  for (const token of tokens) {
    if (!compareUuidSchema.safeParse(token).success) {
      hasInvalid = true;
      continue;
    }
    if (seen.has(token)) continue;
    if (valid.length >= MAX_COMPARE_INSTITUTIONS) {
      hasOverflow = true;
      continue;
    }
    seen.add(token);
    valid.push(token);
  }

  return { ids: valid, hasInvalid, hasOverflow };
}

export function ComparePage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { items: contextItems, addInstitution, removeInstitution, clearSelection } = useCompareSelection();
  const [searchTerm, setSearchTerm] = useState('');
  const [pendingId, setPendingId] = useState<string | null>(null);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [highlightIndex, setHighlightIndex] = useState(0);
  const [selectorNotice, setSelectorNotice] = useState<string | null>(null);
  const [highlightDiffsOnly, setHighlightDiffsOnly] = useState(false);
  const [openGroups, setOpenGroups] = useState<Record<string, boolean>>({
    identity: true,
    recognition: true,
    programs: true,
    admissions_fees: true,
    provenance: true,
  });
  const pickerRef = useRef<HTMLDivElement>(null);

  function toggleGroup(key: string) {
    setOpenGroups((prev) => ({ ...prev, [key]: !prev[key] }));
  }

  const parsed = useMemo(() => parseCompareIds(searchParams), [searchParams]);

  // If user opens /compare directly with active context items and no URL param, sync URL once
  useEffect(() => {
    if (!searchParams.has('institutions') && contextItems.length > 0) {
      setSearchParams({ institutions: contextItems.map((i) => i.institution_id).join(',') }, { replace: true });
    }
  }, [searchParams, contextItems, setSearchParams]);

  const activeIds = parsed.ids;
  const [stagedIds, setStagedIds] = useState<string[]>(activeIds);

  // Sync stagedIds when URL activeIds change (e.g., reload, Back/Forward, CompareTray)
  const activeKey = activeIds.join(',');
  useEffect(() => {
    setStagedIds(activeKey ? activeKey.split(',') : []);
  }, [activeKey]);

  // Close suggestion dropdown on outside click
  useEffect(() => {
    function onDocMouseDown(e: MouseEvent) {
      if (pickerRef.current && !pickerRef.current.contains(e.target as Node)) {
        setShowSuggestions(false);
      }
    }
    document.addEventListener('mousedown', onDocMouseDown);
    return () => document.removeEventListener('mousedown', onDocMouseDown);
  }, []);

  const compareQuery = useCompareQuery(activeIds);
  const universitiesQuery = useAllPublishedUniversitiesQuery();

  const universityLookup = useMemo(() => {
    const map = new Map<string, { canonical_name: string; short_name: string | null; slug: string; city: string | null; province_territory: string }>();
    for (const u of universitiesQuery.data?.items ?? []) {
      map.set(u.institution_id, {
        canonical_name: u.canonical_name,
        short_name: u.short_name ?? null,
        slug: u.slug,
        city: u.city ?? null,
        province_territory: u.province_territory,
      });
    }
    for (const c of contextItems) {
      if (!map.has(c.institution_id)) {
        map.set(c.institution_id, {
          canonical_name: c.canonical_name,
          short_name: null,
          slug: c.slug,
          city: null,
          province_territory: '',
        });
      }
    }
    return map;
  }, [universitiesQuery.data, contextItems]);

  const filteredSuggestions = useMemo(() => {
    const all = universitiesQuery.data?.items ?? [];
    const q = searchTerm.trim().toLowerCase();
    if (!q) return all.slice(0, 12);
    return all
      .filter((u) => {
        const name = u.canonical_name.toLowerCase();
        const shortName = (u.short_name ?? '').toLowerCase();
        const city = (u.city ?? '').toLowerCase();
        return name.includes(q) || shortName.includes(q) || city.includes(q);
      })
      .slice(0, 15);
  }, [universitiesQuery.data, searchTerm]);

  function setUrlIds(nextIds: string[]) {
    if (nextIds.length === 0) {
      setSearchParams(new URLSearchParams());
    } else {
      setSearchParams({ institutions: nextIds.join(',') });
    }
  }

  function handleSelectSuggestion(u: { institution_id: string; canonical_name: string }) {
    setPendingId(u.institution_id);
    setSearchTerm(u.canonical_name);
    setShowSuggestions(false);
    setSelectorNotice(null);
  }

  function handleAddSelected() {
    let targetId = pendingId;
    if (!targetId && searchTerm.trim()) {
      const exact = filteredSuggestions.find(
        (u) => u.canonical_name.toLowerCase() === searchTerm.trim().toLowerCase(),
      );
      if (exact) {
        targetId = exact.institution_id;
      } else if (filteredSuggestions.length === 1) {
        targetId = filteredSuggestions[0].institution_id;
      }
    }
    if (!targetId) {
      setSelectorNotice('Please select a university from the search suggestions.');
      return;
    }
    if (stagedIds.includes(targetId)) {
      setSelectorNotice('That university is already selected for comparison.');
      return;
    }
    if (stagedIds.length >= MAX_COMPARE_INSTITUTIONS) {
      setSelectorNotice(`You can compare up to ${MAX_COMPARE_INSTITUTIONS} universities at a time.`);
      return;
    }
    const meta = universityLookup.get(targetId);
    if (meta) {
      addInstitution({ institution_id: targetId, canonical_name: meta.canonical_name, slug: meta.slug });
    }
    setStagedIds((prev) => [...prev, targetId]);
    setPendingId(null);
    setSearchTerm('');
    setShowSuggestions(false);
    setSelectorNotice(null);
  }

  function handlePickerKeyDown(e: KeyboardEvent<HTMLInputElement>) {
    if (!showSuggestions && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
      setShowSuggestions(true);
      setHighlightIndex(0);
      return;
    }
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setHighlightIndex((prev) => Math.min(prev + 1, Math.max(0, filteredSuggestions.length - 1)));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setHighlightIndex((prev) => Math.max(0, prev - 1));
    } else if (e.key === 'Enter') {
      if (showSuggestions && filteredSuggestions[highlightIndex]) {
        e.preventDefault();
        handleSelectSuggestion(filteredSuggestions[highlightIndex]);
      } else if (pendingId) {
        e.preventDefault();
        handleAddSelected();
      }
    } else if (e.key === 'Escape') {
      setShowSuggestions(false);
    }
  }

  function handleRemoveId(id: string) {
    removeInstitution(id);
    const nextStaged = stagedIds.filter((x) => x !== id);
    setStagedIds(nextStaged);
    if (activeIds.includes(id)) {
      const nextActive = activeIds.filter((x) => x !== id);
      setUrlIds(nextActive);
    }
    setSelectorNotice(null);
  }

  function handleClearAll() {
    clearSelection();
    setStagedIds([]);
    setPendingId(null);
    setSearchTerm('');
    setUrlIds([]);
    setSelectorNotice(null);
  }

  function handleStartComparison() {
    if (stagedIds.length < 2 || stagedIds.length > MAX_COMPARE_INSTITUTIONS) return;
    setSelectorNotice(null);
    setUrlIds(stagedIds);
  }

  const compared = compareQuery.data?.institutions ?? [];
  const apiErr = compareQuery.isError ? normalizeApiError(compareQuery.error) : null;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Compare Universities' }]} />

      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-[#111827]">Compare Universities</h1>
        <p className="max-w-3xl text-sm text-[#4B5563]">
          Search and select up to three universities to compare side by side. UniGuide Pakistan does not compute rankings or scores, and preserves regulatory caveats and source provenance without fee totals.
        </p>
      </div>

      {/* Searchable University Selector & Staging */}
      <Card className="space-y-4">
        <div className="flex flex-col gap-3 md:flex-row md:items-end">
          <div ref={pickerRef} className="relative flex-1">
            <label htmlFor="compare-search-university" className="mb-1.5 block text-sm font-medium text-[#111827]">
              Find a university to add
            </label>
            <div className="relative">
              <Search
                className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#6B7280]"
                aria-hidden="true"
              />
              <input
                id="compare-search-university"
                type="text"
                role="combobox"
                aria-autocomplete="list"
                aria-expanded={showSuggestions}
                aria-controls="compare-university-listbox"
                aria-activedescendant={
                  showSuggestions && filteredSuggestions[highlightIndex]
                    ? `compare-opt-${filteredSuggestions[highlightIndex].institution_id}`
                    : undefined
                }
                value={searchTerm}
                onFocus={() => setShowSuggestions(true)}
                onChange={(e) => {
                  setSearchTerm(e.target.value);
                  setPendingId(null);
                  setShowSuggestions(true);
                  setHighlightIndex(0);
                }}
                onKeyDown={handlePickerKeyDown}
                placeholder="Search for a university by name..."
                className="h-10 w-full rounded-md border border-[#D1D5DB] bg-white pl-9 pr-8 text-sm text-[#111827] placeholder:text-[#6B7280] focus:border-[#14532D] focus:outline-none"
              />
              {searchTerm && (
                <button
                  type="button"
                  aria-label="Clear university search"
                  onClick={() => {
                    setSearchTerm('');
                    setPendingId(null);
                    setShowSuggestions(false);
                  }}
                  className="absolute right-2 top-1/2 -translate-y-1/2 rounded p-1 text-[#6B7280] hover:bg-[#F3F4F6] hover:text-[#111827]"
                >
                  <X className="h-3.5 w-3.5" aria-hidden="true" />
                </button>
              )}
            </div>

            {showSuggestions && (
              <ul
                id="compare-university-listbox"
                role="listbox"
                aria-label="Matching universities"
                className="absolute z-30 mt-1 max-h-64 w-full overflow-y-auto rounded-md border border-[#E5E7EB] bg-white py-1 shadow-md"
              >
                {universitiesQuery.isLoading ? (
                  <li className="px-3 py-2 text-xs text-[#6B7280]">Loading universities...</li>
                ) : filteredSuggestions.length === 0 ? (
                  <li className="px-3 py-2 text-xs text-[#6B7280]">No matching universities found.</li>
                ) : (
                  filteredSuggestions.map((u, idx) => {
                    const already = stagedIds.includes(u.institution_id);
                    const highlighted = idx === highlightIndex;
                    return (
                      <li
                        key={u.institution_id}
                        id={`compare-opt-${u.institution_id}`}
                        role="option"
                        aria-selected={pendingId === u.institution_id}
                        onMouseDown={(e) => {
                          e.preventDefault();
                          handleSelectSuggestion(u);
                        }}
                        onMouseEnter={() => setHighlightIndex(idx)}
                        className={cn(
                          'flex cursor-pointer items-center justify-between gap-2 px-3 py-2 text-xs transition-colors',
                          highlighted ? 'bg-[#F0FDF4] text-[#111827]' : 'text-[#111827] hover:bg-[#F8FAF9]',
                        )}
                      >
                        <div className="min-w-0">
                          <p className="truncate font-medium">
                            {u.canonical_name}
                            {u.short_name ? ` (${u.short_name})` : ''}
                          </p>
                          <p className="truncate text-[11px] text-[#6B7280]">
                            {[u.city, formatProvinceTerritory(u.province_territory)].filter(Boolean).join(', ')}
                          </p>
                        </div>
                        {already && (
                          <span className="inline-flex shrink-0 items-center gap-1 text-[11px] font-medium text-[#14532D]">
                            <Check className="h-3 w-3" aria-hidden="true" />
                            Selected
                          </span>
                        )}
                      </li>
                    );
                  })
                )}
              </ul>
            )}
          </div>

          <div className="flex shrink-0 items-center gap-2">
            <Button
              type="button"
              variant="outline"
              onClick={handleAddSelected}
              disabled={!pendingId && !searchTerm.trim()}
            >
              <Plus className="h-4 w-4" aria-hidden="true" />
              Add University
            </Button>
            <Button
              type="button"
              variant="ghost"
              onClick={handleClearAll}
              disabled={stagedIds.length === 0 && activeIds.length === 0}
            >
              <Trash2 className="h-4 w-4" aria-hidden="true" />
              Clear All
            </Button>
          </div>
        </div>

        {/* Selected Universities (X/3) */}
        <div className="space-y-2 border-t border-[#E5E7EB] pt-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-xs font-semibold uppercase tracking-wide text-[#4B5563]">
              Selected Universities ({stagedIds.length}/{MAX_COMPARE_INSTITUTIONS})
            </h2>
          </div>

          {stagedIds.length > 0 ? (
            <div className="flex flex-wrap gap-2" aria-label="Selected universities">
              {stagedIds.map((id) => {
                const label = universityLookup.get(id)?.canonical_name ?? id;
                return (
                  <span
                    key={id}
                    className="inline-flex items-center gap-1.5 rounded-full border border-[#E5E7EB] bg-[#F8FAF9] px-3 py-1 text-xs font-medium text-[#111827]"
                  >
                    <span>{label}</span>
                    <button
                      type="button"
                      onClick={() => handleRemoveId(id)}
                      aria-label={`Remove ${label}`}
                      className="rounded-full p-0.5 text-[#4B5563] hover:bg-[#E5E7EB] hover:text-[#111827]"
                    >
                      <X className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                  </span>
                );
              })}
            </div>
          ) : (
            <p className="text-xs text-[#6B7280]">No universities selected yet.</p>
          )}
        </div>

        {/* Prominent Compare Universities CTA */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#E5E7EB] pt-3">
          <p className="text-xs text-[#4B5563]">
            {stagedIds.length >= 2
              ? `${stagedIds.length} universities selected and ready to compare.`
              : 'Select 2 or 3 universities to start comparing.'}
          </p>
          <Button
            type="button"
            variant="primary"
            onClick={handleStartComparison}
            disabled={stagedIds.length < 2 || stagedIds.length > MAX_COMPARE_INSTITUTIONS}
          >
            <GitCompare className="h-4 w-4" aria-hidden="true" />
            Compare Universities
          </Button>
        </div>

        {(parsed.hasInvalid || parsed.hasOverflow || selectorNotice) && (
          <div
            role="status"
            className="rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] px-3.5 py-2 text-xs text-[#8A5A00]"
          >
            {selectorNotice ??
              (parsed.hasOverflow
                ? `Only up to ${MAX_COMPARE_INSTITUTIONS} universities can be compared at once; extra IDs were ignored.`
                : 'Some invalid institution IDs in the URL were ignored.')}
          </div>
        )}
      </Card>

      {/* States & Comparison Matrix */}
      {activeIds.length === 0 ? (
        <EmptyState
          title="No universities selected for comparison"
          description="Select 2 or 3 universities above or add them from the Universities Directory."
          action={
            <Link
              to="/universities"
              className="inline-flex h-10 items-center justify-center rounded-md bg-[#14532D] px-4 text-sm font-medium text-white hover:bg-[#166534]"
            >
              Browse Universities
            </Link>
          }
        />
      ) : activeIds.length < 2 ? (
        <Card className="space-y-3 border-[#C2DAE6] bg-[#EAF2F6]">
          <div className="flex items-start gap-2 text-sm text-[#1D4E66]">
            <GitCompare className="mt-0.5 h-5 w-5 shrink-0" aria-hidden="true" />
            <div>
              <p className="font-semibold">Select at least 2 universities to compare</p>
              <p className="mt-1 text-xs">
                You currently have 1 university selected. Add another university above or from the{' '}
                <Link to="/universities" className="font-semibold underline">
                  Universities Directory
                </Link>
                .
              </p>
            </div>
          </div>
        </Card>
      ) : compareQuery.isLoading ? (
        <div className="grid gap-4 md:grid-cols-2" aria-label="Loading comparison">
          {activeIds.map((id) => (
            <Card key={id} className="space-y-3">
              <Skeleton className="h-6 w-2/3" />
              <Skeleton className="h-24 w-full" />
              <Skeleton className="h-16 w-full" />
            </Card>
          ))}
        </div>
      ) : apiErr ? (
        apiErr.status === 404 ? (
          <Card className="space-y-4 border-[#F5C2C2] bg-[#FDECEC]">
            <div className="space-y-1">
              <h2 className="text-lg font-semibold text-[#9E2424]">
                One or more selected universities are unavailable for public comparison
              </h2>
              <p className="text-sm text-[#111827]">
                The comparison endpoint requires all selected institutions to be published and accessible.
                Remove an unavailable or unpublished ID below to retry, or return to university discovery.
              </p>
            </div>

            <div className="flex flex-wrap gap-2">
              {activeIds.map((id) => (
                <Button key={id} variant="outline" size="sm" onClick={() => handleRemoveId(id)}>
                  <X className="h-3.5 w-3.5" aria-hidden="true" />
                  Remove {universityLookup.get(id)?.canonical_name ?? id}
                </Button>
              ))}
            </div>

            <div className="flex flex-wrap gap-3">
              <Button variant="outline" size="sm" onClick={handleClearAll}>
                Clear All
              </Button>
              <Link
                to="/universities"
                className="inline-flex h-8 items-center justify-center rounded-md bg-[#14532D] px-3 text-xs font-medium text-white hover:bg-[#166534]"
              >
                Return to Universities Directory
              </Link>
            </div>
          </Card>
        ) : (
          <ErrorState
            title="Unable to load comparison"
            message={apiErr.message}
            onRetry={() => compareQuery.refetch()}
          />
        )
      ) : compared.length > 0 ? (
        <div className="space-y-4">
          <div className="flex items-start gap-2 rounded-lg border border-[#C2DAE6] bg-[#EAF2F6] px-4 py-3 text-xs text-[#1D4E66]">
            <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
            <span>
              Institution recognition, campus HEC recognition, and program-level accreditation remain separate
              dimensions. Total fees are never calculated, and zero open admissions or fee schedules do not
              imply permanent absence.
            </span>
          </div>

          {/* Comparison Controls */}
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-[#E5E7EB] bg-[#F8FAF9] px-4 py-2.5 text-xs">
            <label className="inline-flex cursor-pointer items-center gap-2 font-medium text-[#111827]">
              <input
                type="checkbox"
                checked={highlightDiffsOnly}
                onChange={(e) => setHighlightDiffsOnly(e.target.checked)}
                className="h-4 w-4 rounded border-[#D1D5DB] accent-[#14532D]"
              />
              <span>Highlight differences only</span>
            </label>
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() =>
                  setOpenGroups({
                    identity: true,
                    recognition: true,
                    programs: true,
                    admissions_fees: true,
                    provenance: true,
                  })
                }
                className="font-medium text-[#14532D] hover:underline"
              >
                Expand all
              </button>
              <span className="text-[#D1D5DB]">|</span>
              <button
                type="button"
                onClick={() =>
                  setOpenGroups({
                    identity: true,
                    recognition: false,
                    programs: false,
                    admissions_fees: false,
                    provenance: false,
                  })
                }
                className="font-medium text-[#4B5563] hover:text-[#111827] hover:underline"
              >
                Collapse details
              </button>
            </div>
          </div>

          {(() => {
            const nameDiffers = new Set(compared.map((c) => c.institution.canonical_name)).size > 1;
            const cityDiffers = new Set(compared.map((c) => c.institution.city ?? '')).size > 1;
            const provinceDiffers = new Set(compared.map((c) => c.institution.province_territory)).size > 1;
            const sectorDiffers = new Set(compared.map((c) => c.institution.sector)).size > 1;
            const typeDiffers = new Set(compared.map((c) => c.institution.institution_type)).size > 1;
            const recogDiffers =
              new Set(
                compared.map(
                  (c) => `${c.institution.operational_status}|${c.institution.verification_status}|${c.institution.chartered_by ?? ''}`,
                ),
              ).size > 1;
            const campusesDiffers = new Set(compared.map((c) => c.institution.campuses.length)).size > 1;
            const programsDiffers =
              new Set(compared.map((c) => JSON.stringify(c.institution.program_counts_by_level))).size > 1;
            const admissionsDiffers = new Set(compared.map((c) => c.current_open_admissions_count)).size > 1;
            const feesDiffers = new Set(compared.map((c) => c.current_fee_schedules_count)).size > 1;

            const rowClass = (differs: boolean) =>
              cn(
                differs ? 'border-l-4 border-l-[#14532D]' : '',
                highlightDiffsOnly && !differs ? 'opacity-40' : '',
              );

            const GroupHeader = ({ groupKey, title }: { groupKey: string; title: string }) => {
              const isOpen = !!openGroups[groupKey];
              return (
                <tr className="bg-[#F8FAF9]">
                  <td colSpan={compared.length + 1} className="p-0">
                    <button
                      type="button"
                      aria-expanded={isOpen}
                      onClick={() => toggleGroup(groupKey)}
                      className="flex w-full items-center gap-2 px-4 py-2.5 text-left text-xs font-semibold uppercase tracking-wide text-[#111827] hover:bg-[#F1F5F3]"
                    >
                      {isOpen ? (
                        <ChevronDown className="h-4 w-4 text-[#14532D]" aria-hidden="true" />
                      ) : (
                        <ChevronRight className="h-4 w-4 text-[#4B5563]" aria-hidden="true" />
                      )}
                      <span>{title}</span>
                    </button>
                  </td>
                </tr>
              );
            };

            return (
              <>
                {/* Desktop & Tablet Horizontal Comparison Matrix (Up to 3 Parallel Columns) */}
                <div className="hidden overflow-x-auto rounded-lg border border-[#E5E7EB] bg-white md:block">
                  <table className="w-full min-w-[760px] table-fixed divide-y divide-[#E5E7EB] text-left text-sm" data-testid="compare-matrix-table">
                    <thead className="bg-[#F8FAF9]">
                      <tr>
                        <th
                          scope="col"
                          className="sticky left-0 z-10 w-52 bg-[#F8FAF9] px-4 py-3.5 text-xs font-semibold uppercase tracking-wide text-[#4B5563]"
                        >
                          Attribute
                        </th>
                        {compared.map(({ institution }) => (
                          <th key={institution.institution_id} scope="col" className="px-4 py-3.5 align-top">
                            <div className="flex items-start justify-between gap-2">
                              <div className="min-w-0">
                                <Link
                                  to={`/universities/${institution.slug}`}
                                  className="block text-sm font-semibold text-[#111827] hover:text-[#14532D] hover:underline"
                                >
                                  {institution.canonical_name}
                                </Link>
                                <p className="mt-0.5 text-xs font-normal text-[#4B5563]">
                                  {[institution.city, formatProvinceTerritory(institution.province_territory)]
                                    .filter(Boolean)
                                    .join(', ')}
                                </p>
                              </div>
                              <button
                                type="button"
                                onClick={() => handleRemoveId(institution.institution_id)}
                                aria-label={`Remove ${institution.canonical_name} from comparison`}
                                className="shrink-0 rounded p-1 text-[#6B7280] hover:bg-[#E5E7EB] hover:text-[#111827]"
                              >
                                <X className="h-4 w-4" aria-hidden="true" />
                              </button>
                            </div>
                          </th>
                        ))}
                      </tr>
                    </thead>

                    <tbody className="divide-y divide-[#E5E7EB]">
                      {/* Group 1: Identity & Location */}
                      <GroupHeader groupKey="identity" title="Identity & Location" />
                      {openGroups.identity && (
                        <>
                          <tr className={rowClass(nameDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              University Name
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="px-4 py-3 align-top text-xs font-semibold text-[#111827]">
                                <Link to={`/universities/${institution.slug}`} className="hover:text-[#14532D] hover:underline">
                                  {institution.canonical_name}
                                </Link>
                              </td>
                            ))}
                          </tr>
                          <tr className={rowClass(cityDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Location
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="px-4 py-3 align-top text-xs text-[#111827]">
                                {institution.city ?? 'Information unavailable'}
                              </td>
                            ))}
                          </tr>
                          <tr className={rowClass(provinceDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Province
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="px-4 py-3 align-top text-xs text-[#111827]">
                                {formatProvinceTerritory(institution.province_territory)}
                              </td>
                            ))}
                          </tr>
                          <tr className={rowClass(sectorDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Public / Private Sector
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="px-4 py-3 align-top text-xs capitalize text-[#111827]">
                                <Badge variant="hec_recognized" label={institution.sector} />
                              </td>
                            ))}
                          </tr>
                          <tr className={rowClass(typeDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Institution Type
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="px-4 py-3 align-top text-xs capitalize text-[#111827]">
                                {institution.institution_type.replaceAll('_', ' ')}
                              </td>
                            ))}
                          </tr>
                        </>
                      )}

                      {/* Group 2: Recognition & Campuses */}
                      <GroupHeader groupKey="recognition" title="Recognition & Campuses" />
                      {openGroups.recognition && (
                        <>
                          <tr className={rowClass(recogDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Recognition Information
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="space-y-1 px-4 py-3 align-top text-xs">
                                <p className="font-medium text-[#111827]">
                                  Verification: {institution.verification_status.replaceAll('_', ' ')}
                                </p>
                                <p className="text-[#4B5563]">
                                  Operational: {institution.operational_status}
                                </p>
                                <p className="text-[#4B5563]">
                                  Chartered by: {institution.chartered_by ?? 'Information unavailable'}
                                </p>
                                {institution.official_website_url && (
                                  <a
                                    href={institution.official_website_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="inline-flex items-center gap-1 font-medium text-[#14532D] hover:underline"
                                  >
                                    Official Website <ExternalLink className="h-3 w-3" aria-hidden="true" />
                                  </a>
                                )}
                              </td>
                            ))}
                          </tr>
                          <tr className={rowClass(campusesDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Available Campuses
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="space-y-2 px-4 py-3 align-top text-xs">
                                <p className="tabular-nums font-semibold text-[#111827]">
                                  {institution.campuses.length} campus{institution.campuses.length === 1 ? '' : 'es'}
                                </p>
                                {institution.campuses.length === 0 ? (
                                  <p className="text-[#6B7280]">Information unavailable</p>
                                ) : (
                                  <ul className="space-y-1.5">
                                    {institution.campuses.map((c) => (
                                      <li key={c.campus_id} className="rounded border border-[#E5E7EB] bg-[#F8FAF9] p-2">
                                        <p className="font-medium text-[#111827]">{c.official_name}</p>
                                        <p className="text-[#4B5563]">
                                          {[c.city, formatProvinceTerritory(c.province_territory)].filter(Boolean).join(', ')} ·
                                          HEC: {c.hec_recognition_status.replaceAll('_', ' ')}
                                        </p>
                                      </li>
                                    ))}
                                  </ul>
                                )}
                              </td>
                            ))}
                          </tr>
                        </>
                      )}

                      {/* Group 3: Programs & Eligibility */}
                      <GroupHeader groupKey="programs" title="Programs & Eligibility" />
                      {openGroups.programs && (
                        <>
                          <tr className={rowClass(programsDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Available Degree Programs
                            </th>
                            {compared.map(({ institution }) => {
                              const entries = Object.entries(institution.program_counts_by_level);
                              return (
                                <td key={institution.institution_id} className="space-y-2 px-4 py-3 align-top text-xs">
                                  {entries.length === 0 ? (
                                    <p className="text-[#6B7280]">Information unavailable</p>
                                  ) : (
                                    <div className="flex flex-wrap gap-1.5">
                                      {entries.map(([lvl, cnt]) => (
                                        <Badge key={lvl} variant="neutral" label={`${lvl}: ${cnt}`} className="tabular-nums" />
                                      ))}
                                    </div>
                                  )}
                                  <Link
                                    to={`/programs?institution_id=${institution.institution_id}`}
                                    className="inline-block font-medium text-[#14532D] hover:underline"
                                  >
                                    Browse programs
                                  </Link>
                                </td>
                              );
                            })}
                          </tr>
                          <tr className={rowClass(false)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Degree Duration
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="px-4 py-3 align-top text-xs text-[#6B7280]">
                                Information unavailable at university summary level; inspect individual programs.
                              </td>
                            ))}
                          </tr>
                          <tr className={rowClass(false)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Eligibility Requirements
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="px-4 py-3 align-top text-xs text-[#6B7280]">
                                Information unavailable at university summary level; inspect individual programs.
                              </td>
                            ))}
                          </tr>
                          <tr className={rowClass(false)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Entry Test Requirements
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="px-4 py-3 align-top text-xs text-[#6B7280]">
                                Information unavailable at university summary level; inspect individual programs.
                              </td>
                            ))}
                          </tr>
                        </>
                      )}

                      {/* Group 4: Admissions, Fees & Scholarships */}
                      <GroupHeader groupKey="admissions_fees" title="Admissions, Fees & Scholarships" />
                      {openGroups.admissions_fees && (
                        <>
                          <tr className={rowClass(admissionsDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Admission Status
                            </th>
                            {compared.map((item) => (
                              <td key={item.institution.institution_id} className="space-y-1.5 px-4 py-3 align-top text-xs">
                                <p className="tabular-nums font-semibold text-[#111827]">
                                  {item.current_open_admissions_count} currently open cycle
                                  {item.current_open_admissions_count === 1 ? '' : 's'}
                                </p>
                                <p className="text-[#4B5563]">
                                  Zero open cycles does not imply permanent absence.{' '}
                                  <Link
                                    to={`/admissions?institution_id=${item.institution.institution_id}`}
                                    className="font-medium text-[#14532D] hover:underline"
                                  >
                                    View admissions
                                  </Link>
                                </p>
                              </td>
                            ))}
                          </tr>
                          <tr className={rowClass(feesDiffers)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Fee Information
                            </th>
                            {compared.map((item) => (
                              <td key={item.institution.institution_id} className="space-y-1.5 px-4 py-3 align-top text-xs">
                                <p className="tabular-nums font-semibold text-[#111827]">
                                  {item.current_fee_schedules_count} current schedule
                                  {item.current_fee_schedules_count === 1 ? '' : 's'}
                                </p>
                                <p className="text-[#4B5563]">
                                  Total fees are not calculated.{' '}
                                  <Link
                                    to={`/fees?institution_id=${item.institution.institution_id}`}
                                    className="font-medium text-[#14532D] hover:underline"
                                  >
                                    Inspect fee schedules
                                  </Link>
                                </p>
                              </td>
                            ))}
                          </tr>
                          <tr className={rowClass(false)}>
                            <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                              Scholarships
                            </th>
                            {compared.map(({ institution }) => (
                              <td key={institution.institution_id} className="space-y-1 px-4 py-3 align-top text-xs text-[#6B7280]">
                                <p>Information unavailable in comparison summary.</p>
                                <Link
                                  to={`/scholarships?institution_id=${institution.institution_id}`}
                                  className="inline-block font-medium text-[#14532D] hover:underline"
                                >
                                  Inspect scholarships
                                </Link>
                              </td>
                            ))}
                          </tr>
                        </>
                      )}

                      {/* Group 5: Provenance & Caveats */}
                      <GroupHeader groupKey="provenance" title="Provenance & Caveats" />
                      {openGroups.provenance && (
                        <tr>
                          <th scope="row" className="sticky left-0 z-10 bg-[#F8FAF9] px-4 py-3 align-top text-xs font-medium text-[#4B5563]">
                            Provenance and Caveats
                          </th>
                          {compared.map((item) => (
                            <td key={item.institution.institution_id} className="space-y-2 px-4 py-3 align-top">
                              <CaveatList caveats={item.caveats} />
                              <ProvenanceNote provenance={item.institution.provenance} />
                            </td>
                          ))}
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>

                {/* Mobile Stacked Comparison Cards (Clear Attribute Labels) */}
                <div className="space-y-4 md:hidden">
                  {compared.map((item) => {
                    const { institution } = item;
                    const levelEntries = Object.entries(institution.program_counts_by_level);
                    return (
                      <Card key={institution.institution_id} className="space-y-3">
                        <div className="flex items-start justify-between gap-2 border-b border-[#E5E7EB] pb-3">
                          <div>
                            <h2 className="text-base font-semibold text-[#111827]">
                              <Link to={`/universities/${institution.slug}`} className="hover:text-[#14532D] hover:underline">
                                {institution.canonical_name}
                              </Link>
                            </h2>
                            <p className="text-xs text-[#4B5563]">
                              {[institution.city, formatProvinceTerritory(institution.province_territory)]
                                .filter(Boolean)
                                .join(', ')}
                            </p>
                          </div>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => handleRemoveId(institution.institution_id)}
                            aria-label={`Remove ${institution.canonical_name}`}
                          >
                            <X className="h-4 w-4" aria-hidden="true" />
                          </Button>
                        </div>

                        <dl className="grid gap-1.5 rounded-md border border-[#E5E7EB] bg-[#F8FAF9] p-3 text-xs">
                          <div className="flex justify-between gap-2">
                            <dt className="text-[#4B5563]">Sector / Type:</dt>
                            <dd className="font-medium capitalize text-[#111827]">
                              {institution.sector} · {institution.institution_type.replaceAll('_', ' ')}
                            </dd>
                          </div>
                          <div className="flex justify-between gap-2">
                            <dt className="text-[#4B5563]">Recognition:</dt>
                            <dd className="font-medium text-[#111827]">{institution.verification_status.replaceAll('_', ' ')}</dd>
                          </div>
                          <div className="flex justify-between gap-2">
                            <dt className="text-[#4B5563]">Campuses:</dt>
                            <dd className="tabular-nums font-medium text-[#111827]">{institution.campuses.length}</dd>
                          </div>
                          <div className="flex justify-between gap-2">
                            <dt className="text-[#4B5563]">Open Admissions:</dt>
                            <dd className="tabular-nums font-medium text-[#111827]">{item.current_open_admissions_count}</dd>
                          </div>
                          <div className="flex justify-between gap-2">
                            <dt className="text-[#4B5563]">Current Fee Schedules:</dt>
                            <dd className="tabular-nums font-medium text-[#111827]">{item.current_fee_schedules_count}</dd>
                          </div>
                          <div className="flex justify-between gap-2">
                            <dt className="text-[#4B5563]">Duration / Eligibility / Test:</dt>
                            <dd className="text-right text-[#6B7280]">Inspect program pages</dd>
                          </div>
                        </dl>

                        {levelEntries.length > 0 && (
                          <div className="flex flex-wrap gap-1.5">
                            {levelEntries.map(([lvl, cnt]) => (
                              <Badge key={lvl} variant="neutral" label={`${lvl}: ${cnt}`} className="tabular-nums" />
                            ))}
                          </div>
                        )}

                        <CaveatList caveats={item.caveats} />
                        <ProvenanceNote provenance={institution.provenance} />
                      </Card>
                    );
                  })}
                </div>
              </>
            );
          })()}
        </div>
      ) : null}
    </div>
  );
}
