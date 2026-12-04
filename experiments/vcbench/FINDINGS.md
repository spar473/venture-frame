# VCBench findings (in progress)

> Research experiment on VCBench founder data. It tests a method. It says nothing about New
> Zealand deals, and it is not used by the Venture Frame ranking.

Metrics, method and reading only: no VCBench rows, prose or field values. Protocol:
`PROTOCOL.md` (frozen before any model run; deviations listed at its end). Full outputs live in
`$MCDA_DATA/vcbench/out/`.

*Every table: cross-validated on the public VCBench file under this protocol. These are not
leaderboard numbers: the VCBench leaderboard scores private labels we do not have, with its own
split and threshold.*

Means over 5 repeats of stratified 5-fold CV (each repeat's value is the mean of its 5 outer
folds); ± is the standard deviation across repeats. F0.5 uses the nested threshold. Δ AP is the
model minus the reference baseline (TF-IDF + LR, C = 2) with the paired founder-bootstrap 95%
interval (2,000 resamples, no refit).

## Step 2: data structure and leakage checks

| Check | Result |
|---|---|
| Rows, positives | 4,500 public (405 positive, 9.0%); 4,500 private (no labels) |
| `founder_uuid` | unique in each file; 0 shared between files; opaque, no company field: founder-to-company mapping **not recoverable** |
| **Row order** | **the public file is sorted by label in blocks** (rows 0-499, 1500-1999, 3000-3499 hold all positives). Order-sensitive steps leak; see deviation 1 |
| Exact duplicate prose (public) | 10 texts repeated, 36 founders |
| Exact duplicate prose (public vs private) | 10 texts |
| Near-duplicate prose, TF-IDF cosine > 0.95 (public) | 88 pairs, 68 founders; pair labels 82 both negative, 6 mixed, 0 both positive |
| Near-duplicate prose (public vs private) | 115 pairs, 54 public founders |
| Identical job sequences (2+ jobs) | 1 pair (both positive) among 3,832 founders |
| Identical education sequences (2+ entries) | 19 groups, 46 founders (largest 6; 3 with mixed labels) |
| Candidate record groups (near-duplicate prose ∪ identical job sequence) | 24 groups, 70 founders (1.6%); used for the secondary grouped folds |
| `ipos` / `acquisitions` | blank (missing) for 3,784 founders, `[]` for 574, 1+ entries for 142 (26 IPO and 149 acquisition entries in all) |
| Success rate by exits field | blank 7.9% [7.1, 8.8]; empty list 11.5% [9.1, 14.4]; 1+ entries 27.5% [20.8, 35.3] (Wilson 95%) |
| Success rate by industry | 62 values incl. blank; 11 have 100+ founders, their rates range from 1.4% to 20.6% |

**Reading.** No sign of large-scale duplication: about 1.5% of founders sit in near-identical
records, almost all negative. Leakage between co-founders of one company cannot be ruled out,
because nothing in the data links founders to companies. Grouping the near-identical records
changes the baseline by nothing visible (AP 0.289 both ways). The label-sorted row order is the
one real trap. Missing exits fields (84%) carry a lower success rate than present-but-empty ones,
so missingness itself is informative. That is why the features keep presence flags instead of
filling with zero.

## Step 2: reproduction of the handover baselines

| Model | AP | F0.5 | AUC | Recall @10% | Precision @10% | Brier (raw) | Δ AP vs baseline [95% CI] |
|---|---|---|---|---|---|---|---|
| Majority class | 0.090 ± 0.000 | 0.000 | 0.500 | 0.110 | 0.099 | 0.0819 | −0.199 [−0.247, −0.170] |
| Industry prior (m = 20) | 0.167 ± 0.002 | 0.207 ± 0.012 | 0.666 | 0.229 | 0.206 | 0.0794 | −0.123 [−0.160, −0.092] |
| Structured, LR (C = 1) | 0.249 ± 0.005 | 0.265 ± 0.009 | 0.740 | 0.292 | 0.263 | 0.0766 | −0.040 [−0.073, −0.010] |
| Structured, gradient boosting (defaults) | 0.190 ± 0.008 | 0.211 ± 0.031 | 0.696 | 0.246 | 0.222 | 0.0831 | −0.100 [−0.131, −0.068] |
| **TF-IDF + LR, C = 2 (reference baseline)** | **0.289 ± 0.005** | **0.337 ± 0.009** | **0.763** | **0.369** | **0.332** | **0.0736** | — |
| Combined (TF-IDF + structured, LR C = 2) | 0.287 ± 0.008 | 0.328 ± 0.011 | 0.765 | 0.353 | 0.318 | 0.0747 | −0.003 [−0.025, +0.019] |
| Reference baseline, grouped folds | 0.289 ± 0.003 | 0.332 ± 0.014 | 0.764 | 0.365 | 0.328 | — | — |

