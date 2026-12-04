# Velocity winners worked example

The [case brief](../../cases/5-velocity-100k-winners/README.md) covers the six 2025 and
2026 podium teams. The [draft assessment](assessment.md) shows the rubric, its open cells and
the score bounds under two illustrative profile weights. The
[generated screening report](../../cases/5-velocity-100k-winners/screening-report.html) is the
standard Venture Frame export for the current draft.

## Open it in Venture Frame

1. On **Projects**, use **Import file…** and select [project.json](project.json).
2. In **Evidence**, load [evidence.json](evidence.json) under **Evidence dossier or review workspace**.
   The dossier matches the original project ID and saved measurements.
3. In **Measurements**, inspect the draft levels and open ratings. Use **Open Questions** to see
   what the engine needs for a complete screen.

## How the criteria were adapted

| Group | Velocity criteria | Where they came from |
| --- | --- | --- |
| Team | Founder–problem expertise, team coverage | Case 1's founder expertise and team coverage, with Case 2's focus on the specific problem |
| Problem and solution | Problem significance, solution viability and readiness, differentiation and defensibility | Case 1's significance and viability, with Cases 2–3 distinguishing readiness from differentiation |
| Market | Buyer and route to market, addressable market and growth | Case 1's market size and growth, with the route-to-market criterion in Cases 2–3 focused on the first payer and adoption path |
| Traction | Customer validation, milestone delivery, strategic partnerships | Customer validation from Case 1, with delivery and partnerships from Cases 2–3 |

Each assessed cell has an explicit draft rung in the [rubric input](rubric.json) and a dated
public citation in the dossier. The draft assigns equally spaced values from 0 to 1 to each
criterion's ordered rungs. Both profiles use illustrative swing ratings. The engine report
leaves the overall ranking unavailable while
material cells are open. The assessment companion uses the existing additive engine to show
conditional bounds under the two weight profiles. It holds the draft assessments fixed and
varies the open cells across their full rubric ranges. This gives an analyst a way to discuss
missing evidence before committing to a rank.

[Case 1 criteria](../nz_deeptech_vc/README.md) ·
[Case 2 rubric](../nz_venture_screening/rubrics.json) ·
[Case 3 rubric](../nz_first_round_retrospective/rubrics.json)

## Reproduce the files

With Venture Frame installed, run from the repository root:

```sh
.venv/bin/python examples/velocity_100k_winners/build.py --check
.venv/bin/mcda report screening examples/velocity_100k_winners/project.json \
  --evidence examples/velocity_100k_winners/evidence.json --generated-on 2026-12-03 -o report.html
```

Run the builder without `--check` to regenerate the project, dossier, assessment and report.
