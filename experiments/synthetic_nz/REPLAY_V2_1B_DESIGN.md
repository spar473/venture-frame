Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Block 4b (v2.1b): replay on the considered cohort, design before code

Written and committed 2026-12-07 by Claude Code (takeover of the retired Codex agent), on branch
`exp/synthetic-nz-4b` from `f14ee36`, before any v2.1b code exists or runs. The v2.1 replay
(`REPLAY_DESIGN.md`, `replay_demo.py`, `~/synthetic-nz-out/v2.1/replay-demo/`) and every earlier
file and result stay unchanged. New outputs go to `~/synthetic-nz-out/v2.1b/`.

This checks the pipeline. It does not test whether a screen helps, and "the screen helps" is not
defined here.

## What was looked at before writing this design

To size the cohorts and check which existing mechanism can apply, I ran one structural script
(scratchpad, not committed) that called `replay_demo.public_project` on each of the 36 cohorts and
counted cells. It called no engine, no bounds service and no comparison, and read no outcome. Its
findings, which this design must disclose because they shape what can run:

- In **all 36 cohorts, zero criteria are publicly rated for every venture** in the cohort, and no
  venture has all 16 leaves rated. The best-covered criterion covers 158 of 887 ventures
  (2020-06-30, d0) to 139 of 352 (2025-06-30, d2).
- Every cohort has open cells on both numeric leaves (`market_size`, `market_growth`): from 1,499
  (2020-06-30, d2) down to 433 (2025-12-31, d0).

The consequence, stated before the run: the reduced view below will keep no criterion, and the
unknown-bounds service will refuse on numeric unknowns, in every cohort. The run records what the
existing functions actually return. Nothing in this design is changed after the run to make a
screen run.

## 1. Cohort

A cohort is the set of ventures sharing one `cohort_id` in `decisions.csv` of
`~/synthetic-nz-out/v2.1/panel-v21-info25/` (the panel the v2.1 replay used). In this panel a
`cohort_id` is one decider at one gate (`g<gate><decider>`), so each gate has three cohorts. Sizes,
counted from `decisions.csv` (ventures per cohort; each venture appears once per cohort):

| Gate | d0 | d1 | d2 |
| --- | --- | --- | --- |
| 2020-06-30 | 887 | 885 | 910 |
| 2020-12-31 | 637 | 591 | 628 |
| 2021-06-30 | 477 | 475 | 528 |
| 2021-12-31 | 448 | 458 | 457 |
| 2022-06-30 | 419 | 426 | 419 |
| 2022-12-31 | 380 | 382 | 403 |
| 2023-06-30 | 409 | 355 | 404 |
| 2023-12-31 | 383 | 365 | 368 |
| 2024-06-30 | 396 | 336 | 370 |
| 2024-12-31 | 363 | 334 | 332 |
| 2025-06-30 | 357 | 337 | 352 |
| 2025-12-31 | 328 | 348 | 330 |

**Demo gates, by rule:** the three June 30 (H1) gates that the v2.1 replay already registered in
`REPLAY_DESIGN.md` before any result: 2020-06-30, 2022-06-30 and 2025-06-30. This keeps the 4b
demo directly comparable with the blocked v2.1 demo and was fixed before any 4b result existed.
All three cohorts (d0, d1, d2) at each demo gate are screened: nine demo cohorts. The structural
table (sizes, rated and open cells, criteria rated by every venture, open numeric cells, work
against the cap) is produced for all 36 cohorts.

## 2. Evidence

Ratings come only from public snippets in `evidence.csv` with `reported_date` on or before the
gate date, parsed with `text.rating_from_text`, latest parseable snippet per cell, ties by snippet
id. This is exactly `replay_demo.public_project`, called with the cohort's ventures and cutoff =
gate + 1 day (its rule is `reported_date < cutoff`). It is reused, not copied.

Default taken: simulated judgements (`observations.csv`, `evidence_origin = judgement_only`) are
**excluded**. They have no `reported_date`, and they are the simulated deciders' own internal
assessments, so including them would leak the compared decision into the screen. This is the same
choice as the v2.1 replay. Missing stays missing: absent from `Project.performances`, never zero,
never a lowest rung, never filled. No decision, outcome, observation, truth file or decider weight
enters a rating.

## 3. Screening with incomplete evidence

Two existing mechanisms, used through their existing functions, never copied or altered:

**A. Reduced view (criteria every venture in the cohort has).** The Velocity all-winners view,
`examples/velocity_100k_winners_evidence_only/build.py`. Its `complete_case(project)` keeps each
criterion rated for every venture, then each venture rated on every kept criterion. I import and
call `complete_case`; the reduced project is then built with the existing
`project_service.remove_alternative` / `remove_criterion` (groups left with no kept criterion
first, as that example does), and screened with the v2.1 replay's own `configure_screen` (ranking
prior from `tradeoff_service.build_prior`, profile `technical_ip`) and `screen_project`
(`analysis_service.evaluate_project`, SMAA-2, 10,000 samples, seed 2026120503). If
`complete_case` keeps no criterion, there is no project to screen: the status is "blocked: no
criterion is rated for every venture in the cohort", recorded with the coverage counts. The
example's `build()` itself is not called because it needs the Velocity case ledger.

