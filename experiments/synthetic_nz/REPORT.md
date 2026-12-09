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


# Panel v2: design revision beside the unchanged v1 record

The entire v1 report above is preserved byte-for-byte, also archived as REPORT_V1.md. All v1 data, manifests and analyses are unchanged. V2 has its own config version and external output directory. The review explains the v1 choice and hazard failures: these failures are within noise or underpowered, not generator bugs. DD11 also exposes a method/prior limitation. Nothing here describes a real company or fund.

## V2 acceptance and remaining gaps

| Check | Result | Evidence |
|---|---|---|
| Pre-generation design | PASS | V2_DESIGN committed at 3c20f98; calibration frozen at 9dab345 before any recovery |
| Oracle power | PASS | All eight registered generator cohorts pass >=80% for funding/closure effects; rare exits weak by design |
| Closure visibility | PASS | 149 visible of 332 true endpoint events; minimum 30 |
| Full determinism | PASS | Two N=1500 builds: 39 data files and data manifests byte-identical |
| Schemas/FKs/time/missing | PASS | Both complete public panels; decider FK added; planted violations rejected |
| Name safety | PASS on pinned text clone | Full names and bare tokens, normalized edit distance <=2, zero remaining collisions |
| Choice headline | 8-seed distribution below | 48 fits, same .30 bar and default convergence gate; pure no-capacity control retains selection |
| DD11 | FAIL for most runs | Original partners, .50 ratio and 15 questions retained; controls below |
| Realism | 72/76 pass | funding_count_2025, funding_count_2025_Pre-seed, funding_count_2025_Seed, quiet_closure_unknown_minus_raised_unknown |
| Quality | PASS | 29 tests; Ruff check/format clean; v1 preserved |
| Parquet | NOT DONE | N1 unticked; no pyarrow installed |
| Committed generated fixture | NOT DONE | N2 unticked; two external 120-venture fixtures only |
| Reference refresh | NOT DONE | N3 unticked; pinned existing clone unchanged |
| Full project completeness | FAIL | Loader accepts schema and dossier; 13796 missing measurements still block complete evaluation |

## Power before and after, fixed alpha .05

Expected Fisher information includes an intercept and the oracle stage/year/sector/frailty exposure. The calculation is the same Poisson equivalent reviewed by Agent 1. Wider trait spread alone was insufficient for the original small coefficients. V2 therefore uses funding/closure effects at the original plausible range endpoints; population size and the 36-month endpoint remain unchanged. Exit effects are unchanged and explicitly weak by design. High expected power is a design gate, not a guarantee about every realised estimate.

| Endpoint | Trait | V1 effect | V1 SE | V1 power | V2 effect | V2 SE | V2 power | V1/V2 events | V2 declaration |
|---|---|---|---|---|---|---|---|---|---|
| next_priced_round_36m | team | 0.150000 | 0.345366 | 0.071876 | 0.800000 | 0.179524 | 0.993724 | 329/384 | recoverable |
| next_priced_round_36m | problem_solution | 0.350000 | 0.347745 | 0.171680 | 0.800000 | 0.177001 | 0.994763 | 329/384 | recoverable |
| next_priced_round_36m | market | 0.300000 | 0.365422 | 0.130063 | 0.800000 | 0.188106 | 0.989075 | 329/384 | recoverable |
| next_priced_round_36m | traction | 0.400000 | 0.366982 | 0.193297 | 0.800000 | 0.191852 | 0.986444 | 329/384 | recoverable |
| closed | team | -0.250000 | 0.343891 | 0.112395 | -0.800000 | 0.196310 | 0.982794 | 302/332 | recoverable |
| closed | problem_solution | -0.150000 | 0.346722 | 0.071703 | -0.800000 | 0.199085 | 0.980225 | 302/332 | recoverable |
| closed | market | -0.100000 | 0.367453 | 0.058527 | -0.800000 | 0.204068 | 0.975020 | 302/332 | recoverable |
| closed | traction | -0.350000 | 0.365531 | 0.159827 | -0.800000 | 0.205803 | 0.973025 | 302/332 | recoverable |
| exited | team | 0.100000 | 0.893348 | 0.051437 | 0.100000 | 0.423889 | 0.056400 | 42/75 | weak by design |
| exited | problem_solution | 0.150000 | 0.915252 | 0.053083 | 0.150000 | 0.416045 | 0.065020 | 42/75 | weak by design |
| exited | market | 0.250000 | 0.949479 | 0.057979 | 0.250000 | 0.448559 | 0.086277 | 42/75 | weak by design |
| exited | traction | 0.300000 | 0.956149 | 0.061352 | 0.300000 | 0.459451 | 0.100093 | 42/75 | weak by design |

| Generator seed | Funding min power | Closure min power | Exit min power (weak) | Gate |
|---|---|---|---|---|
| 2026120502 | 0.986444 | 0.973025 | 0.056400 | True |
| 2026121502 | 0.987992 | 0.973097 | 0.056486 | True |
| 2026122502 | 0.981533 | 0.964187 | 0.056167 | True |
| 2026123502 | 0.986434 | 0.977446 | 0.056438 | True |
| 2026124502 | 0.983973 | 0.967936 | 0.056359 | True |
| 2026125502 | 0.991580 | 0.975826 | 0.056888 | True |
| 2026126502 | 0.989426 | 0.974266 | 0.056416 | True |
| 2026127502 | 0.988252 | 0.971452 | 0.056836 | True |

## Actual latent-trait spread (not an empirical NZ estimate)

| Trait | V1 SD | V2 SD |
|---|---|---|
| team | 0.175662 | 0.313995 |
| problem_solution | 0.183229 | 0.321397 |
| market | 0.177619 | 0.315143 |
| traction | 0.176867 | 0.314324 |

## Outcome estimates, unchanged recovery reporting

The existing repo likelihood and the original BFGS settings are unchanged. V1 had no registered numerical hazard-error pass tolerance, so none is invented here. Point estimates, optimizer status and L1 errors remain visible. Oracle exposure offsets are known; the Bayesian outcome-calibration service is not run. Known-only estimates retain the repo's missing-at-random limitation, which this MNAR mechanism deliberately violates.

| Endpoint | Follow-up | Events | True coefficients | Estimate (intercept, slopes) | L1 | Optimizer |
|---|---|---|---|---|---|---|
| next_priced_round_36m | oracle_complete | 384 | [0.8,0.8,0.8,0.8] | [-0.030903051526910145,0.8883544513593796,0.8936032794996512,0.7411258412839196,0.8792840452534535] | 0.320116 | True |
| next_priced_round_36m | observed_MNAR | 93 | [0.8,0.8,0.8,0.8] | [-0.9515029034890996,1.1304018714304824,1.2145119092974404,1.0934010595858716,1.1290522242107186] | 1.367367 | True |
| closed | oracle_complete | 332 | [-0.8,-0.8,-0.8,-0.8] | [-0.01506318204560153,-0.7530593715596151,-0.6760280277571606,-1.008613070385805,-0.9255172029107375] | 0.505043 | True |
| closed | observed_MNAR | 149 | [-0.8,-0.8,-0.8,-0.8] | [-0.4988788659121562,-1.0688705597186274,-0.6974807615646375,-1.2655231605683028,-1.1669112339430416] | 1.203824 | True |
| exited | oracle_complete | 75 | [0.1,0.15,0.25,0.3] | [0.17108016167073511,-0.30762281570132183,0.545990871593999,-0.07159887363897689,0.018081911869634662] | 1.407131 | True |
| exited | observed_MNAR | 19 | [0.1,0.15,0.25,0.3] | [-0.8249848384588561,-1.4438668937168209,0.2508048823510622,0.0449725278047265,-0.1968375853433151] | 2.346537 | True |

## Single-mechanism MNAR sensitivity

Chosen hiding probability 0.6 is an assumption. One uniform per venture controls closure disclosure and endpoint hiding; there is no additional random closure follow-up loss, quiet increment or PR/selection multiplier. Positive reporting lag can still cross the administrative cutoff. The controlled sweep keeps non-event follow-up complete to isolate event-dependent missingness. It differs from the full public panel, which retains other ordinary follow-up gaps.

| Hiding probability | Visible closure events | Intercept | Intercept distortion | Coefficient L1 | Original downward direction |
|---|---|---|---|---|---|
| 0.100000 | 299 | -0.118592 | -0.103529 | 0.606235 | True |
| 0.300000 | 237 | -0.349711 | -0.334648 | 1.065686 | True |
| 0.500000 | 181 | -0.623560 | -0.608497 | 1.095615 | True |
| 0.700000 | 111 | -1.101316 | -1.086253 | 1.928716 | True |
| 0.900000 | 36 | -2.098143 | -2.083080 | 1.659026 | True |

Intercept distortion grows with hiding. Individual slope/L1 errors need not increase monotonically in a single finite sample; the 90% hiding row is reported without tuning or replacement. This is a selection-distortion demonstration, not a repeated-sample bias estimate.

## Choice recovery: headline across eight generator seeds

Original partner truths, noise, capacities, prior, sampler settings and seeds are retained. The pure no-capacity control uses the same considered cohorts and the same pre-capacity intentions; selection is held fixed. V1's older no-capacity/no-selection control remains in the unchanged report above and is not relabelled as this narrower control.

| Scenario | Decider | Median L1 | Worst L1 | Pass <=.30 and converged | Converged |
|---|---|---|---|---|---|
| capacity_and_selection | d0 | 0.170270 | 0.230103 | 8/8 | 8/8 |
| capacity_and_selection | d1 | 0.157254 | 0.350015 | 6/8 | 8/8 |
| capacity_and_selection | d2 | 0.203554 | 0.435789 | 7/8 | 8/8 |
| no_capacity_same_selection | d0 | 0.054129 | 0.081111 | 8/8 | 8/8 |
| no_capacity_same_selection | d1 | 0.054587 | 0.079076 | 8/8 | 8/8 |
| no_capacity_same_selection | d2 | 0.049552 | 0.101844 | 8/8 | 8/8 |

| Generator seed | Scenario | Decider | Cases | Advances | L1 | Pass |
|---|---|---|---|---|---|---|
| 2026120502 | capacity_and_selection | d0 | 5484 | 360 | 0.098631 | True |
| 2026120502 | capacity_and_selection | d1 | 5292 | 288 | 0.113265 | True |
| 2026120502 | capacity_and_selection | d2 | 5501 | 216 | 0.196830 | True |
| 2026120502 | no_capacity_same_selection | d0 | 5484 | 2591 | 0.059863 | True |
| 2026120502 | no_capacity_same_selection | d1 | 5292 | 2414 | 0.056028 | True |
| 2026120502 | no_capacity_same_selection | d2 | 5501 | 2596 | 0.033084 | True |
| 2026121502 | capacity_and_selection | d0 | 5377 | 360 | 0.132401 | True |
| 2026121502 | capacity_and_selection | d1 | 5486 | 288 | 0.350015 | False |
| 2026121502 | capacity_and_selection | d2 | 5506 | 216 | 0.197861 | True |
| 2026121502 | no_capacity_same_selection | d0 | 5377 | 2516 | 0.066547 | True |
| 2026121502 | no_capacity_same_selection | d1 | 5486 | 2617 | 0.064350 | True |
| 2026121502 | no_capacity_same_selection | d2 | 5506 | 2553 | 0.043801 | True |
| 2026122502 | capacity_and_selection | d0 | 5252 | 360 | 0.161922 | True |
| 2026122502 | capacity_and_selection | d1 | 5356 | 288 | 0.128496 | True |
| 2026122502 | capacity_and_selection | d2 | 5412 | 216 | 0.069532 | True |
| 2026122502 | no_capacity_same_selection | d0 | 5252 | 2367 | 0.031576 | True |
| 2026122502 | no_capacity_same_selection | d1 | 5356 | 2487 | 0.061903 | True |
| 2026122502 | no_capacity_same_selection | d2 | 5412 | 2505 | 0.054474 | True |
| 2026123502 | capacity_and_selection | d0 | 5566 | 360 | 0.178618 | True |
| 2026123502 | capacity_and_selection | d1 | 5579 | 288 | 0.340272 | False |
| 2026123502 | capacity_and_selection | d2 | 5488 | 216 | 0.435789 | False |
| 2026123502 | no_capacity_same_selection | d0 | 5566 | 2607 | 0.033797 | True |
| 2026123502 | no_capacity_same_selection | d1 | 5579 | 2640 | 0.053146 | True |
| 2026123502 | no_capacity_same_selection | d2 | 5488 | 2531 | 0.101844 | True |
| 2026124502 | capacity_and_selection | d0 | 5385 | 360 | 0.144092 | True |
| 2026124502 | capacity_and_selection | d1 | 5356 | 288 | 0.251304 | True |
| 2026124502 | capacity_and_selection | d2 | 5372 | 216 | 0.249521 | True |
| 2026124502 | no_capacity_same_selection | d0 | 5385 | 2519 | 0.081111 | True |
| 2026124502 | no_capacity_same_selection | d1 | 5356 | 2455 | 0.013549 | True |
| 2026124502 | no_capacity_same_selection | d2 | 5372 | 2470 | 0.032715 | True |
| 2026125502 | capacity_and_selection | d0 | 5558 | 360 | 0.190165 | True |
| 2026125502 | capacity_and_selection | d1 | 5669 | 288 | 0.150027 | True |
| 2026125502 | capacity_and_selection | d2 | 5615 | 216 | 0.177160 | True |
| 2026125502 | no_capacity_same_selection | d0 | 5558 | 2602 | 0.039060 | True |
| 2026125502 | no_capacity_same_selection | d1 | 5669 | 2663 | 0.079076 | True |
| 2026125502 | no_capacity_same_selection | d2 | 5615 | 2635 | 0.044630 | True |
| 2026126502 | capacity_and_selection | d0 | 5764 | 360 | 0.197443 | True |
| 2026126502 | capacity_and_selection | d1 | 5658 | 288 | 0.110286 | True |
| 2026126502 | capacity_and_selection | d2 | 5672 | 216 | 0.224037 | True |
| 2026126502 | no_capacity_same_selection | d0 | 5764 | 2802 | 0.062703 | True |
| 2026126502 | no_capacity_same_selection | d1 | 5658 | 2729 | 0.026898 | True |
| 2026126502 | no_capacity_same_selection | d2 | 5672 | 2776 | 0.067430 | True |
| 2026127502 | capacity_and_selection | d0 | 5680 | 360 | 0.230103 | True |
| 2026127502 | capacity_and_selection | d1 | 5530 | 288 | 0.164481 | True |
| 2026127502 | capacity_and_selection | d2 | 5492 | 216 | 0.209247 | True |
| 2026127502 | no_capacity_same_selection | d0 | 5680 | 2725 | 0.048395 | True |
| 2026127502 | no_capacity_same_selection | d1 | 5530 | 2612 | 0.036839 | True |
| 2026127502 | no_capacity_same_selection | d2 | 5492 | 2486 | 0.083223 | True |

