import { forwardRef, type InputHTMLAttributes } from 'react';
import { cn } from '@/utilities/cn';

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(function Input(
  { label, error, id, className, ...props },
  ref,
) {
  const inputId = id ?? props.name;
  return (
    <div className="flex flex-col gap-1.5">
      {label && (
        <label htmlFor={inputId} className="text-sm font-medium text-[#111827]">
          {label}
        </label>
      )}
      <input
        ref={ref}
        id={inputId}
        className={cn(
          'h-10 w-full rounded-lg border bg-white px-3 text-sm text-[#111827] placeholder:text-[#4B5563] focus:border-[#14532D] focus:outline-none',
          error ? 'border-[#9E2424]' : 'border-[#E5E7EB]',
          className,
        )}
        {...props}
      />
      {error && <p className="text-xs text-[#9E2424]">{error}</p>}
    </div>
  );
});
