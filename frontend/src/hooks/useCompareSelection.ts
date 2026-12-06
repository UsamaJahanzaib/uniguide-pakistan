import { useContext } from 'react';
import { CompareContext, type CompareContextValue } from '@/features/compare/compareContextDef';

export function useCompareSelection(): CompareContextValue {
  const ctx = useContext(CompareContext);
  if (!ctx) {
    throw new Error('useCompareSelection must be used within a CompareProvider.');
  }
  return ctx;
}
