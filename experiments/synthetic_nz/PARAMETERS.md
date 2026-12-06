Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Parameters (registered before generator code)

No recovery output has been seen. Values are not estimates of a real NZ venture population. Probabilities are normalised when used. Plausible ranges are sensitivity ranges, not confidence intervals. All model controls live in config.py.

| Parameter | Value | Basis | Reason | Plausible range |
|---|---|---|---|---|
| `seed` | `2026120502` | assumption | Requested independent root seed | fixed |
| `ventures` | `1500` | assumption | Requested watcher population | 1000..2000 |
| `fixture_ventures` | `120` | assumption | Small external fixture below cap 200 | 50..200 |
| `start` | `"2020-01-01"` | assumption | Requested active-since boundary | fixed |
| `end` | `"2025-12-31"` | assumption | Avoid retrospective 2026 information | fixed |
| `founded_start` | `"2012-01-01"` | assumption | Requested founding window | fixed |
| `stages` | `["Pre-seed", "Seed", "Series A", "Series B+"]` | R01 | Consolidate proof/pre-seed and seed/pre-A | fixed |
| `entry_stage_p` | `[0.58, 0.29, 0.1, 0.03]` | assumption | Long tail of tiny firms | each +/- .1, renormalise |
| `sector_p` | `[0.34, 0.07, 0.04, 0.03, 0.13, 0.05, 0.08, 0.12, 0.03, 0.025, 0.025, 0.025, 0.02, 0.015]` | assumption | Vocabulary order; tracked population not funded deals | each +/- .05, renormalise |
| `regions` | `["Northland", "Auckland", "Waikato", "Bay of Plenty", "Gisborne", "Hawke's Bay", "Taranaki", "Manawatu-Whanganui", "Wellington", "Tasman", "Nelson", "Marlborough", "West Coast", "Canterbury", "Otago", "Southland"]` | R07 | NZ region labels | fixed |
| `region_p` | `[0.01, 0.5, 0.05, 0.04, 0.005, 0.015, 0.015, 0.025, 0.17, 0.005, 0.01, 0.005, 0.005, 0.1, 0.035, 0.01]` | assumption | Large-city concentration with regional tail | each +/- .05 |
| `trait_corr` | `[[1, 0.25, 0.2, 0.3], [0.25, 1, 0.35, 0.25], [0.2, 0.35, 1, 0.4], [0.3, 0.25, 0.4, 1]]` | assumption | Correlated substance dimensions | off-diagonal .1.. .5, positive definite |
| `trait_sd` | `0.8` | assumption | Logistic normal heterogeneity | .5..1.2 |
| `sector_shift` | `0.12` | assumption | Small signed sector effects | 0.. .25 |
| `criterion_noise` | `0.12` | assumption | Within-group variation | .05.. .25 |
| `pr_beta` | `[2, 3]` | assumption | PR effort independent of substance | positive shape 1..5 |
| `quiet_probability` | `0.22` | assumption | Quiet but active ventures exist | .1.. .4 |
| `founder_counts` | `[1, 2, 3]` | assumption | Small founding teams | 1..4 |
| `founder_count_p` | `[0.4, 0.45, 0.15]` | assumption | Small-team long tail | each +/- .1 |
| `funding_base` | `[0.09, 0.13, 0.1, 0.06]` | assumption | Annual next-priced-round hazards; noisy graduation |  .03.. .25 |
| `closure_base` | `[0.1, 0.08, 0.055, 0.035]` | assumption (R06 sanity bound) | Assumed VC hazards below broad-enterprise disappearance |  .02.. .18 |
| `exit_base` | `[0.006, 0.012, 0.025, 0.04]` | assumption | Rare early exits |  .002.. .08 |
| `funding_coef` | `[0.15, 0.35, 0.3, 0.4]` | assumption (R09 qualitative direction) | Assumed small positive log-hazard effects | 0.. .8 |
| `closure_coef` | `[-0.25, -0.15, -0.1, -0.35]` | assumption | Small protective effects | -.8..0 |
| `exit_coef` | `[0.1, 0.15, 0.25, 0.3]` | assumption | Small positive effects | 0.. .8 |
| `frailty_sd` | `0.45` | assumption | Unobserved noisy hazards | .2.. .8 |
| `annual_funding_multiplier` | `[0.85, 1.2, 1.0, 0.85, 1.0, 1.1]` | assumption | 2020..25 macro variation; not a reconstructed time series | .5..1.5 |
| `round_medians` | `[500000, 1500000, 6000000, 18000000]` | assumption (R04 magnitude only) | Assumed stage medians, only magnitude informed by new-deal mean |  .2m..1m; .7m..3m; 3m..12m; 10m..40m |
| `round_log_sd` | `0.85` | assumption | Heavy right tail | .5..1.2 |
| `grant_median` | `100000` | assumption | Smaller non-priced support | 25000..300000 |
| `activity_rate` | `[0.7, 1.1, 1.7, 2.2]` | assumption | Annual Poisson non-funding intensity | .2..4 |
| `activity_traction_effect` | `0.8` | assumption | Traction lifts activity | 0..1.5 |
| `quiet_rate_multiplier` | `0.12` | assumption | Quiet firms still get one qualifying update | .05.. .3 |
| `event_types` | `["grant", "product_update", "customer_win", "hire", "press", "partnership", "pivot", "downsize"]` | assumption | Requested update vocabulary | fixed |
| `event_type_p` | `[0.07, 0.23, 0.2, 0.13, 0.13, 0.13, 0.06, 0.05]` | assumption | More operating updates than grants | each +/- .05 |
| `report_intercept` | `-0.4` | assumption | Imperfect public visibility | -1.5.. .5 |
| `report_stage_effect` | `0.35` | assumption | Larger rounds more visible |  .1.. .7 |
| `report_pr_effect` | `1.2` | assumption | PR biases evidence |  .5..2 |
| `report_sector_effect` | `0.15` | assumption | Sector coverage differences | 0.. .4 |
| `closure_reporting_multiplier` | `0.35` | assumption | Quiet closures often unreported | .1.. .6 |
| `selection_multiplier` | `0.45` | assumption | Not advanced -> less observation after gate | .2.. .8 |
| `lag_median_days` | `35` | assumption | Individual reporting lag not identified by report release dates | 7..180 |
| `lag_log_sd` | `0.9` | assumption | Long disclosure tail | .3..1.3 |
| `source_types` | `["media", "company site", "registry", "fund portfolio page", "report"]` | assumption | Requested public source classes | fixed |
| `source_p` | `[0.27, 0.4, 0.08, 0.15, 0.1]` | assumption | Self-reported evidence common | each +/- .1 |
| `source_quality_p` | `[0.25, 0.5, 0.25]` | assumption | Low/medium/high mixture | each +/- .1 |
| `judgement_probability` | `0.18` | assumption | Some cells judgement only | .05.. .35 |
| `judgement_noise` | `0.22` | assumption | Judgement is noisy and PR-influenced | .1.. .35 |
| `evidence_opportunity_p` | `0.5` | assumption | Evidence snippets on half the criteria per reported activity | .2.. .8 |
| `informative_rate` | `0.25` | assumption | Requested base information regime | fixed .25 |
| `sparse_rate` | `0.08` | assumption | Requested sparse information regime | fixed .08 |
| `unknown_live` | `0.28` | assumption | Lost public follow-up without terminal event | .1.. .5 |
| `unknown_closed` | `0.78` | assumption | Closure-dependent MNAR, before quiet increment | .5.. .95 |
| `unknown_quiet_extra` | `0.12` | assumption | Quiet cases even less observed | 0.. .2 |
| `decider_weights` | `[[0.4, 0.25, 0.2, 0.15], [0.15, 0.2, 0.25, 0.4], [0.25, 0.35, 0.25, 0.15]]` | assumption (R08/R09 qualitative heterogeneity) | Assumed heterogeneous synthetic partner profiles | simplex, each .1.. .5 |
| `decision_beta` | `6.0` | assumption | Noisy logistic score response | 3..10 |
| `decision_alpha` | `-0.4` | assumption | Many watch/pass calls | -1.5..0 |
| `capacity` | `[30, 24, 18]` | assumption | Per-decider maximum advances per semiannual gate | 10..50 |
| `considered_p` | `0.75` | assumption | Selection into screened cohort | .4..1 |
| `reconsider_pass_p` | `0.35` | assumption | Previously passed firms appear less often | .1.. .7 |
| `name_syllables` | `["zavi", "quro", "xel", "nufi", "bexo", "vuli", "qami", "zuto", "fyra", "noxa", "wyvi", "pazu"]` | assumption | Artificial syllabic identifiers, no real-name seeds | fixed |
| `name_distance` | `2` | assumption | Requested accent/case-insensitive edit-distance exclusion | fixed |
| `recovery_seed` | `2026120503` | assumption | Pre-registered analysis RNG | fixed |
| `classifier_C` | `[0.1, 1, 10]` | assumption | Inner-fold choice, never tune generator | fixed |
| `classifier_folds` | `[3, 3]` | assumption | Outer/inner grouped folds | fixed |
| `recovery_l1_bar` | `0.3` | assumption | Diagnostic weight recovery limit, no tuning | fixed |
| `dd11_ratio_bar` | `0.5` | assumption | Requested half-baseline bar by question 15 | fixed |
| `dd11_questions` | `15` | assumption | Requested pre-registered endpoint | fixed |
| `high_attrition_multiplier` | `1.8` | assumption | Stress preset on closure hazard | 1.4..2.4 |

