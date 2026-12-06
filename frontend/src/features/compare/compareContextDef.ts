import { createContext } from 'react';

export const MAX_COMPARE_INSTITUTIONS = 3;

export interface CompareSelectionItem {
  institution_id: string;
  canonical_name: string;
  slug: string;
}

export interface CompareContextValue {
  items: CompareSelectionItem[];
  notice: string | null;
  isSelected: (institutionId: string) => boolean;
  addInstitution: (item: CompareSelectionItem) => boolean;
  removeInstitution: (institutionId: string) => void;
  clearSelection: () => void;
  clearNotice: () => void;
  compareUrl: string;
}

export const CompareContext = createContext<CompareContextValue | null>(null);
