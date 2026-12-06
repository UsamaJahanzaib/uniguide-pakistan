import type { ReactNode } from 'react';
import { AlertTriangle, CheckCircle2, Clock, HelpCircle, ShieldCheck, XCircle } from 'lucide-react';
import { cn } from '@/utilities/cn';

export type BadgeVariant =
  | 'hec_recognized'
  | 'program_accredited'
  | 'conditional'
  | 'historical'
  | 'unverified'
  | 'restricted'
  | 'neutral';

const variantStyles: Record<BadgeVariant, string> = {
  hec_recognized: 'bg-[#F0FDF4] text-[#166534] border-[#BBF7D0]',
  program_accredited: 'bg-[#F0FDF4] text-[#14532D] border-[#BBF7D0]',
  conditional: 'bg-[#FFFBEB] text-[#92400E] border-[#FDE68A]',
  historical: 'bg-[#F3F4F6] text-[#4B5563] border-[#E5E7EB]',
  unverified: 'bg-[#FFFBEB] text-[#92400E] border-[#FDE68A]',
  restricted: 'bg-[#FEF2F2] text-[#991B1B] border-[#FECACA]',
  neutral: 'bg-[#F8FAF9] text-[#374151] border-[#E5E7EB]',
};

const variantIcons: Record<BadgeVariant, ReactNode> = {
  hec_recognized: <ShieldCheck className="h-3 w-3" aria-hidden="true" />,
  program_accredited: <CheckCircle2 className="h-3 w-3" aria-hidden="true" />,
  conditional: <AlertTriangle className="h-3 w-3" aria-hidden="true" />,
  historical: <Clock className="h-3 w-3" aria-hidden="true" />,
  unverified: <HelpCircle className="h-3 w-3" aria-hidden="true" />,
  restricted: <XCircle className="h-3 w-3" aria-hidden="true" />,
  neutral: null,
};

export interface BadgeProps {
  variant?: BadgeVariant;
  label: string;
  ariaLabel?: string;
  className?: string;
}

export function Badge({ variant = 'neutral', label, ariaLabel, className }: BadgeProps) {
  return (
    <span
      role="status"
      aria-label={ariaLabel ?? label}
      className={cn(
        'inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium whitespace-nowrap',
        variantStyles[variant],
        className,
      )}
    >
      {variantIcons[variant]}
      <span>{label}</span>
    </span>
  );
}