Presets: base uses the table; sparse-evidence changes only informative_rate to 0.08; high-attrition multiplies closure hazards by 1.8. Build emits a paired 25%/8% experiment for every preset.

Held out before any run: 2025 funded count 166 +/-30% (R03), clean/health 2024 funded share .28 +/- .10 (R01). Annual counts in 2019..2023 and stage medians remain assumptions; 2019 is outside generated tracking horizon. No parameter calibration after recovery is permitted.

Additional controls registered before first build: stage_progress_probability=.65 (assumption, range .4.. .9); founder_exit_scale=.15 (assumption, .05.. .25); founder_startup_scale=1.5 (assumption, .5..2.5); name_syllable_count=4 (fixed). Priced rounds can repeat their current stage; after funding maturity progresses probabilistically. Seed next-priced-round is therefore broader than seed-to-A graduation.

Recovery controls before first fit: choice_prior_kappa=10 (assumption; uses Layer 2 weak-prior default, range 1..47), classifier_max_iter=1000 (solver limit; not a statistical target). Risk interval metadata added to truth to permit correctly integrated time-varying stage/year exposure; no random draws or hazards changed.

| Additional parameter | Value | Basis | Reason | Plausible range |
|---|---|---|---|---|
| stage_progress_probability | .65 | assumption | Repeated stages allow bridges | .4.. .9 |
| founder_exit_scale | .15 | assumption | Binomial prior exits weakly depend on team | .05.. .25 |
| founder_startup_scale | 1.5 | assumption | Poisson prior startups weakly depend on team | .5..2.5 |
| name_syllable_count | 4 | assumption | Artificial identity length | fixed |
| choice_prior_kappa | 10 | assumption / existing Layer 2 default | Weak diagnostic prior | 1..47 |
| classifier_max_iter | 1000 | assumption | Solver iteration limit | fixed |

