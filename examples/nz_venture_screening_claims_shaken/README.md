# Case 2, if company claims can be one level off

This folder is a second reading of [Case 2](../nz_venture_screening/README.md), not a
replacement. It is built by [`../nz_venture_screening/build.py`](../nz_venture_screening/build.py)
and must not be edited by hand.

## Why it exists

The pinned study states rating uncertainty only on the ratings that rest on the author's
judgement: each can move one rubric level (half the weight on the rating, a quarter on each
neighbour, or half on the one neighbour at the end of a scale). Its default run also varies the
market estimates and the top-level weights. The
ratings read from a company's own pages, or from sources more than 12 months older than the
as-of date, are held fixed. Upstock has 6 of those, tied with Hectre for the most, so the pinned
headline, *first in 97% of draws*, quietly assumes its company claims hold.

This reading also lets those ratings move, by the same one-level rule. It changes nothing else:
the companies, ratings, weights, classes, mandate and market ranges are identical, and so is the
evidence dossier apart from the project fingerprint it binds to.

| | Pinned study | This reading |
| --- | --- | --- |
| Cells varied in SMAA-2 | 87 (judgement ratings and market ranges) | 112 (plus 25 company-reported or outdated ratings) |
| Upstock first, Technical/IP-led | 97.2% of draws | 78.6% |
| Upstock first, Commercial/traction-led | 97.9% | 86.2% |
| Upstock in *Prioritise for diligence*, Technical/IP-led | 99.5% | 85.0% |
| Upstock in *Prioritise for diligence*, Commercial/traction-led | 99.7% | 91.1% |
| Upstock's rank range | stands alone | grouped with the middle six (1–2 under Technical/IP-led; 1–1 under Commercial/traction-led, linked through Wych's 1–4) |

Shares are from the app's decision-confidence run (10,000 draws, seed 0). A regression test
rebuilds this folder and checks these figures.

## How to read it

Upstock still leads in most draws under both partner weightings, so the showcase reading holds.
It is less settled than 97% suggests, and the reason is evidence age and source, not the weights.
The 25 extra cells are 6 for Hectre, 6 for Upstock, 5 for Wellumio, 4 for Hnry, 2 for Wych and 1
each for Scentian Bio and Kea Aerospace.

Rebuild with `python examples/nz_venture_screening/build.py`.
