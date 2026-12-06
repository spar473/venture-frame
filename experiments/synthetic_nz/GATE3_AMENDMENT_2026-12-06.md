Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Gate 3 amendment approved by Kevin — 2026-12-06

This is an explicitly dated deviation made AFTER seeing the original result:
13,733 MISSING_MEASUREMENT errors and an old Gate 3 failure at 4e24a9a.
Kevin approved replacing the defective gate on 2026-12-06, after that result.
It is not preregistration, and the original failure remains in the historical record.
The original GATE-3.md will be preserved as GATE-3-ORIGINAL.md before replacement.

New conditions, quoted from Kevin:
1. Full validation reports no error code other than missing measurements.
2. The missing-measurement count equals the number of `missing` cells in the
   2022 H1 observations (explain any difference, including the change from v2's
   15,202 to 13,733).
3. Open Questions runs and lists those cells.
4. LOADER_GAPS.md is concrete.
If all hold, Gate 3 passes under the amended conditions and Block 4 proceeds.
If any fails, stop. No tests, bars, tolerances, seeds or engine/schema changes.

Count scope is the ORIGINAL imported project's cohort, unchanged since 4e24a9a:
all ventures first tracked by 2022-06-30, with no completeness filtering. The
full panel also stores pre-tracking `missing` placeholders for future entrants;
these must be counted and explained separately, not silently removed. Check exact
(venture_id, criterion_id) identity as well as counts against validation and CLI
Open Questions. The preceding count inspection found that 15,202 is v1 at 2025 H2,
while v2 at 2025 H2 is 13,796; the checker will reproduce all relevant counts and
attribute differences by version and gate. These are post-result checks, not a
claim that the old missing-measurement errors have disappeared.
