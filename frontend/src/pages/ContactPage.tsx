import { Link } from 'react-router-dom';
import { Info, Mail } from 'lucide-react';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Card } from '@/components/ui/Card';

export function ContactPage() {
  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Contact' }]} />

      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-[var(--color-primary)]">Contact & Data Corrections</h1>
        <p className="max-w-3xl text-sm text-[var(--color-text-secondary)]">
          Information about contacting the UniGuide Pakistan project team and reporting data discrepancies.
        </p>
      </div>

      <Card className="space-y-4">
        <h2 className="inline-flex items-center gap-2 text-lg font-semibold text-[var(--color-primary)]">
          <Mail className="h-5 w-5 text-[var(--color-accent-action)]" aria-hidden="true" />
          Public Contact Channel Status
        </h2>

        <div className="flex items-start gap-2 rounded-lg border border-[#C2DAE6] bg-[#EAF2F6] p-3.5 text-sm text-[#1D4E66]">
          <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <span>
            An official public email address, telephone number, or support desk channel has not yet been
            configured for this environment. No unverified contact details are displayed.
          </span>
        </div>

        <p className="text-sm text-[var(--color-text-secondary)]">
          To understand how official sources, verification statuses, and corrections are governed before
          publication, review the{' '}
          <Link to="/methodology#corrections" className="font-semibold text-[var(--color-accent-action)] hover:underline">
            Verification & Corrections Methodology
          </Link>
          .
        </p>
      </Card>
    </div>
  );
}
