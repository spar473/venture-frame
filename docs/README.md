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
| Read about the original study | [Original study citation and summary](reference/original-study/) |
| Read the whole story: research, decisions and methods | [The story so far](story.md) (a dated snapshot, 10 December 2026) |

## Design notes

Each note gives the exact rules behind one part of the engine or interface. Notes mention dated
verification records kept in the private development repository; those are not included here.

- [AHP: priorities from pairwise judgements](design/ahp.md)
- [Analysis context and request safety](design/analysis-context.md)
- [Blind rater kit and a frozen benchmark protocol](design/blind-rater-kit.md)
- [Calibration: weights that fit recorded outcomes, validated on synthetic data](design/calibration.md)
- [Calculation workspace: authoring and applying reviewed formulas](design/calculation-workspace.md)
- [Classifier agreement benchmark](design/classifier-agreement-benchmark.md)
- [Decision impact for qualitative and ordinal cells](design/decision-impact.md)
- [Decision records](design/decision-records.md)
- [Deterministic derived measurements: foundation](design/derived-measurements.md)
- [Fundamental-factor uncertainty — implementation and mathematical gates](design/derived-uncertainty-verification-plan.md)
- [Disclosed model proxy criterion](design/disclosed-model-proxy-criterion.md)
- [Evidence sidecar foundation](design/evidence-foundation.md)
- [Local evidence review workspace](design/evidence-workspace.md)
- [External proposals](design/external-proposals.md)
- [Feasibility check: mandatory requirements on individual measurements](design/feasibility-check.md)
- [Looking back: five first rounds](design/first-round-study.md)
- [Library backup and restore](design/library-backup-and-restore.md)
- [Live model canvas: first implementation specification](design/live-model-canvas.md)
- [Market research models and starter templates](design/market-research-models.md)
- [Method comparison view: every method's reading of one model, side by side](design/method-comparison.md)
- [Method seam](design/method-seam.md)
- [Name-swap check](design/name-swap-check.md)
- [Open Questions: next implementation slice](design/open-questions-follow-up.md)
- [Portable outputs: the same bytes on every platform](design/portable-outputs.md)
- [Read-only previews](design/previews.md)
- [PROMETHEE II: net outranking flows, with an explanation against MAVT](design/promethee-ii.md)
- [Reference cases](design/reference-cases.md)
- [Reference rating: reviewed ratings for reference cases](design/reference-rating.md)
- [Results, dominance and reproducible exports](design/results-and-exports.md)
- [Sampled weights in SMAA-2: the conviction prior and the samples weight source](design/sampled-weights-in-smaa.md)
- [Scenarios and comparison](design/scenarios.md)
- [Screening report export (share-readiness)](design/screening-report.md)
- [Screening summary: one row per alternative at the top of Results](design/screening-summary.md)
- [One-way weight sensitivity](design/sensitivity.md)
- [Separate-copy provenance](design/separate-copy-provenance.md)
- [Showcase polish: investor exploration without diagnostic noise](design/showcase-polish.md)
- [SMAA-2: sampled acceptability under stated uncertainty](design/smaa-2.md)
- [Typed-proposal runner (external; the application is unchanged)](design/typed-proposal-runner.md)
- [Value-based sorting](design/value-based-sorting.md)
- [Value-function editor](design/value-function-editor.md)
- [Venture screening study: real New Zealand startups from public information](design/vc-screening-study.md)
- [Hierarchical swing weighting and preference profiles](design/weighting-and-profiles.md)