## DD11: original truths, ten SMC seeds each, controls

The .50 ratio at 15 questions is unchanged. Equal within-group truths sit on the ranking-prior boundaries; d0/d1 also conflict with parts of the Technical/IP-led top-level order. They are not moved into the prior or adjusted to pass. The bar is hard to reach even for truths drawn from the prior itself. The prior control uses ten fixed draws and base SMC seed, matching Agent 1; each original partner uses all ten SMC seeds.

| Truth/control | Median ratio | Minimum | Maximum | Pass <=.50 by 15 |
|---|---|---|---|---|
| d0 | 0.684743 | 0.494956 | 1.009673 | 1/10 |
| d1 | 0.652527 | 0.571195 | 0.834705 | 0/10 |
| d2 | 0.657320 | 0.558423 | 0.784699 | 0/10 |
| prior_draw | 0.592045 | 0.350801 | 0.810486 | 3/10 |
| Repo DD11 reference (not rerun) | 0.560000 | — | — | fail |

| Partner/control | SMC seed | Prior draw | Ratio | Pass |
|---|---|---|---|---|
| d0 | 2026120503 | — | 0.608056 | False |
| d0 | 2026120504 | — | 0.697952 | False |
| d0 | 2026120505 | — | 0.648915 | False |
| d0 | 2026120506 | — | 0.721707 | False |
| d0 | 2026120507 | — | 0.548534 | False |
| d0 | 2026120508 | — | 0.494956 | True |
| d0 | 2026120509 | — | 0.712057 | False |
| d0 | 2026120510 | — | 0.699771 | False |
| d0 | 2026120511 | — | 1.009673 | False |
| d0 | 2026120512 | — | 0.671534 | False |
| d1 | 2026120503 | — | 0.672101 | False |
| d1 | 2026120504 | — | 0.615943 | False |
| d1 | 2026120505 | — | 0.834705 | False |
| d1 | 2026120506 | — | 0.700877 | False |
| d1 | 2026120507 | — | 0.605767 | False |
| d1 | 2026120508 | — | 0.722826 | False |
| d1 | 2026120509 | — | 0.589020 | False |
| d1 | 2026120510 | — | 0.632952 | False |
| d1 | 2026120511 | — | 0.571195 | False |
| d1 | 2026120512 | — | 0.718625 | False |
| d2 | 2026120503 | — | 0.661843 | False |
| d2 | 2026120504 | — | 0.652797 | False |
| d2 | 2026120505 | — | 0.687090 | False |
| d2 | 2026120506 | — | 0.558423 | False |
| d2 | 2026120507 | — | 0.591987 | False |
| d2 | 2026120508 | — | 0.625690 | False |
| d2 | 2026120509 | — | 0.669174 | False |
| d2 | 2026120510 | — | 0.676191 | False |
| d2 | 2026120511 | — | 0.612356 | False |
| d2 | 2026120512 | — | 0.784699 | False |
| prior_draw | 2026120503 | 0 | 0.399645 | True |
| prior_draw | 2026120503 | 1 | 0.447007 | True |
| prior_draw | 2026120503 | 2 | 0.810486 | False |
| prior_draw | 2026120503 | 3 | 0.600226 | False |
| prior_draw | 2026120503 | 4 | 0.590939 | False |
| prior_draw | 2026120503 | 5 | 0.350801 | True |
| prior_draw | 2026120503 | 6 | 0.593151 | False |
| prior_draw | 2026120503 | 7 | 0.519278 | False |
| prior_draw | 2026120503 | 8 | 0.621824 | False |
| prior_draw | 2026120503 | 9 | 0.771379 | False |

Reference source: docs/design/tradeoff-elicitation.md, ‘What the synthetic study found’. Its .56 result is quoted as an existing reference, not a new run or a changed bar.

## Realism: design-visible v1 versus v2

Design-visible pass counts: v1 54/74; v2 71/74. The 2020..2024 stage counts and amounts were calibrated before any recovery. The first global-stream calibration trace (24 evaluations, two remaining count misses) is retained. The registered stable-innovation refinement reached all 20 count bands in four evaluations. 2025 stage-count targets algebraically reveal the held-out annual total, so all 2025 count targets were validation-only. No recovery outcome was a calibration objective. All original bands are unchanged.

| Metric | V1 generated | V2 generated | Target | Low | High | V1 | V2 |
|---|---|---|---|---|---|---|---|
| funding_count_2020 | 66 | 139 | 140 | 91.000000 | 189.000000 | fail | pass |
| funding_count_2020_Pre-seed | 31 | 20 | 22.400000 | 14.560000 | 30.240000 | fail | pass |
| median_nzd_2020_Pre-seed | 538939.000000 | 500000.000000 | 500000 | 300000.000000 | 700000.000000 | pass | pass |
| funding_count_2020_Seed | 24 | 95 | 91.000000 | 59.150000 | 122.850000 | fail | pass |
| median_nzd_2020_Seed | 1752601.000000 | 1500000.000000 | 1500000 | 900000.000000 | 2100000.000000 | pass | pass |
| funding_count_2020_Series A | 10 | 13 | 15.400000 | 10.010000 | 20.790000 | fail | pass |
| median_nzd_2020_Series A | 5095081.500000 | 6000000.000000 | 6000000 | 3600000.000000 | 8400000.000000 | pass | pass |
| funding_count_2020_Series B+ | 1 | 11 | 11.200000 | 7.280000 | 15.120000 | fail | pass |
| median_nzd_2020_Series B+ | 14679933.000000 | 18000000.000000 | 18000000 | 10800000.000000 | 25200000.000000 | pass | pass |
| funding_count_2021 | 129 | 176 | 175 | 113.750000 | 236.250000 | pass | pass |
| funding_count_2021_Pre-seed | 60 | 28 | 28.000000 | 18.200000 | 37.800000 | fail | pass |
| median_nzd_2021_Pre-seed | 513161.000000 | 500000.500000 | 500000 | 300000.000000 | 700000.000000 | pass | pass |
| funding_count_2021_Seed | 46 | 118 | 113.750000 | 73.937500 | 153.562500 | fail | pass |
| median_nzd_2021_Seed | 1752535.500000 | 1499999.500000 | 1500000 | 900000.000000 | 2100000.000000 | pass | pass |
| funding_count_2021_Series A | 18 | 18 | 19.250000 | 12.512500 | 25.987500 | pass | pass |
| median_nzd_2021_Series A | 4376525.500000 | 6000000.500000 | 6000000 | 3600000.000000 | 8400000.000000 | pass | pass |
| funding_count_2021_Series B+ | 5 | 12 | 14.000000 | 9.100000 | 18.900000 | fail | pass |
| median_nzd_2021_Series B+ | 13315227.000000 | 18000000.000000 | 18000000 | 10800000.000000 | 25200000.000000 | pass | pass |
| funding_count_2022 | 94 | 137 | 135 | 87.750000 | 182.250000 | pass | pass |
| funding_count_2022_Pre-seed | 40 | 22 | 21.600000 | 14.040000 | 29.160000 | fail | pass |
| median_nzd_2022_Pre-seed | 372342.500000 | 500000.000000 | 500000 | 300000.000000 | 700000.000000 | pass | pass |
| funding_count_2022_Seed | 36 | 88 | 87.750000 | 57.037500 | 118.462500 | fail | pass |
| median_nzd_2022_Seed | 1291099.000000 | 1500000.500000 | 1500000 | 900000.000000 | 2100000.000000 | pass | pass |
| funding_count_2022_Series A | 15 | 16 | 14.850000 | 9.652500 | 20.047500 | pass | pass |
| median_nzd_2022_Series A | 6436621.000000 | 6000000.000000 | 6000000 | 3600000.000000 | 8400000.000000 | pass | pass |
| funding_count_2022_Series B+ | 3 | 11 | 10.800000 | 7.020000 | 14.580000 | fail | pass |
| median_nzd_2022_Series B+ | 20105700.000000 | 18000000.000000 | 18000000 | 10800000.000000 | 25200000.000000 | pass | pass |
| funding_count_2023 | 80 | 141 | 144 | 93.600000 | 194.400000 | fail | pass |
| funding_count_2023_Pre-seed | 26 | 22 | 23.040000 | 14.976000 | 31.104000 | pass | pass |
| median_nzd_2023_Pre-seed | 727385.000000 | 500000.000000 | 500000 | 300000.000000 | 700000.000000 | fail | pass |
| funding_count_2023_Seed | 32 | 92 | 93.600000 | 60.840000 | 126.360000 | fail | pass |
| median_nzd_2023_Seed | 1936642.000000 | 1500000.000000 | 1500000 | 900000.000000 | 2100000.000000 | pass | pass |
| funding_count_2023_Series A | 16 | 15 | 15.840000 | 10.296000 | 21.384000 | pass | pass |
| median_nzd_2023_Series A | 5367033.000000 | 6000000.000000 | 6000000 | 3600000.000000 | 8400000.000000 | pass | pass |
| funding_count_2023_Series B+ | 6 | 12 | 11.520000 | 7.488000 | 15.552000 | fail | pass |
| median_nzd_2023_Series B+ | 14232235.000000 | 18000000.000000 | 18000000 | 10800000.000000 | 25200000.000000 | pass | pass |
| funding_count_2024 | 112 | 144 | 146 | 94.900000 | 197.100000 | pass | pass |
| funding_count_2024_Pre-seed | 31 | 19 | 23.360000 | 15.184000 | 31.536000 | pass | pass |
| median_nzd_2024_Pre-seed | 904109.000000 | 500000.000000 | 500000 | 300000.000000 | 700000.000000 | fail | pass |
| funding_count_2024_Seed | 53 | 95 | 94.900000 | 61.685000 | 128.115000 | fail | pass |
| median_nzd_2024_Seed | 1518802.000000 | 1500000.000000 | 1500000 | 900000.000000 | 2100000.000000 | pass | pass |
| funding_count_2024_Series A | 18 | 18 | 16.060000 | 10.439000 | 21.681000 | pass | pass |
| median_nzd_2024_Series A | 4015794.500000 | 6000000.000000 | 6000000 | 3600000.000000 | 8400000.000000 | pass | pass |
| funding_count_2024_Series B+ | 10 | 12 | 11.680000 | 7.592000 | 15.768000 | pass | pass |
| median_nzd_2024_Series B+ | 19313106.000000 | 18000000.000000 | 18000000 | 10800000.000000 | 25200000.000000 | pass | pass |
| funding_count_2025_Pre-seed | 42 | 16 | 26.560000 | 17.264000 | 35.856000 | fail | fail |
| median_nzd_2025_Pre-seed | 581487.000000 | 434936.500000 | 500000 | 300000.000000 | 700000.000000 | pass | pass |
| funding_count_2025_Seed | 42 | 65 | 107.900000 | 70.135000 | 145.665000 | fail | fail |
| median_nzd_2025_Seed | 1597357.000000 | 1330250.000000 | 1500000 | 900000.000000 | 2100000.000000 | pass | pass |
| funding_count_2025_Series A | 20 | 21 | 18.260000 | 11.869000 | 24.651000 | pass | pass |
| median_nzd_2025_Series A | 6550847.000000 | 6230313.000000 | 6000000 | 3600000.000000 | 8400000.000000 | pass | pass |
| funding_count_2025_Series B+ | 4 | 11 | 13.280000 | 8.632000 | 17.928000 | fail | pass |
| median_nzd_2025_Series B+ | 17536606.500000 | 12387546.000000 | 18000000 | 10800000.000000 | 25200000.000000 | pass | pass |
| seed_next_priced_24m | 0.236467 | 0.226218 | 0.180000 | 0.080000 | 0.280000 | pass | pass |
| seed_next_priced_36m | 0.299145 | 0.299304 | 0.260000 | 0.160000 | 0.360000 | pass | pass |
| closed_36m | 0.219283 | 0.234559 | 0.200000 | 0.100000 | 0.300000 | pass | pass |
| exited_36m | 0.032423 | 0.051471 | 0.040000 | 0 | 0.140000 | pass | pass |
| population_sector_enterprise_software | 0.346000 | 0.337333 | 0.340000 | 0.240000 | 0.440000 | pass | pass |
| population_sector_fintech | 0.060000 | 0.064667 | 0.070000 | 0 | 0.170000 | pass | pass |
| population_sector_retail_ecommerce | 0.040667 | 0.040000 | 0.040000 | 0 | 0.140000 | pass | pass |
| population_sector_media | 0.028667 | 0.028667 | 0.030000 | 0 | 0.130000 | pass | pass |
| population_sector_healthtech | 0.138667 | 0.120667 | 0.130000 | 0.030000 | 0.230000 | pass | pass |
| population_sector_biotech | 0.040667 | 0.039333 | 0.050000 | 0 | 0.150000 | pass | pass |
| population_sector_agritech | 0.085333 | 0.069333 | 0.080000 | 0 | 0.180000 | pass | pass |
| population_sector_cleantech | 0.113333 | 0.148000 | 0.120000 | 0.020000 | 0.220000 | pass | pass |
| population_sector_advanced_materials | 0.036667 | 0.030667 | 0.030000 | 0 | 0.130000 | pass | pass |
| population_sector_manufacturing | 0.022667 | 0.030000 | 0.025000 | 0 | 0.125000 | pass | pass |
| population_sector_aerospace | 0.022667 | 0.030667 | 0.025000 | 0 | 0.125000 | pass | pass |
| population_sector_energy | 0.028667 | 0.023333 | 0.025000 | 0 | 0.125000 | pass | pass |
| population_sector_food_beverage | 0.020000 | 0.019333 | 0.020000 | 0 | 0.120000 | pass | pass |
| population_sector_consumer_products | 0.016000 | 0.018000 | 0.015000 | 0 | 0.115000 | pass | pass |
| reporting_lag_median_nonintake_days | 35.000000 | 35.000000 | 35 | 15 | 90 | pass | pass |
| unknown_share | 0.534667 | 0.483333 | 0.400000 | 0.250000 | 0.550000 | pass | pass |
| quiet_closure_unknown_minus_raised_unknown | 0.133552 | -0.202257 | 0.300000 | 0.100000 | 1.000000 | pass | fail |

