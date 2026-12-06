import type { HTMLAttributes } from 'react';
import { cn } from '@/utilities/cn';

export function Card({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        'rounded-lg border border-[#E5E7EB] bg-white p-5 shadow-[0_1px_2px_rgba(17,24,39,0.03)]',
        className,
      )}
      {...props}
    />
  );
}
