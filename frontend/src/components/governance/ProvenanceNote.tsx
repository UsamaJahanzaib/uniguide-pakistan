import { ExternalLink, ShieldAlert, ShieldCheck } from 'lucide-react';
import type { ProvenanceRef } from '@/types/api';
import { formatDate } from '@/utilities/format';

export function ProvenanceNote({ provenance }: { provenance: ProvenanceRef }) {
  const isVerified = provenance.provenance_status === 'verified' && Boolean(provenance.source_url);

  return (
    <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-[#4B5563]">
      <span className="inline-flex items-center gap-1 font-medium text-[#111827]">
        {isVerified ? (
          <ShieldCheck className="h-3.5 w-3.5 text-[#166534]" aria-hidden="true" />
        ) : (
          <ShieldAlert className="h-3.5 w-3.5 text-[#8A5A00]" aria-hidden="true" />
        )}
        {isVerified ? 'Official source cited' : 'Source citation unavailable'}
      </span>
      {provenance.retrieved_at && <span>Retrieved {formatDate(provenance.retrieved_at)}</span>}
      {provenance.source_url && (
        <a
          href={provenance.source_url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1 font-medium text-[#14532D] hover:underline"
        >
          View official source
          <ExternalLink className="h-3 w-3" aria-hidden="true" />
        </a>
      )}
    </div>
  );
}