## Realism: the two original held-out comparators

Their v1 values were already disclosed in the prompt and cannot be made unseen. Neither target, nor the derived 2025 stage counts, was used to choose parameters. Scoring was blocked until all 48 choice fits, 40 DD11/control runs and six outcome fits completed.

| Held-out metric | V1 | V2 | Target | Low | High | V1 result | V2 result |
|---|---|---|---|---|---|---|---|
| funding_count_2025 | 108 | 113 | 166 | 116.200000 | 215.800000 | fail | fail |
| clean_health_2024_deal_share | 0.285714 | 0.284722 | 0.280000 | 0.180000 | 0.380000 | pass | pass |

Remaining failed realism metrics: funding_count_2025, funding_count_2025_Pre-seed, funding_count_2025_Seed, quiet_closure_unknown_minus_raised_unknown. No parameters were changed after recovery to remove these failures.

## Remaining visibility trade-off and endpoint balance

Quietly closed ventures' primary unknown rate is 0.555556; the true-raised cohort rate is 0.757812. The single closure-hiding mechanism increases visible closure events but no longer reproduces the original quiet-closure-versus-raised primary visibility ordering. This is a systematic remaining design mismatch, not sampling noise. No post-recovery adjustment was made to hide it. Closure-event ascertainment and the primary funding endpoint compare different cohorts and should not be conflated.

| Endpoint | event | no_event | censored | competing_event | unknown |
|---|---|---|---|---|---|
| closed | 149 | 667 | 91 | 19 | 574 |
| exited | 19 | 667 | 91 | 149 | 574 |
| next_priced_round_36m | 93 | 471 | 69 | 142 | 725 |

## V2 table counts and information panels

| Table | panel-v2-info25 | panel-v2-info08 |
|---|---|---|
| deciders | 3 | 3 |
| decisions | 16277 | 16277 |
| events | 4438 | 4438 |
| evidence | 35569 | 35569 |
| founders | 2654 | 2654 |
| investors | 77 | 77 |
| observations | 288000 | 288000 |
| outcomes | 4500 | 4500 |
| ventures | 1500 | 1500 |

The 25% and 8% panels differ in snippet text AND the observations derived from it. Ventures, founders, investors, events, outcomes, decisions and deciders are identical. Decisions reference the public deciders.id; true weights stay in truth/.

| Panel | Informative rate | Informative recall | Precision | Nested folds |
|---|---|---|---|---|
| panel-v2-info25 | 0.249852 | 1.000000 | 1.000000 | 3 outer / 3 inner GroupKFold by venture |
| panel-v2-info08 | 0.079676 | 1.000000 | 1.000000 | 3 outer / 3 inner GroupKFold by venture |

Template learnability remains trivial; this says nothing about real-prose classifier performance.

## Source revision, optional approvals and loader gaps

VEE commit 1c1316741f43874ad25e10424b9e9695de9c3b30; conservative blocklist 5692 strings, 254 rejected candidates, zero remaining full-name or bare-token matches within edit distance 2. The blocklist is never output. N3 was unticked, so this existing clone was not refreshed; newer local checkouts and names encoded in binary/image assets remain outside the audit. N1 unticked: no pyarrow or Parquet copies. N2 unticked: no committed generated fixture; 120-venture external fixtures are byte-reproducible.

The v2 project loads with 1500 alternatives and 7223 proposed claims, 0 structural errors and 0 dossier issues. Full semantic validation has 13796 errors, all missing measurements; these remain absent rather than zero. No human acceptance, schema change or mandate mapping is invented. Historical capacity/outcomes stay in sidecars.

## Frozen v2 controls (differences from v1)

| Control | V2 value |
|---|---|
| calibration_amount_scale_bounds | [0.5,2.0] |
| calibration_annual_counts | [140,175,135,144,146] |
| calibration_count_tolerance | 0.350000 |
| calibration_damping | 0.600000 |
| calibration_max_iterations | 24 |
| calibration_rate_bounds | [0.03,0.25] |
| calibration_stage_shares | [0.16,0.65,0.11,0.08] |
| calibration_years | [2020,2021,2022,2023,2024] |
| choice_generator_seeds | [2026120502,2026121502,2026122502,2026123502,2026124502,2026125502,2026126502,2026127502] |
| closure_coef | [-0.8,-0.8,-0.8,-0.8] |
| closure_hiding_probability | 0.600000 |
| closure_hiding_sweep | [0.1,0.3,0.5,0.7,0.9] |
| config_version | synthetic-nz.v2.0 |
| dd11_reference_ratio | 0.560000 |
| entry_stage_p | [0.16,0.64,0.12,0.08] |
| funding_base_by_year | [[0.09993287231988514,0.0820741375589795,0.07225430669409778,0.08454917847417993],[0.12680098957663077,0.13560748191926886,0.05910704363499844,0.10053695491312818],[0.14236031129238064,0.13155761248730413,0.0377173290639594,0.038490331734289666],[0.21613983636279185,0.15577962183526686,0.045494894230538624,0.04162250944631596],[0.18889509952772138,0.21730942349566107,0.047548886514783145,0.0652364664323916],[0.18246508239429793,0.16821555260607735,0.04358703660309373,0.048449769204332416]] |
| funding_coef | [0.8,0.8,0.8,0.8] |
| independent_venture_hazards | True |
| initial_tracking_delay_days | 0 |
| power_alpha | 0.050000 |
| power_required | 0.800000 |
| pre2020_population_share | 0.850000 |
| prior_truth_draws | 10 |
| prior_truth_seed | 20261205 |
| recoverable_effects | {"closure":[true,true,true,true],"exit":[false,false,false,false],"funding":[true,true,true,true]} |
| round_log_sd | 0.550000 |
| round_scale_by_year | [[1.1906604593568053,0.8528731305731705,1.0222086760642854,1.0728654447921324],[1.275223929321989,0.893434418488851,1.3048679294236083,0.8715482422651365],[1.099502804831655,0.9976001066767047,1.1723866597639145,1.2025344616313343],[0.895595105035394,0.9550739577437078,1.18716038556595,0.7919327221475226],[0.9725128955209946,0.9601634582271286,1.1894487569120602,0.9181792607279682],[1.0,1.0,1.0,1.0]] |
| smc_seeds | [2026120503,2026120504,2026120505,2026120506,2026120507,2026120508,2026120509,2026120510,2026120511,2026120512] |
| thesis_version | synthetic-v2 |
| trait_sd | 2.000000 |
| visible_closure_min | 30 |

All numerical bases, ranges and assumptions are in PARAMETERS.md; the complete generation controls are in config_v2.py. No decider truth, root/recovery seed, pass bar, tolerance or engine setting was changed after recovery. The 53-file historical v1 inventory and its original small-fixture digests were independently rechecked unchanged.

## Verification scope

29 tests passed, including all original synthetic tests, the new v2 contracts and the existing calibration boundary file. Only v1 test output destinations were redirected into the v2 directory to preserve old files; no assertion was changed. Both full panels passed row schemas, identities, all FKs, provenance/as-of and missingness checks. Full names and tokens were checked on the pinned clone. Two full builds and external fixtures passed byte determinism. Ruff check and format --check passed. The whole repository suite, Parquet, committed-data fixture and VEE refresh were not run. No graph refresh, push, PR or merge was performed. Final Git diff/status are recorded in the external HANDOFF-SYNTH.md after the results commit.

# Panel v2.1: registered quiet hiding, 2026-12-06

All results below are synthetic. Earlier v1/v2 text above is preserved byte for byte.
Design committed at accfc5e before generation. Base closure hiding .78; quiet multiplier 15/13, inherited from v1 (.78+.12)/.78. No calibration, seed, prior, bar or tolerance changed. Two held-out targets remained excluded from parameter choices; scoring followed all registered recovery runs.

## Realism side by side

Design-visible targets

