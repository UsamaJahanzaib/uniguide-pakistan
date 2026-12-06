import type { ReactNode } from 'react';
import { AlertCircle, Inbox, Loader2 } from 'lucide-react';
import { cn } from '@/utilities/cn';
import { Button } from './Button';

export function Skeleton({ className }: { className?: string }) {
  return <div className={cn('animate-pulse rounded-md bg-[#E5E7EB]/70', className)} aria-hidden="true" />;
}

export function LoadingState({ message = 'Loading verified records...' }: { message?: string }) {
  return (
    <div role="status" className="flex flex-col items-center justify-center gap-3 rounded-xl border border-[var(--color-border)] bg-[var(--color-surface)] p-10 text-center">
      <Loader2 className="h-6 w-6 animate-spin text-[var(--color-accent-action)]" aria-hidden="true" />
      <p className="text-sm text-[var(--color-text-secondary)]">{message}</p>
    </div>
  );
}

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 rounded-xl border border-[var(--color-border)] bg-[var(--color-surface)] p-10 text-center">
      <Inbox className="h-8 w-8 text-[var(--color-text-secondary)]" aria-hidden="true" />
      <h3 className="text-base font-semibold text-[var(--color-text-primary)]">{title}</h3>
      <p className="max-w-md text-sm text-[var(--color-text-secondary)]">{description}</p>
      {action}
    </div>
  );
}

export function ErrorState({
  title = 'Unable to load data',
  message,
  onRetry,
}: {
  title?: string;
  message: string;
  onRetry?: () => void;
}) {
  return (
    <div role="alert" className="flex flex-col items-center justify-center gap-3 rounded-xl border border-[#F5C2C2] bg-[var(--color-danger-bg)] p-8 text-center">
      <AlertCircle className="h-7 w-7 text-[var(--color-danger-text)]" aria-hidden="true" />
      <h3 className="text-base font-semibold text-[var(--color-danger-text)]">{title}</h3>
      <p className="max-w-md text-sm text-[var(--color-text-primary)]">{message}</p>
      {onRetry && (
        <Button variant="outline" size="sm" onClick={onRetry}>
          Try again
        </Button>
      )}
    </div>
  );
}
