# Velocity winners: December 2026 snapshot

For the fuller commercial assessment, read the
[4 December analyst review](../../cases/5-velocity-100k-winners/december-2026/ANALYST-REVIEW.md)
and [model audit](../../cases/5-velocity-100k-winners/december-2026/MODEL-AUDIT.md). They add current
research and explain the numerical snapshot's limitations; the fixed inputs described below are
preserved. In particular, later access to TGA guidance resolves the fetch problem, while the
ventures' intended-use classifications still need diligence.

The six Velocity winners as of **4 December 2026**: the award-day ratings, later venture evidence
dated by the snapshot, and a new **Sector conditions** group. The award-day projects are not
changed; [build.py](build.py) copies the
[award-day project](../velocity_100k_winners/README.md) and adds to the copy.

> **Scope.** Sector conditions describe the market each venture faces as of the snapshot date.
> They are not a forecast of the venture's performance, its chance of success or returns.

> The author was CEO of the 2026 Velocity Student Leadership Committee. See the
> [disclosure in the case brief](../../cases/5-velocity-100k-winners/README.md#executive-summary).

The sources, quotes, quality labels and every figure are in the
[research notes](../../cases/5-velocity-100k-winners/december-2026/RESEARCH.md). The judgements
this builder uses are in [inputs.json](inputs.json), and every sector cell there is either rated
from a dated source or left open with a stated reason.

## Sector conditions

| Criterion | Rung 1 | Rung 2 | Rung 3 |
| --- | --- | --- | --- |
| Segment growth | Under 5% a year | 5–15% a year | Over 15% a year |
| Funding climate | Falling | Flat (within ±15%) | Rising |
| Path-to-market burden | High: premarket medical-device clearance, or space qualification and launch | Moderate: consumer-device, wellness-claim, certification, or prize-promotion or gambling rules | Low: no product clearance |

Segment size is recorded as context in the research notes and is not scored. Where sources put a
sector in different bands, the lower band is used.

| Criterion | IVF Decision Support Tool | Deployable Space Optics | Pollsport (NextPlay) | Scentsation | Tango | Automated Breast MRI Reporting |
| --- | --- | --- | --- | --- | --- | --- |
| Segment growth | 5–15% | 5–15% | 5–15% | open | 5–15% | Over 15% |
| Funding climate | Falling | Rising | Rising | open | open | Falling |
| Path-to-market burden | open | open | Moderate | Moderate | Moderate | open |

### No sector criterion met the evidence bar for all six

The evidence bar for the all-winners view is a dated rating for every winner. None of the three
sector criteria clears it:

- **Segment growth:** Scentsation has no independent second source. PW Consulting (10.25% a year)
  is the only one; Verified Market Reports (9.3%) is not counted, because its independence from
  Verified Market Research isn't established. The other five ventures are rated, four of them
  from two independent market-research pages that agree on the band. Pollsport's rests on the
  lower of two bands (sports technology at 14.9% against fan engagement platforms at 15.08%).
- **Funding climate:** no funding report comparing periods was found for scent marketing
  (Scentsation) or for sleep and snoring devices (Tango).
- **Path-to-market burden:** the regulator pages could not be read for IVF Decision Support Tool
  and Automated Breast MRI Reporting (the TGA's software and clinical decision support pages
  timed out on every attempt) or for Deployable Space Optics (no payload-permit or space
  qualification page loaded). Scentsation's Moderate rung cites Consumer NZ, a secondary source,
  because the EPA's HSNO labelling page returned no text.

Open cells stay open: a missing rating is never zero. Had segment growth entered the all-winners
view, it would have been the only sector criterion there, carrying the whole Sector conditions
weight, and it would have put Automated Breast MRI Reporting first under the Commercial profile
on a single growth band.

## Venture changes since award day

- **Pollsport: solution viability and readiness rises one rung** to "Prototype or component
  demonstrated", from the public NextPlay app listing (undated; observed 3 December 2026). The
  University of Auckland confirms NextPlay is Pollsport (14 October 2026).
- **Pollsport: customer validation stays open.** The KiwiNet finalists page that reports 2025
  live-streamer trials has an Internet Archive capture dated 15 August 2026, but the capture
  could not be opened, so it isn't used.
- **Tango: readiness stays at the lowest rung.** Its 28 October 2026 article reports prototype
  iteration, not a demonstration.

Every other venture rating is the award-day rating.

## Weights

| Profile | Top level | Within Sector conditions |
| --- | --- | --- |
| Technical and execution emphasis | Award-day swings, plus Sector conditions 2 | Path 3, growth 1, funding 1 |
| Commercial and traction emphasis | Award-day swings, plus Sector conditions 3 | Growth 2, funding 2, path 1 |
| Thin-evidence screen (market and team first) | Team 3, Sector conditions 3, Problem and solution 2, Market 2, Traction 1 | Leaf swings copied from Technical |

The Thin-evidence screen is the owner's judgement, not a partner's.

## The all-winners view

The [December 2026 all-winners view](../velocity_100k_winners_december_2026_all_winners/README.md)
applies the [award-day evidence view's](../velocity_100k_winners_evidence_only/README.md) rule
to this snapshot: keep the criteria rated for every venture. No sector criterion qualifies, so it
keeps the same four criteria as award day. The only difference from award day is Pollsport's
readiness, which now ties it with the leaders.

The full December project has 48 of 78 cells rated, so the engine withholds its ranking.

## Open it in Venture Frame

1. On **Projects**, choose **Examples…** and add **Velocity winners: December 2026 snapshot**, or
   use **Import file…** with [project.json](project.json).
2. In **Evidence**, load [evidence.json](evidence.json).

## Reproduce the files

```sh
python examples/velocity_100k_winners_december_2026/build.py          # write
python examples/velocity_100k_winners_december_2026/build.py --check  # verify
```

The builder writes this project and dossier, the all-winners view's project and dossier in
[its own folder](../velocity_100k_winners_december_2026_all_winners/), and the two reports in
[cases/5-velocity-100k-winners/december-2026](../../cases/5-velocity-100k-winners/december-2026/):
the [snapshot report](../../cases/5-velocity-100k-winners/december-2026/screening-report.html)
and the [all-winners report](../../cases/5-velocity-100k-winners/december-2026/all-winners-report.html).
