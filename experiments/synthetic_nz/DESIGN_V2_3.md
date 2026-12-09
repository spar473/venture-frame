Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Panel v2.3: synthetic-only oracle check, then rating uncertainty in SMAA-2. Design before code

Written 2026-12-10 by Claude Code under Kevin's decision of 2026-12-09 (approvals W1 and W2), on
local branch `exp/synthetic-nz-v23` from the tip of `exp/synthetic-nz-v22` (`2fb911c`), after the
v2.3 erratum commit (`2ed272f`). Committed alone, before any v2.3 code. Prompt:
`$MCDA_DATA/prompts/panel-v2-3.md`. Binding input: `~/synthetic-nz-out/v2.2-review/REVIEW-V22.md`.

**What this is.** Two diagnostics on the v2.2 mechanics demo. Panel v2.1 and v2.2 files and results
are frozen; v2.3 reads the v2.2 ratings files unchanged (verified by SHA-256 against
`v2.2/ratings/manifest.json`) and writes only to `~/synthetic-nz-out/v2.3/`. New code only under
`experiments/synthetic_nz/`; no engine, service or app change. Nothing in v2.3 is evidence about NZ
ventures or about Venture Frame's validity: the same latents drive the ratings and the outcomes, so
any association is planted.

## 0. Common set-up (unchanged from v2.2)

- Cohorts: the 9 considered cohorts at the three H1 gates (2020-06-30, 2022-06-30, 2025-06-30;
  deciders d0, d1, d2) from v2.1 `panel-v21-info25/decisions.csv`. The 2020 cohorts use the v2.2
  sub-cohort rule (DESIGN_V2_2 section 5, 625 of 885-910); the other six are screened whole.
- Ratings: v2.2 `screener-{low,high}.csv.gz` (sigma 0.10 and 0.30) and `control-b-{low,high}.csv.gz`.
- SMAA-2: the existing engine through `replay_demo.configure_screen` and `screen_project`; profile
  `technical_ip`, ranking prior from `build_prior`, 10,000 samples, seed 2026120503 (the v2.2 seed),
  `uncertainty = "combined"`. The screen score is the expected rank; "Spearman" below always means
  Spearman(-expected rank, outcome), average ranks for ties.
- New seed stream for v2.3: `np.random.SeedSequence(2026120502, spawn_key=(17,))` (panel child 17,
  unused; v2.1 uses 0-15 and v2.2 uses 16), `.spawn(3)` in this fixed order: 0 bootstrap,
  1 shuffle (control a), 2 random ranking (control c1). Cohorts are processed in sorted cohort-id
  order; within a cohort, draws follow the order written in each section below.
- Bootstrap: B = 2,000 resamples, 95% percentile intervals. Per cohort, one set of 2,000 venture
  index resamples (with replacement, size n) is drawn from stream 0 and reused for every condition,
  noise level and outcome in that cohort, so every contrast is paired over ventures. A resample in
  which a Spearman is undefined (constant column) is dropped and the count reported.

## Part 2 (main part): synthetic-only oracle check

Every table, file and sentence that uses these outcomes carries the label **"synthetic-only oracle,
never a product feature, never evidence about NZ"**. The oracle code is a separate module that reads
v2.1 truth files; the ratings and interval code never import it (a test enforces this).

### 2.1 Oracle outcomes (item 4)

- **O1, primary: latent funding propensity.** For every screened venture in a cohort (not only
  resolved ones): `eta_f[v] = sum_j funding_coef[j] * (traits[v, j] - 0.5) + sector_shift[v] +
  frailty[v]`, read from v2.1 `truth/ventures.json` (`traits`, `sector_shift`, `frailty`) and
  `truth/coefficients.json` (`funding_coef` = 0.8 on each of the 4 traits). This is exactly the
  venture-specific log multiplier the v2.1 generator applied to the funding (next priced round)
  hazard (`build.py` lines 224-225); the stage- and year-specific base rate multiplies on top and is
  not part of O1. It is continuous, defined for all ventures, and untouched by reporting, follow-up
  loss or censoring. It includes the frailty term, which no rating can see.
- **O2, secondary: true event indicator.** From v2.1 `truth/outcomes.json`, endpoint
  `next_priced_round_36m`, original 36-month window from the anchor date (as v2.2): O2 = 1 if the
  truth status is `event`, else 0 (`no_event`, `competing_event`, `censored`). Cases: every screened
  venture whose truth row passes `replay_demo.future_exclusion` at the gate cutoff (window not ended
  before the cutoff, endpoint not settled before it). Unreported events count as events here;
  truth-censored rows count as 0 and their number is reported.
