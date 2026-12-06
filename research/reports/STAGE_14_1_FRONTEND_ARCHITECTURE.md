# Stage 14.1 — Frontend Architecture

**Project:** UniGuide Pakistan  
**Scope:** Stage 14.1 — Frontend Architecture, Design System & Project Foundation  
**Frontend Root:** `frontend/`

---

## 1. Technology Stack

| Layer | Package / Tool | Version Spec | Purpose |
| :--- | :--- | :--- | :--- |
| UI Library | `react`, `react-dom` | `^19.0.0` | Component rendering |
| Language | `typescript` | `~5.7.2` | Strict type safety (`strict: true`) |
| Bundler / Dev Server | `vite`, `@vitejs/plugin-react` | `^6.0.7`, `^4.3.4` | Fast HMR dev server & build pipeline |
| Styling | `tailwindcss`, `@tailwindcss/vite` | `^4.0.0` | Utility-first styling + CSS design tokens |
| Routing | `react-router-dom` | `^7.1.1` | Declarative client routing (`createBrowserRouter`) |
| Server State | `@tanstack/react-query` | `^5.62.7` | Caching, retry, and query invalidation |
| HTTP Client | `axios` | `^1.7.9` | Typed `/api/v1` requests and auth refresh |
| Forms & Validation | `react-hook-form`, `@hookform/resolvers`, `zod` | `^7.54.2`, `^3.9.1`, `^3.24.1` | Schema-validated search & auth forms |
| Icons | `lucide-react` | `^0.468.0` | Consistent UI iconography |
| Linting | `eslint`, `typescript-eslint` | `^9.17.0`, `^8.19.1` | Static code quality checks |

---

## 2. Directory Structure

```text
frontend/
├── .env.example
├── eslint.config.js
├── index.html
├── package.json
├── tsconfig.app.json
├── tsconfig.json
├── tsconfig.node.json
├── vite.config.ts
└── src/
    ├── main.tsx
    ├── vite-env.d.ts
    ├── api/                  # Axios client, normalized API errors, token storage
    ├── app/                  # App root & React Query provider
    ├── assets/               # Brand SVG logo
    ├── components/
    │   ├── feedback/         # ErrorBoundary
    │   └── ui/               # Reusable design-system primitives & state components
    ├── constants/            # Environment config & primary navigation links
    ├── features/
    │   └── auth/             # AuthContext & AuthProvider
    ├── hooks/                # useAuth & usePublicQueries
    ├── layouts/              # MainLayout (header, mobile drawer, main, footer)
    ├── pages/                # PlaceholderSectionPage & NotFoundPage
    ├── routes/               # createBrowserRouter route tree
    ├── schemas/              # Zod schemas for auth and search filters
    ├── services/             # publicApi, authApi, adminApi
    ├── styles/               # tokens.css & globals.css
    ├── types/                # TypeScript contracts matching FastAPI schemas
    └── utilities/            # cn class helper & PKR/date formatting helpers
```

---

## 3. Application Shell & Routing

- **Entrypoint:** `src/main.tsx` mounts `<App />` inside `React.StrictMode`.
- **Providers (`src/app/App.tsx`):** `ErrorBoundary` -> `QueryProvider` -> `AuthProvider` -> `RouterProvider` (`appRouter`).
- **Layout (`src/layouts/MainLayout.tsx`):** Sticky top navigation bar with brand logo, responsive desktop navigation, collapsible mobile navigation drawer, `<main>` container constrained to `--container-max` (`1280px`), and institutional footer.
- **Routes (`src/routes/router.tsx`):**
  - `/` (Home placeholder)
  - `/universities`
  - `/programs`
  - `/compare`
  - `/admissions`
  - `/scholarships`
  - `/career-guide`
  - `/methodology`
  - `*` (`NotFoundPage`)

All domain routes use `PlaceholderSectionPage` in Stage 14.1; full page implementations are deferred to Stage 14.2+.

---

## 4. Environment & Security Boundaries

- `src/constants/env.ts` reads only Vite `VITE_*` variables (`VITE_API_BASE_URL`, `VITE_APP_ENV`, `VITE_USE_SYNTHETIC_DEV_DATA`), defaulting `API_BASE_URL` to `http://127.0.0.1:8000/api/v1`.
- No secrets, PostgreSQL credentials, or backend admin tokens are embedded in frontend source files or `.env.example`.
- Access tokens are held in memory in `src/api/tokenStorage.ts`; refresh tokens use `sessionStorage` so credentials do not persist across browser sessions.
