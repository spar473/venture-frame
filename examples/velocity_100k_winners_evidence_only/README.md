# Velocity winners: all-winners evidence view

A demonstration of the Venture Frame workflow on the Velocity ratings that public award-day
sources support. It ranks all six winners on the four criteria every winner has award-day
evidence for; it is not a judgement of the teams. It leaves out traction and market size, founder
expertise and differentiation, and award placement is not investment merit.

> The author was CEO of the 2026 Velocity Student Leadership Committee. See the
> [disclosure in the case brief](../../cases/5-velocity-100k-winners/README.md#executive-summary).

The [main Velocity project](../velocity_100k_winners/README.md) has 36 of 60 ratings entered, so
the engine withholds its ranking. This view keeps only cells that have an entered rating, with no
invented values. [build.py](build.py) derives everything from the main project; nothing is typed
in by hand. (The folder keeps its earlier name, `velocity_100k_winners_evidence_only`, so links
and the project identifier stay stable.)

## What was kept, and why

The rule was chosen so that all six winners appear, at the cost of leaving out founder expertise
and differentiation:

1. Keep each criterion that every venture has a rating for.
2. Keep every venture that has a rating for each kept criterion (all six do, by construction).

| | Kept | Dropped |
| --- | --- | --- |
| Criteria | Team coverage, problem significance, solution viability and readiness, buyer and route to market | Founder–problem expertise (5 of 6 rated), differentiation and defensibility (5 of 6); addressable market and growth, customer validation, milestone delivery (0 of 6); strategic partnerships (2 of 6). The Traction group goes, and Market keeps only buyer and route to market. |
| Ventures | IVF Decision Support Tool, Deployable Space Optics, Pollsport (later NextPlay; the rename is a follow-up lead), Scentsation, Tango, Automated Breast MRI Reporting | None |

That leaves 24 cells, all entered. Pollsport is in because its two open cells, founder–problem
expertise and differentiation and defensibility, are for criteria this view drops. No public
source dated by its 17 October 2025 snapshot supports either rating, and this view fills no open
cell. Later pages, including NextPlay's own, can't support a snapshot rating.

An earlier version of this view kept more criteria (six) and fewer ventures (five); it listed
Pollsport as "Not ranked yet". The builder still does that for any winner missing a kept rating,
and prints nothing when none is. Today none is missing.

## Weights

Both profiles keep their swing ratings for the kept nodes, and the engine normalises within each
group. Removing groups and criteria moves their share to what remains, so **this is not the
case's full weighting**.

| | Top level | Problem and solution | Team |
| --- | --- | --- | --- |
| Technical and execution emphasis | Team 3/8, Problem and solution 4/8, Market 1/8 | Readiness 3/4, problem significance 1/4 | Team coverage only |
| Commercial and traction emphasis | Team 2/7, Problem and solution 2/7, Market 3/7 | Problem significance 2/3, readiness 1/3 | Team coverage only |

## Results

| Venture | Technical and execution emphasis | Commercial and traction emphasis |
| --- | --- | --- |
| IVF Decision Support Tool | 1st · 0.3125 | 1st · 0.1746 |
| Deployable Space Optics | 1st · 0.3125 | 1st · 0.1746 |
| Pollsport | 3rd · 0.1875 | 3rd · 0.1429 |
| Scentsation | 4th · 0.0000 | 4th · 0.0000 |
| Tango | 4th · 0.0000 | 4th · 0.0000 |
| Automated Breast MRI Reporting | 4th · 0.0000 | 4th · 0.0000 |

**Two groups of exact ties.** IVF Decision Support Tool and Deployable Space Optics have
identical ratings on all four criteria. Scentsation, Tango and Automated Breast MRI Reporting
sit at the lowest rung on all four, so they score 0: a low score on existing ratings, not a
missing value. Award-day evidence is too coarse to separate those teams; this is a finding about
the evidence, not an error. Each venture is at or above the next on every kept criterion, so no
positive weighting changes the order.

## Decision confidence

Ratings are taken as stated, with no measurement ranges. For weights the view uses the engine's
existing **ranking-only** weight uncertainty: every split that keeps the profile's stated order
is equally likely (SMAA-2 defaults: 10,000 draws, seed 0). The engine does not allow ties in a
ranking, and no tie is broken here. So a group's order is recorded only where the profile's
swing ratings are all different:

- **Technical and execution emphasis**: the top level (Problem and solution, Team, Market) and
  Problem and solution (readiness, then problem significance) are strictly ordered. IVF Decision
  Support Tool and Deployable Space Optics are first in 100% of draws (tied in every draw); the
  other four are first in 0%. Pollsport is in the top three in 100% of draws and the other three
  in 0%. Every venture keeps the same rank in all draws (1, 1, 3, 4, 4, 4).
- **Commercial and traction emphasis**: the top-level swing ratings are tied (Team and Problem and
  solution at 2), so the top level has no order to vary. Only Problem and solution is strictly
  ordered (problem significance, then readiness), so its ranking-only proposal varies that split
  alone. The shares are the same as Technical's.

The project stores no weight uncertainty of its own, because one stored model cannot hold both
profiles' orders. In the app's **Judgement** tab, **Compare decision confidence** shows the
stated swing weights (no variation) beside ranking-only for the selected profile. Decision
confidence is a share of weight draws, never a probability of success.

To see decision confidence on **Results**, select Technical and execution emphasis, open
**Judgement** and choose **Use as the weight uncertainty** under the **Ranking only** proposal,
then open **Results**. Its footnote, "uncertainty stated in the project", then refers to that
applied proposal. You can undo it. The
[all-winners evidence report](../../cases/5-velocity-100k-winners/evidence-only-report.html) is
built from the stored project, so its decision-confidence sections show no stated uncertainty;
its "Read this first" notes give the Ranking only shares and say which proposal they use.

There are no screening classes and no mandate, because the Velocity case defines neither.

## Open it in Venture Frame

On **Projects**, use **Examples…** and add **Velocity winners: all-winners evidence view**, or
use **Import file…** with [project.json](project.json).

## Reproduce the files

```
python examples/velocity_100k_winners_evidence_only/build.py          # writes project.json and the report
python examples/velocity_100k_winners_evidence_only/build.py --check  # verifies them
```

The [all-winners evidence report](../../cases/5-velocity-100k-winners/evidence-only-report.html)
is the standard Venture Frame export for this view.