- **R, the v2.2 resolved-only outcome**, kept beside the oracle: public status `event` among public
  rows with status `event`, `no_event` or `competing_event` after the same exclusion
  (`replay_v22.resolved_rows`).

### 2.2 Readability rule (item 7; a v2.3 rule, not a change to v2.2 results)

No cohort with fewer than 30 resolved cases may support any claim; such a cohort is reported as
"too few to read". Applied to R (resolved n) and to O2 (cases). v2.3 adds one stricter condition,
fixed now: a binary outcome (R or O2) with fewer than 10 events in the cohort is also "too few to
read" (the review found 5 or 6 events per 2022 cohort). O1 is defined for every screened venture
(n = 337 to 625), so every cohort is readable on O1.

### 2.3 Noise-contrast test (item 5)

- Statistic per cohort: `D_noise = Spearman_O1(main, low) - Spearman_O1(main, high)`.
- Interval: paired bootstrap over ventures (section 0; B = 2,000, stream 0 of the v2.3 seed).
- Expected sign: positive (low noise ranks the oracle better).
- **Per-cohort criterion:** detected if the 95% interval lies above 0; reversed if it lies below 0;
  otherwise not detected.
- **Pooled claim, fixed now:** cohorts share ventures within and across gates (330 ventures sit in
  all three 2020 sub-cohorts), so cohorts are not treated as independent. The pooled statistic is
  the mean of `D_noise` over the 9 cohorts, with a **venture-cluster bootstrap**: each resample draws
  unique venture ids with replacement from the union of all 9 cohorts' screened ventures (2,000
  resamples from stream 0, drawn after all per-cohort resamples), and every cohort's statistic is
  computed on its own members with the drawn multiplicities. **Pass criterion for "noise contrast
  detected":** pooled 95% interval above 0. No claim of "absent" is made in any case.
- **Smallest detectable contrast (pre-run, from parameters only).** A simulation from the stated
  v2.1/v2.2 generator parameters (trait SD 2.0 and the trait correlation matrix, criterion noise
  0.12, funding coefficient 0.8, frailty SD 0.45, analyst bias SD 0.05, sigma 0.10/0.30, the rubric
  rung mapping; no panel file read; equal-weight mean of rung values as a stand-in for the SMAA-2
  score; 400 simulated cohorts per size) gives O1 Spearman about 0.82 at low noise and 0.77 at high,
  an expected `D_noise` of about 0.044, and a standard deviation of `D_noise` of 0.007 (n = 625),
  0.009 (n = 400) and 0.010 (n = 340). The smallest contrast detectable with 80% power at two-sided
  5% (2.8 SD) is therefore about **0.020 at n = 625, 0.026 at n = 400 and 0.029 at n = 340**. The
  SMAA-2 score with ranking-prior weights is not an equal-weight mean, so these are approximate. The
  run also reports an empirical per-cohort figure, 2.8 x the bootstrap SD of `D_noise`. Where a
  cohort's interval includes 0, the report says "not detected; contrasts below about X are not
  detectable at this n", never "absent".
- Also reported, descriptive only: the same contrast on O2 and on R, under the readability rule.
  For R, the v2.2-style attenuation (about 0.14 to 0.11) is below what these n can detect, as the
  erratum states.

### 2.4 Selection table (item 6)

Per cohort, from public `outcomes.csv` and truth `outcomes.json` (endpoint `next_priced_round_36m`):
- events in the truth file (O2 events among O2 cases);
- events visible as resolved (R events);
- events hidden as `unknown` (truth `event`, public `unknown`), and other truth events not visible
  (public `censored`, or excluded publicly but not in truth), each counted;
- the share of the engine's top fifth (the `ceil(n / 5)` ventures with the smallest expected rank,
  main condition, each noise level) that is unresolved (not in the R set), against a random ranking:
  the cohort's overall unresolved share (the expectation for any random top fifth) and the mean over
  the 20 control (c1) permutations.

### 2.5 Controls, rewritten (item 8)

Distinct computations, listed once each:
1. main SMAA-2, low noise; 2. main SMAA-2, high noise;
3. control (b) SMAA-2, low noise: ratings from latents permuted among all ventures tracked at the
   gate (the v2.2 control-b file); 4. control (b) SMAA-2, high noise;
