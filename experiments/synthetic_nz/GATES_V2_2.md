Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Panel v2.2 gate log

Gate files with full detail live in `~/synthetic-nz-out/v2.2/GATE-<n>.md`. Design: `DESIGN_V2_2.md`.

## Gate 1 — PASS, 2026-12-08
Design committed alone at `127a6d1` before any v2.2 code; self-reviewed against all eight required
items (generative model, independence, two noise levels, evidence class, 2020 sub-cohort,
circularity, controls with pass criteria, gates and stop rules). All present. Not an independent review.

## Gate 2 — PASS, 2026-12-08
Generator `screener_v22.py` built; two builds byte-identical; independence tests pass (source scan,
non-latent truth fields have no effect, new stream `spawn_key (16,)`); loader path on 18 projects
(9 demo cohorts x 2 noise levels): complete grids, zero structure/semantic errors, zero dossier
issues, every cell an unreviewed tool proposal; 2020 cohorts sub-sampled 625 of 887/885/910. v2.1
files byte-identical to their manifests (57, 100, 8 files).

## Gate 3 — PASS, 2026-12-08
Replay ran twice, byte-identical: 54 native SMAA-2 runs (9 cohorts x 2 noise levels x main, control
(a), control (b)), zero refusals; 2020 cohorts sub-sampled 625 of 887/885/910. All six controls pass
the pre-registered rule; one control (b) exclusion is the degenerate 2025 d1 cohort (4 resolved).
Main lift positive in all 2020/2022 cohorts; the expected low-versus-high noise difference is not
clearly visible. No gate or criterion amended.

## Gate 4 — PASS, 2026-12-08
REPORT.md and LOADER_GAPS.md v2.2 sections appended (earlier bytes unchanged), handoff written to
`~/mcda-data/HANDOFF-V22.md`. Results table, pre-registered criteria and which were met are in the
REPORT section. Mechanics demo only: the lift measures the generator's own assumptions.
