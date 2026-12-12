# Case studies

The cases include three screening reports, a proposal-review workflow, and a point-in-time
study of six Velocity $100k Challenge winners.

**Current Velocity entry:** [the analyst assessment](5-velocity-100k-winners/analyst-2026/screening-report.html)
retains all six ventures and all nine criteria, with full-weight uncertainty and six commercial
briefs. The award-day and first December reports in the table remain historical snapshots.

| # | Case | Brief | Screening report |
| --- | --- | --- | --- |
| — | **Investment memos:** one page per company for case 2 and the Velocity analyst assessment | [All memos](memos/README.md) | [Upstock](https://spar473.github.io/venture-frame/cases/memos/case-2/upstock.html) · [file](memos/case-2/upstock.html) |
| 1 | **Venture screening: four NZ deep-tech startups:** the original deep-tech study, the September 2026 study this project reproduces | [Brief](1-original-deep-tech-study/README.md) | [Open](https://spar473.github.io/venture-frame/cases/1-original-deep-tech-study/screening-report.html) · [file](1-original-deep-tech-study/screening-report.html) |
| 2 | **Venture screening: eight NZ startups:** two partner weightings, a fund mandate | [Brief](2-venture-screening/README.md) | [Open](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html) · [file](2-venture-screening/screening-report.html) |
| 3 | **Venture screening: five NZ first rounds:** a first-round retrospective of five companies, beside what happened next | [Brief](3-first-round-retrospective/README.md) | [Open](https://spar473.github.io/venture-frame/cases/3-first-round-retrospective/screening-report.html) · [file](3-first-round-retrospective/screening-report.html) |
| 4 | **Model suggestions, reviewed by a person:** how a classifier can propose ratings without deciding them (invented data) | [Brief](4-model-proposals-reviewed/README.md) | — |
| 5 | **Venture screening: Velocity $100k Challenge winners (2025–2026):** six Auckland ventures, dated public snapshots and diligence questions | [Brief and sources](5-velocity-100k-winners/README.md) | [Open](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/screening-report.html) · [file](5-velocity-100k-winners/screening-report.html) · all-winners evidence view: [Open](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/evidence-only-report.html) · [file](5-velocity-100k-winners/evidence-only-report.html) · December 2026 all-winners view: [Open](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/december-2026/all-winners-report.html) · [file](5-velocity-100k-winners/december-2026/all-winners-report.html) |

The engine generated the screening reports for cases 1–3 and 5 with `mcda report screening` and the
project and evidence files under [`examples/`](../examples/README.md). The engine generated cases 1
and 3 on 17 November 2026. It regenerated case 2 on 2 December 2026 after the source replacements,
and that report shows decision confidence by profile. It regenerated cases 2 and 3 on 11 December
2026 after the whole-team rubric and the case 3 re-rating. Case 5 applies a venture rubric to the
dated award records and keeps open ratings visible.
To regenerate one, for example case 2:

```sh
.venv/bin/mcda report screening examples/nz_venture_screening/project.json \
  --evidence examples/nz_venture_screening/evidence.json --generated-on 2026-12-11 -o report.html
```
