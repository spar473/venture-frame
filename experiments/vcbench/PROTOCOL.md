# VCBench experiment protocol (frozen before any model run)

> Research experiment on VCBench founder data. It tests a method. It says nothing about New
> Zealand deals, and it is not used by the Venture Frame ranking.

**Status:** frozen on 5 Dec 2026, committed on branch `exp/vcbench-ml` before any model was
fitted or scored. No model result of any kind had been produced in this repository or in this
session when it was written. The only facts known about the data at that point were its digests,
row counts, columns, the count of positive labels (405 of 4,500) and that no `founder_uuid`
appears in both files. A first baseline from an earlier chat session exists (summarised in the
handover prompt); its numbers are treated as unverified and do not set any choice below except
the definition of the reference baseline, which copies that run's stated settings.

**Changing this file.** The text above the "Deviations" heading is not edited after this commit.
Any departure is appended under "Deviations" with the date, what changed, why, and whether it was
made before or after seeing any outer-fold result. Results produced under a deviation are reported
next to the protocol-conforming result wherever both exist. The bar in section 6 is never changed
after results.

**Caption for every results table** (copied verbatim): *Cross-validated on the public VCBench
file under this protocol. These are not leaderboard numbers: the VCBench leaderboard scores
private labels we do not have, with its own split and threshold.*

## 1. Data

| File (in `$MCDA_DATA/vcbench/`, read-only) | SHA-256 | Rows | Use |
|---|---|---|---|
| `vcbench_final_public.csv` | `339ea4d8…09da9` | 4,500 (405 `success` = 1) | all fitting, tuning and evaluation |
| `vcbench_final_private_nolabels.csv` | `e3519ef5…34dc5` | 4,500 (no labels) | scored once, at export only (section 9) |

Full digests are pinned in `load.py`; every run refuses a file whose digest differs. The files
never enter the repository.

- The private file is **never** used to fit anything, supervised or not: no vocabulary, scaler,
  embedding normaliser, temperature or threshold is fitted on private rows, and no private-set
  prediction is looked at to choose a model, a setting or a threshold.
- Every fitted step (vectoriser, scaler, encoder head, imputer, temperature, threshold) is fitted
  on the training part of the current fold only.

## 2. Task

Binary, founder-level: predict `success` (1/0) for one founder from the supplied fields
`industry`, `ipos`, `acquisitions`, `educations_json`, `jobs_json` and `anonymised_prose`.
`founder_uuid` is an identifier, never a feature. The positive class is rare (9.0%).
Structured features are defined one by one in `features.py`; text models read `anonymised_prose`
unless the rung says otherwise. A rung's features and settings are committed before that rung's
first full run.

## 3. Splits and seeds

- **Base seed** `2026120501`. All randomness derives from
  `numpy.random.SeedSequence(2026120501).spawn(8)`:
  children 0–4 drive the five outer repeats, child 5 the bootstrap, child 6 the smoke-test
  subsample, child 7 the export-time cross-validation. An integer seed is taken from a child as
  `int(child.generate_state(1, dtype=numpy.uint32)[0])`.
- **Outer loop:** stratified 5-fold (`StratifiedKFold(5, shuffle=True)`), 5 repeats, repeat *r*
  seeded from child *r*. 25 outer folds in all. Fold assignments are written to the run output.
- **Inner loop:** inside each outer training set, stratified 5-fold with the seed from
  `child_r.spawn(5)[k]` for outer fold *k*; the same seed is the model's own `random_state`
  where a model has one.
- **Grouping.** Folds are by founder. Step 2 checks whether founders can be grouped into
  companies or near-identical records (shared job and school sequences, duplicate or near-duplicate
  prose with cosine > 0.95). If a grouping can be recovered, grouped folds
  (`StratifiedGroupKFold`, same seeds) are reported as a secondary analysis; the stratified folds
  stay primary. If no grouping can be recovered, every table says that leakage between founders of
  the same company cannot be ruled out.

## 4. Fitting, tuning and thresholds (nested)

1. **Hyperparameters** are tuned only inside the outer training set, by inner 5-fold CV, over a
   small grid declared in the rung's code before the rung's first full run. The selection score
   is mean inner-fold average precision; ties go to the first setting in the declared grid order.
   Rungs without trainable settings (for example zero-shot scoring) skip this step.
2. **Refit:** the selected setting is refitted on the whole outer training set and scores the
   outer test fold.
3. **F0.5 threshold:** chosen on the inner out-of-fold scores of the selected setting: candidates
   are the distinct inner out-of-fold scores, a founder is flagged if `score >= t`, the candidate
   with the highest F0.5 wins, ties go to the higher threshold. That threshold is applied unchanged
   to the outer test fold.
