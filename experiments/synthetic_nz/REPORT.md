Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Results from the fixed-seed synthetic experiment

Nothing here says anything about real companies, founders, investors or funds. Public aggregate sources motivate a few comparators; most generative controls are assumptions. Recovery results were not used to retune the generator. Read RESEARCH.md and PARAMETERS.md for provenance and scope.

## Acceptance summary

| Item | Result | Evidence |
|---|---|---|
| 1 Determinism | PASS | Two independent final builds at N=1500: 35 files byte-identical, identical SHA-256 digests; small fixture repeated as well |
| 2 Schema, IDs, foreign keys | PASS for CSV | All rows of both full panels validated; 8 strict row schemas. Parquet NOT RUN |
| 3 No time leakage | PASS | Every full observation provenance link checked; public template parser independently checked on all fixture snippets; future-evidence plant fails |
| 4 Missing never zero | PASS | Explicit missing; pre-entry cells missing; numeric market zeros are valid measurements, never missing codes |
| 5 Name safety | PASS against extracted blocklist; completeness UNVERIFIED | 5692 blocked strings; 4251 names checked; 276 candidates regenerated; zero remaining edit-distance <=2 matches. Names encoded in images/binaries not covered |
| 6 Revealed preference | FAIL overall / 5 of 6 error bars pass | All six default sampler fits converge; capacity/selection d2 error .309294 exceeds registered .30 |
| 6 Hazard recovery | FAIL | Weak planted effects are not reliably recovered; signs can flip even with complete oracle follow-up |
| 6 MNAR demonstration | PASS as single-seed distortion check | Known-only errors worsen for all three endpoints; unchanged repo missing-at-random limitation retained |
| 6 Trade-off DD11-style bar | FAIL | 15-question ratio 0.661843 > .5; single partner, not the 40-truth DD11 study |
| 6 Minimal classifier | PASS for template diagnostic | 3x3 nested GroupKFold by venture; recall/precision 1 at both rates; trivial template syntax, no real-prose claim |
| 7 Realism | FAIL overall | 55 / 76 comparators pass. One of two held-out targets fails |
| 8 Quality | PASS | 11 new tests pass; 5 existing calibration boundary tests pass (8-test run includes 3 new boundary tests); Ruff check and format --check clean on 17 Python files |
| Committed generated fixture | NOT DONE under hard boundary | Only fixture recipe committed; <=120-venture fixtures generated externally |
| Parquet copies | NOT RUN | Neither approved environment nor existing repository environment has pyarrow/fastparquet; no unapproved package installed |
| Loader | PASS load/structure/dossier; FAIL completeness | Existing schema loader accepts all 1500 ventures, zero structure/dossier issues; 15202 missing measurements block full evaluation |


## Counts per table

| Table | panel-v1-info25 | panel-v1-info08 |
|---|---|---|
| ventures | 1500 | 1500 |
| founders | 2674 | 2674 |
| events | 3112 | 3112 |
| investors | 77 | 77 |
| evidence | 25033 | 25033 |
| observations | 288000 | 288000 |
| outcomes | 4500 | 4500 |
| decisions | 15180 | 15180 |


Public funding/update records are separate event types. All six common tables are byte-identical across the paired information panels. Truth lives only in the sibling truth/ directory. Main digest manifest: ~/synthetic-nz-out/truth/manifest.json. Reproducibility builds: ~/synthetic-nz-out/base-replay and base-replay-2, each with its own manifest.

## Revealed preference recovery

Existing calibration.choices + sampler, four group weights, fixed equal within-group weights. Fits use the historical deciders’ stored internal assessments, not public sparse ratings. The unconstrained comparison removes both capacity and selection; it does not identify their separate causal contributions. No partner pooling. Registered L1 diagnostic bar .30; convergence gate unchanged: R-hat <1.01, ESS >=400.