| Metric | V1 | V2 | V2.1 | Allowed band | V1/V2/V2.1 |
| --- | --- | --- | --- | --- | --- |
| funding_count_2020 | 66 | 139 | 139 | [91.0, 189.0] | fail/pass/pass |
| funding_count_2020_Pre-seed | 31 | 20 | 20 | [14.560000000000002, 30.240000000000006] | fail/pass/pass |
| median_nzd_2020_Pre-seed | 538939.000000 | 500000.000000 | 500000.000000 | [300000.0, 700000.0] | pass/pass/pass |
| funding_count_2020_Seed | 24 | 95 | 95 | [59.15, 122.85000000000001] | fail/pass/pass |
| median_nzd_2020_Seed | 1752601.000000 | 1500000.000000 | 1500000.000000 | [900000.0, 2100000.0] | pass/pass/pass |
| funding_count_2020_Series A | 10 | 13 | 13 | [10.01, 20.790000000000003] | fail/pass/pass |
| median_nzd_2020_Series A | 5095081.500000 | 6000000.000000 | 6000000.000000 | [3600000.0, 8400000.0] | pass/pass/pass |
| funding_count_2020_Series B+ | 1 | 11 | 11 | [7.280000000000001, 15.120000000000003] | fail/pass/pass |
| median_nzd_2020_Series B+ | 14679933.000000 | 18000000.000000 | 18000000.000000 | [10800000.0, 25200000.0] | pass/pass/pass |
| funding_count_2021 | 129 | 176 | 176 | [113.75, 236.25000000000003] | pass/pass/pass |
| funding_count_2021_Pre-seed | 60 | 28 | 28 | [18.2, 37.800000000000004] | fail/pass/pass |
| median_nzd_2021_Pre-seed | 513161.000000 | 500000.500000 | 500000.500000 | [300000.0, 700000.0] | pass/pass/pass |
| funding_count_2021_Seed | 46 | 118 | 118 | [73.9375, 153.5625] | fail/pass/pass |
| median_nzd_2021_Seed | 1752535.500000 | 1499999.500000 | 1499999.500000 | [900000.0, 2100000.0] | pass/pass/pass |
| funding_count_2021_Series A | 18 | 18 | 18 | [12.512500000000001, 25.9875] | pass/pass/pass |
| median_nzd_2021_Series A | 4376525.500000 | 6000000.500000 | 6000000.500000 | [3600000.0, 8400000.0] | pass/pass/pass |
| funding_count_2021_Series B+ | 5 | 12 | 12 | [9.1, 18.900000000000002] | fail/pass/pass |
| median_nzd_2021_Series B+ | 13315227.000000 | 18000000.000000 | 18000000.000000 | [10800000.0, 25200000.0] | pass/pass/pass |
| funding_count_2022 | 94 | 137 | 137 | [87.75, 182.25] | pass/pass/pass |
| funding_count_2022_Pre-seed | 40 | 22 | 22 | [14.040000000000001, 29.160000000000004] | fail/pass/pass |
| median_nzd_2022_Pre-seed | 372342.500000 | 500000.000000 | 500000.000000 | [300000.0, 700000.0] | pass/pass/pass |
| funding_count_2022_Seed | 36 | 88 | 88 | [57.0375, 118.4625] | fail/pass/pass |
| median_nzd_2022_Seed | 1291099.000000 | 1500000.500000 | 1500000.500000 | [900000.0, 2100000.0] | pass/pass/pass |
| funding_count_2022_Series A | 15 | 16 | 16 | [9.6525, 20.0475] | pass/pass/pass |
| median_nzd_2022_Series A | 6436621.000000 | 6000000.000000 | 6000000.000000 | [3600000.0, 8400000.0] | pass/pass/pass |
| funding_count_2022_Series B+ | 3 | 11 | 11 | [7.0200000000000005, 14.580000000000002] | fail/pass/pass |
| median_nzd_2022_Series B+ | 20105700.000000 | 18000000.000000 | 18000000.000000 | [10800000.0, 25200000.0] | pass/pass/pass |
| funding_count_2023 | 80 | 141 | 141 | [93.60000000000001, 194.4] | fail/pass/pass |
| funding_count_2023_Pre-seed | 26 | 22 | 22 | [14.975999999999999, 31.104] | pass/pass/pass |
| median_nzd_2023_Pre-seed | 727385.000000 | 500000.000000 | 500000.000000 | [300000.0, 700000.0] | fail/pass/pass |
| funding_count_2023_Seed | 32 | 92 | 92 | [60.84000000000001, 126.36000000000001] | fail/pass/pass |
| median_nzd_2023_Seed | 1936642.000000 | 1500000.000000 | 1500000.000000 | [900000.0, 2100000.0] | pass/pass/pass |
| funding_count_2023_Series A | 16 | 15 | 15 | [10.296, 21.384] | pass/pass/pass |
| median_nzd_2023_Series A | 5367033.000000 | 6000000.000000 | 6000000.000000 | [3600000.0, 8400000.0] | pass/pass/pass |
| funding_count_2023_Series B+ | 6 | 12 | 12 | [7.4879999999999995, 15.552] | fail/pass/pass |
| median_nzd_2023_Series B+ | 14232235.000000 | 18000000.000000 | 18000000.000000 | [10800000.0, 25200000.0] | pass/pass/pass |
| funding_count_2024 | 112 | 144 | 144 | [94.9, 197.10000000000002] | pass/pass/pass |
| funding_count_2024_Pre-seed | 31 | 19 | 19 | [15.184, 31.536] | pass/pass/pass |
| median_nzd_2024_Pre-seed | 904109.000000 | 500000.000000 | 500000.000000 | [300000.0, 700000.0] | fail/pass/pass |
| funding_count_2024_Seed | 53 | 95 | 95 | [61.685, 128.115] | fail/pass/pass |
| median_nzd_2024_Seed | 1518802.000000 | 1500000.000000 | 1500000.000000 | [900000.0, 2100000.0] | pass/pass/pass |
| funding_count_2024_Series A | 18 | 18 | 18 | [10.439, 21.681] | pass/pass/pass |
| median_nzd_2024_Series A | 4015794.500000 | 6000000.000000 | 6000000.000000 | [3600000.0, 8400000.0] | pass/pass/pass |
| funding_count_2024_Series B+ | 10 | 12 | 12 | [7.592, 15.768] | pass/pass/pass |
| median_nzd_2024_Series B+ | 19313106.000000 | 18000000.000000 | 18000000.000000 | [10800000.0, 25200000.0] | pass/pass/pass |
| funding_count_2025_Pre-seed | 42 | 16 | 16 | [17.264000000000003, 35.85600000000001] | fail/fail/fail |
| median_nzd_2025_Pre-seed | 581487.000000 | 434936.500000 | 434936.500000 | [300000.0, 700000.0] | pass/pass/pass |
| funding_count_2025_Seed | 42 | 65 | 65 | [70.135, 145.66500000000002] | fail/fail/fail |
| median_nzd_2025_Seed | 1597357.000000 | 1330250.000000 | 1330250.000000 | [900000.0, 2100000.0] | pass/pass/pass |
| funding_count_2025_Series A | 20 | 21 | 21 | [11.869000000000002, 24.651000000000003] | pass/pass/pass |
| median_nzd_2025_Series A | 6550847.000000 | 6230313.000000 | 6230313.000000 | [3600000.0, 8400000.0] | pass/pass/pass |
| funding_count_2025_Series B+ | 4 | 11 | 11 | [8.632000000000001, 17.928000000000004] | fail/pass/pass |
| median_nzd_2025_Series B+ | 17536606.500000 | 12387546.000000 | 12387546.000000 | [10800000.0, 25200000.0] | pass/pass/pass |
| seed_next_priced_24m | 0.236467 | 0.226218 | 0.226218 | [0.07999999999999999, 0.28] | pass/pass/pass |
| seed_next_priced_36m | 0.299145 | 0.299304 | 0.299304 | [0.16, 0.36] | pass/pass/pass |
| closed_36m | 0.219283 | 0.234559 | 0.234559 | [0.1, 0.3] | pass/pass/pass |
| exited_36m | 0.032423 | 0.051471 | 0.051471 | [0, 0.14] | pass/pass/pass |
| population_sector_enterprise_software | 0.346000 | 0.337333 | 0.337333 | [0.24000000000000002, 0.44000000000000006] | pass/pass/pass |
| population_sector_fintech | 0.060000 | 0.064667 | 0.064667 | [0, 0.17] | pass/pass/pass |
| population_sector_retail_ecommerce | 0.040667 | 0.040000 | 0.040000 | [0, 0.14] | pass/pass/pass |
| population_sector_media | 0.028667 | 0.028667 | 0.028667 | [0, 0.13] | pass/pass/pass |
| population_sector_healthtech | 0.138667 | 0.120667 | 0.120667 | [0.03, 0.23] | pass/pass/pass |
| population_sector_biotech | 0.040667 | 0.039333 | 0.039333 | [0, 0.15000000000000002] | pass/pass/pass |
| population_sector_agritech | 0.085333 | 0.069333 | 0.069333 | [0, 0.18] | pass/pass/pass |
| population_sector_cleantech | 0.113333 | 0.148000 | 0.148000 | [0.01999999999999999, 0.22] | pass/pass/pass |
| population_sector_advanced_materials | 0.036667 | 0.030667 | 0.030667 | [0, 0.13] | pass/pass/pass |
| population_sector_manufacturing | 0.022667 | 0.030000 | 0.030000 | [0, 0.125] | pass/pass/pass |
| population_sector_aerospace | 0.022667 | 0.030667 | 0.030667 | [0, 0.125] | pass/pass/pass |
| population_sector_energy | 0.028667 | 0.023333 | 0.023333 | [0, 0.125] | pass/pass/pass |
| population_sector_food_beverage | 0.020000 | 0.019333 | 0.019333 | [0, 0.12000000000000001] | pass/pass/pass |
| population_sector_consumer_products | 0.016000 | 0.018000 | 0.018000 | [0, 0.115] | pass/pass/pass |
| reporting_lag_median_nonintake_days | 35.000000 | 35.000000 | 35.000000 | [15, 90] | pass/pass/pass |
| unknown_share | 0.534667 | 0.483333 | 0.526667 | [0.25, 0.55] | pass/pass/pass |
| quiet_closure_unknown_minus_raised_unknown | 0.133552 | -0.202257 | 0.131076 | [0.1, 1.0] | pass/fail/pass |

Held-out targets

| Metric | V1 | V2 | V2.1 | Allowed band | V1/V2/V2.1 |
| --- | --- | --- | --- | --- | --- |
| funding_count_2025 | 108 | 113 | 113 | [116.19999999999999, 215.8] | fail/fail/fail |
| clean_health_2024_deal_share | 0.285714 | 0.284722 | 0.284722 | [0.18, 0.38] | pass/pass/pass |

## Expected power before recovery

| Version | Funding events | Closure events | Minimum recoverable power |
| --- | --- | --- | --- |
| v1 | 329 | 302 | 0.058527 |
| v2 | 384 | 332 | 0.973025 |
| v2.1 | 384 | 332 | 0.973025 |