Preset semantics: both paired panels are always produced. sparse-evidence selects the 8% panel as the focus in truth/preset.json; high-attrition changes only the closure multiplier for both panels. Rates are read from config.py, never inferred from results. Numeric literals for calendar units, four group dimensions, stage caps and one-based rubric indices are structural conventions rather than estimated parameters.

| Extracted existing control (value unchanged) | Value | Basis | Reason | Plausible range |
|---|---|---|---|---|
| closure_multiplier | 1 | assumption | Base stress multiplier | 1..2.4 |
| tracking_delay_cap_days | 180 | assumption | Intake lag after birth/start | 30..365 |
| investor_min | 12 | assumption | Small fixtures have multiple investor types | 8..30 |
| investor_scale | 2 | assumption | Investor population scales with sqrt(N) | 1..4 |
| investor_exponent | .5 | assumption | Sublinear investor count | .3.. .7 |
| founder_exit_trials | 2 | assumption | Upper bound of prior-exit count | 1..4 |
| education_bands | secondary/undergraduate/postgraduate/doctorate, uniform | assumption | Synthetic metadata, no empirical identity signal | fixed |
| qs_buckets | 1-100/101-500/501+/unranked_or_unknown, uniform | assumption | Synthetic metadata, not actual QS data | fixed |
| experience_bands | 0-4/5-9/10+ years, uniform | assumption | Synthetic metadata | fixed |