| Scenario | Decider | Cases | Advance rate | True group weights | Estimated group weights | L1 error | Max R-hat | Min ESS | Result |
|---|---|---|---|---|---|---|---|---|---|
| capacity_and_selection | d0 | 5010 | 0.071856 | [0.4,0.25,0.2,0.15] | [0.4219741671268921,0.23093342047372553,0.15384852267114518,0.19324388972823742] | 0.130436 | 1.002272 | 2524.044018 | pass |
| capacity_and_selection | d1 | 5004 | 0.057554 | [0.15,0.2,0.25,0.4] | [0.12320701864132459,0.23359962275978768,0.1788903229224253,0.46430303567646064] | 0.195805 | 1.002044 | 2425.003501 | pass |
| capacity_and_selection | d2 | 5166 | 0.041812 | [0.25,0.35,0.25,0.15] | [0.19038464134969796,0.42990432134860507,0.15496841782318507,0.22474261947851057] | 0.309294 | 1.001982 | 2508.750777 | fail |
| unconstrained_no_selection | d0 | 11280 | 0.379965 | [0.4,0.25,0.2,0.15] | [0.41129802018784,0.25455820087379294,0.19553193660201804,0.13861184233634602] | 0.031712 | 1.002467 | 2454.386426 | pass |
| unconstrained_no_selection | d1 | 11280 | 0.385284 | [0.15,0.2,0.25,0.4] | [0.19199528442110292,0.17970619126651718,0.23644065674090448,0.39185786757147656] | 0.083991 | 1.001584 | 2642.972894 | pass |
| unconstrained_no_selection | d2 | 11280 | 0.391489 | [0.25,0.35,0.25,0.15] | [0.27734387212459927,0.35629639230332527,0.22107522461319393,0.14528451095887887] | 0.067281 | 1.002524 | 2922.881609 | pass |


## Hazard recovery and MNAR

Auxiliary signed-coefficient MLE calls the repository’s unchanged cause-specific likelihood, with oracle stage/year/sector/frailty exposure offsets. It is not a run of the Bayesian outcome-calibration service. Coefficients follow team, problem/solution, market, traction. Even this favourable oracle assessment struggles with small effects and rare exits. No numerical hazard-recovery success tolerance was registered; recovery is reported failed rather than adding a post-hoc tolerance.

| Endpoint | Follow-up | N | Events | True coefficients | Estimated coefficients | Intercept (true 0) | L1 error | Optimizer success |
|---|---|---|---|---|---|---|---|---|
| next_priced_round_36m | oracle_complete | 1500 | 329 | [0.15,0.35,0.3,0.4] | [-0.21299540316300086,0.5181941151396098,0.5426684166972889,0.6232442945130858] | 0.047075 | 0.997102 | True |
| next_priced_round_36m | observed_MNAR | 698 | 49 | [0.15,0.35,0.3,0.4] | [0.09675562440225766,1.0766408277105028,0.5406438297037385,-0.5176414236979913] | -1.178491 | 1.938170 | True |
| closed | oracle_complete | 1500 | 302 | [-0.25,-0.15,-0.1,-0.35] | [0.03966785550914914,-0.31909358094927837,-0.346333362146487,-0.46981557021872] | -0.034315 | 0.824910 | True |
| closed | observed_MNAR | 822 | 6 | [-0.25,-0.15,-0.1,-0.35] | [2.917822415153195,-3.126269344031082,0.32795846234496234,-0.8258060332592277] | -3.601458 | 7.047856 | True |
| exited | oracle_complete | 1500 | 42 | [0.1,0.15,0.25,0.3] | [-2.4244791659936635,0.2768774396856867,0.8452248974968074,0.1994757717090082] | -0.156539 | 3.347106 | True |
| exited | observed_MNAR | 822 | 6 | [0.1,0.15,0.25,0.3] | [-0.5259684592438991,-1.4792644708235574,1.734915408566659,-3.6031891936346385] | -1.721948 | 7.643338 | True |


Known-only follow-up raises coefficient error from .997102 to 1.938170 for funding, .824910 to 7.047856 for closure, and 3.347106 to 7.643338 for exit. This is a one-seed selection-distortion demonstration, not a Monte Carlo estimate of statistical bias. The observed funding intercept is -1.178491 versus .047075 with complete truth. The repo’s actual limitation is retained in outcome-recovery.json: “Cases with no follow-up are left out, which assumes follow-up does not depend on the outcome given the ratings.” The planted closure-dependent unknown mechanism violates that assumption.

## Trade-off error versus questions

