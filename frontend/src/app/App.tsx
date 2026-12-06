import { RouterProvider } from 'react-router-dom';
import { ErrorBoundary } from '@/components/feedback/ErrorBoundary';
import { AuthProvider } from '@/features/auth/AuthContext';
import { CompareProvider } from '@/features/compare/CompareContext';
import { appRouter } from '@/routes/router';
import { QueryProvider } from './QueryProvider';

export function App() {
  return (
    <ErrorBoundary>
      <QueryProvider>
        <AuthProvider>
          <CompareProvider>
            <RouterProvider router={appRouter} />
          </CompareProvider>
        </AuthProvider>
      </QueryProvider>
    </ErrorBoundary>
  );
}