4. **Temperature scaling:** one temperature *T* > 0 (no bias term) is fitted by minimising log
   loss on the inner out-of-fold logits of the selected setting, then applied to the outer test
   logits. Logit = `log(p / (1 - p))` with *p* clipped to `[1e-6, 1 - 1e-6]` for models that output
   probabilities; the raw decision value for margin models. The threshold from step 3 is mapped
   through the same monotone transform, so flags do not change.

## 5. Metrics

All metrics are computed per outer test fold, averaged over the 5 folds of a repeat, then
averaged over the 5 repeats. The standard deviation across repeats is reported next to each mean.

**Primary**

- **F0.5** at the nested threshold (section 4.3), to match VCBench's headline metric.

**Co-primary**

- **Average precision** (scikit-learn `average_precision_score`).
- **Recall at a fixed review budget:** flag the top `ceil(0.05 n)` and `ceil(0.10 n)` founders of
  each outer test fold by score (ties broken by founder order in the file); recall = flagged
  positives / positives in the fold. Precision at the same budgets is reported alongside.

**Secondary**

- ROC AUC.
- Brier score of the temperature-scaled probability (and of the raw probability where one exists).
- ECE with 15 equal-width bins on `[0, 1]` of the positive-class probability: sum over bins of
  (bin share) × |mean predicted − observed rate|, after temperature scaling; also before, where a
  raw probability exists.
- Reliability diagram (same 15 bins) from the pooled outer-fold scores of each repeat.
- Coverage–risk curve and AURC: confidence = |calibrated probability − calibrated threshold|; at
  coverage *c* the founders with the highest confidence are kept and risk is the misclassification
  rate of the threshold rule on the kept founders; AURC is the mean risk over coverages
  1/n, 2/n, …, 1. Precision at 50/70/90% coverage is read off the same ordering.
- Precision at 5, 10 and 20% flagged.
- Seconds per item: wall-clock fit time per training founder and scoring time per test founder,
  single process, with the hardware (CPU/MPS) recorded.

**Reference rows in every table:** majority class (all scores equal, never flags; AP equals the
fold's prevalence, F0.5 = 0) and prior-only (score = training-fold success rate of the founder's
industry, shrunk toward the overall training rate by an m-estimate with m = 20; an industry unseen
in training gets the overall rate). A model that only learns industry shows up next to the
prior-only row.

## 6. The pre-registered bar

**Reference baseline:** TF-IDF on `anonymised_prose` with word 1–2 grams and sublinear tf
(`TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)`, other settings scikit-learn defaults)
followed by `LogisticRegression(C=2, max_iter=5000)` (other settings default), fitted inside each
training fold with no tuning. Its definition does not change if the step 2 reproduction differs
from the earlier chat table; any difference over 0.02 AP is explained in the handoff instead.

A model **beats the baseline** if and only if the 95% bootstrap interval of

  Δ = mean AP over the 25 outer folds (model) − mean AP over the 25 outer folds (baseline)

lies entirely above 0. (The mean over 25 folds equals the mean over repeats of the per-repeat
means, since every repeat has five folds.)

Bootstrap: 2,000 resamples, seeded from child 5. Each resample draws founders with replacement
from the 4,500 (not stratified). Every outer fold's AP is recomputed on the resampled founders in
that fold, for both models with the same draw (paired), using the scores already produced (no
refitting). The interval is the 2.5th to 97.5th percentile of Δ. A resample fold with no positive
founder is skipped for both models in that resample. The interval reflects test-set sampling;
training variation is shown by the standard deviation across repeats, not by the interval.

Each rung gets its own verdict against the same baseline. No multiplicity correction is applied;
with about ten rungs, a single narrow pass can be chance, and the findings say so.

The bar is fixed now and is not changed after any result.

## 7. Rungs (order of work)

1. Prior-only (industry) and structured features with logistic regression and gradient boosting.
2. TF-IDF (1–2 grams, sublinear tf) with logistic regression, and a linear SVM with a calibrated
   variant. Coefficient report with stability: a term is stable only if its sign holds in at least
   4 of 5 outer folds in at least 4 of 5 repeats.
3. `BAAI/bge-small-en-v1.5` embeddings with logistic regression; SetFit on the same encoder with
   16, 64 and 256 positives per class (sampled inside the training fold, chosen by inner CV).
