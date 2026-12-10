Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Existing-format loader exercise: 2022 H1

**Original Gate 3 FAIL (historical result at 4e24a9a).** The project loads, the dossier previews without issues, and Open
Questions runs, but full `mcda validate` exits 1 with 13,733 missing-measurement
errors. The design committed at accfc5e registered that semantic validation must
pass; structural loading alone does not meet that interpretation. No cell was
filled, no cohort filtered to rescue validation, and no schema or test changed.
Block 4 is not executed, despite P1 approval, because Gate 3 did not pass.

## Concrete artifacts and checks

Outputs under `~/synthetic-nz-out/v2.1/`:

| Artifact | Path |
| --- | --- |
| Project schema 1 | project/panel-v21-info25-2022-06-30.json |
| EvidenceDossier schema 1 | project/panel-v21-info25-2022-06-30-dossier.json |
| Machine-readable result | analysis/loader-2022-H1.json |
| Read-only CLI validation output | analysis/loader-validate.txt |
| Read-only CLI Open Questions output | analysis/loader-open-questions.txt |

The gate is **2022-06-30**, the existing panel's H1 as-of date. The 25% information
panel and all 1,340 ventures tracked by that day are used, with no selection on
completeness. `to_project.definitions` reuses the Case 2 project/rubrics: four scored
groups, sixteen leaves (fourteen ordinal and two numeric), and its weight profiles.
Mandate leaves are excluded, as in the existing importer; no sector/mandate mapping
is invented. The project contains 7,707 nonmissing measurements from as-of
observations: 4,791 reported cells and 2,916 simulated judgements. All dossier
sources have reported dates on or before the gate; all 4,791 claims remain tool
proposals, with no human review fabricated. No outcome/truth fields enter ratings.

| Existing check/command | Result |
| --- | --- |
| JsonProjectRepository.load and schema validation | PASS; schema 1 |
| validate_structure | PASS; zero errors |
| evidence_service.preview | PASS; zero issues, 4,791 unreviewed claims |
| validate_project | FAIL; 13,733 MISSING_MEASUREMENT errors, no other error codes |
| python -B -m mcda_studio.cli validate PROJECT | exit 1 |
| python -B -m mcda_studio.cli open-questions PROJECT --evidence-file DOSSIER | exit 0 |
| Project/dossier byte hashes before vs after CLI commands | unchanged |

Open Questions returns 26,231 questions: 13,733 missing measurements, 7,707
measurements without accepted support, and 4,791 unreviewed claims. Its coverage is
missing cells, unknown requirements, and dossier review/provenance gaps. Ranking,
weight/class sensitivity and method comparison cannot run on this incomplete draft;
no SMAA-2 uncertainty section was supplied. Open Questions running is not evidence
that the screen can rank the cohort. This count is for a different snapshot/version
than the earlier demonstration; 15,202 belongs to v1 at 2025 H2, while v2 at
that date has 13,796. The post-result amendment reconciliation below gives the
full arithmetic; none of these count changes is a claimed completeness repair.

