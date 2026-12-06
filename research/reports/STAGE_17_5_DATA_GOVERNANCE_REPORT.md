# Stage 17.5 — Data Governance Report

**Date:** 2026-12-05

---

## 1. Governance Controls Verified
- **Public vs Preview Isolation:** Production builds enforce `VITE_ENABLE_PREVIEW_MODE=false` (`resolveEnv` in `env.ts`), routing all career guidance calls strictly to `/api/v1/public/career-guidance/*` (`published_*` views). Development preview mode routes to `/api/v1/preview/career-guidance/*` and visibly renders **Development Preview Mode Active** banners on both the landing page and results view.
- **`UNKNOWN` Preservation:** Unstructured DB rules (`structured_criteria = null`) render explicitly as `INSUFFICIENT INFORMATION (UNVERIFIED)` with exact counts of unknown requirements; never converted to `ELIGIBLE`.
- **Non-Guarantee Disclosure:** Both the landing page and every recommendation card display explicit eligibility-vs-admission-guarantee disclaimers.
- **Zero Persistence & Zero DB Mutation:** Student profile inputs live only in React component state (`CareerGuidanceWizard`); no student profiles are persisted, and no real university records, publication states, or unapproved Stage 17.3.1 corrections were modified.