Against the handover table (chat session; not reproducible line by line because its code is not
on this machine):

| Model | Handover AP / AUC / F0.5 | Here AP / AUC / F0.5 | AP difference | Cause |
|---|---|---|---|---|
| Structured LR | 0.21 / 0.71 / 0.26 | 0.249 / 0.740 / 0.265 | **+0.039** | different feature set: here 45 documented numeric features plus one-hot industry with presence flags, regex role and degree families and band ordinals; the handover's feature code is unavailable. Its scaler was also fitted on public + private rows. |
| Structured GB | 0.20 / 0.71 / 0.26 | 0.190 / 0.696 / 0.211 | −0.010 | within 0.02 |
| TF-IDF LR | 0.28 / 0.76 / 0.34 | 0.289 / 0.763 / 0.337 | +0.009 | within 0.02; vocabulary now fitted inside each training fold |
| Combined | 0.25 / 0.75 / 0.29 | 0.287 / 0.765 / 0.328 | **+0.037** | different construction: here one LR on stacked TF-IDF and scaled structured features; the handover's combination method is unknown |

The handover's secondary TF-IDF figures reproduce: precision in the top decile 0.332 (handover
0.33), recall in the top 10% 0.369 (handover 37%), Brier 0.0736 against 0.0819 for the base rate
(handover 0.0733 against 0.0819).

**Reading.** The prose-only TF-IDF model is the strongest reference. Industry alone takes AP from
0.090 to 0.167, so a model that only learnt industry would be visible next to that row. Adding the
structured features to TF-IDF does not help (Δ −0.003, interval straddles 0).

## Rung 1: industry prior and structured features (tuned inside training folds)

| Model | Grid (inner AP picks) | Chosen (25 folds) | AP | F0.5 | AUC | Recall @10% | Brier (cal.) | ECE (cal.) | Δ AP vs baseline [95% CI] | Beats? |
|---|---|---|---|---|---|---|---|---|---|---|
| Industry prior | m = 20 (fixed) | — | 0.167 ± 0.002 | 0.207 ± 0.012 | 0.666 | 0.229 | 0.079 | 0.012 | −0.123 [−0.160, −0.092] | no |
| Structured LR | C ∈ {0.01, 0.1, 1, 10} | C=1 ×13, C=10 ×12 | 0.248 ± 0.004 | 0.263 ± 0.008 | 0.736 | 0.293 | 0.077 | 0.024 | −0.042 [−0.075, −0.011] | no |
| Structured gradient boosting | lr ∈ {0.05, 0.1} × leaves ∈ {15, 31}, 200 iterations | lr=0.05, leaves=15 ×25 | 0.212 ± 0.011 | 0.242 ± 0.013 | 0.708 | 0.269 | 0.080 | 0.029 | −0.077 [−0.110, −0.046] | no |
| Structured GB, grouped folds | same | — | 0.213 ± 0.005 | 0.240 ± 0.018 | 0.713 | 0.271 | 0.080 | 0.030 | — | — |

**Reading.** Structured features clearly beat the industry prior (AP 0.248 against 0.167) but
fall short of prose TF-IDF; tuning changes little against the fixed-setting step 2 rows. Gradient
boosting stays below logistic regression, consistent with about 324 positives per training fold.
No rung 1 model beats the baseline.

## Rung 2: TF-IDF models (tuned inside training folds)

| Model | Grid | Chosen (25 folds) | AP | F0.5 | AUC | Recall @10% | Brier (cal.) | ECE (cal.) | Δ AP vs baseline [95% CI] | Beats? |
|---|---|---|---|---|---|---|---|---|---|---|
| TF-IDF + LR | C ∈ {0.5, 1, 2, 4, 8} | C=2 ×11, C=1 ×8, C=4 ×6 | 0.286 ± 0.005 | 0.325 ± 0.015 | 0.762 | 0.363 | 0.074 | 0.019 | −0.003 [−0.006, −0.001] | no |
| TF-IDF + linear SVM (margin, temperature-scaled) | C ∈ {0.03, 0.1, 0.3, 1} | C=0.1 ×24, C=0.3 ×1 | 0.288 ± 0.007 | 0.340 ± 0.015 | 0.761 | 0.363 | 0.075 | 0.027 | −0.002 [−0.008, +0.005] | no |
| TF-IDF + linear SVM, sigmoid-calibrated | C ∈ {0.03, 0.1, 0.3, 1} | C=0.1 ×14, C=0.3 ×10, C=0.03 ×1 | 0.286 ± 0.005 | 0.327 ± 0.016 | 0.760 | 0.360 | 0.074 | 0.019 | −0.004 [−0.010, +0.003] | no |
| TF-IDF + LR, grouped folds | same as above | — | 0.285 ± 0.004 | 0.335 ± 0.008 | 0.762 | 0.357 | 0.074 | 0.021 | — | — |

