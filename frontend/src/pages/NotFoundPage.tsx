import { Link } from 'react-router-dom';
import { Card } from '@/components/ui/Card';

export function NotFoundPage() {
  return (
    <Card className="mx-auto max-w-lg py-12 text-center">
      <p className="text-sm font-semibold uppercase tracking-wider text-[#14532D]">404</p>
      <h1 className="mt-2 text-2xl font-bold text-[#111827]">Page not found</h1>
      <p className="mt-2 text-sm text-[#4B5563]">
        The page you requested does not exist or has been moved.
      </p>
      <div className="mt-6">
        <Link
          to="/"
          className="inline-flex h-10 items-center justify-center rounded-lg bg-[#111827] px-4 text-sm font-medium text-white transition-colors hover:bg-[#166534]"
        >
          Return Home
        </Link>
      </div>
    </Card>
  );
}
