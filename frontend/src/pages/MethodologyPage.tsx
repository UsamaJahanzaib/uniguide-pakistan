import { AlertTriangle, CheckCircle2, FileCheck2, ShieldCheck } from 'lucide-react';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Card } from '@/components/ui/Card';

export function MethodologyPage() {
  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'About & Methodology' }]} />

      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-[var(--color-primary)]">
          Verification & Data Methodology
        </h1>
        <p className="max-w-3xl text-sm text-[var(--color-text-secondary)]">
          UniGuide Pakistan publishes structured higher-education records backed by official institutional
          and regulatory sources. Records are not guaranteed to be complete or perpetually current; every
          view surfaces source provenance and explicit caveats.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card className="space-y-2">
          <h2 className="inline-flex items-center gap-2 text-lg font-semibold text-[var(--color-primary)]">
            <FileCheck2 className="h-5 w-5 text-[var(--color-accent-action)]" aria-hidden="true" />
            Source Collection & Provenance
          </h2>
          <p className="text-sm leading-relaxed text-[var(--color-text-secondary)]">
            Records are collected from official university websites, prospectuses, and statutory regulator
            directories. Each published record preserves its source URL, retrieval timestamp, and
            provenance status (`verified`, `source_unavailable`, or `source_inaccessible`).
          </p>
        </Card>

        <Card className="space-y-2">
          <h2 className="inline-flex items-center gap-2 text-lg font-semibold text-[var(--color-primary)]">
            <ShieldCheck className="h-5 w-5 text-[var(--color-accent-action)]" aria-hidden="true" />
            Institution vs. Campus Recognition
          </h2>
          <p className="text-sm leading-relaxed text-[var(--color-text-secondary)]">
            University charter status does not automatically verify sub-campuses or affiliated colleges.
            Campuses carry explicit HEC recognition labels and unresolved campus offerings are flagged
            rather than silently linked.
          </p>
        </Card>

        <Card className="space-y-2">
          <h2 className="inline-flex items-center gap-2 text-lg font-semibold text-[var(--color-primary)]">
            <CheckCircle2 className="h-5 w-5 text-[var(--color-accent-action)]" aria-hidden="true" />
            Program Accreditation & Eligibility
          </h2>
          <p className="text-sm leading-relaxed text-[var(--color-text-secondary)]">
            Professional council accreditation (e.g., PEC, NCEAC, PMDC) is tracked independently from
            university recognition. Undated accreditations carry caution notices, and minimum eligibility
            thresholds do not guarantee admission or reflect final merit cutoffs.
          </p>
        </Card>

        <Card className="space-y-2">
          <h2 className="inline-flex items-center gap-2 text-lg font-semibold text-[var(--color-primary)]">
            <AlertTriangle className="h-5 w-5 text-[#8A5A00]" aria-hidden="true" />
            Current, Historical & Uncertain Records
          </h2>
          <p className="text-sm leading-relaxed text-[var(--color-text-secondary)]">
            Historical admission cycles, stale open claims, undated fee schedules, and unknown scholarship
            availabilities are labeled explicitly and never presented as verified current opportunities.
          </p>
        </Card>
      </div>

      <Card id="corrections" className="space-y-3 scroll-mt-20">
        <h2 className="text-xl font-bold text-[var(--color-primary)]">
          Corrections, Review & Publication Safeguards
        </h2>
        <p className="text-sm leading-relaxed text-[var(--color-text-primary)]">
          Public student routes read strictly from published database views. Draft records, pending
          research revisions, and unapproved entries are excluded from public endpoints. Updates follow
          a controlled submission, independent human review, and approval workflow with immutable audit
          logging before publication.
        </p>
        <p className="text-xs text-[var(--color-text-secondary)]">
          Missing evidence is never treated as proof of non-recognition. Always confirm time-sensitive
          deadlines and fee notices on the official university portal cited in each record&apos;s provenance.
        </p>
      </Card>
    </div>
  );
}
