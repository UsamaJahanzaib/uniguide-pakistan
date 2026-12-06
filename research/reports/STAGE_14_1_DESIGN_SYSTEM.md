# Stage 14.1 — Design System

**Project:** UniGuide Pakistan  
**Source of Truth:** `UI_UX_GUIDELINES.md`  
**Implementation:** `frontend/src/styles/tokens.css`, `frontend/src/styles/globals.css`, `frontend/src/components/ui/*`

---

## 1. Design Tokens (`src/styles/tokens.css`)

### Color Palette
- **Primary Brand:** `--color-primary: #102C35` (Deep Teal), `--color-primary-hover: #173D49`
- **Action Accent:** `--color-accent-action: #367E75`, `--color-accent-action-hover: #2B655E`
- **Gold Accent:** `--color-accent-gold: #D9B45B`, `--color-accent-gold-soft: #FBF5E6`
- **Neutrals:**
  - `--color-bg: #F4F6F5`
  - `--color-surface: #FFFFFF`
  - `--color-surface-subtle: #FAFBF9`
  - `--color-text-primary: #172A30`
  - `--color-text-secondary: #64747A`
  - `--color-border: #E2E8E7`

### Semantic Status Tokens
- **Verified:** `--color-verified-bg: #E7F5EF`, `--color-verified-text: #156247`
- **Warning / Caveat:** `--color-warning-bg: #FEF6E6`, `--color-warning-text: #8A5A00`
- **Danger / Error:** `--color-danger-bg: #FDECEC`, `--color-danger-text: #9E2424`
- **Info:** `--color-info-bg: #EAF2F6`, `--color-info-text: #1D4E66`

### Typography, Radii, Shadows & Layout
- **Fonts:** `--font-sans` (`Inter`), `--font-display` (`Plus Jakarta Sans`)
- **Radii:** `--radius-sm: 0.375rem`, `--radius-md: 0.5rem`, `--radius-lg: 0.75rem`, `--radius-xl: 1rem`
- **Shadows:** `--shadow-sm`, `--shadow-md`, `--shadow-lg` tinted with `rgba(16, 44, 53, ...)`
- **Container:** `--container-max: 1280px`

---

## 2. Reusable UI Component Inventory (`src/components/ui/`)

| Component File | Exported Primitives | Notes |
| :--- | :--- | :--- |
| `Button.tsx` | `Button` | Variants (`primary`, `secondary`, `outline`, `ghost`, `danger`), sizes, loading state |
| `Input.tsx` | `Input` | Labeled text input with error & helper text support |
| `SearchField.tsx` | `SearchField` | Search icon, input, and clear button |
| `Select.tsx` | `Select` | Accessible select dropdown with label & error state |
| `Card.tsx` | `Card`, `CardHeader`, `CardTitle`, `CardContent` | Surface container with consistent border & padding |
| `Badge.tsx` | `Badge` | Semantic status badges (`verified`, `warning`, `danger`, `info`, `neutral`) |
| `Tabs.tsx` | `Tabs` | Controlled tab list and panels |
| `Table.tsx` | `Table` | Typed column-driven data table |
| `Pagination.tsx` | `Pagination` | Page navigation controls |
| `Breadcrumbs.tsx` | `Breadcrumbs` | Route breadcrumb trail |
| `Modal.tsx` | `Modal` | Accessible dialog overlay with Escape/backdrop close |
| `Dropdown.tsx` | `Dropdown` | Triggered action menu |
| `States.tsx` | `LoadingState`, `EmptyState`, `ErrorState`, `Skeleton` | Standardized async UI states |

---

## 3. Accessibility & Responsiveness

- Focus-visible rings, semantic HTML landmarks (`header`, `nav`, `main`, `footer`), and ARIA labels on interactive controls.
- Mobile-first responsive breakpoints (`md`, `lg`) in `MainLayout.tsx` with a collapsible mobile navigation drawer.
