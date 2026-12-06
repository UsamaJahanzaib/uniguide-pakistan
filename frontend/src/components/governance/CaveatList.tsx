import { AlertTriangle, Info } from 'lucide-react';
import type { CaveatItem } from '@/types/api';
import { cn } from '@/utilities/cn';

export function CaveatList({ caveats, className }: { caveats: CaveatItem[]; className?: string }) {
  if (!caveats.length) return null;

  return (
    <ul className={cn('space-y-1.5', className)} aria-label="Verification caveats">
      {caveats.map((cav, idx) => {
        const isWarning = cav.severity === 'warning';
        return (
          <li
            key={`${cav.code}-${idx}`}
            className={cn(
              'flex items-start gap-2 rounded-lg border px-3 py-2 text-xs',
              isWarning
                ? 'border-[#F3DCAB] bg-[#FEF6E6] text-[#8A5A00]'
                : 'border-[#C2DAE6] bg-[#EAF2F6] text-[#1D4E66]',
            )}
          >
            {isWarning ? (
              <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden="true" />
            ) : (
              <Info className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden="true" />
            )}
            <span>{cav.message}</span>
          </li>
        );
      })}
    </ul>
  );
}
