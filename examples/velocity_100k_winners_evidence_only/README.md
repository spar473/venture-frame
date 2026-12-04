# Velocity winners: evidence-only view

A demonstration of the Venture Frame workflow on the Velocity ratings that public award-day
sources support. It is **not a ranking of the six winners**. It leaves out traction and market
size, award placement is not investment merit, and nothing here judges the teams.

> The author was CEO of the 2026 Velocity Student Leadership Committee. See the
> [disclosure in the case brief](../../cases/5-velocity-100k-winners/README.md#executive-summary).

The [main Velocity project](../velocity_100k_winners/README.md) has 36 of 60 ratings entered, so
the engine withholds its ranking. This view keeps only cells that have an entered rating, with no
invented values. [build.py](build.py) derives everything from the main project; nothing is typed
in by hand.

## What was kept, and why

The rule is complete-case, criteria first:

1. Keep each criterion rated for more than half the ventures.
2. Keep each venture rated on every kept criterion.

| | Kept | Dropped |
| --- | --- | --- |
| Criteria | Founder–problem expertise, team coverage, problem significance, solution viability and readiness, differentiation and defensibility, buyer and route to market | Addressable market and growth, customer validation, milestone delivery (0 of 6 rated); strategic partnerships (2 of 6). The Traction group goes, and Market keeps only buyer and route to market. |
| Ventures | IVF Decision Support Tool, Deployable Space Optics, Scentsation, Tango, Automated Breast MRI Reporting | **Not ranked yet:** Pollsport (later NextPlay; the rename is a follow-up lead), with no rating for founder–problem expertise or for differentiation and defensibility |

That leaves 30 cells, all entered. It is also the largest complete table in the main project.
Keeping all six winners would mean dropping founder–problem expertise and differentiation for
everyone, which leaves 4 criteria and 24 cells.

## Not ranked yet

A winner without a rating on every kept criterion is listed, not ranked. The project description
and the report's "Read this first" notes name it, give the missing cells, the case's diligence
question and the evidence to request. The builder derives all of that from the main project and
the [case ledger](../../cases/5-velocity-100k-winners/evidence.json).

- **Pollsport (later NextPlay; the rename is a follow-up lead).** Missing: founder–problem
  expertise; differentiation and defensibility. Case question: does audience engagement repeat
  across events, and can it support sponsor or broadcaster renewals? A rating needs a public
  source dated on or before its snapshot, 17 October 2025. The 2025 award article names the
  three developers as undergraduate students with their disciplines and describes the product,
  but states neither a link between them and sports or fan engagement nor a difference from
  other products, so both cells stay open. Later pages,
  including NextPlay's own, can't support a snapshot rating.

Tango entered the view when its team coverage got a rating from the 2026 award article (it names
the team's ABI research assistant and doctoral candidate and two further team members, and
describes no commercial or clinical delivery role).

## Weights

Both profiles keep their swing ratings for the kept criteria, and the engine normalises within
each group. Removing Traction moves its share to the remaining groups, so **this is not the
case's full weighting**. At the top level, Technical and execution emphasis becomes Team 3/8,
Problem and solution 4/8, Market 1/8 (it was 3/10, 4/10, 1/10, Traction 2/10). Commercial and
traction emphasis becomes 2/7, 2/7, 3/7 (it was 2/10, 2/10, 3/10, Traction 3/10).

## Results

| Venture | Technical and execution emphasis | Commercial and traction emphasis |
| --- | --- | --- |
| IVF Decision Support Tool | 1st · 0.2708 | 1st · 0.1667 |
| Deployable Space Optics | 1st · 0.2708 | 1st · 0.1667 |
| Scentsation | 3rd · 0.1250 | 3rd · 0.0714 |
| Automated Breast MRI Reporting | 3rd · 0.1250 | 3rd · 0.0714 |
| Tango | 5th · 0.0000 | 5th · 0.0000 |

**Two exact ties.** IVF Decision Support Tool and Deployable Space Optics have identical ratings
on all six criteria, and so do Scentsation and Automated Breast MRI Reporting. This is a finding
about award-day evidence: it is too coarse to separate those teams. It is not an error. The
pairs differ only on team coverage and readiness, where IVF Decision Support Tool and Deployable
Space Optics have the higher rung. They are equal everywhere else, so no positive weighting
changes the order. **Tango scores 0.0000** because each of its six entered ratings is the lowest
rung. That is a low score on the ratings that exist, not a missing value.

## Decision confidence

Ratings are taken as stated, with no measurement ranges. For weights the view uses the engine's
existing **ranking-only** weight uncertainty: every split that keeps the profile's stated order
is equally likely (SMAA-2 defaults: 10,000 draws, seed 0). The engine does not allow ties in a
ranking, and no tie is broken here. So a group's order is recorded only where the profile's
swing ratings are all different:

- **Technical and execution emphasis**: the top level (Problem and solution, Team, Market), Team
  (founder–problem expertise, team coverage) and Problem and solution (readiness,
  differentiation, problem significance) are all strictly ordered. IVF Decision Support Tool and
  Deployable Space Optics are first in 100% of draws (tied in every draw); Scentsation,
  Automated Breast MRI Reporting and Tango are first in 0%. Every venture keeps the same rank in
  all 10,000 draws (1, 1, 3, 3, 5).
- **Commercial and traction emphasis**: every group with two or more criteria has tied swing
  ratings, so there is no order to vary and no ranking-only proposal. Only the stated weights
  apply.

The project stores no weight uncertainty of its own, because one stored model cannot hold both
profiles' orders. In the app's **Judgement** tab, **Compare decision confidence** shows the
stated swing weights (no variation) beside ranking-only for the selected profile. Decision
confidence is a share of weight draws, never a probability of success.

To see decision confidence on **Results**, select Technical and execution emphasis, open
**Judgement** and choose **Use as the weight uncertainty** under the **Ranking only** proposal,
then open **Results**. Its footnote, "uncertainty stated in the project", then refers to that
applied proposal. You can undo it. The
[evidence-only report](../../cases/5-velocity-100k-winners/evidence-only-report.html) is built
from the stored project, so its decision-confidence sections show no stated uncertainty; its
"Read this first" notes give the Ranking only shares and say which proposal they use.

There are no screening classes and no mandate, because the Velocity case defines neither.

## Open it in Venture Frame

On **Projects**, use **Examples…** and add **Velocity winners: evidence-only view**, or use
**Import file…** with [project.json](project.json).

## Reproduce the files

```
python examples/velocity_100k_winners_evidence_only/build.py          # writes project.json and the report
python examples/velocity_100k_winners_evidence_only/build.py --check  # verifies them
```

The [evidence-only report](../../cases/5-velocity-100k-winners/evidence-only-report.html) is the
standard Venture Frame export for this view.
