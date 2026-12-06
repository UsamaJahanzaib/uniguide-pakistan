import { Badge } from '@/components/ui/Badge';
import { Card } from '@/components/ui/Card';

export function PlaceholderSectionPage({
  title,
  description,
  stageLabel = 'Stage 14.1 Foundation Route',
}: {
  title: string;
  description: string;
  stageLabel?: string;
}) {
  return (
    <Card className="space-y-3">
      <Badge variant="neutral" label={stageLabel} />
      <h1 className="text-2xl font-bold text-[#111827]">{title}</h1>
      <p className="max-w-2xl text-sm text-[#4B5563]">{description}</p>
    </Card>
  );
}