Truthful simulated partner d2, Case 2 ranking prior and candidate questions, existing exact SMC (4000 particles, 20 moves). Truth is on some within-group ranking boundaries. Ratio after 15 questions: 0.661843; required <=.5. FAIL without tuning. This is one partner, not the full DD11 replicated study.

| Questions | L1 error |
|---|---|
| 0 | 0.678228 |
| 1 | 0.667854 |
| 2 | 0.640386 |
| 3 | 0.643725 |
| 4 | 0.643469 |
| 5 | 0.657700 |
| 6 | 0.634600 |
| 7 | 0.640979 |
| 8 | 0.605569 |
| 9 | 0.649930 |
| 10 | 0.521360 |
| 11 | 0.503821 |
| 12 | 0.474866 |
| 13 | 0.460749 |
| 14 | 0.448964 |
| 15 | 0.448881 |


## Minimal informative-snippet classifier

TF-IDF + logistic regression, 3 outer and 3 inner GroupKFold splits by venture. Inner balanced accuracy selects C from [.1,1,10]. Each outer fold’s training ventures are disjoint from its test ventures; vocabulary and classifier are fitted inside folds. Truth supplies evaluation labels only. Informative and boilerplate templates have distinct grammar, so perfect recall is unsurprising and does not validate an extractor for real public text.

| Panel | Snippets | Informative | Actual informative rate | Recall | Precision | Balanced accuracy | Selected C by outer fold |
|---|---|---|---|---|---|---|---|
| panel-v1-info25 | 25033 | 6251 | 0.249710 | 1.000000 | 1.000000 | 1.000000 | [0.1,0.1,0.1] |
| panel-v1-info08 | 25033 | 1990 | 0.079495 | 1.000000 | 1.000000 | 1.000000 | [1,1,1] |


## Realism scorecard

These tolerances were fixed in GENERATOR.md before the first build. No calibration was performed after seeing recovery. Counts below use all true funding events, including unreported ones; the public events table is visibility-selected. R01/R03 YCF totals cover a different instrument/coverage universe, so this is an approximate check. Transferring an H2 stage distribution to annual counts is explicitly an assumption. No 2019 events are generated. Median amounts are assumed stage targets, not sourced medians. Seed next-priced includes repeat-stage rounds; it is not synonymous with seed-to-Series-A graduation.

