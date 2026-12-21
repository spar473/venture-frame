# Examples

The venture cases are presented in [`cases/`](../cases/README.md). Their project files live here:

| Folder | Case |
| --- | --- |
| [`velocity_100k_winners_analyst_2026`](velocity_100k_winners_analyst_2026/README.md) | 5. Current analyst assessment: all six winners, full criteria, explicit unknowns and three preference profiles |
| [`nz_deeptech_vc`](nz_deeptech_vc/README.md) | 1. Venture screening: four NZ deep-tech startups |
| [`nz_venture_screening`](nz_venture_screening/README.md) | 2. Venture screening: eight NZ startups |
| [`nz_venture_screening_claims_shaken`](nz_venture_screening_claims_shaken/README.md) | 2. The same study, if company claims can also be one level off (built by the folder above; a second reading, not a replacement) |
| [`nz_venture_screening_claims_haircut`](nz_venture_screening_claims_haircut/README.md) | 2. The same study, if every company claim is one level too generous (built by `nz_venture_screening`; a downside reading, not a replacement) |
| [`external_proposals`](external_proposals/README.md) | 4. Model suggestions, reviewed by a person |
| [`velocity_100k_winners`](velocity_100k_winners/README.md) | 5. Venture screening: Velocity $100k Challenge winners (2025–2026) |
| [`velocity_100k_winners_evidence_only`](velocity_100k_winners_evidence_only/README.md) | 5. Velocity winners: all-winners evidence view (derived from the folder above; all six winners on the four criteria every winner has a rating for; not a judgement of the teams) |
| [`velocity_100k_winners_december_2026`](velocity_100k_winners_december_2026/README.md) | 5. Velocity winners: December 2026 snapshot (the award-day project plus later evidence and a Sector conditions group; sector conditions are not a forecast) |
| [`velocity_100k_winners_december_2026_all_winners`](velocity_100k_winners_december_2026_all_winners/README.md) | 5. Velocity winners: December 2026 all-winners view (derived from the folder above; no sector criterion is rated for all six, so it keeps the four award-day criteria; not a judgement of the teams) |

[`vee_bridge`](vee_bridge/README.md) is not a case: it converts a Venture Evidence Explorer cohort
audit into a version 2 reference set (proposed format) and writes it to `$MCDA_DATA`, outside the
repository.

The other folders are small invented or synthetic projects used by the engine's test suite and
the application's starter gallery: supplier selection and qualification, infrastructure
procurement, evidence compilation, calculated measurements, formula models and the classifier
agreement benchmark. They demonstrate that the engine is domain-neutral and are not part of the
venture showcase.
