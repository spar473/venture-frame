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