| Metric | Generated | Target | Tolerance low | Tolerance high | Basis | Held out | Result |
|---|---|---|---|---|---|---|---|
| funding_count_2020 | 66 | 140 | 91.000000 | 189.000000 | assumption | False | fail |
| funding_count_2020_Pre-seed | 31 | 22.400000 | 14.560000 | 30.240000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2020_Pre-seed | 538939.000000 | 500000 | 300000.000000 | 700000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2020_Seed | 24 | 91.000000 | 59.150000 | 122.850000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2020_Seed | 1752601.000000 | 1500000 | 900000.000000 | 2100000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2020_Series A | 10 | 15.400000 | 10.010000 | 20.790000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2020_Series A | 5095081.500000 | 6000000 | 3600000.000000 | 8400000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2020_Series B+ | 1 | 11.200000 | 7.280000 | 15.120000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2020_Series B+ | 14679933.000000 | 18000000 | 10800000.000000 | 25200000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2021 | 129 | 175 | 113.750000 | 236.250000 | assumption | False | pass |
| funding_count_2021_Pre-seed | 60 | 28.000000 | 18.200000 | 37.800000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2021_Pre-seed | 513161.000000 | 500000 | 300000.000000 | 700000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2021_Seed | 46 | 113.750000 | 73.937500 | 153.562500 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2021_Seed | 1752535.500000 | 1500000 | 900000.000000 | 2100000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2021_Series A | 18 | 19.250000 | 12.512500 | 25.987500 | assumption: R01 H2 shares transferred to other years | False | pass |
| median_nzd_2021_Series A | 4376525.500000 | 6000000 | 3600000.000000 | 8400000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2021_Series B+ | 5 | 14.000000 | 9.100000 | 18.900000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2021_Series B+ | 13315227.000000 | 18000000 | 10800000.000000 | 25200000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2022 | 94 | 135 | 87.750000 | 182.250000 | assumption | False | pass |
| funding_count_2022_Pre-seed | 40 | 21.600000 | 14.040000 | 29.160000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2022_Pre-seed | 372342.500000 | 500000 | 300000.000000 | 700000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2022_Seed | 36 | 87.750000 | 57.037500 | 118.462500 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2022_Seed | 1291099.000000 | 1500000 | 900000.000000 | 2100000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2022_Series A | 15 | 14.850000 | 9.652500 | 20.047500 | assumption: R01 H2 shares transferred to other years | False | pass |
| median_nzd_2022_Series A | 6436621.000000 | 6000000 | 3600000.000000 | 8400000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2022_Series B+ | 3 | 10.800000 | 7.020000 | 14.580000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2022_Series B+ | 20105700.000000 | 18000000 | 10800000.000000 | 25200000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2023 | 80 | 144 | 93.600000 | 194.400000 | R05 different coverage | False | fail |
| funding_count_2023_Pre-seed | 26 | 23.040000 | 14.976000 | 31.104000 | assumption: R01 H2 shares transferred to other years | False | pass |
| median_nzd_2023_Pre-seed | 727385.000000 | 500000 | 300000.000000 | 700000.000000 | assumption; R04 magnitude only | False | fail |
| funding_count_2023_Seed | 32 | 93.600000 | 60.840000 | 126.360000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2023_Seed | 1936642.000000 | 1500000 | 900000.000000 | 2100000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2023_Series A | 16 | 15.840000 | 10.296000 | 21.384000 | assumption: R01 H2 shares transferred to other years | False | pass |
| median_nzd_2023_Series A | 5367033.000000 | 6000000 | 3600000.000000 | 8400000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2023_Series B+ | 6 | 11.520000 | 7.488000 | 15.552000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2023_Series B+ | 14232235.000000 | 18000000 | 10800000.000000 | 25200000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2024 | 112 | 146 | 94.900000 | 197.100000 | R01 | False | pass |
| funding_count_2024_Pre-seed | 31 | 23.360000 | 15.184000 | 31.536000 | assumption: R01 H2 shares transferred to other years | False | pass |
| median_nzd_2024_Pre-seed | 904109.000000 | 500000 | 300000.000000 | 700000.000000 | assumption; R04 magnitude only | False | fail |
| funding_count_2024_Seed | 53 | 94.900000 | 61.685000 | 128.115000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2024_Seed | 1518802.000000 | 1500000 | 900000.000000 | 2100000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2024_Series A | 18 | 16.060000 | 10.439000 | 21.681000 | assumption: R01 H2 shares transferred to other years | False | pass |
| median_nzd_2024_Series A | 4015794.500000 | 6000000 | 3600000.000000 | 8400000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2024_Series B+ | 10 | 11.680000 | 7.592000 | 15.768000 | assumption: R01 H2 shares transferred to other years | False | pass |
| median_nzd_2024_Series B+ | 19313106.000000 | 18000000 | 10800000.000000 | 25200000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2025 | 108 | 166 | 116.200000 | 215.800000 | R03 | True | fail |
| funding_count_2025_Pre-seed | 42 | 26.560000 | 17.264000 | 35.856000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2025_Pre-seed | 581487.000000 | 500000 | 300000.000000 | 700000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2025_Seed | 42 | 107.900000 | 70.135000 | 145.665000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2025_Seed | 1597357.000000 | 1500000 | 900000.000000 | 2100000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2025_Series A | 20 | 18.260000 | 11.869000 | 24.651000 | assumption: R01 H2 shares transferred to other years | False | pass |
| median_nzd_2025_Series A | 6550847.000000 | 6000000 | 3600000.000000 | 8400000.000000 | assumption; R04 magnitude only | False | pass |
| funding_count_2025_Series B+ | 4 | 13.280000 | 8.632000 | 17.928000 | assumption: R01 H2 shares transferred to other years | False | fail |
| median_nzd_2025_Series B+ | 17536606.500000 | 18000000 | 10800000.000000 | 25200000.000000 | assumption; R04 magnitude only | False | pass |
| seed_next_priced_24m | 0.236467 | 0.180000 | 0.080000 | 0.280000 | assumption; next-priced includes same-stage rounds, not seed-to-A | False | pass |
| seed_next_priced_36m | 0.299145 | 0.260000 | 0.160000 | 0.360000 | assumption; next-priced includes same-stage rounds, not seed-to-A | False | pass |
| closed_36m | 0.219283 | 0.200000 | 0.100000 | 0.300000 | assumption bounded qualitatively by R06 | False | pass |
| exited_36m | 0.032423 | 0.040000 | 0 | 0.140000 | assumption | False | pass |
| clean_health_2024_deal_share | 0.285714 | 0.280000 | 0.180000 | 0.380000 | R01 | True | pass |
| population_sector_enterprise_software | 0.346000 | 0.340000 | 0.240000 | 0.440000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_fintech | 0.060000 | 0.070000 | 0 | 0.170000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_retail_ecommerce | 0.040667 | 0.040000 | 0 | 0.140000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_media | 0.028667 | 0.030000 | 0 | 0.130000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_healthtech | 0.138667 | 0.130000 | 0.030000 | 0.230000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_biotech | 0.040667 | 0.050000 | 0 | 0.150000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_agritech | 0.085333 | 0.080000 | 0 | 0.180000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_cleantech | 0.113333 | 0.120000 | 0.020000 | 0.220000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_advanced_materials | 0.036667 | 0.030000 | 0 | 0.130000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_manufacturing | 0.022667 | 0.025000 | 0 | 0.125000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_aerospace | 0.022667 | 0.025000 | 0 | 0.125000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_energy | 0.028667 | 0.025000 | 0 | 0.125000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_food_beverage | 0.020000 | 0.020000 | 0 | 0.120000 | assumption; population mix differs from deal mix | False | pass |
| population_sector_consumer_products | 0.016000 | 0.015000 | 0 | 0.115000 | assumption; population mix differs from deal mix | False | pass |
| reporting_lag_median_nonintake_days | 35.000000 | 35 | 15 | 90 | assumption; no verified individual disclosure-lag target | False | pass |
| unknown_share | 0.534667 | 0.400000 | 0.250000 | 0.550000 | assumption | False | pass |
| quiet_closure_unknown_minus_raised_unknown | 0.133552 | 0.300000 | 0.100000 | 1.000000 | assumption: MNAR visibility ordering | False | pass |