| Seed | Endpoint | Trait | Planted | SE | Power | SD | Events | Expected events | Declaration | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026120502 | next_priced_round_36m | team | 0.800000 | 0.179524 | 0.993724 | 0.313995 | 384 | 387.083228 | recoverable | True |
| 2026120502 | next_priced_round_36m | problem_solution | 0.800000 | 0.177001 | 0.994763 | 0.321397 | 384 | 387.083228 | recoverable | True |
| 2026120502 | next_priced_round_36m | market | 0.800000 | 0.188106 | 0.989075 | 0.315143 | 384 | 387.083228 | recoverable | True |
| 2026120502 | next_priced_round_36m | traction | 0.800000 | 0.191852 | 0.986444 | 0.314324 | 384 | 387.083228 | recoverable | True |
| 2026120502 | closed | team | -0.800000 | 0.196310 | 0.982794 | 0.313995 | 332 | 330.382189 | recoverable | True |
| 2026120502 | closed | problem_solution | -0.800000 | 0.199085 | 0.980225 | 0.321397 | 332 | 330.382189 | recoverable | True |
| 2026120502 | closed | market | -0.800000 | 0.204068 | 0.975020 | 0.315143 | 332 | 330.382189 | recoverable | True |
| 2026120502 | closed | traction | -0.800000 | 0.205803 | 0.973025 | 0.314324 | 332 | 330.382189 | recoverable | True |
| 2026120502 | exited | team | 0.100000 | 0.423889 | 0.056400 | 0.313995 | 75 | 65.688863 | weak by design | True |
| 2026120502 | exited | problem_solution | 0.150000 | 0.416045 | 0.065020 | 0.321397 | 75 | 65.688863 | weak by design | True |
| 2026120502 | exited | market | 0.250000 | 0.448559 | 0.086277 | 0.315143 | 75 | 65.688863 | weak by design | True |
| 2026120502 | exited | traction | 0.300000 | 0.459451 | 0.100093 | 0.314324 | 75 | 65.688863 | weak by design | True |
| 2026121502 | next_priced_round_36m | team | 0.800000 | 0.178861 | 0.994011 | 0.316095 | 375 | 384.227738 | recoverable | True |
| 2026121502 | next_priced_round_36m | problem_solution | 0.800000 | 0.178181 | 0.994295 | 0.314365 | 375 | 384.227738 | recoverable | True |
| 2026121502 | next_priced_round_36m | market | 0.800000 | 0.187796 | 0.989275 | 0.312238 | 375 | 384.227738 | recoverable | True |
| 2026121502 | next_priced_round_36m | traction | 0.800000 | 0.189715 | 0.987992 | 0.315396 | 375 | 384.227738 | recoverable | True |
| 2026121502 | closed | team | -0.800000 | 0.191013 | 0.987068 | 0.316095 | 349 | 333.047020 | recoverable | True |
| 2026121502 | closed | problem_solution | -0.800000 | 0.201821 | 0.977462 | 0.314365 | 349 | 333.047020 | recoverable | True |
| 2026121502 | closed | market | -0.800000 | 0.205742 | 0.973097 | 0.312238 | 349 | 333.047020 | recoverable | True |
| 2026121502 | closed | traction | -0.800000 | 0.204751 | 0.974246 | 0.315396 | 349 | 333.047020 | recoverable | True |
| 2026121502 | exited | team | 0.100000 | 0.421063 | 0.056486 | 0.316095 | 88 | 64.559459 | weak by design | True |
| 2026121502 | exited | problem_solution | 0.150000 | 0.431314 | 0.063967 | 0.314365 | 88 | 64.559459 | weak by design | True |
| 2026121502 | exited | market | 0.250000 | 0.448356 | 0.086311 | 0.312238 | 88 | 64.559459 | weak by design | True |
| 2026121502 | exited | traction | 0.300000 | 0.454265 | 0.101268 | 0.315396 | 88 | 64.559459 | weak by design | True |
| 2026122502 | next_priced_round_36m | team | 0.800000 | 0.177734 | 0.994476 | 0.318022 | 378 | 377.216775 | recoverable | True |
| 2026122502 | next_priced_round_36m | problem_solution | 0.800000 | 0.181459 | 0.992832 | 0.308868 | 378 | 377.216775 | recoverable | True |
| 2026122502 | next_priced_round_36m | market | 0.800000 | 0.188829 | 0.988597 | 0.311113 | 378 | 377.216775 | recoverable | True |
| 2026122502 | next_priced_round_36m | traction | 0.800000 | 0.197703 | 0.981533 | 0.318316 | 378 | 377.216775 | recoverable | True |
| 2026122502 | closed | team | -0.800000 | 0.197074 | 0.982110 | 0.318022 | 366 | 319.104213 | recoverable | True |
| 2026122502 | closed | problem_solution | -0.800000 | 0.198431 | 0.980851 | 0.308868 | 366 | 319.104213 | recoverable | True |
| 2026122502 | closed | market | -0.800000 | 0.208633 | 0.969570 | 0.311113 | 366 | 319.104213 | recoverable | True |
| 2026122502 | closed | traction | -0.800000 | 0.212684 | 0.964187 | 0.318316 | 366 | 319.104213 | recoverable | True |
| 2026122502 | exited | team | 0.100000 | 0.431782 | 0.056167 | 0.318022 | 71 | 63.515306 | weak by design | True |
| 2026122502 | exited | problem_solution | 0.150000 | 0.443281 | 0.063218 | 0.308868 | 71 | 63.515306 | weak by design | True |
| 2026122502 | exited | market | 0.250000 | 0.448795 | 0.086239 | 0.311113 | 71 | 63.515306 | weak by design | True |
| 2026122502 | exited | traction | 0.300000 | 0.462578 | 0.099404 | 0.318316 | 71 | 63.515306 | weak by design | True |
| 2026123502 | next_priced_round_36m | team | 0.800000 | 0.179599 | 0.993692 | 0.311271 | 386 | 385.706514 | recoverable | True |
| 2026123502 | next_priced_round_36m | problem_solution | 0.800000 | 0.178387 | 0.994210 | 0.314453 | 386 | 385.706514 | recoverable | True |
| 2026123502 | next_priced_round_36m | market | 0.800000 | 0.191753 | 0.986519 | 0.310859 | 386 | 385.706514 | recoverable | True |
| 2026123502 | next_priced_round_36m | traction | 0.800000 | 0.191866 | 0.986434 | 0.313368 | 386 | 385.706514 | recoverable | True |
| 2026123502 | closed | team | -0.800000 | 0.193457 | 0.985197 | 0.311271 | 327 | 334.860628 | recoverable | True |
| 2026123502 | closed | problem_solution | -0.800000 | 0.192743 | 0.985761 | 0.314453 | 327 | 334.860628 | recoverable | True |
| 2026123502 | closed | market | -0.800000 | 0.201836 | 0.977446 | 0.310859 | 327 | 334.860628 | recoverable | True |
| 2026123502 | closed | traction | -0.800000 | 0.199924 | 0.979402 | 0.313368 | 327 | 334.860628 | recoverable | True |
| 2026123502 | exited | team | 0.100000 | 0.422617 | 0.056438 | 0.311271 | 67 | 66.155302 | weak by design | True |
| 2026123502 | exited | problem_solution | 0.150000 | 0.420311 | 0.064714 | 0.314453 | 67 | 66.155302 | weak by design | True |
| 2026123502 | exited | market | 0.250000 | 0.449858 | 0.086065 | 0.310859 | 67 | 66.155302 | weak by design | True |
| 2026123502 | exited | traction | 0.300000 | 0.450378 | 0.102176 | 0.313368 | 67 | 66.155302 | weak by design | True |
| 2026124502 | next_priced_round_36m | team | 0.800000 | 0.179252 | 0.993843 | 0.314064 | 368 | 377.136613 | recoverable | True |
| 2026124502 | next_priced_round_36m | problem_solution | 0.800000 | 0.189363 | 0.988235 | 0.310845 | 368 | 377.136613 | recoverable | True |
| 2026124502 | next_priced_round_36m | market | 0.800000 | 0.194945 | 0.983973 | 0.314796 | 368 | 377.136613 | recoverable | True |
| 2026124502 | next_priced_round_36m | traction | 0.800000 | 0.190782 | 0.987236 | 0.310329 | 368 | 377.136613 | recoverable | True |
| 2026124502 | closed | team | -0.800000 | 0.192402 | 0.986025 | 0.314064 | 347 | 327.478569 | recoverable | True |
| 2026124502 | closed | problem_solution | -0.800000 | 0.206492 | 0.972208 | 0.310845 | 347 | 327.478569 | recoverable | True |
| 2026124502 | closed | market | -0.800000 | 0.209905 | 0.967936 | 0.314796 | 347 | 327.478569 | recoverable | True |
| 2026124502 | closed | traction | -0.800000 | 0.206414 | 0.972301 | 0.310329 | 347 | 327.478569 | recoverable | True |
| 2026124502 | exited | team | 0.100000 | 0.425222 | 0.056359 | 0.314064 | 63 | 61.570107 | weak by design | True |
| 2026124502 | exited | problem_solution | 0.150000 | 0.462075 | 0.062157 | 0.310845 | 63 | 61.570107 | weak by design | True |
| 2026124502 | exited | market | 0.250000 | 0.478795 | 0.081773 | 0.314796 | 63 | 61.570107 | weak by design | True |
| 2026124502 | exited | traction | 0.300000 | 0.468968 | 0.098040 | 0.310329 | 63 | 61.570107 | weak by design | True |
| 2026125502 | next_priced_round_36m | team | 0.800000 | 0.170764 | 0.996784 | 0.317435 | 367 | 407.725973 | recoverable | True |
| 2026125502 | next_priced_round_36m | problem_solution | 0.800000 | 0.174729 | 0.995585 | 0.322006 | 367 | 407.725973 | recoverable | True |
| 2026125502 | next_priced_round_36m | market | 0.800000 | 0.183901 | 0.991580 | 0.314751 | 367 | 407.725973 | recoverable | True |
| 2026125502 | next_priced_round_36m | traction | 0.800000 | 0.181201 | 0.992956 | 0.315134 | 367 | 407.725973 | recoverable | True |
| 2026125502 | closed | team | -0.800000 | 0.187987 | 0.989152 | 0.317435 | 316 | 341.201156 | recoverable | True |
| 2026125502 | closed | problem_solution | -0.800000 | 0.188329 | 0.988929 | 0.322006 | 316 | 341.201156 | recoverable | True |
| 2026125502 | closed | market | -0.800000 | 0.203342 | 0.975826 | 0.314751 | 316 | 341.201156 | recoverable | True |
| 2026125502 | closed | traction | -0.800000 | 0.199414 | 0.979905 | 0.315134 | 316 | 341.201156 | recoverable | True |
| 2026125502 | exited | team | 0.100000 | 0.408632 | 0.056888 | 0.317435 | 57 | 66.498656 | weak by design | True |
| 2026125502 | exited | problem_solution | 0.150000 | 0.406721 | 0.065722 | 0.322006 | 57 | 66.498656 | weak by design | True |
| 2026125502 | exited | market | 0.250000 | 0.441882 | 0.087401 | 0.314751 | 57 | 66.498656 | weak by design | True |
| 2026125502 | exited | traction | 0.300000 | 0.426111 | 0.108433 | 0.315134 | 57 | 66.498656 | weak by design | True |
| 2026126502 | next_priced_round_36m | team | 0.800000 | 0.174709 | 0.995592 | 0.315392 | 420 | 398.208692 | recoverable | True |
| 2026126502 | next_priced_round_36m | problem_solution | 0.800000 | 0.177021 | 0.994756 | 0.317685 | 420 | 398.208692 | recoverable | True |
| 2026126502 | next_priced_round_36m | market | 0.800000 | 0.187561 | 0.989426 | 0.314273 | 420 | 398.208692 | recoverable | True |
| 2026126502 | next_priced_round_36m | traction | 0.800000 | 0.180063 | 0.993485 | 0.319619 | 420 | 398.208692 | recoverable | True |
| 2026126502 | closed | team | -0.800000 | 0.189133 | 0.988392 | 0.315392 | 327 | 329.065397 | recoverable | True |
| 2026126502 | closed | problem_solution | -0.800000 | 0.192681 | 0.985809 | 0.317685 | 327 | 329.065397 | recoverable | True |
| 2026126502 | closed | market | -0.800000 | 0.204733 | 0.974266 | 0.314273 | 327 | 329.065397 | recoverable | True |
| 2026126502 | closed | traction | -0.800000 | 0.194684 | 0.984193 | 0.319619 | 327 | 329.065397 | recoverable | True |
| 2026126502 | exited | team | 0.100000 | 0.423360 | 0.056416 | 0.315392 | 59 | 65.761342 | weak by design | True |
| 2026126502 | exited | problem_solution | 0.150000 | 0.430662 | 0.064010 | 0.317685 | 59 | 65.761342 | weak by design | True |
| 2026126502 | exited | market | 0.250000 | 0.452099 | 0.085702 | 0.314273 | 59 | 65.761342 | weak by design | True |
| 2026126502 | exited | traction | 0.300000 | 0.432969 | 0.106555 | 0.319619 | 59 | 65.761342 | weak by design | True |
| 2026127502 | next_priced_round_36m | team | 0.800000 | 0.173393 | 0.996021 | 0.313249 | 364 | 390.227051 | recoverable | True |
| 2026127502 | next_priced_round_36m | problem_solution | 0.800000 | 0.176683 | 0.994885 | 0.314291 | 364 | 390.227051 | recoverable | True |
| 2026127502 | next_priced_round_36m | market | 0.800000 | 0.185607 | 0.990619 | 0.313915 | 364 | 390.227051 | recoverable | True |
| 2026127502 | next_priced_round_36m | traction | 0.800000 | 0.189339 | 0.988252 | 0.312711 | 364 | 390.227051 | recoverable | True |
| 2026127502 | closed | team | -0.800000 | 0.188534 | 0.988794 | 0.313249 | 313 | 338.376362 | recoverable | True |
| 2026127502 | closed | problem_solution | -0.800000 | 0.205707 | 0.973139 | 0.314291 | 313 | 338.376362 | recoverable | True |
| 2026127502 | closed | market | -0.800000 | 0.207118 | 0.971452 | 0.313915 | 313 | 338.376362 | recoverable | True |
| 2026127502 | closed | traction | -0.800000 | 0.196413 | 0.982704 | 0.312711 | 313 | 338.376362 | recoverable | True |
| 2026127502 | exited | team | 0.100000 | 0.410201 | 0.056836 | 0.313249 | 61 | 65.671318 | weak by design | True |
| 2026127502 | exited | problem_solution | 0.150000 | 0.427697 | 0.064206 | 0.314291 | 61 | 65.671318 | weak by design | True |
| 2026127502 | exited | market | 0.250000 | 0.452812 | 0.085588 | 0.313915 | 61 | 65.671318 | weak by design | True |
| 2026127502 | exited | traction | 0.300000 | 0.447037 | 0.102976 | 0.312711 | 61 | 65.671318 | weak by design | True |

## Hazards and five-level MNAR sensitivity

| Endpoint | Mode | Estimates (intercept then slopes) | L1 | Optimizer |
| --- | --- | --- | --- | --- |
| next_priced_round_36m | oracle_complete | [-0.030903051526910145, 0.8883544513593796, 0.8936032794996512, 0.7411258412839196, 0.8792840452534535] | 0.320116 | True |
| next_priced_round_36m | observed_MNAR | [-0.9011096361530994, 1.0825885240219246, 1.176146687324012, 1.035789075187071, 1.1084391364873025] | 1.202963 | True |
| closed | oracle_complete | [-0.01506318204560153, -0.7530593715596151, -0.6760280277571606, -1.008613070385805, -0.9255172029107375] | 0.505043 | True |
| closed | observed_MNAR | [-1.0794226158479094, -1.0779619576544281, -0.5601364465743487, -0.8928389765316601, -1.5697451030369003] | 1.380410 | True |
| exited | oracle_complete | [0.17108016167073511, -0.30762281570132183, 0.545990871593999, -0.07159887363897689, 0.018081911869634662] | 1.407131 | True |
| exited | observed_MNAR | [-0.774027164630923, -1.4826814151231125, 0.20087060856051803, -0.01840577448080212, -0.2433141788888275] | 2.445272 | True |

Visible closure events: 76 / 332; minimum 30.

| Level | Mechanism | Visible events | Hidden quiet | Hidden nonquiet | Intercept distortion | Slope L1 | Direction |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.100000 | quiet_multiplier | 297 | 7 | 28 | -0.119038 | 0.624898 | True |
| 0.100000 | homogeneous_equal_count | 297 | 5 | 30 | -0.108253 | 0.607191 | True |
| 0.300000 | quiet_multiplier | 235 | 21 | 76 | -0.337949 | 1.004869 | True |
| 0.300000 | homogeneous_equal_count | 235 | 19 | 78 | -0.342728 | 1.112155 | True |
| 0.500000 | quiet_multiplier | 178 | 33 | 121 | -0.643246 | 1.144125 | True |
| 0.500000 | homogeneous_equal_count | 178 | 30 | 124 | -0.626084 | 1.127213 | True |
| 0.700000 | quiet_multiplier | 103 | 51 | 178 | -1.127589 | 1.747760 | True |
| 0.700000 | homogeneous_equal_count | 103 | 44 | 185 | -1.144048 | 1.905888 | True |
| 0.900000 | quiet_multiplier | 29 | 63 | 240 | -2.529065 | 3.595940 | True |
| 0.900000 | homogeneous_equal_count | 29 | 58 | 245 | -2.427321 | 2.468528 | True |

| Level | Changed hidden identities | Difference in fitted slopes at equal counts |
| --- | --- | --- |
| 0.100000 | 4 | [0.019919403474939368, -0.04479353525490237, -0.015455268492064023, -0.02712549018283772] |
| 0.300000 | 4 | [0.01797258919862177, -0.04144702980243198, 0.04881886647912248, -0.00095238325823499] |
| 0.500000 | 6 | [0.0008178829156881839, -0.03794033793770568, 0.061618061892087406, -0.11728820420027919] |
| 0.700000 | 14 | [0.03170677071288175, -0.04346323288161846, -0.08809149697206986, 0.17104884835266154] |
| 0.900000 | 10 | [-0.901453373092242, 0.2014217011714347, 0.144545020665938, 0.09897495271521173] |

The equal-count controls isolate composition in this synthetic cohort. Differences in slopes may be small and nonmonotone; these are not Monte Carlo bias estimates. Quiet status is independent of substance at generation. Hiding composition also changes the primary endpoint's quiet-versus-raised unknown ordering. This check retains its original band whether it passes or fails.

## Choice with capacity and same-selection control

| Mode | Decider | Median L1 | Worst L1 | Passes | Converged |
| --- | --- | --- | --- | --- | --- |
| capacity_and_selection | d0 | 0.170270 | 0.230103 | 8/8 | 8/8 |
| capacity_and_selection | d1 | 0.157254 | 0.350015 | 6/8 | 8/8 |
| capacity_and_selection | d2 | 0.203554 | 0.435789 | 7/8 | 8/8 |
| no_capacity_same_selection | d0 | 0.054129 | 0.081111 | 8/8 | 8/8 |
| no_capacity_same_selection | d1 | 0.054587 | 0.079076 | 8/8 | 8/8 |
| no_capacity_same_selection | d2 | 0.049552 | 0.101844 | 8/8 | 8/8 |

