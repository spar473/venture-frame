Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Panel v2.3 gate log

Design: `DESIGN_V2_3.md`. Outputs and full gate files: `~/synthetic-nz-out/v2.3/`.

## Gate 1 — PASS (2026-12-10)

Design committed alone (`2f6585c`) after the v2.2 erratum (`2ed272f`). Self-checked against the
prompt's items 1-9; all present. Stricter-than-required choice recorded: binary outcomes with fewer
than 10 events are "too few to read". v2.2 output digest snapshot taken (21 files).

## Gate 2 — PASS (2026-12-10)

Interval specification (36 specs) and oracle digests identical across two builds; v2.1 manifests
(57, 100, 8) and v2.2 ratings (4) and outputs (21 files) byte-identical; 23 tests pass (10 new, the
v2.2 screener tests and the boundary test); ruff clean. Incident: the v2.2 test file leaves scratch
builds in `v2.2/test-temp/`; the first check flagged them, I deleted that folder (new files only,
created by my test run) and the re-check passed. Details in `~/synthetic-nz-out/v2.3/GATE-2.md`.

## Gate 3 — PASS (2026-12-10)

72 of 72 SMAA-2 runs returned, no refusals; replay run twice, byte-identical; no-interval runs
reproduce v2.2 exactly (18/18); control (a) relabelling check exact; outputs 1.1 MB; frozen inputs
unchanged after the runs. Small analysis bug fixes made before the real run are listed in
`~/synthetic-nz-out/v2.3/GATE-3.md`.

## Gate 4 — PASS (2026-12-10)

REPORT.md and LOADER_GAPS.md v2.3 sections appended (no removed lines); handoff written to
`~/mcda-data/HANDOFF-V23.md`. Every Part 2 criterion met; every Part 1 expectation met. No amendment.