Complete-window seed-entry cohort: 351. Unknown rate among quietly closing ventures: 0.984615; among ventures with a true primary funding event: 0.851064. Held-out 2025 count: 108 versus 166, FAIL. Held-out clean/health 2024 funding share: .285714 versus .28, PASS.

## Endpoint class balances

| Endpoint | event | no_event | censored | competing_event | unknown |
|---|---|---|---|---|---|
| closed | 6 | 602 | 208 | 6 | 678 |
| exited | 6 | 602 | 208 | 6 | 678 |
| next_priced_round_36m | 49 | 459 | 180 | 10 | 802 |


## Loader and import gaps

Gate 2025-12-31, info25: 1500 ventures, 5547 proposed claims, 15202 missing measurements. Existing JsonProjectRepository.load accepts schema version 1; structural validation and evidence preview have zero issues. Full semantic validation reports one error per missing cell. No venture has every public criterion rated at that gate, so no complete-case ranking is claimed. A separate proof loads from only ventures.csv, observations.csv and evidence.csv with no truth folder present. Claims stay unreviewed; no human approval is invented.

Mandate branch excluded: the sector/stage sidecars have no lossless mapping to the Case 2 mandate labels. Decision histories, gate cohorts/capacity, outcome follow-up, source quality and alternative snippets remain in panel sidecars rather than changing a project schema. Source classifications stay unknown. Observations encode numeric market fields as decimal strings because those two Case 2 criteria have no ordinal rungs. Project files are loadable and editable but incomplete for full evaluation.

## Research provenance and unverified targets

All sources were read as individual public pages on 2026-12-05. Verified aggregate sources and dates are in RESEARCH.md: NZGCP Autumn 2025, Spring 2024, Spring 2025, Autumn 2026; PwC Autumn 2024 public landing page; Stats NZ business demography (2024 and Stats NZ Table 11 2025 republished by Figure.NZ); NBER w22587 (2016-09) and w33483 (2025-02); Blackbird’s undated process page; Austin/Lee/Fine (2016-02-09). No company, founder or investor facts are retained in these artifacts.