4. Zero-shot NLI (`MoritzLaurer/deberta-v3-large-zeroshot-v2.0`). Hypotheses, fixed now; the score
   is the entailment probability against the founder's prose:
   - H1 "This founder has a strong record of building successful companies."
   - H2 "This person is likely to build a company that reaches a major acquisition or IPO."
   - H3 "This person's background shows exceptional professional achievement."
   - H4 "This person has senior, directly relevant experience for starting a high-growth company."

   The rung's score is the mean entailment probability over H1–H4. Each hypothesis is also
   reported on its own; paraphrase sensitivity is reported as the mean per-founder standard
   deviation across H1–H4, the pairwise Spearman correlations, and the range of AP across them.
5. `convaiinnovations/laya-typed-decisions` as shipped, with the input schema, probabilities,
   conformal prediction set and `route` flag used exactly as its model card documents. The input
   format taken from the card is recorded under "Deviations" (as an addendum, not a change) before
   the first Laya run. Prediction-set size and abstain rate are reported; ECE before and after the
   temperature of section 4.4.
6. Laya fine-tuned: only via a notebook the owner runs (Kaggle free tier), with outer folds fixed
   as in section 3, scored locally by the same harness.

A model or package outside the approved lists is not substituted; the rung is skipped and the
reason recorded. A rung stops early only for a stated reason.

**Smoke tests.** Each rung first runs on a 300-row stratified subsample of the public file
(seeded from child 6) to check that the code runs and to time it. Smoke runs record errors and
seconds only; their metrics are not written out, read, or used for any choice.

## 8. Checks (Part A step 4)

Feature-removal ablations, deterministic paraphrase and format templates, attribute swaps,
calibration and abstention, subgroup stability and the time-saving framing follow the handover
prompt. Their fixed inputs (ablation groups, the three templates, the recorded swap pairs) are
committed in `checks.py` before any check runs. Subgroup AP is reported only for industries with
at least 100 founders and 10 positives, otherwise "too few". Swap results measure sensitivity, not
whether either answer is right.

## 9. Export

Only the best rung that beats the baseline under section 6 is exported; if none does, nothing is
exported and the findings say so. That rung is refitted on the whole public file with settings and
threshold chosen by stratified 5-fold CV on the public file (seeded from child 7), using the
procedure of section 4. It then scores the private file once. Scores go to
`$MCDA_DATA/vcbench/out/private_scores_<rung>.csv` with `founder_uuid`, score, flag at the
threshold, model, version, hash and threshold. Nothing is submitted to the leaderboard; that is the
owner's decision.

## 10. What these results cannot say

- Nothing about New Zealand ventures or deals: the task, the label (founder-level outcomes in an
  enriched sample) and the population differ.
- Cross-validated numbers are not leaderboard numbers, and published leaderboard figures are not a
  like-for-like comparison.
- No analyst time is measured, so no time saving is claimed.
- Committed files hold metrics and method only, never VCBench rows or text.

## Deviations

### Deviation 1 (5 Dec 2026): tie-break for budget and coverage metrics

- **What changed.** Section 5 broke score ties "by founder order in the file" (top-k budgets) and
  the coverage ordering inherited the same tie-break. Both now break ties by the first 8 bytes of
  SHA-256(`founder_uuid`) (`evaluate.tiebreak_keys`).
- **Why.** The public file is ordered by label in blocks: rows 0-499, 1500-1999 and 3000-3499
  hold all 405 positives (27% positive), the other rows none. Breaking ties by file position
  therefore leaks the label into any tied scores. It showed as a constant-score majority row with
  precision at 10% of 0.30 instead of about 0.09, and it inflated the industry-prior row, whose
  scores tie within each industry.
- **When.** Found after the first step 2 outer-fold results were produced (by reading the
  majority row). The change does not depend on which model did well: it removes label
  information from a tie-break.
- **Effect.** Average precision, AUC, F0.5, the threshold rule (ties grouped), Brier, ECE and the
  folds (shuffled) never used file order and are unchanged. All step 2 runs are rerun with the
  fixed tie-break; the earlier outputs are discarded. The hashed key has no visible label signal
  (as a score it gives AP 0.088 against a prevalence of 0.090).
- **Wider note.** Any pipeline that uses row order (unshuffled folds, "first n rows" samples,
  order-sensitive tie-breaks) will leak on this file.


### Deviation 2 (5 Dec 2026): SetFit (rung 3) stopped before any result, for compute

- **What changed.** The SetFit half of rung 3 (16, 64 and 256 positives per class, size chosen
  by inner CV) was not run. The embedding + logistic regression half of rung 3 ran as written.
