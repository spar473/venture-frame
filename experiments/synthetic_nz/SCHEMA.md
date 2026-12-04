Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Panel schema v1
UTF-8 CSV; all CSV cells are strings, empty nullable cells are empty strings; ids opaque. Each row includes the fixed `label` column. Identical fields in Parquet, if an authorized engine is available. No truth fields in the observed panel. JSON Schemas are per-row schemas with additionalProperties=false; cross-table semantics are checked separately.

## ventures
`venture_id name founded_date sector region entry_stage first_tracked_date` plus `label`.

## founders
`founder_id venture_id name role education_band qs_rank_bucket prior_exit_count prior_startup_count experience_band` plus `label`.

## events
`event_id venture_id event_date event_type amount_nzd stage_label lead_investor_id syndicate_ids reported_date source_type source_quality` plus `label`.

## investors
`investor_id name type region` plus `label`.

## evidence
`snippet_id venture_id criterion_id text reported_date source_type source_quality` plus `label`.

## observations
`venture_id as_of_date criterion_id rung_or_missing evidence_origin` plus `label`.

## outcomes
`venture_id anchor_date endpoint status event_date` plus `label`.

## decisions
`decision_id decider_id gate_date cohort_id venture_id action reason_code thesis_version capacity_remaining` plus `label`.

## Interpretation
`rung_or_missing` is 1-based, worst-to-best on the Case 2 rubric. Two criteria are numeric, not ordinal: market_size is an invented US$bn amount in [0.01,200], market_growth an invented CAGR percentage in [0,40]. These are decimal strings in the same column, mapped through existing Case 2 functions on import. Missing cells always say `missing`, including no evidence; a lowest rubric rung is not a missing code. Rungs are never inverted for the two minimisation-worded labels: the rubric already orders worst to best.

Every venture is observed at all twelve semiannual gate dates (June 30, December 31, 2020..2025); before entry all cells are missing. Decision cohorts include only eligible living, entered ventures. At least one dated qualifying update is guaranteed by population conditioning. `first_tracked_date` is that intake update's public date. Funding events are priced equity by construction; grant events do not graduate stages. `stage_label` belongs only to funding_round. `amount_nzd` is empty outside funding/grant. `syndicate_ids` is a JSON array of opaque investor ids. All events in panel are public by end date; never-reported or late events live only in truth.

Outcomes: one anchor (first tracked) per venture and three 36-calendar-month endpoints. Primary next priced round races closure and exit. Closure races exit; exit races closure. Other funding does not compete with terminal endpoints. `event_date` is the observed endpoint date, competitor date or last known censoring date; empty for unknown/no_event. Unknown never becomes a negative label. Administrative end-date censoring differs from MNAR loss. 2019 is a research comparator only, not generated events.

Truth is a sibling directory outside panel-v1-info25 and panel-v1-info08: latent venture traits, criterion values, all event states with disclosure probabilities, snippet flags and true rungs, observation provenance links, partner weights, pre-capacity intentions, counterfactual unconstrained/no-selection decisions, hazard coefficients and true outcomes. Metadata includes the root seed and configuration. Digest manifests hash all generated data files excluding themselves, byte-for-byte.

Every CSV validates as a decoded row. Unique primary keys except observations (venture,as_of,criterion) and outcomes (venture,anchor,endpoint). All foreign keys resolve, evidence links must reference the same venture/criterion and be public at the gate. Dates are ISO and lags strictly positive. Late evidence is excluded, never backfilled. Public observations cite only snippets that actually supply a rated value, or explicitly judgement_only with no evidence link.

Name safety: all venture, founder and investor names are invented syllable strings with synthetic prefixes. Conservative blocklist extracts structured entity-name fields, proper-name spans and code-name tokens across VEE text files, never writing its contents. The scanner skips symlinks, .git, binary files and any filename beginning vcbench. This is deliberately broader than entity names; it cannot prove completeness of names in images or encoded binary assets. Blocklist size and regenerated count are reported after scanning. No underlying names are committed.

Measured name audit for the full base build: 5,692 conservative blocklist strings from 286 VEE text files; 4,251 generated entity names checked; 276 rejected candidates regenerated; zero remaining distance-2 collisions. Binary/image completeness is unverified.

The rejection audit separates 276 duplicate synthetic identities from 0 blocklist-distance rejections; all accepted names exactly reproduce the original stream.
