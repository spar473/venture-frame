Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Block 4 replay defaults, before replay results

Proceed only after amended Gate 3 PASS (eb67e8e). P1 approved. This implementation
records the existing SMAA-2 method's response, including refusal, without changing
the engine, schema, tests, pass bars, tolerances, seeds, panels or held-out targets.

- Preserve the previously registered cutoffs 2020-07-01, 2022-07-01, 2025-07-01.
  Each corresponds to the panel decision gate on the preceding day, June 30.
- Build one project per cutoff from ventures.csv and public evidence.csv only:
  eligible first_tracked_date < cutoff; snippets reported_date < cutoff. Parse
  the public template with text.rating_from_text, keep the latest parseable
  snippet per cell, tie by snippet ID. No observations.csv judgements, assessments,
  truth files, decider weights, later snippets or outcome information enter ratings.
  Missing cells stay absent. Keep the Case 2 sixteen scored leaves and existing
  Technical/IP-led profile; mandate mapping is not invented. Claims are synthetic
  tool inputs, not human-reviewed evidence.
- Call services.analysis_service.evaluate_project(method=smaa2), using the existing
  ranking-only prior from tradeoff_service.build_prior, represented by existing
  GroupUncertainty groups. Seed remains recovery_seed=2026120503. Native defaults
  remain 10,000 samples, combined uncertainty, 95% confidence; only weights vary.
- The existing method explicitly refuses missing measurements, even with uncertainty.
  Record any ValidationFailed or other McdaError as a blocked engine result. Do not
  fabricate a rating, fill with a midpoint/zero, drop incomplete ventures or reduce
  the sample count to obtain a ranking. Missing-result comparisons are null with an
  explicit reason, never zero agreement or an empty predicted advance set.
- If available, order picks by rank-1 acceptability, then expected competition rank,
  then venture ID. The stored deterministic MAVT reference ranking is not mislabelled
  an SMAA acceptability order. For each decider compare within their actual considered
  cohort at June 30; top-k uses their actual number of advances, as already registered.
  Report overlap/k, Jaccard and Spearman(-expected rank, advance=2/watch=1/pass=0),
  replacement/drop IDs and conditional 95% intervals from 2,000 paired venture
  bootstrap draws. Restart the unchanged recovery seed for each comparison; undefined
  resamples are counted and excluded from interval quantiles, not set to zero.
- Later outcomes use only public outcomes.csv, with its ORIGINAL first-tracked-date
  36-month anchor. Do not reanchor to a replay gate or consult oracle outcomes. Exclude
  windows already ended by cutoff and public event/competing events before cutoff;
  retain unknown and censored separately. Unknown cases may have unobserved earlier
  events: this is a potential-follow-up cohort, not a verified hazard risk set.
  Show endpoint status counts, follow-up coverage, event share among resolved cases
  with existing Clopper-Pearson 95% intervals, and worst-case bounds retaining unknown
  and censored. Compare advance versus not-advance and report ordinal-action/future
  funding Spearman with the same bootstrap settings where defined.
- Selection is planted in build.simulate: after the first non-advance, later non-closure event
  reporting probability is multiplied by .45; closures use the registered hiding rule. Current-gate/decider associations need
  not reproduce that causal contrast. Observed-only outcomes are selected; none of
  these associations estimates the effect of screening or a fund's return. Later
  gates have many expired outcome windows and follow-up ends 2025-12-31.
- Two executions into separate external replay-demo folders must match every byte,
  including project inputs, engine result/status, summary and report. No truth file
  is read. Gate 4's original conditions remain deterministic execution and stated
  limits. Screen availability is reported separately: a deterministic blocked demo
  does not establish that screening comparisons or counterfactual changes succeeded.
  All unavailable quantities and the unmet numerical comparison must remain explicit.

Three one-page proposal notes name existing functions, limitations and required tests.
They propose future work only; no engine implementation or usable simulated-answer
weight sidecar is produced. No push, PR, merge, graph refresh or ~/mcda-data access.