- **Why (the stated reason section 7 requires).** On this machine (Apple M2, 16 GB, disk 95%
  full) one SetFit fit with 16 per class on bge-small took 86 s on CPU and 140 s on MPS (timed on
  the full public file; no metric computed). Contrastive pairs grow with the sample, so 256 per
  class is roughly 16 times the steps, i.e. 15-25 min per fit. The declared nested design needs
  25 outer folds × (3 sizes × 5 inner folds + 1 refit) = 400 fine-tunes, about 2-5 days. The
  300-row smoke run also stalled on MPS (blocked in the autograd backward pass while the process
  was paged out) and was stopped after about 20 minutes without producing anything.
- **When.** Before any SetFit metric existed: smoke runs record no metrics, the stalled smoke
  produced none, and the timing run computed none.
- **Not done instead.** No reduced design (fewer repeats, a fixed size, fewer contrastive
  iterations) was substituted, because each would change the protocol. Options are listed for
  the owner in the handoff.

### Deviation 3 (5 Dec 2026): row position is never a feature

- **What changed.** Added to the feature rules of section 2: *the row position of a founder in
  either file, and anything derived from file order (row index, block, neighbours, order of first
  appearance), is never a feature, a grouping key, a sampling key or a tie-break.* Only
  label-independent keys (such as the SHA-256 of `founder_uuid`) may order founders.
- **Why.** The public file is ordered by label in blocks (deviation 1), so any use of position is
  label leakage.
- **When.** Before any rung 4 or later result, and before any step 4 check. No earlier model used
  position: the structured features are per-row transforms, text models read only the prose, folds
  are shuffled, and the SetFit sampler draws with a seeded generator. Tests now check that
  features and scores do not change when the rows are permuted.


### Deviation 4 (5 Dec 2026): rung 5 (Laya as shipped) not run: package outside the approved list

- **What.** Rung 5 was not run, and rung 6 (fine-tuned Laya) depends on it.
- **Why.** The model card documents use only through the `laya` Python package
  (`laya.load(...)`, `agent.predict(state, questions)`); the question schema is defined in that
  package's documentation, not on the card. Installing it adds laya 0.5.12, vegaml 0.20.8,
  cryptography, cffi and pycparser (all open licences), none of which is in the approved package
  list (B2). The handover rule is: a rung that needs a package outside B2 or B3 is skipped and the
  reason recorded. The weights were not downloaded. Licence recorded: Apache-2.0, revision
  4d97aac55f30519d9a992818523e81cd33eedc94.
- **When.** Before any Laya result (none exists).

#### Addendum to deviation 4 (5 Dec 2026, before any Laya result): rung 5 approved and run

- **Approval.** Kevin approved the `laya` package on 5 Dec 2026. It is installed only into
  `experiments/.venv`, from `experiments/requirements-laya.txt` (exact versions with SHA-256
  hashes, `--no-deps --require-hashes`). `requirements-ml.txt` stays the B2 list.
- **Package review (before use).** The laya 0.5.12 and vegaml 0.20.8 source was read before
  install. No telemetry or analytics code and no upload calls. Network code: Hugging Face
  `snapshot_download` (model fetch), and `urllib` only in the optional HTTP-server, MCP-remote and
  agent-framework integration modules, which this rung does not import. Scoring runs with
  `HF_HUB_OFFLINE=1` under a macOS sandbox profile that denies all network access.
- **Checkpoint and loading.** `convaiinnovations/laya-typed-decisions` at revision 4d97aac,
  loaded from the local snapshot folder with `laya.load(path, vegaml=False)`: the checkpoint's
  own ModernBERT-large encoder, as the card's quickstart loads it when the checkpoint is named.
- **Input format** (the card shows `agent.predict(state, questions)`; the schema is from the
  package's own validator and presets): `state` = the founder's `anonymised_prose` as one string;
  four `noul` (yes/no) questions whose `instructions` are the fixed wordings of section 7.4, each
  prefixed by the fixed text "Is this statement true of the founder described? ". Nothing else is
  set (no criteria, labels, option order, calibration file or hooks). Context limit: the
  checkpoint's own `max_len` of 1,024 tokens; truncation is counted and reported.
- **Score.** P(yes) (`noul`) for each question; the rung's score is the mean over the four (as in
  rung 4), and each question is also run on its own. The harness fits the threshold and the
  temperature of section 4.4 in training folds; ECE is reported before and after.
- **Prediction set, abstain, route.** For laya's ModernBERT checkpoints the package returns only
  the probability and a temperature-scaled confidence. Its own documentation (`laya/vega.py`)
  says the conformal `prediction_set`, `abstain`, `unbound` and `route` fields come from the
  separate vegaml engine, which uses a different reader model (0.8B or larger) that is not in the
  approved model list. That engine is not substituted. These fields are reported as "not produced
  by this checkpoint", and no stand-in is built.
