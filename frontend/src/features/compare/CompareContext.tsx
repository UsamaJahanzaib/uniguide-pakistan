import { useCallback, useMemo, useState, type ReactNode } from 'react';
import {
  CompareContext,
  MAX_COMPARE_INSTITUTIONS,
  type CompareSelectionItem,
} from '@/features/compare/compareContextDef';

const STORAGE_KEY = 'uniguide_compare_selection';

function loadInitialSelection(): CompareSelectionItem[] {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    const seen = new Set<string>();
    const clean: CompareSelectionItem[] = [];
    for (const entry of parsed) {
      if (
        entry &&
        typeof entry.institution_id === 'string' &&
        typeof entry.canonical_name === 'string' &&
        typeof entry.slug === 'string' &&
        !seen.has(entry.institution_id)
      ) {
        seen.add(entry.institution_id);
        clean.push({
          institution_id: entry.institution_id,
          canonical_name: entry.canonical_name,
          slug: entry.slug,
        });
      }
      if (clean.length >= MAX_COMPARE_INSTITUTIONS) break;
    }
    return clean;
  } catch {
    return [];
  }
}

function persistSelection(items: CompareSelectionItem[]) {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(items));
  } catch {
    // Ignore storage errors
  }
}

export function CompareProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<CompareSelectionItem[]>(loadInitialSelection);
  const [notice, setNotice] = useState<string | null>(null);

  const isSelected = useCallback(
    (institutionId: string) => items.some((item) => item.institution_id === institutionId),
    [items],
  );

  const addInstitution = useCallback((candidate: CompareSelectionItem): boolean => {
    let added = false;
    setItems((prev) => {
      if (prev.some((x) => x.institution_id === candidate.institution_id)) {
        setNotice(`${candidate.canonical_name} is already in your comparison list.`);
        return prev;
      }
      if (prev.length >= MAX_COMPARE_INSTITUTIONS) {
        setNotice(`You can compare up to ${MAX_COMPARE_INSTITUTIONS} universities at a time.`);
        return prev;
      }
      const next = [...prev, candidate];
      persistSelection(next);
      setNotice(null);
      added = true;
      return next;
    });
    return added;
  }, []);

  const removeInstitution = useCallback((institutionId: string) => {
    setItems((prev) => {
      const next = prev.filter((x) => x.institution_id !== institutionId);
      persistSelection(next);
      return next;
    });
    setNotice(null);
  }, []);

  const clearSelection = useCallback(() => {
    setItems([]);
    persistSelection([]);
    setNotice(null);
  }, []);

  const clearNotice = useCallback(() => setNotice(null), []);

  const compareUrl = useMemo(() => {
    if (items.length === 0) return '/compare';
    return `/compare?institutions=${items.map((i) => i.institution_id).join(',')}`;
  }, [items]);

  return (
    <CompareContext.Provider
      value={{
        items,
        notice,
        isSelected,
        addInstitution,
        removeInstitution,
        clearSelection,
        clearNotice,
        compareUrl,
      }}
    >
      {children}
    </CompareContext.Provider>
  );
}
