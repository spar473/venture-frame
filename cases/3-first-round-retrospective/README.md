# Case 3: First-round retrospective

**The question.** How would five New Zealand companies have screened as they stood around their
first funding rounds, using only what was public then, and how does that compare with what
happened next?

**Open:** [the screening report](https://spar473.github.io/venture-frame/cases/3-first-round-retrospective/screening-report.html)
([file](screening-report.html)) · [the full study](../../examples/nz_first_round_retrospective/README.md).

[![The top of the screening report](report-preview.png)](https://spar473.github.io/venture-frame/cases/3-first-round-retrospective/screening-report.html)

> A look-back showcase, **not a validation study**: five hand-picked companies cannot show whether
> a method predicts anything. Not investment advice. The companies were not contacted and are not
> affiliated. Outcomes are dated public facts and say nothing about the people involved.

## How it was built

This case uses the **seed to Series A framework** ([screening frameworks](../../docs/design/screening-frameworks.md)).

- **Same rubrics, same two partner weightings** as case 2, copied word for word.
- **Point-in-time sources.** Each company is anchored on its first round. Sources count only if
  published or captured from 12 months before the anchor to 180 days after it, plus earlier
  captures of the company's own website. One later source, SatNews on 13 March 2023, reports a
  2020 pre-seed round and is used only for Argo Navis's mandate stage at its 20 March 2021
  snapshot. A second, approved on 11 December 2026, is Croptide's patent application: filed six
  days after its round, published in 2024, used only for its defensibility. Neither exception is
  ever a reference-case rating.
- **Re-rated 11 December 2026.** Team completeness now uses the whole-team rubric shared with
  case 2 (does the team cover build, sell and domain?), and new in-window sources (NZ Herald,
  University of Auckland news, the patent filing) changed eight cells. RosterLab's team rating is a
  judgement; the strict reading is one step lower.
- **Outcomes are shown, never used.** No outcome enters the project, the evidence or the ratings.
- **Draft ratings, made with hindsight.** AI coding assistants drafted and checked the ratings
  while knowing each outcome. Every rating is marked *draft; author review pending*, and source
  dates cannot remove hindsight bias.
- **Read one report line with care.** The report says "0 of 80 scored ratings rest on judgement
  alone" because it counts only reviewed claims, and all 95 claims here are unreviewed drafts (the
  report lists them as "Not yet reviewed: 95"). In fact every claim is a judgement against the
  rubric, and 39 cells rest on the absence rule below or a sector judgement.
- **Thin records score low.** Where in-window sources say nothing, a cell gets the rubric's lowest
  "nothing public" label. This biases against companies that later closed, because they tend to
  leave fewer public traces.

## Results beside what happened next

| Company | Technical/IP-led | Commercial/traction-led | What happened next (as of) |
| --- | --- | --- | --- |
| Vertus Energy | 1 (0.3969) | 1 (0.3247) | Larger follow-on round raised (2024-06-27) |
| Croptide | 2 (0.3731) | 2 (0.2976) | Larger follow-on round raised (2023-12-13) |
| RosterLab | 3 (0.3432) | 3 (0.2762) | Larger follow-on round raised (2024-11-27) |
| Argo Navis Aerospace | 4 (0.3073) | 4 (0.2489) | Liquidator appointed (2023-12-05) |
| Helico | 5 (0.1921) | 5 (0.1518) | Liquidator appointed (2025-12-19) |

Every company falls in *Not now*. The classes were set for a fund's current pipeline, and these are
first-round snapshots with thin public records. Neighbours now sit 2.4 to 11.5 points apart under
the Technical/IP-led weighting (before the re-rating, Croptide and Argo Navis were 0.2 points
apart). The order matches what happened next, but the ratings were drafted knowing the outcomes, so
this is not evidence that the screen predicts. The full study links every outcome to its public
source.

## Limits

- Five selected companies, not a representative sample.
- Market segments are broad for three companies; two have only one publisher's estimate.
- Two cells use stated exceptions to the source window: Argo Navis's stage and Croptide's
  defensibility.