Unverified/not used to set empirical parameters: comparable 2019–2022 stage counts, stage medians for 2019–2025, NZ/Australasian cohort graduation, venture closure/exit rates, individual disclosure lag, numerical fund capacity, quantitative bias corrections, the Morris et al. full page. Carta dates were inconsistent in the returned archive and no Carta figure was used. All such controls are assumptions.

## Planted controls and basis flags

The full basis/range table is in PARAMETERS.md; current controls below are synthetic planted values, not estimates. Structural calendar/scale constants and unchanged engine settings are not empirical parameters.

| Parameter | Planted value | Basis |
|---|---|---|
| seed | 2026120502 | assumption |
| ventures | 1500 | assumption |
| fixture_ventures | 120 | assumption |
| start | 2020-01-01 | assumption |
| end | 2025-12-31 | assumption |
| founded_start | 2012-01-01 | assumption |
| stages | ["Pre-seed","Seed","Series A","Series B+"] | R01 |
| entry_stage_p | [0.58,0.29,0.1,0.03] | assumption |
| sector_p | [0.34,0.07,0.04,0.03,0.13,0.05,0.08,0.12,0.03,0.025,0.025,0.025,0.02,0.015] | assumption |
| regions | ["Northland","Auckland","Waikato","Bay of Plenty","Gisborne","Hawke's Bay","Taranaki","Manawatu-Whanganui","Wellington","Tasman","Nelson","Marlborough","West Coast","Canterbury","Otago","Southland"] | R07 |
| region_p | [0.01,0.5,0.05,0.04,0.005,0.015,0.015,0.025,0.17,0.005,0.01,0.005,0.005,0.1,0.035,0.01] | assumption |
| trait_corr | [[1,0.25,0.2,0.3],[0.25,1,0.35,0.25],[0.2,0.35,1,0.4],[0.3,0.25,0.4,1]] | assumption |
| trait_sd | 0.800000 | assumption |
| sector_shift | 0.120000 | assumption |
| criterion_noise | 0.120000 | assumption |
| pr_beta | [2,3] | assumption |
| quiet_probability | 0.220000 | assumption |
| founder_counts | [1,2,3] | assumption |
| founder_count_p | [0.4,0.45,0.15] | assumption |
| funding_base | [0.09,0.13,0.1,0.06] | assumption |
| closure_base | [0.1,0.08,0.055,0.035] | assumption (R06 sanity bound) |
| exit_base | [0.006,0.012,0.025,0.04] | assumption |
| funding_coef | [0.15,0.35,0.3,0.4] | assumption (R09 qualitative direction) |
| closure_coef | [-0.25,-0.15,-0.1,-0.35] | assumption |
| exit_coef | [0.1,0.15,0.25,0.3] | assumption |
| frailty_sd | 0.450000 | assumption |
| annual_funding_multiplier | [0.85,1.2,1.0,0.85,1.0,1.1] | assumption |
| round_medians | [500000,1500000,6000000,18000000] | assumption (R04 magnitude only) |
| round_log_sd | 0.850000 | assumption |
| grant_median | 100000 | assumption |
| activity_rate | [0.7,1.1,1.7,2.2] | assumption |
| activity_traction_effect | 0.800000 | assumption |
| quiet_rate_multiplier | 0.120000 | assumption |
| event_types | ["grant","product_update","customer_win","hire","press","partnership","pivot","downsize"] | assumption |
| event_type_p | [0.07,0.23,0.2,0.13,0.13,0.13,0.06,0.05] | assumption |
| report_intercept | -0.400000 | assumption |
| report_stage_effect | 0.350000 | assumption |
| report_pr_effect | 1.200000 | assumption |
| report_sector_effect | 0.150000 | assumption |
| closure_reporting_multiplier | 0.350000 | assumption |
| selection_multiplier | 0.450000 | assumption |
| lag_median_days | 35 | assumption |
| lag_log_sd | 0.900000 | assumption |
| source_types | ["media","company site","registry","fund portfolio page","report"] | assumption |
| source_p | [0.27,0.4,0.08,0.15,0.1] | assumption |
| source_quality_p | [0.25,0.5,0.25] | assumption |
| judgement_probability | 0.180000 | assumption |
| judgement_noise | 0.220000 | assumption |
| evidence_opportunity_p | 0.500000 | assumption |
| informative_rate | 0.250000 | assumption |
| sparse_rate | 0.080000 | assumption |
| unknown_live | 0.280000 | assumption |
| unknown_closed | 0.780000 | assumption |
| unknown_quiet_extra | 0.120000 | assumption |
| decider_weights | [[0.4,0.25,0.2,0.15],[0.15,0.2,0.25,0.4],[0.25,0.35,0.25,0.15]] | assumption (R08/R09 qualitative heterogeneity) |
| decision_beta | 6.000000 | assumption |
| decision_alpha | -0.400000 | assumption |
| capacity | [30,24,18] | assumption |
| considered_p | 0.750000 | assumption |
| reconsider_pass_p | 0.350000 | assumption |
| name_syllables | ["zavi","quro","xel","nufi","bexo","vuli","qami","zuto","fyra","noxa","wyvi","pazu"] | assumption |
| name_distance | 2 | assumption |
| recovery_seed | 2026120503 | assumption |
| classifier_C | [0.1,1,10] | assumption |
| classifier_folds | [3,3] | assumption |
| recovery_l1_bar | 0.300000 | assumption |
| dd11_ratio_bar | 0.500000 | assumption |
| dd11_questions | 15 | assumption |
| high_attrition_multiplier | 1.800000 | assumption |
| stage_progress_probability | 0.650000 | assumption |
| founder_exit_scale | 0.150000 | assumption |
| founder_startup_scale | 1.500000 | assumption |
| name_syllable_count | 4 | assumption |
| choice_prior_kappa | 10.000000 | assumption / existing Layer 2 default |
| classifier_max_iter | 1000 | assumption |
| closure_multiplier | 1.000000 | assumption |
| tracking_delay_cap_days | 180 | assumption |
| investor_min | 12 | assumption |
| investor_scale | 2 | assumption |
| investor_exponent | 0.500000 | assumption |
| founder_exit_trials | 2 | assumption |
| education_bands | ["secondary","undergraduate","postgraduate","doctorate"] | assumption |
| qs_buckets | ["1-100","101-500","501+","unranked_or_unknown"] | assumption |
| experience_bands | ["0-4 years","5-9 years","10+ years"] | assumption |


