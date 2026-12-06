import { Lock } from 'lucide-react';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Card } from '@/components/ui/Card';

export function PrivacyPage() {
  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Privacy Policy' }]} />

      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-[var(--color-primary)]">Privacy Information</h1>
        <p className="max-w-3xl text-sm text-[var(--color-text-secondary)]">
          Summary of browser storage and API transmission behavior implemented in the UniGuide Pakistan
          frontend.
        </p>
      </div>

      <Card className="space-y-4">
        <h2 className="inline-flex items-center gap-2 text-lg font-semibold text-[var(--color-primary)]">
          <Lock className="h-5 w-5 text-[var(--color-accent-action)]" aria-hidden="true" />
          What the Public Frontend Stores & Transmits
        </h2>

        <ul className="list-disc space-y-2 pl-5 text-sm text-[var(--color-text-primary)]">
          <li>
            <strong>Public Browsing:</strong> Searching universities, programs, admissions, fees,
            scholarships, and comparisons does not require user registration or login.
          </li>
          <li>
            <strong>Browser Session Storage:</strong> Selected comparison university IDs
            (`uniguide_compare_selection`) are stored in browser `sessionStorage` so selections persist
            during your tab session and clear when the session ends.
          </li>
          <li>
            <strong>Staff Authentication Storage:</strong> Authenticated editorial sessions (when used)
            keep access tokens in memory and refresh tokens in `sessionStorage` (`uniguide_refresh_token`).
          </li>
          <li>
            <strong>API Requests:</strong> Search queries and filter parameters are sent to the configured
            UniGuide API endpoint with diagnostic `X-Request-ID` headers. The frontend does not include
            third-party advertising trackers or analytics scripts.
          </li>
        </ul>

        <p className="rounded-lg border border-[var(--color-border)] bg-[var(--color-surface-subtle)] p-3 text-xs text-[var(--color-text-secondary)]">
          Formal legal-entity disclosures, retention schedules, and designated privacy-contact details
          are pending owner and legal approval.
        </p>
      </Card>
    </div>
  );
}
