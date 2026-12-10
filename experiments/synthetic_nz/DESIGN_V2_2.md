Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Panel v2.2: screener-rating layer, design before code

Written 2026-12-08 by Claude Code under Kevin's approval V1 (2026-12-08), on local branch
`exp/synthetic-nz-v22` from `exp/synthetic-nz-4b` (`f7dbd3c`). Committed alone, before any v2.2 code.
Panel v2.1 files are frozen; v2.2 is additive (new files, version label `synthetic-nz.v2.2`, new seed
stream). Outputs go to `~/synthetic-nz-out/v2.2/`.

**What this is.** A mechanics demo. It shows that the replay pipeline (cohort, complete rating grid,
SMAA-2, ranking confidence, outcome comparison) runs end to end. Any lift it shows measures the
generator's own assumptions, not evidence about NZ ventures. It does not validate Venture Frame or
any screening method.

## 1. Generative model

For venture v, criterion c (the 16 scored leaves of `examples/nz_venture_screening/rubrics.json`)
and gate t:

    x[v,c,t] = clip( L[v,c] + b[c] + sigma * z[v,c,t], 0, 1 )
    rating[v,c,t] = build.rung(x[v,c,t], c)

- `L[v,c]` is the venture's criterion latent from v2.1 `truth/ventures.json` (`criteria`, 16 values
  in [0,1]; between-venture SD about 0.32 on every criterion). The v2.1 generator has no time-varying
  latent, so the latent "as known at t" is this static value. The layer reads **only** the
  `criteria` field. It never reads `traits`, `frailty`, `terminal`, `pr`, `quiet`, `sector_shift`,
  hazards, risk intervals, events, outcomes, closure hiding, decisions or any later-period field.
- `b[c] ~ Normal(0, 0.05)`: one analyst (rater id `screener-s0`) with a fixed per-criterion bias,
  drawn once and shared by both noise settings.
- `z[v,c,t] ~ Normal(0, 1)`, independent across venture, criterion and gate (the screener re-rates
  at each gate). The same `z` draws are used for both noise settings (common random numbers), so the
  two settings differ only in `sigma`.
- `build.rung` is the existing v2.1 mapping onto each criterion's scale (ordinal rung 1..k for the
  14 ordinal leaves; market size 0.01 + 199.99x and market growth 40x for the two numeric leaves).
  In a project, ordinal rungs become the scale's label, numeric values stay numbers (as
  `replay_demo.public_project` does).
- Who is rated at gate t: every venture whose public `first_tracked_date` is on or before t (from
  v2.1 `ventures.csv`). Not filtered on closure or any outcome. The replay later selects each
  decider's considered cohort from `decisions.csv`; the generator never reads it.
- Gates rated: the three H1 gates registered by the v2.1 replay and Block 4b, 2020-06-30,
  2022-06-30, 2025-06-30. Other gates are not generated in v2.2 (keeps outputs small).

## 2. Independence from deciders

- Seed stream: `np.random.SeedSequence(2026120502, spawn_key=(16,))`, the panel seed with a new
  child index. v2.1 uses children 0-15 (`common.PROCESSES`) and hazard grandchildren `(5, i)`; 16 is
  unused. Sub-streams are `.spawn(5)` of it, in this fixed order: 0 bias, 1 noise, 2 control (b)
  permutation, 3 control (a) shuffle, 4 random-ranking baseline. Draw order is fixed: bias for the
  16 criteria in rubric order; noise for (gate, venture_id sorted, criterion in rubric order).
- Ratings never read decider decisions. Decisions are the frozen v2.1 `decisions.csv`; they were
  generated before v2.2 existed and never read ratings.
- Tests (Gate 2): the generator module source references none of decisions, outcomes, events,
  hazards, frailty, terminal or closure fields; changing every non-`criteria` truth field leaves the
  ratings byte-identical; the v2.1 `streams()` draws are unchanged; v2.1 files byte-identical.

## 3. Noise levels (pre-registered; both run, both reported)

| Setting | sigma | Analyst bias SD | Implied reliability (0.32^2 / (0.32^2 + sigma^2)) |
| --- | --- | --- | --- |
| low | 0.10 | 0.05 | about 0.91 |
| high | 0.30 | 0.05 | about 0.53 |

For context only: v2.1's simulated decider judgement noise is 0.22. Neither setting is chosen after
seeing results.

## 4. Evidence class

- Panel file rows carry `evidence_origin = judgement_only`, `rater_id = screener-s0`,
  `noise_setting`, `version = synthetic-nz.v2.2` and the fixed label.
- In Venture Frame terms each rating is a **tool proposal**: an `EvidenceDossier` `Claim` with
  `origin.kind = "tool"`, `tool_id = "synthetic-screener-v2.2"`, no review, source classification
  `unknown`. It is never presented as measured or reviewed evidence. Open Questions is expected to
  list every such claim as unreviewed.
- Missing is never zero. No cell is left missing on purpose: the layer's purpose is a complete grid
  for every rated venture at the three gates. A venture not tracked by a gate is not rated at that
  gate (absent, not zero). Public snippets are not mixed into the grid: the replay grid is the
  screener's ratings only, so each cell has one origin.

## 5. Work cap and the 2020 sub-cohort

`MAX_WORK = 10^8` draws x alternatives x leaves; at 10,000 samples and 16 leaves a cohort may hold
at most 625 ventures. The 2020-06-30 cohorts (d0 887, d1 885, d2 910) exceed it; the 2022 and 2025
demo cohorts (337-426) do not. (The 2020-12-31 cohorts, 637 and 628, would too, but are not run.)

