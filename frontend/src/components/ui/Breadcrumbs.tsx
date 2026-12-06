import { Link } from 'react-router-dom';
import { ChevronRight } from 'lucide-react';

export interface BreadcrumbItem {
  label: string;
  to?: string;
}

export function Breadcrumbs({ items }: { items: BreadcrumbItem[] }) {
  return (
    <nav aria-label="Breadcrumb" className="mb-4 flex flex-wrap items-center gap-1.5 text-sm text-[#4B5563]">
      {items.map((item, idx) => {
        const isLast = idx === items.length - 1;
        return (
          <span key={item.label} className="inline-flex items-center gap-1.5">
            {idx > 0 && <ChevronRight className="h-3.5 w-3.5" aria-hidden="true" />}
            {item.to && !isLast ? (
              <Link to={item.to} className="hover:text-[#111827] hover:underline">
                {item.label}
              </Link>
            ) : (
              <span className={isLast ? 'font-medium text-[#111827]' : undefined}>{item.label}</span>
            )}
          </span>
        );
      })}
    </nav>
  );
}
