import type { InputHTMLAttributes } from 'react';
import { Search, X } from 'lucide-react';
import { cn } from '@/utilities/cn';

export interface SearchFieldProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  onClear?: () => void;
}

export function SearchField({ className, value, onClear, ...props }: SearchFieldProps) {
  return (
    <div className={cn('relative flex items-center', className)}>
      <Search className="pointer-events-none absolute left-3 h-4 w-4 text-[#4B5563]" aria-hidden="true" />
      <input
        type="search"
        value={value}
        className="h-10 w-full rounded-lg border border-[#E5E7EB] bg-white pl-9 pr-9 text-sm text-[#111827] placeholder:text-[#4B5563] focus:border-[#14532D] focus:outline-none"
        {...props}
      />
      {Boolean(value) && onClear && (
        <button
          type="button"
          onClick={onClear}
          aria-label="Clear search"
          className="absolute right-2.5 rounded p-1 text-[#4B5563] hover:text-[#111827]"
        >
          <X className="h-3.5 w-3.5" />
        </button>
      )}
    </div>
  );
}
