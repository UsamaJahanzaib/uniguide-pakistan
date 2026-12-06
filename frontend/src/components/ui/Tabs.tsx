import { useState, type ReactNode } from 'react';
import { cn } from '@/utilities/cn';

export interface TabItem {
  id: string;
  label: string;
  content: ReactNode;
}

export function Tabs({ items, defaultTabId }: { items: TabItem[]; defaultTabId?: string }) {
  const [activeId, setActiveId] = useState(defaultTabId ?? items[0]?.id ?? '');
  const current = items.find((i) => i.id === activeId) ?? items[0];

  return (
    <div>
      <div role="tablist" className="flex flex-wrap gap-1 border-b border-[#E5E7EB]">
        {items.map((item) => {
          const isActive = item.id === current?.id;
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={isActive}
              onClick={() => setActiveId(item.id)}
              className={cn(
                'px-4 py-2.5 text-sm font-medium transition-colors border-b-2 -mb-px',
                isActive
                  ? 'border-[#14532D] text-[#14532D] font-semibold'
                  : 'border-transparent text-[#4B5563] hover:text-[#111827]',
              )}
            >
              {item.label}
            </button>
          );
        })}
      </div>
      {current && (
        <div role="tabpanel" className="pt-4">
          {current.content}
        </div>
      )}
    </div>
  );
}