| Seed | Mode | Decider | L1 | Pass |
| --- | --- | --- | --- | --- |
| 2026120502 | capacity_and_selection | d0 | 0.098631 | True |
| 2026120502 | capacity_and_selection | d1 | 0.113265 | True |
| 2026120502 | capacity_and_selection | d2 | 0.196830 | True |
| 2026120502 | no_capacity_same_selection | d0 | 0.059863 | True |
| 2026120502 | no_capacity_same_selection | d1 | 0.056028 | True |
| 2026120502 | no_capacity_same_selection | d2 | 0.033084 | True |
| 2026121502 | capacity_and_selection | d0 | 0.132401 | True |
| 2026121502 | capacity_and_selection | d1 | 0.350015 | False |
| 2026121502 | capacity_and_selection | d2 | 0.197861 | True |
| 2026121502 | no_capacity_same_selection | d0 | 0.066547 | True |
| 2026121502 | no_capacity_same_selection | d1 | 0.064350 | True |
| 2026121502 | no_capacity_same_selection | d2 | 0.043801 | True |
| 2026122502 | capacity_and_selection | d0 | 0.161922 | True |
| 2026122502 | capacity_and_selection | d1 | 0.128496 | True |
| 2026122502 | capacity_and_selection | d2 | 0.069532 | True |
| 2026122502 | no_capacity_same_selection | d0 | 0.031576 | True |
| 2026122502 | no_capacity_same_selection | d1 | 0.061903 | True |
| 2026122502 | no_capacity_same_selection | d2 | 0.054474 | True |
| 2026123502 | capacity_and_selection | d0 | 0.178618 | True |
| 2026123502 | capacity_and_selection | d1 | 0.340272 | False |
| 2026123502 | capacity_and_selection | d2 | 0.435789 | False |
| 2026123502 | no_capacity_same_selection | d0 | 0.033797 | True |
| 2026123502 | no_capacity_same_selection | d1 | 0.053146 | True |
| 2026123502 | no_capacity_same_selection | d2 | 0.101844 | True |
| 2026124502 | capacity_and_selection | d0 | 0.144092 | True |
| 2026124502 | capacity_and_selection | d1 | 0.251304 | True |
| 2026124502 | capacity_and_selection | d2 | 0.249521 | True |
| 2026124502 | no_capacity_same_selection | d0 | 0.081111 | True |
| 2026124502 | no_capacity_same_selection | d1 | 0.013549 | True |
| 2026124502 | no_capacity_same_selection | d2 | 0.032715 | True |
| 2026125502 | capacity_and_selection | d0 | 0.190165 | True |
| 2026125502 | capacity_and_selection | d1 | 0.150027 | True |
| 2026125502 | capacity_and_selection | d2 | 0.177160 | True |
| 2026125502 | no_capacity_same_selection | d0 | 0.039060 | True |
| 2026125502 | no_capacity_same_selection | d1 | 0.079076 | True |
| 2026125502 | no_capacity_same_selection | d2 | 0.044630 | True |
| 2026126502 | capacity_and_selection | d0 | 0.197443 | True |
| 2026126502 | capacity_and_selection | d1 | 0.110286 | True |
| 2026126502 | capacity_and_selection | d2 | 0.224037 | True |
| 2026126502 | no_capacity_same_selection | d0 | 0.062703 | True |
| 2026126502 | no_capacity_same_selection | d1 | 0.026898 | True |
| 2026126502 | no_capacity_same_selection | d2 | 0.067430 | True |
| 2026127502 | capacity_and_selection | d0 | 0.230103 | True |
| 2026127502 | capacity_and_selection | d1 | 0.164481 | True |
| 2026127502 | capacity_and_selection | d2 | 0.209247 | True |
| 2026127502 | no_capacity_same_selection | d0 | 0.048395 | True |
| 2026127502 | no_capacity_same_selection | d1 | 0.036839 | True |
| 2026127502 | no_capacity_same_selection | d2 | 0.083223 | True |

## DD11 unchanged bar and prior controls

| Truth | Median ratio | Worst ratio | Passes |
| --- | --- | --- | --- |
| d0 | 0.684743 | 1.009673 | 1/10 |
| d1 | 0.652527 | 0.834705 | 0/10 |
| d2 | 0.657320 | 0.784699 | 0/10 |
| prior_draw | 0.592045 | 0.810486 | 3/10 |

The repo reference .56 is quoted, not rerun; .50 by question 15 stays the bar. Original partner truths and priors remain mismatched in places. Failures remain failures.

| Truth | SMC seed | Draw | Ratio | Pass |
| --- | --- | --- | --- | --- |
| d0 | 2026120503 |  | 0.608056 | False |
| d0 | 2026120504 |  | 0.697952 | False |
| d0 | 2026120505 |  | 0.648915 | False |
| d0 | 2026120506 |  | 0.721707 | False |
| d0 | 2026120507 |  | 0.548534 | False |
| d0 | 2026120508 |  | 0.494956 | True |
| d0 | 2026120509 |  | 0.712057 | False |
| d0 | 2026120510 |  | 0.699771 | False |
| d0 | 2026120511 |  | 1.009673 | False |
| d0 | 2026120512 |  | 0.671534 | False |
| d1 | 2026120503 |  | 0.672101 | False |
| d1 | 2026120504 |  | 0.615943 | False |
| d1 | 2026120505 |  | 0.834705 | False |
| d1 | 2026120506 |  | 0.700877 | False |
| d1 | 2026120507 |  | 0.605767 | False |
| d1 | 2026120508 |  | 0.722826 | False |
| d1 | 2026120509 |  | 0.589020 | False |
| d1 | 2026120510 |  | 0.632952 | False |
| d1 | 2026120511 |  | 0.571195 | False |
| d1 | 2026120512 |  | 0.718625 | False |
| d2 | 2026120503 |  | 0.661843 | False |
| d2 | 2026120504 |  | 0.652797 | False |
| d2 | 2026120505 |  | 0.687090 | False |
| d2 | 2026120506 |  | 0.558423 | False |
| d2 | 2026120507 |  | 0.591987 | False |
| d2 | 2026120508 |  | 0.625690 | False |
| d2 | 2026120509 |  | 0.669174 | False |
| d2 | 2026120510 |  | 0.676191 | False |
| d2 | 2026120511 |  | 0.612356 | False |
| d2 | 2026120512 |  | 0.784699 | False |
| prior_draw | 2026120503 | 0 | 0.399645 | True |
| prior_draw | 2026120503 | 1 | 0.447007 | True |
| prior_draw | 2026120503 | 2 | 0.810486 | False |
| prior_draw | 2026120503 | 3 | 0.600226 | False |
| prior_draw | 2026120503 | 4 | 0.590939 | False |
| prior_draw | 2026120503 | 5 | 0.350801 | True |
| prior_draw | 2026120503 | 6 | 0.593151 | False |
| prior_draw | 2026120503 | 7 | 0.519278 | False |
| prior_draw | 2026120503 | 8 | 0.621824 | False |
| prior_draw | 2026120503 | 9 | 0.771379 | False |

## Recovery comparison across versions

V1/v2 columns are preserved historical results, not new reruns. Hazard errors use each version's registered truth. V1 choice is one base cohort; v2/v2.1 choice columns are eight-cohort medians, so they are descriptive comparisons.

| Endpoint | Mode | V1 L1 | V2 L1 | V2.1 L1 |
| --- | --- | --- | --- | --- |
| next_priced_round_36m | oracle_complete | 0.997102 | 0.320116 | 0.320116 |
| next_priced_round_36m | observed_MNAR | 1.938170 | 1.367367 | 1.202963 |
| closed | oracle_complete | 0.824910 | 0.505043 | 0.505043 |
| closed | observed_MNAR | 7.047856 | 1.203824 | 1.380410 |
| exited | oracle_complete | 3.347106 | 1.407131 | 1.407131 |
| exited | observed_MNAR | 7.643338 | 2.346537 | 2.445272 |

| Capacity decider | V1 base L1 | V2 median L1 | V2.1 median L1 |
| --- | --- | --- | --- |
| d0 | 0.130436 | 0.170270 | 0.170270 |
| d1 | 0.195805 | 0.157254 | 0.157254 |
| d2 | 0.309294 | 0.203554 | 0.203554 |

| DD11 d2 | V1 single ratio | V2 median ratio | V2.1 median ratio |
| --- | --- | --- | --- |
| Different replication counts | 0.661843 | 0.657320 | 0.657320 |


## Gate 1 verification and limits

31 tests passed using the documented existing engine environment. Initial invocations failed because the source path, then engine dependencies, were missing; no test assertion changed. An initial byte comparison ran before the second build exited and was repeated after completion. A report-rendering error from treating v1 as having v2 recovery declarations was corrected to compare the same funding/closure endpoints; no analysis changed. Both complete builds match across 39 data files, including corrected approval/deferred-export metadata. All 437 snapshotted v1/v2 external files are unchanged. All eight power cohorts pass (minimum 0.964187). Main closure visibility is 76/332; the highest sweep level retains only 29, reported without dropping that level. Full panel/schema/provenance/name checks and Ruff check/format pass. The whole repository suite was not run.

Realism failures: funding_count_2025, funding_count_2025_Pre-seed, funding_count_2025_Seed. Quiet check: pass at 0.13107638888888884 against [0.10,1.00]. No result-driven changes were made. N1/N2/N3 are approved and deferred to Block 2; P1 is approved and gated by Blocks 1–3. No item is skipped because it is unticked.


## Gate 2: approved infrastructure — PASS

N1: installed pyarrow 26.0.1 in ~/venvs/synthetic-nz; 18 Parquet copies match every
CSV row, preserving UTF-8 cells and empty strings. Defaults: no compression, format
2.6. Both independent builds match on all 57 generated data files after export.
N2: committed fixture/v21 contains 120 unique ventures in paired CSV panels, 18
public table files plus labelled digest manifest (14 MiB). Regeneration compares
all bytes. This structural fixture is intentionally underpowered; it is not used
as a hazard-recovery demonstration. No truth weights are committed.
N3: git pull --ff-only succeeded, Already up to date; VEE remains
1c1316741f43874ad25e10424b9e9695de9c3b30. A fresh blocklist scan covers 5,692
normalized strings from 286 text files. All 4,231 v2.1 names pass both full-name and
bare-token edit-distance-2 checks, case/accent-insensitive; binary/image assets
remain outside coverage. The existing public deciders schema and FK tests are reused.
All 34 tests, Ruff check/format and diff checks pass; 437 historical v1/v2 external
files remain unchanged. No item is skipped for lack of approval. No engine/schema,
shared-fixture, graph, push, PR or merge changes. Block 3 follows this passing gate.


## Gate 3: loader gaps — FAIL; work stopped

For 2022 H1 (2022-06-30), the existing Case 2 importer produces a schema-1 project
and dossier under v2.1/project. The 1,340 eligible ventures have 7,707 entered
measurements and 13,733 open cells. Project loading and structural validation pass;
the dossier has zero issues and 4,791 proposed, unreviewed claims. All source dates
are on or before the gate. The read-only mcda validate command exits 1 with 13,733
MISSING_MEASUREMENT errors and no other error codes. Open Questions exits 0,
returning 26,231 questions (13,733 missing cells, 7,707 measurements without
accepted support, 4,791 unreviewed claims). Both input files remain byte unchanged.

The precommitted interpretation requires full semantic validation to pass, so Gate
3 fails. Structural loading is not reclassified as a pass. No cells were imputed or
cohort filtered to obtain a pass. LOADER_GAPS.md distinguishes missing panel/time,
capacity-log and reporting-lag semantics from existing ReferenceCasesV2 support
for censoring/unknown/competing outcomes. Outcome censoring is not falsely called
an engine-wide format gap. No schema patch is needed to retain a draft, but the
incomplete draft cannot run the requested complete screen.

Block 4 (replay_demo.py and proposal notes) was not started because Gate 3 failed;
P1 approval remains recorded. Nothing was skipped because an approval was unticked.
All three realism misses, three capacity-choice failures and 36 of 40 DD11/control
failures remain. Exit recovery is weak by design; the .9 sweep has 29 visible
closures although the main demonstration retains 76. Binary/image names, the full
repository test suite, and any investment interpretation remain unverified. No
push, PR, merge, graph refresh, engine/schema/shared-fixture edits or ~/mcda-data.


## Gate 3 amendment — PASS under Kevin's post-result conditions, 2026-12-06

Kevin approved replacing the defective gate AFTER seeing its failure. This is a
dated deviation, not preregistration; the original failure and full-completeness
errors remain in the sections above and GATE-3-ORIGINAL.md. The amendment is
recorded in GATE3_AMENDMENT_2026-12-06.md (commit 8e47154).

All four amended conditions pass: (1) only MISSING_MEASUREMENT error codes;
(2) exactly 13,733 missing cells in the unchanged 1,340-venture project cohort,
with identical cell IDs in the observations and validation errors; (3) the existing
CLI Open Questions command exits 0 and lists exactly those 13,733 missing cells;
(4) LOADER_GAPS.md gives concrete artifacts, field mappings and adjacent-format
support. Full mcda validate still exits 1; this is explicitly allowed by the amendment.
The raw 1,500-venture table has 16,293 missing cells at 2022 H1, including 2,560
pre-tracking placeholders for 160 future entrants excluded by the original importer.
No eligibility or completeness filter was changed after results.

Correction: 15,202 was v1 at 2025 H2, not v2. V2 has 13,796 at 2025 H2 and 13,622
at 2022 H1; v2.1 has 13,929 at 2025 H2 and 13,733 at 2022 H1. Relative to the
quoted baseline: 15,202 - 1,406 (version at the same late gate) - 174 (gate/cohort
at v2) + 111 (closure-visibility change at 2022 H1) = 13,733. No missing rating was
filled. Exact checks and CLI logs are in v2.1/analysis/gate3-amended.json. No tests,
bars, tolerances or seeds changed. Block 4 may proceed under the amended gate.

## Block 4: deterministic replay, blocked SMAA-2 screens, proposal notes

Gate 4 meets its original execution/limits conditions: two independent executions match all eight artifact files, and limits are explicit. This is **not a successful screening comparison**. The actual existing SMAA-2 method refuses all three public-only projects for missing ratings. Numerical engine agreement, screen/outcome correlations, engine top-pick sets and counterfactual changes are unavailable, not zero, an empty advance set, or no change. No input is filled or cohort filtered to get a ranking. The five replay contracts were written before their first execution; all existing test files, bars and seeds remain unchanged.

