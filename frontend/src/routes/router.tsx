import { lazy, Suspense, type ReactNode } from 'react';
import { createBrowserRouter } from 'react-router-dom';
import { LoadingState } from '@/components/ui/States';
import { MainLayout } from '@/layouts/MainLayout';

const MeritsPage = lazy(() => import('@/pages/MeritsPage'));
const RankingsPage = lazy(() => import('@/pages/RankingsPage'));
const HomePage = lazy(() => import('@/pages/HomePage').then((m) => ({ default: m.HomePage })));
const UniversitiesPage = lazy(() =>
  import('@/pages/UniversitiesPage').then((m) => ({ default: m.UniversitiesPage })),
);
const UniversityProfilePage = lazy(() =>
  import('@/pages/UniversityProfilePage').then((m) => ({ default: m.UniversityProfilePage })),
);
const ProgramsPage = lazy(() =>
  import('@/pages/ProgramsPage').then((m) => ({ default: m.ProgramsPage })),
);
const ProgramDetailPage = lazy(() =>
  import('@/pages/ProgramDetailPage').then((m) => ({ default: m.ProgramDetailPage })),
);
const ComparePage = lazy(() =>
  import('@/pages/ComparePage').then((m) => ({ default: m.ComparePage })),
);
const AdmissionsPage = lazy(() =>
  import('@/pages/AdmissionsPage').then((m) => ({ default: m.AdmissionsPage })),
);
const FeesPage = lazy(() => import('@/pages/FeesPage').then((m) => ({ default: m.FeesPage })));
const ScholarshipsPage = lazy(() =>
  import('@/pages/ScholarshipsPage').then((m) => ({ default: m.ScholarshipsPage })),
);
const MethodologyPage = lazy(() =>
  import('@/pages/MethodologyPage').then((m) => ({ default: m.MethodologyPage })),
);
const CareerGuidePage = lazy(() =>
  import('@/pages/CareerGuidePage').then((m) => ({ default: m.CareerGuidePage })),
);
const PrivacyPage = lazy(() =>
  import('@/pages/PrivacyPage').then((m) => ({ default: m.PrivacyPage })),
);
const ContactPage = lazy(() =>
  import('@/pages/ContactPage').then((m) => ({ default: m.ContactPage })),
);
const AdminLoginPage = lazy(() =>
  import('@/pages/AdminLoginPage').then((m) => ({ default: m.AdminLoginPage })),
);
const AdminReviewPage = lazy(() =>
  import('@/pages/AdminReviewPage').then((m) => ({ default: m.AdminReviewPage })),
);
const NotFoundPage = lazy(() =>
  import('@/pages/NotFoundPage').then((m) => ({ default: m.NotFoundPage })),
);

function withSuspense(node: ReactNode) {
  return <Suspense fallback={<LoadingState message="Loading page..." />}>{node}</Suspense>;
}

export const appRouter = createBrowserRouter([
  {
    path: '/',
    element: <MainLayout />,
    children: [
      { index: true, element: withSuspense(<HomePage />) },
      { path: 'universities', element: withSuspense(<UniversitiesPage />) },
      { path: 'universities/:slug', element: withSuspense(<UniversityProfilePage />) },
      { path: 'programs', element: withSuspense(<ProgramsPage />) },
      { path: 'programs/:programId', element: withSuspense(<ProgramDetailPage />) },
      { path: 'compare', element: withSuspense(<ComparePage />) },
      { path: 'admissions', element: withSuspense(<AdmissionsPage />) },
      { path: 'fees', element: withSuspense(<FeesPage />) },
      { path: 'scholarships', element: withSuspense(<ScholarshipsPage />) },
      { path: 'career-guide', element: withSuspense(<CareerGuidePage />) },
      { path: 'rankings', element: withSuspense(<RankingsPage />) },
      { path: 'merits', element: withSuspense(<MeritsPage />) },
      { path: 'methodology', element: withSuspense(<MethodologyPage />) },
      { path: 'privacy', element: withSuspense(<PrivacyPage />) },
      { path: 'contact', element: withSuspense(<ContactPage />) },
      { path: 'admin/login', element: withSuspense(<AdminLoginPage />) },
      { path: 'admin/review', element: withSuspense(<AdminReviewPage />) },
      { path: '*', element: withSuspense(<NotFoundPage />) },
    ],
  },
]);