## Verification scope and deviations

Executed: two full N=1500 deterministic builds, complete CSV/schema/FK/name/provenance validation for both panels, 11 new tests, five existing boundary tests, three deliberately failing external plants (then removed), all six choice fits at default settings, three paired outcome likelihood fits, one 15-question trade-off curve, both nested classifier checks, all realism rows, N=60 builds/validation for sparse and high-attrition presets, existing-format loader, and Ruff check/format. Not executed: whole repository suite, Monte Carlo/SBC recovery study, full 40-partner DD11 reproduction, Bayesian outcome service, Parquet writer/reader, exhaustive name identification in binary assets, any real-data study.

Hard-boundary resolution: committed fixture is a recipe only. The worktree was created by the managed desktop tool at ~/.codex/worktrees/venture-frame-synth/venture-frame instead of the requested adjacent directory. Existing main-checkout .venv was reused read-only for engine dependencies; only the approved external venv received installations. Early Ruff invocation created a cache outside the authorized source subtree; it was removed and subsequent runs disabled caching. VEE STATUS.md/DATA_USE.md were read as requested; raw tool output included individual source facts, but none was copied into generated or committed artifacts. No access to ~/mcda-data or MCDA_DATA, no vcbench file read, no graph update or graph modification, no engine/schema/frontend changes, no push/PR/tag/release.

## Name rejection audit

Exact replay of the name stream reproduced all 4,251 names. Rejected candidates: 276 duplicate synthetic identities and 0 candidates within edit distance 2 of the extracted blocklist. Remaining blocklist collisions: 0. The blocklist itself was never written or printed.
