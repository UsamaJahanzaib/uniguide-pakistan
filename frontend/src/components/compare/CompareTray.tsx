import { Link, useLocation } from 'react-router-dom';
import { GitCompare, X } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { MAX_COMPARE_INSTITUTIONS } from '@/features/compare/compareContextDef';
import { useCompareSelection } from '@/hooks/useCompareSelection';

export function CompareTray() {
  const { items, notice, removeInstitution, clearSelection, clearNotice, compareUrl } = useCompareSelection();
  const location = useLocation();

  if (items.length === 0 || location.pathname === '/compare') {
    return null;
  }

  return (
    <aside
      aria-label="University comparison tray"
      className="sticky bottom-0 z-20 border-t border-[#E5E7EB] bg-white/95 shadow-[0_-4px_12px_rgba(16,44,53,0.08)] backdrop-blur-xs"
    >
      <div className="mx-auto flex max-w-[1280px] flex-col gap-3 px-4 py-3 sm:px-6 lg:flex-row lg:items-center lg:justify-between">
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#111827]">
              <GitCompare className="h-4 w-4 text-[#14532D]" aria-hidden="true" />
              Compare ({items.length}/{MAX_COMPARE_INSTITUTIONS})
            </span>
            {items.length < 2 && (
              <span className="text-xs text-[#4B5563]">Select at least 2 universities to compare.</span>
            )}
            {notice && (
              <span role="status" className="text-xs font-medium text-[#8A5A00]">
                {notice}{' '}
                <button type="button" onClick={clearNotice} className="underline">
                  Dismiss
                </button>
              </span>
            )}
          </div>

          <div className="flex flex-wrap gap-1.5">
            {items.map((item) => (
              <span
                key={item.institution_id}
                className="inline-flex items-center gap-1.5 rounded-full border border-[#E5E7EB] bg-[#F8FAF9] px-2.5 py-1 text-xs font-medium text-[#111827]"
              >
                <span>{item.canonical_name}</span>
                <button
                  type="button"
                  onClick={() => removeInstitution(item.institution_id)}
                  aria-label={`Remove ${item.canonical_name} from comparison`}
                  className="rounded-full p-0.5 text-[#4B5563] hover:bg-[#E5E7EB] hover:text-[#111827]"
                >
                  <X className="h-3 w-3" aria-hidden="true" />
                </button>
              </span>
            ))}
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-2">
          <Button variant="ghost" size="sm" onClick={clearSelection}>
            Clear All
          </Button>
          <Link
            to={compareUrl}
            className="inline-flex h-8 items-center justify-center gap-1.5 rounded-md bg-[#14532D] px-3 text-xs font-medium text-white transition-colors hover:bg-[#166534]"
          >
            Open Comparison
          </Link>
        </div>
      </div>
    </aside>
  );
}
