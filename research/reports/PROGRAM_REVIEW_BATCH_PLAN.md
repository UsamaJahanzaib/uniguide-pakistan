# Program Review Batch Plan (Stage 22)

**Date:** 2026-12-06  
**Scope:** `7,208` valid distinct programs (`2,506` DB + `4,702` Stage 19 + recovery) and `397` potential duplicate groups (`139` DB + `258` Stage 19).

---

## Phased Human-Review Batching Rules
1. **Do NOT bulk-submit or bulk-approve all `7,208` programs at once.**
2. **Batch Sizing:** Group proposals by institution (`10–15` institutions per review batch, starting with `Batch 01` in `review_batch_01.json`).
3. **Noise & Duplicate Handling:**
   - Reject/drop the `131` Stage 19 regex noise rows (fee/merit-list/prospectus headings).
   - Review `115` DB exact duplicates (`programs` table rows with identical normalized titles inside the same institution) and map shift/campus differences to `program_offerings`.
   - Never auto-merge the `397` potential duplicate groups (`BS (CS)` vs `BS Computer Science`); require reviewer verification against official prospectuses.
4. **Campus-Specific Offering Distinction:** Keep campus-level offerings separate (e.g., `Abasyn` Peshawar-only, `Al-Hamd` Quetta vs Islamabad vs ADP).
5. **Unresolved `67` Follow-Up Queue:** Tracked independently so verified institutions proceed through review without blocking.