These controls were moved from inline defaults to config after the first diagnostics without changing their values. No outcome, hazard, coefficient, selection, text or recovery threshold was tuned.

## Panel v2 pre-registered changes (v1 table above unchanged)

All controls are in config_v2.py; V2_DESIGN.md specifies the freeze and calibration gate. Ranges concern simulation assumptions, not estimates of real NZ firms.

| Parameter | V2 value | Basis | Plausible range / reason |
|---|---|---|---|
| config_version | synthetic-nz.v2.0 | assumption | Separate design and artifact namespace |
| trait_sd | 2.0 logistic-normal input; trait SD approximately .31 | assumption, review power calculation | 1.5..2.5; spans worst-to-best rubric bands |
| funding_coef | [.8,.8,.8,.8] | assumption | Within prior [0,.8]; HR 2.23 across full band, about 1.28 per SD |
| closure_coef | [-.8,-.8,-.8,-.8] | assumption | Within prior [-.8,0]; inverse of the above |
| exit_coef | [.1,.15,.25,.3], unchanged | weak by design | Rare events; print power without claiming recovery |
| ventures / endpoint | 1500 / 36 months, unchanged | assumption | Preserve population scale and estimand |
| power_alpha / required | .05 / .80 | requested design gate | Two-sided Wald expected information, eight oracle effects |
| closure_hiding_probability | .60 | assumption | .1.. .9; a single mechanism, >=30 visible closure events required |
| closure_hiding_sweep | [.1,.3,.5,.7,.9] | assumption | Common uniforms; never selected using fit results |
| entry_stage_p | [.16,.64,.12,.08] | assumption, review marginal diagnosis | Preserves all four stages; corrects tiny-stage excess |
| pre2020_population_share | .85 | assumption, review early-year diagnosis | .75.. .95; watcher includes established active ventures |
| initial_tracking_delay_days | 0 | assumption | Remove artificial first-year underexposure |
| round_log_sd | .55 | assumption | Within prior .5..1.2; still heavy-tailed, less unstable tiny medians |
| funding_base_by_year | deterministic visible-target calibration, 2020..24 only | assumption, original visible count targets | Every annual stage hazard in [.03,.25]; 2025 mean of 2022..24 |
| round_scale_by_year | 2020..24 target/median; 2025 fixed 1 | assumption | [.5,2], no change to random draws or hazards |
| calibration iterations / damping | 24 / .60 | assumption | Fixed before first v2 build; original count bands unchanged |
| choice generator seeds | base+1000*k, k=0..7 | Agent 1's registered sequence | Fixed; original base retained |
| SMC seeds / prior-truth seed | recovery_seed+k, k=0..9 / 20261205 | Agent 1's sequence | Fixed; no truth/seed replacement |
| choice/DD11 bars | .30 L1 / .50 ratio at 15 | unchanged v1 requirements | No tuning; report distribution and every failure |

| Additional v2 control | Value | Basis | Reason |
|---|---|---|---|
| independent_venture_hazards | true | assumption, calibration implementation | Stable per-venture child of the existing hazard process; unchanged root seed; avoids random-stream cascades between unrelated ventures. Registered before any v2 power calculation or recovery. |

### Frozen visible-target calibration

Stable per-venture streams reached zero stage-count band violations after four evaluations (iterations 0..3). The original shared-stream 24-evaluation trace is retained separately; no recovery or power calculation had run. All 2020..2024 funding baselines are in [.03,.25]. The numerical grids and amount multipliers are now frozen in config_v2.py before full v2 generation and recovery. 2025 rates are the 2022..2024 mean and its amount scales stay 1. Neither held-out target was scored or used.