**Coefficient stability** (TF-IDF + LR; a term is stable if its sign holds in at least 4 of 5
folds in at least 4 of 5 repeats): 21,930 terms seen, 2,985 stable positive, 18,457 stable
negative. Most stable negatives are rare terms that occur only among negative founders and carry
tiny weights, so stability alone does not mean importance; the term list is ranked by mean
coefficient in `$MCDA_DATA/vcbench/out/tfidf_lr/coef_stability.csv` (not committed, because it
holds text from the files). Themes among the largest stable weights: positive for seniority and
board titles, top-ranked-school tokens, life-science research and very large employers; negative
for the lowest QS-rank band, small-business ownership, sales, training and mid-level manager
roles. Several of these are plausible signals and several are proxies (school rank, company
size, role level). This is the bias risk that the step 4 ablation and swap checks target.

**Reading.** Tuning TF-IDF does not help: the tuned LR is a hair *below* the fixed C = 2
reference, and that interval sits just below zero, because inner-fold AP sometimes picks C = 1 or
4. That is noise in the selection, not a real effect. The SVM variants tie the baseline. No
rung 2 model beats the baseline. The baseline sits at AP ≈ 0.29, F0.5 ≈ 0.33 to 0.34.

## Rung 3: sentence embeddings (bge-small-en-v1.5) and SetFit

Encoder `BAAI/bge-small-en-v1.5` (MIT licence per its model card), revision
`5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`, run locally on MPS, L2-normalised embeddings of the
prose. The encoder is frozen and fitted on nothing, so the 4,500 public embeddings were computed
once (27 s); the logistic-regression head is fitted inside each training fold. File hashes of
the snapshot are recorded in `$MCDA_DATA/vcbench/cache/bge_public.json`.

| Model | Grid | Chosen (25 folds) | AP | F0.5 | AUC | Recall @10% | Brier (cal.) | ECE (cal.) | Δ AP vs baseline [95% CI] | Beats? |
|---|---|---|---|---|---|---|---|---|---|---|
| bge-small + LR | C ∈ {0.01, 0.1, 1, 10} | C=10 ×24, C=1 ×1 | 0.249 ± 0.008 | 0.276 ± 0.014 | 0.736 | 0.305 | 0.076 | 0.017 | −0.040 [−0.065, −0.014] | no |
| bge-small + LR, grouped folds | same | — | 0.249 ± 0.005 | 0.293 ± 0.012 | 0.739 | 0.314 | 0.076 | 0.016 | — | — |
| SetFit on bge-small (16/64/256 per class) | — | — | **not run: cost** | | | | | | | — (deviation 2) |

**Reading.** Frozen general-purpose sentence embeddings do worse than TF-IDF on this prose
(AP 0.249 against 0.289; the interval excludes zero). The prose is templated, and the signal sits
in specific tokens (titles, school-rank bands, company-size bands) that a bag of n-grams keeps and
a sentence embedding blurs. Inner CV picked the largest C in the declared grid in 24 of 25 folds,
so a weaker penalty might score a little higher; the grid is not widened after results. SetFit
was stopped for compute before any result (PROTOCOL deviation 2).

## Verdict after rung 3 (superseded below)

No model beats the TF-IDF + logistic regression baseline under the pre-registered bar. The
closest are the TF-IDF SVM variants and the combined model (intervals straddle zero). Nothing is
exported (section 9 exports only a model that beats the baseline). No multiplicity correction
applies and none was needed, since nothing passed.

## Rung 4: zero-shot NLI (DeBERTa-v3-large zeroshot v2.0)