**B. Unknown bounds.** `services.screening_bounds_service.screening_bounds` from main commit
`7458043` (in this branch's history). It is called on the full 16-leaf cohort project with
`AnalysisConfiguration(weight_profile_id="technical_ip")`. It reuses MAVT at fixed weights with two
temporary endpoint completions and never changes the project. It supports missing qualitative
ratings only and refuses numeric unknowns. Its returned status and reason are recorded as they
are. If it returns ranges, they are reported as attainable score ranges, not ranks: the service
produces no ranking, so no top-k or rank correlation is computed from it. Instead the count of
certified strict relations (`above`) between the decider's advanced and not-advanced ventures, in
each direction, is reported.

Both are attempted on all nine demo cohorts, labelled "reduced view (criteria every venture in the
cohort has)" and "unknown bounds". For context, the native full-criteria SMAA-2 call on the cohort
project (as in v2.1) is also recorded, labelled "native SMAA-2 (all 16 criteria)".

## 4. Work cap

`methods/smaa/engine.py` `MAX_WORK = 100_000_000` draws x alternatives x leaves. At 10,000 samples
and 16 leaves a cohort may hold at most 625 ventures; with L kept leaves, at most
floor(10^8 / (10,000 x L)). At 16 leaves five cohorts exceed it: 2020-06-30 d0, d1, d2 (887, 885,
910) and 2020-12-31 d0, d2 (637, 628). Of these only the 2020-06-30 cohorts are demo cohorts.

Sub-cohort rule, used only if a reduced-view SMAA-2 project exceeds the cap: keep the N_max
ventures with the most publicly rated cells in the full 16-leaf cohort project, ties broken by
`venture_id` ascending, N_max = floor(10^8 / (10,000 x kept leaves)). The rule uses evidence counts
only, never a result. Comparisons on a sub-cohort are restricted to it and print its size. The
unknown-bounds service is MAVT and has no SMAA work cap. The native SMAA-2 context call is not
sub-cohorted (it is recorded as the engine returns it).

The sub-cohort is **not** used to rescue coverage. Choosing a smaller, better-evidenced set so that
`complete_case` keeps criteria would be a new selection policy, not the work-cap rule this design
is allowed; it is listed under "what it would take" for Kevin to decide.

## 5. Comparisons (all synthetic)

For each demo cohort, through the v2.1 replay's own `decider_comparison` (reused, unchanged):

- (a) engine top picks against (b) the decider's actual `advance` set: overlap/k and Jaccard with
  top-k = the decider's number of advances, and Spearman(-expected rank, action with advance=2,
  watch=1, pass=0). Picks are ordered by rank-1 acceptability, then expected rank, then id.
- (a) against (c) later public outcomes: Spearman(-expected rank, event) on resolved outcomes.
- (b) against (c): advance vs not-advance outcome summaries per endpoint and Spearman(action,
  event) on resolved outcomes.

Intervals: 2,000 paired venture bootstrap resamples, seed 2026120503, 95% percentile; Clopper-
Pearson 95% for shares. The cohort size (and resolved n) is printed beside every number. A blocked
screen gives "unavailable" with the reason, never zero agreement or an empty pick set.

Stated in the report: the planted selection effect (after a venture's first non-advance, later
non-closure reporting is multiplied by .45; closures use the registered hiding rule), so observed
outcomes are selected; outcomes keep their original first-tracked 36-month windows and are partly
resolved (unknown and censored are not negative; follow-up ends 2025-12-31, which leaves 2025 with
very few resolved cases). With cohorts this small the intervals are wide and some correlations are
undefined or degenerate (for example a constant variable, or rho = 1 on four cases); they are
printed and called that.

## 6. Build, tests and outputs

Code: new `experiments/synthetic_nz/replay_cohort.py`; tests in
`experiments/synthetic_nz/tests/test_replay_cohort.py`. Tests, written before the first full run:
deterministic output; no cell filled (every performance has a public provenance row, counts
match); every rating dated on or before its gate; cohort alternatives equal the `decisions` cohort
ids; a planted violation of the date check and of the cohort check each fails as intended (plus
one for the no-fill check).

Outputs: `~/synthetic-nz-out/v2.1b/cohort-replay/` and an independent repeat in
`~/synthetic-nz-out/v2.1b/cohort-replay-repeat/`; the two must match byte for byte. Gate record:
`~/synthetic-nz-out/GATE-4B.md` with the full fixed label. Gate conditions: deterministic, no
filled cells, honest labelling. A screen that stays blocked is acceptable when the report says
why and what it would take; it is not forced to run.

Nothing here changes the engine, a schema, a shared fixture, a test, bar, tolerance or seed.
