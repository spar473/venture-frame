# Documentation

| If you want to… | Read |
| --- | --- |
| See the venture cases | [Case studies](../cases/README.md) |
| Demo case 2 in six minutes | [Venture screening walkthrough](vc-demo-walkthrough.md) |
| Use the application | [User guide](user-guide.md) |
| Understand the mathematics | [Specification](mathematics/specification.md) · [Method limitations](mathematics/method-limitations.md) |
| Understand how it is built | [Architecture overview](architecture/overview.md) · [Project file schema](architecture/project-schema.md) ([JSON Schema](architecture/project_schema.json)) |
| Use the HTTP API | [API contract](api/contract.md) · [OpenAPI document](api/openapi.json) |
| Run the tests | [Testing](development/testing.md) |
| Know the limits | [Known limitations](development/known-limitations.md) |
| See what is core and what is research | [Architecture overview: what is core](architecture/overview.md#what-is-core) |
| Read about the original study | [Original study citation and summary](reference/original-study/) |
| Read the whole story: research, decisions and methods | [The story so far](story.md) (a dated snapshot, 10 December 2026) |
| Continue the work (for a new contributor or coding agent) | [Handover](HANDOVER.md) (where things stand and what is left, 16 December 2026) |

## Design notes

Each note gives the exact rules behind one part of the engine or interface. Notes mention dated
verification records kept in the private development repository; those are not included here.

### The screening path

What a screen uses, from the project file to the report.

- [Hierarchical swing weighting and preference profiles](design/weighting-and-profiles.md)
- [Structured judgement](design/structured-judgement.md)
- [Value-based sorting](design/value-based-sorting.md)
- [Feasibility check: mandatory requirements on individual measurements](design/feasibility-check.md)
- [SMAA-2: sampled acceptability under stated uncertainty](design/smaa-2.md)
- [Sampled weights in SMAA-2: the conviction prior and the samples weight source](design/sampled-weights-in-smaa.md)
- [Robustness bands: which ranks are too close to separate](design/robustness-bands.md)
- [One-way weight sensitivity](design/sensitivity.md)
- [Screening summary: one row per alternative at the top of Results](design/screening-summary.md)
- [Decision impact for qualitative and ordinal cells](design/decision-impact.md)
- [Evidence sidecar foundation](design/evidence-foundation.md)
- [Local evidence review workspace](design/evidence-workspace.md)
- [Screening report export (share-readiness)](design/screening-report.md)
- [Decision records](design/decision-records.md)
- [Two screening frameworks: pre-seed and seed to Series A](design/screening-frameworks.md)
- [Velocity analyst screen: decisions and implementation](design/velocity-analyst-screen.md)

### Cross-check methods

- [Method seam](design/method-seam.md)
- [Method comparison view: every method's reading of one model, side by side](design/method-comparison.md)
- [PROMETHEE II: net outranking flows, with an explanation against MAVT](design/promethee-ii.md)
- [AHP: priorities from pairwise judgements](design/ahp.md)

### Research modules

Built and tested, but not part of a screen: they explore how weights and ratings could be learned
or checked against outcomes.

- [Calibration: weights that fit recorded outcomes, validated on synthetic data](design/calibration.md)
- [Revealed preference: weights that fit a log of accept/decline decisions](design/revealed-preference.md)
- [Trade-off elicitation: weights implied by a person's own choices](design/tradeoff-elicitation.md)
- [Reference cases](design/reference-cases.md)
- [Reference rating: reviewed ratings for reference cases](design/reference-rating.md)
- [Blind rater kit and a frozen benchmark protocol](design/blind-rater-kit.md)
- [Disclosed model proxy criterion](design/disclosed-model-proxy-criterion.md)
- [Deterministic derived measurements: foundation](design/derived-measurements.md)
- [Calculation workspace: authoring and applying reviewed formulas](design/calculation-workspace.md)
- [External proposals](design/external-proposals.md)
- [Typed-proposal runner (external; the application is unchanged)](design/typed-proposal-runner.md)

### Platform and interface

- [Analysis context and request safety](design/analysis-context.md)
- [Read-only previews](design/previews.md)
- [Results, dominance and reproducible exports](design/results-and-exports.md)
- [Portable outputs: the same bytes on every platform](design/portable-outputs.md)
- [Scenarios and comparison](design/scenarios.md)
- [Value-function editor](design/value-function-editor.md)
- [Library backup and restore](design/library-backup-and-restore.md)
- [Separate-copy provenance](design/separate-copy-provenance.md)

### Studies

- [Venture screening study: real New Zealand startups from public information](design/vc-screening-study.md)
- [Looking back: five first rounds](design/first-round-study.md)

### Archive

Implementation plans for work that is finished, kept for the record: [archive](archive/README.md).