| Evidence cutoff | Decision date | Tracked ventures | Rated public cells | Missing cells / actual engine errors |
| --- | --- | --- | --- | --- |
| 2020-07-01 | 2020-06-30 | 1263 | 3117 | 17091 |
| 2022-07-01 | 2022-06-30 | 1340 | 4791 | 16649 |
| 2025-07-01 | 2025-06-30 | 1469 | 6756 | 16748 |

Projects use the Case 2 scored rubric and Technical/IP-led ranking prior. Only parseable public snippets reported strictly before each cutoff enter ratings. No observation judgements, oracle traits/outcomes, decider truths or later snippets enter the project. At 2022 H1 the replay has 4,791 sourced values and 16,649 open cells: the amended loader project also contained 2,916 simulated judgement values, so 13,733 + 2,916 = 16,649. This difference is required by the public-only replay; it is not a change in the amended gate or the panel.

The seed remains 2026120503; native SMAA-2 defaults stay at 10,000 samples and 95% confidence. No samples are actually drawn for blocked projects. If those projects were made complete, their full-cohort workload would also exceed the existing 10^8 draws × alternatives × leaves limit; that is a code-visible counterfactual limit, not another observed error from these blocked runs. No sample count, cohort, test tolerance or work cap was changed.

### Recorded actions and later public funding outcomes

| Cutoff | Decider | Considered | Actual advances | Potential future n: advance / other | Resolved funding n | Action/future-event Spearman (95% CI) |
| --- | --- | --- | --- | --- | --- | --- |
| 2020-07-01 | d0 | 887 | 30 | 25 / 839 | 394 | 0.1501 [0.0508, 0.2408] |
| 2020-07-01 | d1 | 885 | 24 | 24 / 842 | 408 | 0.1159 [0.0110, 0.2131] |
| 2020-07-01 | d2 | 910 | 18 | 15 / 879 | 411 | 0.1804 [0.0743, 0.2758] |
| 2022-07-01 | d0 | 419 | 30 | 29 / 362 | 206 | 0.0309 [-0.1192, 0.1812] |
| 2022-07-01 | d1 | 426 | 24 | 21 / 376 | 183 | 0.1884 [0.0915, 0.2717] |
| 2022-07-01 | d2 | 419 | 18 | 15 / 373 | 195 | 0.1319 [0.0013, 0.2316] |
| 2025-07-01 | d0 | 357 | 30 | 3 / 39 | 2 | unavailable |
| 2025-07-01 | d1 | 337 | 24 | 6 / 42 | 4 | 1.0000 [1.0000, 1.0000] |
| 2025-07-01 | d2 | 352 | 18 | 3 / 47 | 3 | unavailable |

Action is ordinal (advance=2, watch=1, pass=0); these correlations compare recorded actions to resolved later public outcomes, not engine agreement. At 2025 d1 the apparent rho=1 and bootstrap interval [1,1] come from only four resolved cases, with 666/2,000 undefined resamples. This degenerate interval is not evidence of precision. The other two 2025 action/funding correlations are undefined. All missing/degenerate quantities retain explicit unavailable reasons.

The full external report contains all three endpoints, status counts, existing Clopper-Pearson 95% intervals for coverage and resolved event shares, unresolved bounds, and advance/non-advance contrasts. Outcomes retain their original first-tracked 36-month windows: ended windows and public endpoints before each cutoff are excluded, never reanchored to the gate. Unknown and censored remain unresolved, and unknown cases may hide earlier events. Only 2–4 funding outcomes are resolved per decider in the 2025 comparison. Follow-up ends 2025-12-31.

Selection is planted: later non-closure reporting is multiplied by .45 after the first non-advance; closures use the separate registered hiding mechanism. Current-gate/current-decider coverage contrasts can reverse and do not identify that causal effect. Resolved-only associations are selected. Neither observed outcomes nor these intervals establish a benefit from replacing a decider, investment performance, a success probability or empirical NZ validity.

### Deliverables and verification

`replay_demo.py` writes eight files under ~/synthetic-nz-out/v2.1/replay-demo: three existing-format projects, three public provenance files, summary.json and REPORT.md. The independent replay-demo-repeat directory matches every byte. Actual advance IDs are in summary.json; engine top picks and changed-call fields are null with reasons. No outcome/truth data enters project construction. Saved replay projects load as schema 7. Manifests and gate checks are in analysis/replay-demo-manifest.json and analysis/gate-4-checks.json.

Three one-page notes are committed in proposals/: open-cell-decision-impact.md, three-assumption-display.md and decision-focused-tradeoff-questions.md. Each names exact existing functions, the additional work and tests needed, supported and unsupported claims. They acknowledge existing missing-measurement refusals and simulated-answer sidecar safeguards. No proposed engine feature is implemented.

All 39 targeted tests pass, including all earlier tests and five new replay contracts: strict future-evidence exclusion, actual sparse-engine refusal, real SMAA-2 on a complete dominance case, agreement/bootstrap invariants, and original outcome-window/unknown-status semantics. Ruff check/format and diff checks pass. The 437 historical v1/v2 files and 57 generated panel files remain unchanged. The full repository suite was not run. All four approvals are ticked; no unticked skips. Numeric engine comparisons remain blocked by the existing method; no engine/schema/shared-fixture changes, push, PR, merge, graph refresh or ~/mcda-data.

# Block 4b (v2.1b): replay on the considered cohort, 2026-12-07

Added by Claude Code after taking over from the retired agent. Earlier sections above are
unchanged. Design `REPLAY_V2_1B_DESIGN.md` was committed (`872f7b8`) before any v2.1b code; code
and tests in `c2a882a`. Outputs: `~/synthetic-nz-out/v2.1b/cohort-replay/` (and an identical
`cohort-replay-repeat/`); gate record `~/synthetic-nz-out/GATE-4B.md`. This checks the pipeline,
not whether a screen helps. I wrote this step, so it has not been independently reviewed.

**Why.** The v2.1 replay screened every tracked venture (1,263 to 1,469 per project), which no
analyst rates at once. Block 4b screens only each decider's considered cohort at a gate (one
`cohort_id` in `decisions.csv`: 328 to 910 ventures), from public snippets reported on or before
the gate. Missing stays missing.

**Result: every screen is still blocked, in all nine demo cohorts** (d0, d1, d2 at 2020-06-30,
2022-06-30 and 2025-06-30, the gates the v2.1 replay registered):

| Mechanism (existing function) | Status | Why |
| --- | --- | --- |
| Reduced view, criteria every venture in the cohort has (`complete_case`, Velocity all-winners view) | blocked | No criterion is publicly rated for every venture in any of the 36 cohorts; best coverage is 158 of 887 (2020-06-30 d0) to 139 of 352 (2025-06-30 d2). The view keeps no criterion. |
| Unknown bounds (`screening_bounds`, main `7458043`) | unavailable | Refuses numeric unknowns by design; every cohort has open market size/growth cells (1,499 to 433). |
| Native SMAA-2, all 16 criteria (context) | blocked | Missing measurements only: 2020 11,981 / 11,946 / 12,295; 2022 5,170 / 5,205 / 5,122; 2025 3,807 / 3,631 / 3,804. The 2020 cohorts also exceed the 10^8 work cap (max 625 ventures at 16 leaves); validation refuses first. |

I checked coverage before writing the design and disclosed it there, so this outcome was expected
and stated in advance; nothing was changed after the run to make a screen run. Engine picks against
actual advances (overlap, Jaccard, rank correlation) and engine against outcomes are therefore
**unavailable**, not zero. The decider-against-outcome figures repeat the v2.1 replay exactly (36 of
36 fields), because that replay already worked within each considered set; for example 2020-06-30
d0 (n = 887): Spearman(action, next priced round) 0.150 [0.051, 0.241] on 394 resolved; 2025-06-30
d1 (n = 337): rho = 1 [1, 1] on 4 resolved with 666 of 2,000 bootstraps undefined, which is
degenerate. These are selected follow-up under the planted .45 reporting rule, not causal.

What it would take: for the reduced view, a smaller better-evidenced selection, which is a new
selection policy needing Kevin's decision (the registered sub-cohort rule is for the work cap
only and was never triggered); for unknown bounds, explicit numeric measurement bounds or an
owner-approved scope without the two numeric leaves; for native SMAA-2, all 16 cells rated and
cohorts within the work cap.

Verification run: two executions byte-identical (20 files); 18 tests passed (10 new, including
planted violations of gate dating, cohort identity and no-fill; 5 existing replay; 3 boundary);
ruff clean; the v2.1 replay outputs still match their manifest. Not run: the full repository suite
and the earlier recovery batch.

# Panel v2.2: screener-rating layer and replay, 2026-12-08

Added by Claude Code under Kevin's approval V1 (2026-12-08). Earlier sections are unchanged.
**This is a mechanics demo. Any lift it shows measures the generator's own assumptions, not evidence
about NZ ventures, and it does not validate Venture Frame or any screening method.** Design
`DESIGN_V2_2.md` (committed alone, `127a6d1`); gate log `GATES_V2_2.md`; outputs
`~/synthetic-nz-out/v2.2/`. Self-run, not independently reviewed.

**Outcome.** With a synthetic screener rating every criterion, the considered-cohort replay now runs
end to end: all 54 native SMAA-2 runs returned rankings with no refusals, and all six controls fall
to the null under the pre-registered rule. The built-in lift shows up in the 2020 and 2022 cohorts,
but the expected weakening from low to high rating noise is not visible at these outcome counts.

**Layer.** Rating = clip(criterion latent + per-criterion analyst bias N(0, 0.05) + sigma x N(0, 1)),
mapped by the existing `build.rung`; sigma 0.10 (low) and 0.30 (high), common noise draws; own seed
stream `SeedSequence(2026120502, spawn_key=(16,))`. It reads only the v2.1 criterion latents and the
public venture table, never decisions, outcomes or hazard fields. Every rating is judgement-only, an
unreviewed tool proposal in Venture Frame terms. Grids are complete; 2020 cohorts are sub-sampled
(625 of 887 / 885 / 910) by a sector x stage, sha256-ordered rule.

**Results.** M1 = Spearman(-expected rank, next priced round within the original 36-month window)
on resolved ventures, 95% bootstrap interval (2,000 resamples). (c2) is the resolved event share.

| Cohort (screened, resolved n) | Noise | Main | (a) shuffled | (b) permuted latents | (c1) random | (c2) base rate |
| --- | --- | --- | --- | --- | --- | --- |
| g20200630d0 (sub-sampled (625 of 887), n=279) | low | 0.148 [0.048, 0.247] | 0.049 [-0.053, 0.154] | -0.023 [-0.143, 0.108] | 0.022 [-0.084, 0.127] | 0.100 (28/279) |
| g20200630d0 (sub-sampled (625 of 887), n=279) | high | 0.138 [0.044, 0.229] | -0.037 [-0.144, 0.082] | -0.028 [-0.148, 0.101] | 0.022 [-0.084, 0.127] | 0.100 (28/279) |
| g20200630d1 (sub-sampled (625 of 885), n=297) | low | 0.105 [-0.009, 0.215] | -0.060 [-0.176, 0.061] | -0.002 [-0.120, 0.118] | -0.041 [-0.145, 0.072] | 0.077 (23/297) |
| g20200630d1 (sub-sampled (625 of 885), n=297) | high | 0.084 [-0.021, 0.184] | 0.045 [-0.053, 0.146] | -0.009 [-0.119, 0.103] | -0.041 [-0.145, 0.072] | 0.077 (23/297) |
| g20200630d2 (sub-sampled (625 of 910), n=287) | low | 0.146 [0.041, 0.245] | -0.021 [-0.142, 0.096] | 0.003 [-0.117, 0.120] | -0.050 [-0.147, 0.055] | 0.080 (23/287) |
| g20200630d2 (sub-sampled (625 of 910), n=287) | high | 0.125 [0.024, 0.219] | -0.056 [-0.164, 0.050] | -0.024 [-0.134, 0.091] | -0.050 [-0.147, 0.055] | 0.080 (23/287) |
| g20220630d0 (419, n=206) | low | 0.024 [-0.131, 0.183] | -0.028 [-0.160, 0.103] | -0.035 [-0.154, 0.090] | 0.034 [-0.054, 0.114] | 0.029 (6/206) |
| g20220630d0 (419, n=206) | high | 0.042 [-0.118, 0.207] | -0.012 [-0.193, 0.169] | -0.006 [-0.173, 0.161] | 0.034 [-0.054, 0.114] | 0.029 (6/206) |
| g20220630d1 (426, n=183) | low | 0.121 [-0.029, 0.251] | 0.180 [0.045, 0.287] | 0.032 [-0.100, 0.129] | 0.012 [-0.126, 0.147] | 0.027 (5/183) |
| g20220630d1 (426, n=183) | high | 0.121 [-0.022, 0.250] | -0.030 [-0.203, 0.165] | 0.047 [-0.107, 0.170] | 0.012 [-0.126, 0.147] | 0.027 (5/183) |
| g20220630d2 (419, n=195) | low | 0.133 [-0.027, 0.258] | -0.055 [-0.221, 0.104] | 0.027 [-0.104, 0.140] | 0.091 [-0.006, 0.179] | 0.031 (6/195) |
| g20220630d2 (419, n=195) | high | 0.150 [0.002, 0.265] | 0.070 [-0.070, 0.198] | 0.062 [-0.109, 0.201] | 0.091 [-0.006, 0.179] | 0.031 (6/195) |
| g20250630d0 (357, n=2) | low | undef. | undef. | undef. | undef. | 0.000 (0/2) |
| g20250630d0 (357, n=2) | high | undef. | undef. | undef. | undef. | 0.000 (0/2) |
| g20250630d1 (337, n=4) | low | 0.258 [-1.000, 1.000] | -0.258 [-1.000, 1.000] | 0.775 [0.775, 1.000] | 0.258 [-1.000, 1.000] | 0.250 (1/4) |
| g20250630d1 (337, n=4) | high | 0.775 [0.775, 1.000] | 0.258 [-1.000, 1.000] | 0.775 [0.775, 1.000] | 0.258 [-1.000, 1.000] | 0.250 (1/4) |
| g20250630d2 (352, n=3) | low | undef. | undef. | undef. | undef. | 0.000 (0/3) |
| g20250630d2 (352, n=3) | high | undef. | undef. | undef. | undef. | 0.000 (0/3) |

