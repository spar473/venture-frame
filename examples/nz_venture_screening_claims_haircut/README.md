# Case 2, if every company claim is one level too generous

This folder is a third reading of [Case 2](../nz_venture_screening/README.md), not a
replacement. It is built by [`../nz_venture_screening/build.py`](../nz_venture_screening/build.py)
and must not be edited by hand.

## Why it exists

The [claims-shaken reading](../nz_venture_screening_claims_shaken/README.md) lets the 25 ratings
that rest on company-reported or outdated sources move to a neighbouring level (9 of them sit at
the top of their scale and can only fall). If company claims tend to be generous rather than
modest, which this study assumes but has not measured, that reading is not a downside case. This
one is: it lowers each of those ratings by one rubric level and holds it there.

Of the 25, 24 move. Wellumio's commercial stage is already on the lowest level and stays. The 24
are 6 for Hectre, 6 for Upstock, 4 for Wellumio, 4 for Hnry, 2 for Wych and 1 each for Scentian
Bio and Kea Aerospace. Nothing else changes: the companies, judgement ratings, market ranges,
weights, classes, mandate and SMAA-2 model are the pinned study's.

| | Pinned study | This reading |
| --- | --- | --- |
| Upstock's value, Technical/IP-led | 0.662, *Prioritise for diligence* | 0.545, *Monitor* (Captivate second at 0.529) |
| Upstock's value, Commercial/traction-led | 0.724, *Prioritise for diligence* | 0.624, *Prioritise for diligence* (Wych second at 0.554) |
| First in SMAA-2's default run, Technical/IP-led | Upstock 97.2% | Wych 43.5%, Upstock 40.8% |
| First in SMAA-2's default run, Commercial/traction-led | Upstock 97.9% | Upstock 81.0%, Wych 14.3% |
| Upstock first with the partner's weights held (`--uncertainty performance`) | 93.94% / 97.95% | 34.82% / 76.02% |

SMAA-2 figures use 10,000 draws and seed 0. A regression test rebuilds this folder and checks
these figures. Reproduce them with:

```sh
mcda evaluate examples/nz_venture_screening_claims_haircut/project.json --profile technical_ip
mcda evaluate examples/nz_venture_screening_claims_haircut/project.json --method smaa2 --profile technical_ip
```

and the same with `--profile commercial_traction`.

## How to read it

Upstock still ranks first on each partner's own weights. Under Technical/IP-led it falls out of
*Prioritise for diligence*. Once the stated uncertainty is added, it no longer leads clearly:
Wych is first in slightly more draws than Upstock in the default run, and with the partner's
weights held Upstock is first in about a third of draws. The showcase lead therefore depends on
Upstock's company claims being right, which is why refreshing that evidence is the first
diligence task.

There is no evidence file here. The ratings in this reading deliberately depart from what the
sources say, so the Case 2 dossier does not describe them.

Rebuild with `python examples/nz_venture_screening/build.py`.