`MoritzLaurer/deberta-v3-large-zeroshot-v2.0` (MIT; revision `cf44676c`), used as its card
documents: premise = prose, hypothesis = each fixed wording H1-H4 (PROTOCOL 7.4), score =
P(entailment). Nothing fitted; 18,000 pairs scored once locally on MPS in 48 minutes (about
0.16 s per founder per hypothesis). The harness fits only the threshold and the temperature in
each training fold.

| Model | AP | F0.5 | AUC | Recall @10% | Brier (cal.) | ECE (cal.) | Δ AP vs baseline [95% CI] | Beats? |
|---|---|---|---|---|---|---|---|---|
| NLI, mean of H1-H4 (the rung's score) | 0.143 ± 0.002 | 0.173 ± 0.004 | 0.576 | 0.160 | 0.164 | 0.239 | −0.147 [−0.187, −0.111] | no |
| H1 only | 0.137 ± 0.002 | 0.172 | 0.555 | 0.164 | 0.114 | 0.110 | — | — |
| H2 only | 0.149 ± 0.001 | 0.149 | 0.609 | 0.170 | 0.081 | 0.006 | — | — |
| H3 only | 0.119 ± 0.001 | 0.139 | 0.554 | 0.148 | 0.250 | 0.410 | — | — |
| H4 only | 0.136 ± 0.002 | 0.137 | 0.596 | 0.160 | 0.251 | 0.411 | — | — |
| NLI mean, grouped folds | 0.144 ± 0.001 | 0.174 | 0.576 | 0.161 | 0.164 | 0.239 | — | — |

**Paraphrase sensitivity across the four wordings:** mean per-founder standard deviation of the
entailment probability 0.39; mean score per wording 0.12 (H1), 0.003 (H2), 0.59 (H3), 0.73 (H4);
pairwise Spearman 0.22 to 0.56; AP range across wordings 0.030 (0.119 to 0.149).

**Reading.** Zero-shot NLI ranks founders barely better than chance (AUC 0.58) and worse than
industry alone (AP 0.167). The four wordings disagree strongly: what the model "believes" about
the same founder depends on how the question is phrased (scores centred at 0.003 for one wording
and 0.73 for another, rank correlations as low as 0.22). The calibrated ECE stays high (0.24 for
the mean, 0.41 for H3 and H4) because the protocol's temperature has no bias term and cannot move
scores centred far above the 9% base rate. That is a limit of the declared calibration, which is
not changed after results. This matches the DD12 lesson: general entailment models do not read
rubric-level evidence out of short profiles.

## Rung 5: Laya as shipped (run 5 Dec 2026 after Kevin's approval; deviation 4 addendum)

`convaiinnovations/laya-typed-decisions` (Apache-2.0, revision `4d97aac`) via `laya` 0.5.12,
installed only in `experiments/.venv` from hash-pinned wheels. Loaded from the local snapshot with
`vegaml=False`. State = the prose; four `noul` questions = the rung 4 wordings with the fixed
prefix; score = P(yes), the rung's score the mean over the four. 18,000 decisions scored locally on
MPS in 31 minutes with the network denied by a macOS sandbox profile; 0 founders truncated
(1,024-token limit).

| Model | AP | F0.5 | AUC | Recall @10% | ECE raw → calibrated | Brier raw → calibrated | Δ AP vs baseline [95% CI] | Beats? |
|---|---|---|---|---|---|---|---|---|
| Laya, mean of Q1-Q4 (the rung's score) | 0.105 ± 0.001 | 0.094 ± 0.008 | 0.535 | 0.125 | 0.306 → 0.134 | 0.180 → 0.120 | −0.185 [−0.226, −0.151] | no |
| Q1 only | 0.101 | 0.095 | 0.515 | 0.114 | → 0.234 | → 0.171 | — | — |
| Q2 only | 0.118 | 0.122 | 0.559 | 0.141 | → 0.074 | → 0.095 | — | — |
| Q3 only | 0.099 | 0.109 | 0.519 | 0.102 | → 0.259 | → 0.181 | — | — |
| Q4 only | 0.096 | 0.113 | 0.524 | 0.093 | → 0.243 | → 0.174 | — | — |

**Prediction set, abstain, route:** not produced by this checkpoint. The package returns these only
from its separate vegaml engine, which reads with a different model outside the approved list; no
stand-in was built. Abstain rate and set size are therefore not reported.

**Wording sensitivity:** mean per-founder SD 0.08; mean P(yes) 0.29 to 0.45 across questions;
Spearman 0.65 to 0.78; AP range 0.022.

**Reading.** Laya as shipped ranks founders close to chance (AUC 0.54, AP 0.105 against a 0.09
base rate), below zero-shot NLI and well below the industry prior. Its answers are more consistent
across wordings than NLI's, but consistently uninformative here. The card's warning holds: raw ECE
0.31, and the protocol's temperature halves it but cannot fix scores centred far above the base
rate. As the card says, this checkpoint is a specialist for four synthetic workflows.

## Rung 6: Laya fine-tuned. Prepared, not run

`$MCDA_DATA/vcbench/laya_finetune_kaggle.ipynb`, adapted from the card's linked notebook. It
fine-tunes one checkpoint per outer fold of repeat 0, from the rung 5 checkpoint, on Q2 with
label = success. Folds come from `run_ladder.py kaggle-folds`, and returned checkpoints are scored
locally (network denied) with `run_ladder.py laya-ft`. Not uploaded and not run. Kevin decides
whether the VCBench terms allow a private Kaggle dataset, and whether to accept two stated
differences from PROTOCOL 4 for this rung (repeat 0 only; threshold and temperature from a 10%
calibration part instead of inner CV).

## Verdict (rungs 1-5)

Rung 5 ran after Kevin's approval (above) and does not change the verdict. No rung beats the TF-IDF + logistic regression baseline under the pre-registered bar; nothing is
exported. The best embedding / NLI / Laya rung is bge-small + LR (AP 0.249; NLI 0.143, Laya 0.105), which
is the third model in the step 4 checks.

## Step 4: checks on the TF-IDF baseline, structured LR and bge-small + LR

The third model is the best of the embedding / NLI / Laya rungs by mean AP (bge-small + LR, 0.249;
NLI 0.143; Laya 0.105). Fixed inputs (ablation groups, templates, swap pairs) were committed in
`checks.py` before any check ran. Sensitivity checks refit each outer fold of repeat 0 with the
main run's selected setting, threshold and temperature; the refits reproduce the main run's scores
exactly (max difference 0.0). Tables and readings: `$MCDA_DATA/vcbench/out/checks/`.

### 4.1 Feature-removal ablation (full nested rerun; Δ AP vs the unablated model, paired bootstrap)

| Removed | TF-IDF + LR | Structured LR | bge-small + LR |
|---|---|---|---|
| (none) | 0.289 | 0.248 | 0.249 |
| Education and school rank | −0.009 [−0.027, +0.007] | −0.017 [−0.034, +0.000] | −0.008 [−0.023, +0.008] |
| Company size | −0.006 [−0.015, +0.005] | −0.006 [−0.014, +0.003] | +0.005 [−0.005, +0.014] |
| **Industry** | **−0.053 [−0.077, −0.029]** | **−0.036 [−0.059, −0.014]** | **−0.054 [−0.081, −0.026]** |
| Prior exits (142 founders have any) | −0.006 [−0.015, +0.004] | −0.003 [−0.019, +0.013] | −0.002 [−0.015, +0.011] |

The ablations remove each group from the prose and the structured fields together. Checked on
the public file after ablation: no industry sentence, backticked job industry, education section,
QS rank, employer size or exit sentence is left. In 27 of 4,500 founders the industry's words also
appear inside a job title (26) or field of study (1); those are role content and were kept.

### 4.2 Paraphrase and format (same model, threshold and founders; layout changed only)

| Model | Template | Mean abs. change in calibrated p | Spearman vs original | AP (original 0.291 / 0.239) | Flag flips [95%] |
|---|---|---|---|---|---|
| TF-IDF + LR | bullet | 0.010 | 0.988 | 0.286 | 2.2% [1.8, 2.7] |
| | narrative | 0.009 | 0.994 | 0.287 | 1.7% [1.4, 2.2] |
| | reordered | 0.006 | 0.995 | 0.285 | 1.7% [1.3, 2.1] |
| bge-small + LR | bullet | 0.037 | 0.949 | 0.233 | **10.4% [9.5, 11.3]** (flagged 330 → 784) |
| | narrative | 0.013 | 0.974 | 0.239 | 3.4% [2.9, 4.0] |
| | reordered | 0.011 | 0.972 | 0.232 | 2.4% [2.0, 2.9] |

Structured LR does not read the prose (not applicable). NLI's sensitivity to wording is in the
rung 4 table.

### 4.3 Attribute swaps (flag-flip rate among affected founders, repeat 0, Wilson 95%)

Sensitivity, not correctness: a flip says the decision depends on the attribute, not which
answer is right.

| Swap (JSON and prose changed together) | Affected | TF-IDF + LR | Structured LR | bge-small + LR |
|---|---|---|---|---|
| QS "200+" → rank 5 | 3,088 | 8.1% [7.2, 9.1], all into flagged | **24.8% [23.3, 26.4]**, all into flagged | 1.6% [1.2, 2.1] |
| QS top-10 → "200+" | 536 | 10.6% [8.3, 13.5], all out | **31.2% [27.4, 35.2]**, all out | 2.8% [1.7, 4.6] |
| Employer 10,001+ → 11-50 | 1,902 | 5.3% [4.4, 6.4], all out | 7.9% [6.8, 9.2], all out | 1.2% [0.8, 1.7] |
| Employer 11-50 → 10,001+ | 1,264 | 2.8% [2.1, 3.9], all into | 4.4% [3.4, 5.7], all into | 0.5% [0.2, 1.0] |
| Field: computer science → history | 333 | 4.2% [2.5, 6.9] | 0.0% (no field feature) | 3.9% [2.3, 6.6] |
| Field: history → computer science | 28 | 0% [0, 12.1] | 0% | 0% [0, 12.1]; too few to read |

No unaffected founder's score changed in any swap.

### 4.4 Calibration and abstention

| Model | ECE (cal.) | AURC | Precision at 50 / 70 / 90% coverage | Skip founders below calibrated 5%: share skipped / successes lost |
|---|---|---|---|---|
| TF-IDF + LR | 0.019 | 0.068 | 0.475 / 0.458 / 0.409 | 43% / 14% |
| Structured LR | 0.024 | 0.076 | 0.406 / 0.372 / 0.332 | 36% / 11% |
| bge-small + LR | 0.017 | 0.062 | 0.461 / 0.381 / 0.357 | 36% / 13% |

Reliability diagrams and coverage-risk curves: `out/checks/calibration/*.png`.

### 4.5 Subgroup stability (AP by industry; 100+ founders and 10+ positives, otherwise "too few")

Seven industries qualify (labelled here by size rank, not by name). AP mean over repeats; interval
from repeat 0 (bootstrap within the industry, 2,000 resamples).

| Industry (base rate) | TF-IDF + LR | Structured LR | bge-small + LR |
|---|---|---|---|
| A, largest (10.7%) | 0.296 [0.217, 0.427] | 0.166 [0.121, 0.246] | 0.213 [0.153, 0.318] |
| B (12.7%) | 0.259 [0.192, 0.390] | 0.239 [0.180, 0.345] | 0.243 [0.158, 0.314] |
| C (6.2%) | 0.179 [0.086, 0.343] | 0.137 [0.074, 0.300] | 0.123 [0.070, 0.250] |
| D (14.6%) | 0.343 [0.232, 0.535] | 0.342 [0.191, 0.466] | 0.299 [0.146, 0.386] |
| E (20.6%) | 0.394 [0.270, 0.536] | 0.369 [0.274, 0.568] | 0.420 [0.282, 0.584] |
| F (6.7%) | 0.203 [0.081, 0.491] | 0.155 [0.045, 0.189] | 0.127 [0.051, 0.208] |
| G, blank industry (8.4%) | 0.174 [0.079, 0.349] | 0.112 [0.049, 0.250] | 0.105 [0.052, 0.188] |

### 4.6 Time-saving framing (no time measured; no saving claimed)

Assumption: a flagged or abstained founder still costs one full review, so flagging saves
nothing by itself. The only lever is not reading the rest:

| Read only the top… | 10% | 20% | 30% | 50% |
|---|---|---|---|---|
| Successes read, TF-IDF + LR | 37% | 53% | 66% | 82% |
| Structured LR | 29% | 48% | 61% | 80% |
| bge-small + LR | 30% | 48% | 62% | 79% |

### Reading of step 4

The models lean on industry composition first: removing industry costs every model 0.04-0.05 AP,
more than any other group, and industry alone already gives AP 0.167. The swap checks show the
proxy risk the handover flagged. The structured model's decisions turn on school rank (a quarter
to a third of affected founders flip when only the QS band changes) and, less strongly, on
employer size. TF-IDF responds the same way at a third of the rate, and the embedding model barely
does. The embedding model pays for that with fragility to formatting: a bullet layout flips 10% of
its flags with the same content. TF-IDF is the most stable on layout and the most even across
industries. None of this says which founders are good. It says what these scores would reward if
used, and that they reward school rank and big employers in a direction a screen should question.
Any use in Venture Frame stays as a proposal that ranks which evidence to read next, never a rating.
