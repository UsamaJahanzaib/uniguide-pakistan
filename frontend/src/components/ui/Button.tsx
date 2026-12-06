import type { ButtonHTMLAttributes } from 'react';
import { cn } from '@/utilities/cn';

type Variant = 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger';
type Size = 'sm' | 'md' | 'lg';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
}

const variantClasses: Record<Variant, string> = {
  primary: 'bg-[#14532D] text-white hover:bg-[#166534] shadow-[0_1px_2px_rgba(17,24,39,0.04)]',
  secondary: 'bg-[#15803D] text-white hover:bg-[#166534] shadow-[0_1px_2px_rgba(17,24,39,0.04)]',
  outline: 'border border-[#D1D5DB] bg-white text-[#111827] hover:bg-[#F8FAF9] hover:border-[#9CA3AF]',
  ghost: 'text-[#14532D] hover:bg-[#F0FDF4]',
  danger: 'bg-[#991B1B] text-white hover:bg-[#7F1D1D]',
};

const sizeClasses: Record<Size, string> = {
  sm: 'h-8 px-3 text-xs rounded-md',
  md: 'h-10 px-4 text-sm rounded-md',
  lg: 'h-11 px-5 text-sm rounded-md',
};

export function Button({
  variant = 'primary',
  size = 'md',
  className,
  type = 'button',
  ...props
}: ButtonProps) {
  return (
    <button
      type={type}
      className={cn(
        'inline-flex items-center justify-center gap-2 font-medium transition-colors whitespace-nowrap disabled:pointer-events-none disabled:opacity-50',
        variantClasses[variant],
        sizeClasses[size],
        className,
      )}
      {...props}
    />
  );
}