Rule, using no outcome, decision-result or rating information: for a cohort over 625, form strata
by (`sector`, `entry_stage`) from v2.1 `ventures.csv`. Allocate 625 places by largest remainder of
625 x stratum size / cohort size (remainder ties broken by stratum key ascending). Within a stratum
take the ventures with the smallest `sha256("synthetic-nz.v2.2|subcohort|" + venture_id)` hex
value. Every condition at that cohort uses the same sub-cohort. It is labelled "sub-sampled
(625 of N)" wherever it appears; comparisons are computed within it.

## 6. Circularity warning

The same latent `L` drives the screener ratings here, the v2.1 outcome hazards (through the group
traits it is built from) and the deciders' internal assessments. So screen/outcome association and
screen/decider agreement are built in by design.

The lift **can** show: the pipeline carries a planted signal from ratings through SMAA-2 to an
outcome comparison without losing or inventing it; how the planted signal degrades from low to high
noise; that controls with the signal removed fall to the null.

The lift **cannot** show: that Venture Frame or SMAA-2 picks better ventures; anything about NZ
ventures, investors or real screeners; the size of any real lift; that the weights or rubric are
right. Outcomes are also selected (planted .45 post-non-advance reporting rule) and partly
resolved (follow-up ends 2025-12-31; 2025 cohorts have 2-4 resolved funding outcomes).

## 7. Metrics, controls and pass criteria (fixed now)

Per cohort and condition, computed with the existing `replay_demo` functions: SMAA-2 (10,000
samples, seed 2026120503, profile `technical_ip`, ranking prior via `configure_screen`), then
`decider_comparison` against the decider's actions and public outcomes (original 36-month
windows, 2,000 paired bootstrap resamples, 95%).

- **M1 (primary lift):** Spearman(-expected rank, event) for `next_priced_round_36m` on resolved
  ventures, with its 95% bootstrap interval. "Defined" means a point estimate exists.
- **M2:** event share among resolved ventures in the engine top-k (k = the decider's advances in
  that cohort) minus the cohort's resolved event share (Clopper-Pearson interval on the top-k share).
- **M3:** agreement with the decider: overlap/k, Jaccard, Spearman(-expected rank, action).
- **Ranking confidence:** leader rank-1 acceptability; number of ventures with rank-1 acceptability
  above 0; mean rank-1 acceptability of the top-k.
- Also reported: the same Spearman for `closed` and `exited`.

Conditions, at each noise level: main; control (a) ratings shuffled within cohort (whole 16-rating
rows permuted among the cohort's ventures, stream 3, one permutation per cohort and noise level);
control (b) ratings generated by the same model from latents permuted among all ventures rated at
that gate (stream 2, one permutation per gate, shared by both noise levels), so a venture's ratings
carry another venture's latent; control (c1) random ranking (a uniform permutation of the cohort,
stream 4, used as the ranking with no SMAA call); control (c2) base rate (resolved event share in
the cohort; what a top-k picked at random would get on average).

Pass criteria:
- **Mechanics (Gate 3):** native SMAA-2 returns a result, with no refusal, for all 9 cohorts x 2
  noise levels x 3 SMAA conditions (main, a, b). Any refusal is reported per cohort; a refusal in a
  main condition fails Gate 3.
- **Control (a), (b) and (c1), each at each noise level:** among cohorts where M1 is defined, at most
  one has a 95% interval excluding 0. Otherwise that control fails, reported as failed.
- **Control (c2):** reference only; passes if computed for every cohort with at least one resolved
  funding outcome.
- **Main condition:** no pass bar, because the lift is built in. Stated expectation: positive M1 in
  the 2020 and 2022 cohorts at low noise, weaker at high noise. If that does not appear it is
  reported as a finding about the pipeline or generator, not tuned away.

## 8. Gates and stop rules

- Gate 1: this document committed alone, then checked against the eight required items. Pass or stop.
- Gate 2: generator built; same seed gives the same bytes (two builds); independence tests pass;
  ratings validate through the existing loader path (`Project` model, `validate_structure`,
  `validate_project`, `evidence_service.preview`) for every demo cohort at both noise levels.
  Expected: zero `validate_project` errors; preview issues only for unreviewed tool claims (listed in
  the gate file); v2.1 files byte-identical to their recorded manifests.
- Gate 3: the replay runs as in section 7, twice, byte-identical; refusals reported per cohort.
- Gate 4: REPORT.md section, LOADER_GAPS.md update, `~/mcda-data/HANDOFF-V22.md`, results table for
  both noise levels and all controls with these pass criteria and which were met.

If a gate fails: stop, write why in `~/synthetic-nz-out/v2.2/GATE-<n>.md`, and do not amend the gate.
If an amendment is ever unavoidable, it is dated, recorded as a post-result amendment in the gate
file and REPORT.md, and raised with Kevin. Gate files carry the full fixed label. Each gate is also
logged in the committed `experiments/synthetic_nz/GATES_V2_2.md`, committed at that gate.

## Outputs (kept small)

`~/synthetic-nz-out/v2.2/`: `ratings/` (gzip CSV, fixed mtime, low/high and control (b) low/high),
`build-repeat/` for the determinism check, `analysis/` (loader check, independence, manifests),
`replay/` and `replay-repeat/` (summary.json, REPORT.md; no full engine payloads), `GATE-1..4.md`.
No other folder under `~/synthetic-nz-out/` is changed or deleted.