5. permutation null: control (a) relabels the main SMAA-2 output (expected ranks permuted among the
   cohort's ventures, 20 seeds per cohort and noise level, stream 1, drawn in order cohort, level
   low then high, seed 0-19), and control (c1) is a uniform random ranking (20 seeds per cohort,
   stream 2, shared by both noise levels). For any rank statistic (a) and (c1) have the same null
   distribution, so they count as one computation. v2.2 ran (a) through SMAA-2 on a shuffled grid;
   v2.3 relabels instead and checks once, at 2022 d1 low noise seed 0, that SMAA-2 on the shuffled
   grid gives the relabelled expected ranks to within 1e-9 (if not, (a) is run through SMAA-2 for
   all seeds and this is reported).
- (c2) base rate stays a reference figure on R only (not a ranking, no contrast).

Rule for each control, at each noise level (c1 compared with main at each level):
- Per cohort: `D_ctrl = Spearman_O1(main) - Spearman_O1(control)` with its paired 95% bootstrap
  interval. The control **passes in a cohort** if `D_ctrl > 0` and the interval lies above 0. For
  (a) and (c1), it passes in a cohort only if all 20 seeds pass.
- A control **passes overall** if it passes in all 9 cohorts. Otherwise it fails and is reported as
  failed, with the cohorts named.
- Descriptive only: the same differences on O2 and R, with "too few to read" where section 2.2
  applies. A control that beats main on O2 or R in a readable cohort is reported.

## Part 1: rating uncertainty in SMAA-2

### 1.1 Engine check (item 1)

The current engine accepts uncertain ratings for judgement-only cells and still runs standard
SMAA-2:
- `src/mcda_studio/domain/uncertainty.py`: `SmaaModel.cells` holds a `CellUncertainty` per
  measurement, "used instead of its entered value in SMAA runs", with `CategoricalDistribution` for
  labelled scales and `Uniform`/`Triangular`/`DiscreteDistribution` for numeric ones.
- `src/mcda_studio/methods/smaa/validation.py` (cell rules, lines 125-200): labelled scales need a
  categorical distribution, numeric scales a uniform, triangular or discrete one; supports must sit
  in the value-function domain; local-anchored criteria are refused. All 16 v2.2 criteria use fixed
  anchors (numeric domains: market size 0.01-200 US$ bn, market growth 0-40 %).
- `src/mcda_studio/methods/smaa/engine.py` (`_cell`, `_sample`): each cell takes one uniform column
  per draw through its quantile; `SmaaParameters.uncertainty = "combined"` varies weights and cells
  together.
- Tests: `tests/unit/test_smaa.py::test_each_distribution_is_sampled_with_its_own_shape` (each
  distribution sampled with its own shape) and
  `tests/regression/test_nz_venture_screening.py::test_each_claim_records_its_kind_and_judgements_drive_the_stated_uncertainty`
  (in the NZ example, judgement cells, and only those, carry categorical distributions that drive
  SMAA-2).
- A timing-only probe (one 2020 cohort, 625 ventures, 10,000 cells; no result value read) returned
  `available` in about 20 s using about 1.2 GB. The work cap (draws x alternatives x leaves) is
  unchanged by cells.
No engine gap is expected; if validation refuses any interval project, the codes are written to
`LOADER_GAPS.md`, Part 1 stops, and the report says so.

### 1.2 Interval rule (item 2)

Half-width in latent units: `h = 1.645 x sigma_declared` (a 90% interval for a normal error),
ignoring the analyst bias (SD 0.05). Centred on the rating:
- **Ordinal leaf with k rungs, rating r:** centre `c = (r - 0.5) / k` (the rung's bin midpoint;
  rung j covers `[(j - 1) / k, j / k)`, as in `build.rung`). The interval `[c - h, c + h]` is spread
  uniformly; rung j gets probability equal to the interval length inside its bin divided by `2h`.
  Length below 0 goes to rung 1 and above 1 to rung k, mirroring the generator's clip. The cell gets
  a `CategoricalDistribution` over the rungs with positive probability (labels from the scale).
  Probabilities are rounded to 12 decimals and renormalised.
- **Numeric leaf (market size, market growth), value v on domain [lo, hi]:** a
  `UniformDistribution` on `[v - h (hi - lo), v + h (hi - lo)]` truncated to `[lo, hi]` (the engine
  has no point mass for numeric cells, so truncation, not clipping; a cell at a bound is therefore
  shifted inward). Bounds rounded to 6 decimals.
- Every cell of every screened venture gets a distribution: 16 x n cells per project.

Cases, fixed now (the "no intervals" case is the v2.2 main run, re-run with the same seed):

| Ratings | none | matched | misspecified |
| --- | --- | --- | --- |
| low noise (sigma 0.10) | point ratings | h from sigma 0.10 = 0.1645 | h from sigma 0.30 = 0.4935 |
| high noise (sigma 0.30) | point ratings | h from sigma 0.30 = 0.4935 | h from sigma 0.10 = 0.1645 |