Reproduce with the README's existing engine/scientific environment:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.loader_v21
```

## Precise mapping gaps

The scope below is the requested Project + EvidenceDossier import, with existing
adjacent formats distinguished. Arbitrary prose can retain facts but does not add
validated fields or downstream semantics. `DomainModel` rejects extra fields.

| Panel content | Existing mapping or support | Remaining gap |
| --- | --- | --- |
| Missing observations | Omit Project.performances entries; Open Questions identifies each missing cell | Full validate_project and MAVT preparation require all active measurements. Open cells are valid draft structure but do not yield a valid complete analysis. Missing is never zero or a lowest rung. |
| Twelve as-of snapshots / observations.as_of_date | One project per gate; dossier Source.date records report date | Project/Performance has no typed snapshot/as-of date or panel-time axis. The importer enforces date cutoffs; loading a standalone JSON cannot reconstruct the original as-of rule or observation history. ReferenceCaseV2.snapshot_date is an adjacent format with its own snapshot guard. |
| decisions: cohort_id, decider_id, considered set, advance/watch/pass, capacity_remaining | calibration.choices.Decision has labels, accepted, decided_on and decider; decision_record_service.DecisionRecordV2 preserves an owned decision and analyses | Project/dossier has no bulk decision log or capacity-conditioned cohort. Boolean accepted loses watch vs pass; the choice dataclass has no cohort capacity/remaining-capacity fields. Sealed selected/deferred decision records are not an automatic lossless import of this multi-decider log. Keep the panel decisions/deciders tables and intentions outside the project. |
| Outcome status, anchor, censoring and competing events | No Project/EvidenceDossier outcome section. Existing domain.reference_cases_v2.OutcomeObservation ALREADY supports event, no_event, competing_event, censored, unknown, event_date and observed_through; OutcomeDefinition supplies a window | Censoring is NOT an engine-wide format gap. This two-artifact export omits it. A separate ReferenceCasesV2 mapping could retain statuses/windows, with cases anchored at the panel's first_tracked_date, not silently reanchored to this replay gate. It is capped at 500 cases per sidecar, so 1,500 ventures require splitting. Earlier ratings cannot use later evidence to satisfy its snapshot guard. No such outcome sidecar was produced in this block. |
| events.event_date versus reported_date; ever_reported and lag | Source.date is populated with reported_date; Source.reference retains the synthetic snippet ID | Source has a single date, not a typed event/report-date pair or lag distribution. Full event IDs, delayed disclosure and never-reported events have no operational fields in this project/dossier. Free text can describe a lag but the engine cannot reconstruct the panel's ascertainment process from it. |
| observations.evidence_origin and source_quality; judgement-only cells | Claim.origin identifies a tool proposal, Source.classification is unknown, review remains absent | Bare Performance stores only value. Tool/human origin is not the panel's reported/judgement/missing axis, and classification is not low/medium/high source quality. Judgement-only rows have no public claim. The 2,916 judgement values are not retrospectively called sourced or reviewed. |
| Founders, investors, syndicates, event-to-snippet links and decider identities | Alternatives carry IDs/names; Source.reference and descriptions can cite external IDs | Project/dossier has no native relational founder/investor/event/decider tables or FK checks for those panel joins. Their original CSVs remain authoritative sidecars, with the experiment's existing FK/provenance validation. |
| MNAR/selection process after non-advancement | Public source dates and claims retain what was observed; reference outcomes can distinguish unknown/censored | No automatic capacity-selection or reporting-lag correction follows from loading these artifacts. A later-outcome comparison among observed ventures is selected. Controls and oracle diagnostics belong in the separate synthetic analysis. |

## Exclusions, not schema gaps

Oracle traits, frailty, hidden-closure uniforms, true outcomes and true partner
weights are intentionally not public ratings. Case 2 mandate screening can use the
existing requirements model after an explicit mapping; its omission here does not
mean the schema cannot express requirements. Source descriptions may retain prose,
but inventing reviews or accepting every claim to remove warnings is not allowed.
No engine, schema, shared fixture, test bar, tolerance or seed changed. Resolving
13,733 open cells or explicitly choosing an uncertainty policy requires a new
reviewed task; this run stops at its failed gate.


## Kevin's amended Gate 3 — post-result deviation, 2026-12-06

Kevin explicitly approved changing the defective gate AFTER seeing the result.
The original failure above is retained. The amended gate requires only missing
measurement error codes, exact observation-cell count reconciliation, Open
Questions listing those cells, and a concrete gap list. Verification is recorded
in analysis/gate3-amended.json and GATE-3.md; no errors are removed or imputed.

The original 2022 H1 project cohort is 1,340 ventures (21,440 cells). The full
1,500-venture observation table has 16,293 `missing` cells that day; 2,560 are the
sixteen pre-tracking placeholders for each of 160 ventures not yet in the project.
Thus 16,293 - 2,560 = 13,733 missing cells in the unchanged eligible cohort. Match
each (venture_id, criterion_id), not just the total, to validation and Open Questions.
This eligibility rule predates the result; no complete-case filtering was introduced.

| Version / gate | Eligible ventures | Eligible missing cells | Full-panel missing cells |
| --- | --- | --- | --- |
| v1 / 2025-12-31 | 1500 | 15202 | 15202 |
| v2 / 2025-12-31 | 1500 | 13796 | 13796 |
| v2 / 2022-06-30 | 1340 | 13622 | 16182 |
| v2.1 / 2025-12-31 | 1500 | 13929 | 13929 |
| v2.1 / 2022-06-30 | 1340 | 13733 | 16293 |

My earlier v2.1 note incorrectly called 15,202 a v2 result. The preserved v1
REPORT_V1.md and root analysis/import.json identify it as v1; v2/analysis/import.json
records 13,796. Relative to the quoted 15,202, the full arithmetic is:
15,202 - 1,406 (v1 to v2 at the same 2025 H2 gate) - 174 (v2 at 2022 H1 rather
than 2025 H2, including its smaller eligible cohort) + 111 (v2 to v2.1 at the same
2022 H1 gate) = 13,733. V2.1 changes closure visibility, which changes public
snippets and derived observations. Comparing at the same 2025 H2 gate instead gives
13,796 + 133 = 13,929; moving to 2022 H1 then subtracts 196. Neither decomposition
is a measurement-filling improvement. Source panels and original imports are read-only.


## Panel v2.2 screener layer — 2026-12-08

Added by Claude Code under Kevin's approval V1. Earlier text above is unchanged. Mechanics demo:
any lift it shows measures the generator's own assumptions, not evidence about NZ ventures.

| Panel content | Existing mapping used | Remaining gap |
| --- | --- | --- |
| Screener ratings (`v2.2/ratings/*.csv.gz`, judgement-only, rater `screener-s0`) | One complete `Project` per cohort and noise level; each cell also an `EvidenceDossier` `Claim` with `origin.kind = "tool"`, `tool_id = "synthetic-screener-v2.2"`, no review. 18 projects: 0 structure errors, 0 `validate_project` errors, 0 dossier issues, every claim unreviewed (`v2.2/analysis/loader-check.json`) | `Performance` stores only a value, so the judgement-only flag, rater id and noise setting live in the dossier claim and the panel CSV, not in the project. Nothing in the project stops an unreviewed proposal from being ranked; SMAA-2 ranks it as given. |
| Analyst bias and noise | None in the project | Rater reliability, bias and per-cell noise have no typed field; the uncertainty model is not told the ratings are noisy (no `SmaaModel` measurement uncertainty is supplied), so ranking confidence reflects weight uncertainty only. |
| Cohorts over the work cap (2020: 887/885/910) | Rule-based sub-cohort of 625 (DESIGN_V2_2 section 5) | The project does not record that it is a sub-sample; the label lives in the replay summary and report only. |
| Gates other than the three H1 demo gates | Not generated | v2.2 rates only 2020-06-30, 2022-06-30 and 2025-06-30. |

Missing measurements: none in v2.2 grids by construction; the public-evidence gaps recorded above
are unchanged and not repaired by this layer.


## Panel v2.3 rating intervals and oracle — 2026-12-10

Added by Claude Code under Kevin's decision of 2026-12-09. Earlier text above is unchanged.

| Need | Existing mapping used | Remaining gap |
| --- | --- | --- |
| Rating uncertainty for judgement-only cells | `SmaaModel.cells`: a `CategoricalDistribution` per ordinal cell and a `UniformDistribution` per numeric cell; standard SMAA-2 with `uncertainty = "combined"`. 36 projects of up to 10,000 cells ran with no validation issue or refusal | None in the engine. The interval rule (h = 1.645 sigma, uniform in latent units, analyst bias ignored) is an experiment choice; the product has no typed rater-reliability field to derive it from, so the v2.2 gap on rater bias and noise stands. Numeric cells cannot carry a point mass at a bound, so a cell at the domain edge is truncated and shifted inward. |
| Memory and time with every cell uncertain | Engine unchanged | About 20 s and 1.2 GB per 625-venture run; inputs-to-check keeps every cell's draws in memory, so larger grids would need care. |
| Oracle outcomes | Read from v2.1 truth by `oracle_v23.py` only | Synthetic-only oracle, never a product feature, never evidence about NZ. Not a loader gap: no product path should ever read it. |