**Pre-registered criteria and whether they were met.**

| Criterion (DESIGN_V2_2 section 7) | Result | Met |
| --- | --- | --- |
| Mechanics: SMAA-2 returns a result for 9 cohorts x 2 noise x 3 conditions | 54 of 54, no refusals | yes |
| Control (a), low: at most one defined cohort's interval excludes 0 | 1 of 7 (2022 d1, 0.180 [0.045, 0.287]) | yes |
| Control (a), high | 0 of 7 | yes |
| Control (b), low | 1 of 7 (2025 d1, 4 resolved, degenerate) | yes |
| Control (b), high | 1 of 7 (2025 d1, 4 resolved, degenerate) | yes |
| Control (c1) random, low and high | 0 of 7 each | yes |
| Control (c2) base rate computed for every cohort with a resolved outcome | computed | yes |
| Main: no pass bar; expected positive at low noise in 2020/2022, weaker at high | positive in 6 of 6 at both levels; intervals exclude 0 in 2020 d0, d2 (both levels) and 2022 d2 (high); no clear low-to-high weakening | expectation partly met |

**What the lift does and does not mean.** The same latent drives the ratings, the outcome hazards
and the deciders' assessments, so a positive association is planted. It shows the pipeline carries
that planted signal from ratings through SMAA-2 to outcomes, and that removing it (controls a, b)
removes the association. It does not show that Venture Frame or SMAA-2 picks better ventures, or
anything about real NZ ventures, investors or screeners. The missing low-to-high noise difference
most likely means the outcome comparison, not the rating noise, limits resolution here (183-297
selected, partly resolved outcomes per cohort); that is an inference, not tested. Other limits:
outcomes are selected by the planted .45 reporting rule; 2025 cohorts have 2-4 resolved outcomes;
M2 top-k shares rest on 1-6 resolved top-k ventures; leader rank-1 acceptability is often 1.0
because the project supplies no measurement uncertainty (only weight uncertainty varies); (c1)'s
rank-1 values are 1.0 by construction.

**Verification run.** Ratings built twice, byte-identical; replay run twice, byte-identical; 10 new
tests plus the boundary and earlier replay tests pass; loader check on 18 projects clean; v2.1 files
byte-identical to their manifests (57, 100, 8). Not run: the full repository suite and the earlier
recovery batch.

# Erratum, v2.3 (2026-12-10): corrections to the panel v2.2 report and handoff

Added by Claude Code on branch `exp/synthetic-nz-v23` under Kevin's decision of 2026-12-09, after
the independent v2.2 review (`~/synthetic-nz-out/v2.2-review/REVIEW-V22.md`, PASS WITH NOTES).
Additions only: the v2.2 section above, its numbers and `~/mcda-data/HANDOFF-V22.md` are unchanged
and stay frozen. The v2.2 numbers reproduce; these corrections are to the wording and to one
explanation. Synthetic panel; nothing here is evidence about NZ ventures or Venture Frame's validity.

1. **"All six controls fall to the null"** (report and handoff) overstates the evidence. Correct
   reading: all six control checks pass the pre-registered rule, which tests only that each control
   is not significantly non-zero in more than one cohort; it never compares a control with the main
   condition. They are five distinct computations, not six: control (c1) is one random ranking used
   at both noise levels. Control (a) is the main SMAA-2 output with the venture labels shuffled, so
   it is a relabelling rather than a separate engine computation.
2. **"Removing it (controls a, b) removes the association"** (report) and **"shuffling or decoupling
   the ratings removes it"** (handoff) were never tested: v2.2 has no main-minus-control contrast.
   One cohort contradicts the sentence: in 2022 d1 at low noise, control (a) gave 0.180
   [0.045, 0.287] against main 0.121. Both sentences are withdrawn.
3. **"The built-in lift shows up in the 2020 and 2022 cohorts"** (report; "the planted lift shows in
   the 2020 and 2022 cohorts" in the handoff) should read: the M1 interval excludes zero only in
   2020 d0 and 2020 d2 (both noise levels) and 2022 d2 at high noise. Point estimates are positive in
   6 of 6 of those cohorts, but 2 to 4 of 6 control point estimates are positive too, and 2022 d0 at
   low noise is 0.024.
4. **The noise contrast.** v2.2 said the expected weakening from low to high noise "is not visible at
   these outcome counts" and that "most likely" the outcome comparison limits resolution. Correct
   reading: the test was underpowered by design. Attenuation from reliability about 0.91 to about
   0.53 moves an M1 of about 0.14 to about 0.11, far below the interval half-width of about 0.1, and
   that could have been computed before the run. The binding limits are the event counts (23 to 28
   per 2020 cohort, 5 or 6 per 2022 cohort) and outcome-dependent hiding: unreported events become
   `unknown` and are dropped, with the reporting probability multiplied by 0.45 for non-advanced
   ventures, so the screen's top-ranked ventures lose most of their events from the resolved set.
5. **The cause given for the 1.0 first-place shares was wrong.** v2.2 said leader rank-1
   acceptability is often 1.0 "because the project supplies no measurement uncertainty". The 11 of
   54 runs with a leader at 1.0 are all at low noise, and in each the leader is one ceiling-saturated
   venture rated at the scale maximum on all 16 criteria that weakly dominates every other venture,
   so it ranks first under any weights: v000199 in the three 2020 cohorts and v0005c7 in 2022 d0 and
   2022 d2. The cause is dominance from ceiling clipping, not missing measurement uncertainty.
   Ranking confidence also does not track noise (2022 d1 leader: 0.388 at low noise, 0.538 at high).

Two further review notes, recorded here for completeness: the v2.2 control rule's "defined" has no
minimum n, so 2025 d1 (n = 4) entered with a degenerate interval [0.775, 1.000] (the result does not
change); and wherever M1 or M2 is quoted, the resolved set is selected on the outcome (point 4).
Panel v2.3 (`DESIGN_V2_3.md`) addresses these with a synthetic-only oracle outcome, a paired
main-minus-control rule and a minimum of 30 resolved cases for any claim.

# Panel v2.3: synthetic-only oracle check and rating intervals in SMAA-2, 2026-12-10

Added by Claude Code under Kevin's decision of 2026-12-09 (W1, W2). Earlier sections, including the
erratum above, are unchanged. Design `DESIGN_V2_3.md` (committed alone, `2f6585c`); gate log
`GATES_V2_3.md`; outputs `~/synthetic-nz-out/v2.3/`. Self-run, not independently reviewed.
**Mechanics diagnostic on a synthetic panel. O1 and O2 are a synthetic-only oracle, never a product
feature, never evidence about NZ. The same latents drive ratings and outcomes, so association is
planted. Nothing here is evidence about NZ ventures or Venture Frame's validity.**

**Outcome.** Against the generator's own truth, the replay ranks clearly better at low rating noise
than at high noise in all 9 cohorts (pooled Spearman difference 0.073 [0.061, 0.087]), and every
control falls well below the main condition; the resolved-only outcome used in v2.2 cannot show
this because it hides 78-83% of true events in 2020 and 2022 and is "too few to read" outside 2020. Stated rating
intervals run in standard SMAA-2 with no engine change; they turn every dominance-driven 1.0
first-place share into 0.24-0.32 (matched) or about 0.06 (wider), so the reported confidence then
tracks the interval width we choose, not the evidence.

**Part 2: oracle check (the main part).** O1 = the venture's latent funding propensity, the exact
log multiplier the generator put on the next-priced-round hazard (all screened ventures). O2 = the
true next-priced-round event, reported or not. R = v2.2's resolved-only outcome.

| Pre-registered criterion | Result | Met |
| --- | --- | --- |
| Per cohort: O1 noise contrast (low minus high) 95% paired interval above 0 | 9 of 9; 0.053 to 0.093; empirical smallest detectable 0.026 to 0.046 | yes, 9 of 9 |
| Pooled O1 noise contrast, venture-cluster bootstrap over 1,249 unique ventures, interval above 0 | 0.073 [0.061, 0.087]; smallest detectable 0.018 | yes |
| Control (a), relabelled main output, 20 seeds: main minus control on O1 above 0 in all 9 cohorts, each level | 9 of 9 at both levels; smallest difference 0.472 | yes |
| Control (b), ratings from permuted latents: same rule | 9 of 9 at both levels; 0.545 to 0.778 | yes |
| Control (c1), uniform random ranking, 20 seeds: same rule | 9 of 9 at both levels; smallest difference 0.492 | yes |
| Readability rule (at least 30 cases and, v2.3 addition, 10 events) | O1 readable in 9; O2 in 6 (2020, 2022); R in 3 (2020 only) | applied |

- O1 Spearman, main: 0.677 to 0.733 at low noise, 0.593 to 0.669 at high. The pre-run, parameter-only
  estimate was a contrast of about 0.044 with an equal-weight score; SMAA-2's contrast is larger.
- O2 (descriptive): 0.189 to 0.262 at low noise in the 6 readable cohorts; the noise contrast is
  positive in all 6 (0.014 to 0.033) but no interval excludes 0: not detected, not shown absent.
- R (descriptive): readable in 2020 only, equal to v2.2's M1 (0.148, 0.105, 0.146); noise contrast
  0.010 to 0.021, intervals include 0. 2022 cohorts have 5-6 resolved events; 2025 has 2-4 cases.
- Selection table: true events per 2020 cohort 128-137, visible 23-28 (the rest `unknown`); 2022:
  27-35 true, 5-6 visible; 2025: 2-3 true among 33-43 cases. The engine's top fifth is more often
  unresolved than a random fifth: 0.59-0.61 against 0.53-0.55 (2020, low noise) and 0.67-0.71 against
  0.51-0.57 (2022). This confirms the review: resolution depends on the outcome and is worst where
  the screen ranks highest.
- All controls on O2 and R where readable: main minus (b) positive in every case; no control beats
  main.

**Part 1: rating intervals.** The engine accepts a stated distribution per judgement cell
(`domain/uncertainty.py`, `methods/smaa/validation.py`, `methods/smaa/engine.py`; tests named in
the design), so no gap. Each rating got a 90% interval (h = 1.645 sigma), matched or misspecified.

| Pre-registered expectation | Result | Met |
| --- | --- | --- |
| Mechanics: 36 interval runs return | 36 of 36, no refusal | yes |
| E1: without intervals, every dominance case is at 1.0 and every 1.0 is a dominance case | 5 of 5 dominance runs at 1.0 (v000199 in the three 2020 cohorts, v0005c7 in 2022 d0 and d2, all low noise); 0 of 13 others | yes |
| E2: dominance cases fall below 1.0 (intervals overlap the maximum), leader usually unchanged, further with the wider interval | matched 0.239-0.321, wider 0.054-0.062; leader unchanged in 5 of 5; 0 of 5 at 1.0 | yes |
| E3: non-dominance cases lose first-place share and spread out, more for the wider interval | high noise: 0.29-0.91 to 0.055-0.091 (matched, wide) and 0.128-0.397 (misspecified, narrow); low noise: 0.39-0.73 to 0.165-0.239 and 0.044-0.062; ventures with rank-1 > 0 rise from 5-18 to 41-162 | yes |
| E4: O1 Spearman changes little | changes of -0.024 to 0.000; most intervals exclude 0 on the negative side | yes in size; a small consistent loss |

- Conclusion fixed in the design: the v2.2 1.0 shares were dominance read with no stated measurement
  uncertainty. With intervals, the figure reflects the width chosen here. In 2020 d0, high-noise
  ratings with the narrow (misspecified) interval report more first-place confidence (0.313) than
  low-noise ratings with their matched interval (0.239): stated uncertainty, not the true noise,
  drives ranking confidence.
- The leader changed in one run (2025 d1, high noise, both interval cases).

**What the numbers do and do not mean.** They show the pipeline carries the planted signal from
ratings through SMAA-2 to the generator's truth, that the signal weakens with more rating noise by
about the expected amount, and that shuffled or decoupled ratings lose it. They also show the v2.2
resolved-only outcome is too selected and too sparse to read that contrast. They do not show that
Venture Frame or SMAA-2 picks better ventures, anything about NZ ventures, investors or screeners,
or the size of any real effect. Limits: O1 intervals resample ventures given one draw of rating
noise (shared by both levels), so they do not include variation from redrawing that noise; O1
includes a frailty term no rating can see; cohorts overlap, handled only in the pooled test.

**Deviations and incidents.** No amendment to the design. Analysis bug fixes after Gate 2 and before
any real result was read (empty-subset guard, rounding of stored floats) are listed in `GATE-3.md`.
Running the frozen v2.2 test file leaves scratch builds in `v2.2/test-temp/`; I deleted that folder
(new files from my run only) and the frozen-file check then passed (`GATE-2.md`). `graphify update`
was not run, because it writes outside `experiments/synthetic_nz/`.

**Verification run.** Gate 2 determinism (36 interval specs and oracle digests, twice); 23 tests
(10 new, v2.2 screener tests, boundary test); ruff clean on new files; 72 SMAA-2 runs twice,
byte-identical; no-interval runs reproduce v2.2 exactly; frozen v2.1 (57, 100, 8) and v2.2 files
unchanged before and after the runs. Not run: the full repository test suite.