36 interval runs (9 cohorts x 2 noise levels x 2 cases), main ratings only.

### 1.3 What is reported (item 3)

Per run (cohort x noise level x case none/matched/misspecified):
- first-place share: the leader's rank-1 acceptability, and the leader's id;
- top-3 share: the leader's acceptability for ranks 1-3 summed, and the largest such sum;
- rank acceptability spread: the number of ventures with rank-1 acceptability above 0, and the
  normalised entropy of the rank-1 acceptability vector (entropy / log n);
- descriptive: O1 Spearman of the expected rank with its paired bootstrap interval, and its
  difference from the no-interval run.

**Dominance split.** Each (cohort, noise level) is classed once, on its point-rating grid:
a dominance case if some venture is at the scale maximum on all 16 criteria (top rung on every
ordinal leaf; 200.0 market size; 40.0 market growth) or weakly Pareto-dominates every other venture
(at least as good on every criterion; all 16 value functions are increasing in the rung or value).
Otherwise a non-dominance case. For each case (none, matched, misspecified) the report gives the
count of runs with first-place share at 1.0 (at least 0.99995, displayed as 1.0000) in each class.

**Pre-registered expectations (no pass bar; the size of any change is set by the stated interval
width, an assumption, not learned from data):**
- E1. Without intervals, every dominance case has first-place share 1.0 and every 1.0 is a
  dominance case.
- E2. Dominance cases stay at 1.0 under intervals unless the intervals overlap the maximum. With
  h = 0.1645 they do: a cell one rung below the top of a 5-rung scale (centre 0.7) reaches 0.8645,
  inside the top bin, and the leader's own top-rung cells (centre 0.9) reach down to 0.7355. So the
  expectation is that dominance cases fall below 1.0 under both matched and misspecified intervals,
  with the leader usually unchanged, and fall further with the wider interval. If they stay at 1.0,
  the conclusion is that intervals of this width do not change first place there and the 1.0 shares
  are driven by dominance alone. If they fall, the conclusion is that the v2.2 1.0 shares were
  dominance read with no stated measurement uncertainty, and that the new figure reflects the
  interval width chosen here.
- E3. Non-dominance cases: intervals lower the first-place share and spread rank-1 acceptability
  over more ventures, more for the wider interval (low noise: misspecified more than matched; high
  noise: matched more than misspecified).
- E4. O1 Spearman of the expected rank changes little with intervals (no bar).

Mechanics criterion (Gate 3): all 36 interval runs return a result; a refusal is reported per run.

## 3. Gates and stop rules (item 9)

- **Gate 1:** this document committed alone, then checked against items 1-9 of the prompt; written
  to `~/synthetic-nz-out/v2.3/GATE-1.md` and `GATES_V2_3.md`.
- **Gate 2:** the new interval and oracle code is deterministic (same seed, same bytes, two builds of
  the interval specification and two runs of a small oracle fixture); v2.1 manifests (57, 100, 8
  files) byte-identical; v2.2 ratings byte-identical to `v2.2/ratings/manifest.json`, and every file
  under `~/synthetic-nz-out/v2.2/` byte-identical to a digest snapshot taken at Gate 1; new
  tests and the boundary test pass; the interval module does not import the oracle module or name
  truth files.
- **Gate 3:** the replay runs every SMAA-2 computation above (36 main/control-b plus 36 interval
  runs) with no unexplained refusal, twice with byte-identical summaries, and all of
  `~/synthetic-nz-out/v2.3/` stays under 5 MB. The no-interval runs must reproduce the v2.2 leader
  rank-1 values exactly; a mismatch fails Gate 3.
- **Gate 4:** `REPORT.md` section (append only), `LOADER_GAPS.md` update (append only),
  `~/mcda-data/HANDOFF-V23.md` with a reviewer checklist, and the results table against these exact
  criteria.

If a gate fails: stop and write why in `~/synthetic-nz-out/v2.3/GATE-<n>.md`. No quiet amendments.
An unavoidable change is dated, recorded as a post-result amendment in the gate file and
`REPORT.md`, and reported to Kevin. Commit at each gate with the gate in the message.

## Outputs (kept small)

`~/synthetic-nz-out/v2.3/`: `GATE-1..4.md`; `analysis/` (digest checks, interval spec digests);
`replay/` and `replay-repeat/` (`summary.json`, `REPORT.md`, and a gzip of per-venture expected
ranks and rank 1-3 acceptability per run, fixed mtime; no full engine payloads). Scratch is deleted
after use; nothing else under `~/synthetic-nz-out/` is changed.