| Year | Pre-seed baseline | Seed baseline | Series A baseline | Series B+ baseline | Amount multipliers |
|---|---|---|---|---|---|
| 2020 | 0.09993287 | 0.08207414 | 0.07225431 | 0.08454918 | [1.1906604593568053, 0.8528731305731705, 1.0222086760642854, 1.0728654447921324] |
| 2021 | 0.12680099 | 0.13560748 | 0.05910704 | 0.10053695 | [1.275223929321989, 0.893434418488851, 1.3048679294236083, 0.8715482422651365] |
| 2022 | 0.14236031 | 0.13155761 | 0.03771733 | 0.03849033 | [1.099502804831655, 0.9976001066767047, 1.1723866597639145, 1.2025344616313343] |
| 2023 | 0.21613984 | 0.15577962 | 0.04549489 | 0.04162251 | [0.895595105035394, 0.9550739577437078, 1.18716038556595, 0.7919327221475226] |
| 2024 | 0.18889510 | 0.21730942 | 0.04754889 | 0.06523647 | [0.9725128955209946, 0.9601634582271286, 1.1894487569120602, 0.9181792607279682] |
| 2025 | 0.18246508 | 0.16821555 | 0.04358704 | 0.04844977 | [1.0, 1.0, 1.0, 1.0] |


## V2.1 disclosure of moved ranges (v1/v2 tables above preserved)

The stress-assumption parameter is exactly `trait_sd`: the standard deviation of
the Gaussian input BEFORE the logistic transform. V1 set it to .8 with a stated
range [.5,1.2]. V2 set it to 2.0, OUTSIDE that original range, and restated the
range as [1.5,2.5]. It was chosen to span the rubric bands and improve expected
hazard information, as a benchmark stress assumption rather than an NZ estimate.
It is NOT the approximately .314 empirical SD of the resulting bounded latent
traits: those are logistic-transformed correlated Gaussian draws (with small
sector shifts); their SD is induced nonlinearly by the input SD and distribution.

A comparison of all v1/v2 config differences and the design/parameter documents
finds one other existing parameter whose old range does not cover the new value:
`entry_stage_p` moved from [.58,.29,.10,.03], each +/- .1 and renormalised, to
[.16,.64,.12,.08]. The first two components exceed those old component ranges.
V2 replaced that sensitivity convention with the fixed design-visible calibrated
mix (all four stages retained); it did not state a new numerical sensitivity range.
V2.1 keeps that mix fixed and explicitly restates its range as fixed for this run.
`initial_tracking_delay_days=0` is a new v2 control replacing the v1 intake delay
bounded by `tracking_delay_cap_days=180` (old cap sensitivity 30..365 days). For the
pre-2020 cohort, v2 replaces a random delay by a fixed zero delay. Zero was already
in the v1 random-delay support; the cap parameter and its range did not change.
This is a changed distributional assumption, not another numerically moved range;
the new pre-2020 delay control is fixed zero.
Other existing changed numerical controls stay within their original ranges:
funding/closure coefficients at inclusive +/- .8, round_log_sd .55, and funding
baselines within [.03,.25]. V2's new grids, amount scales [.5,2], pre-2020 share
[.75,.95], hiding and power settings are new controls, not silently moved v1 ranges.

V2.1 closure hiding uses base .78 (assumption, sensitivity [.1,.9]) and quiet
multiplier 15/13 (fixed, inherited from v1 (.78+.12)/.78). The clipped product is
the sole closure hiding probability. No recovery-selected calibration is allowed.


Block 2 provenance: N3 public VEE pull completed 2026-12-06; HEAD remains
`1c1316741f43874ad25e10424b9e9695de9c3b30`. Rebuilt name blocklist: 5,692 strings;
4,231 v2.1 names rechecked, zero full-name or bare-token collisions within distance
2 after case/accent normalization. N2 fixture_ventures=120 remains the original
default; N1 pyarrow=26.0.1, Parquet fields are text, uncompressed format 2.6.
These infrastructure choices do not change generation or recovery parameters.
