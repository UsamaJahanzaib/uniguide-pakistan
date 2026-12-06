# Stage 8A — Cleanup & Final Database State Report

## Cleanup Actions Executed on `uniguide_test_6b`
- Deleted synthetic `entity_revisions`, `change_log` entries for synthetic IDs, synthetic `institutions` (`id1`, `id2`), and synthetic `user_sessions`.
- Deactivated synthetic test `users` (`is_active = FALSE`) rather than deleting them, because append-only `audit_events` (`18` preserved rows) references `users.user_id` with `ON DELETE RESTRICT` and blocks `DELETE` via trigger.

## Post-Cleanup Verification
- `institutions` total: **`285`** (all `285` real institutions untouched)
- `institutions` in `publication_state = 'draft'`: **`285`** (`0` published)
- `published_institutions` view count: **`0`**
- Live HTTP `GET /api/v1/public/universities`: **`total = 0`**

**Verdict:** **PASS**
