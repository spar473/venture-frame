# Case 2: Venture screening

**The question.** Which early-stage New Zealand startups should a hypothetical generalist
seed/Series A fund prioritise for its next due-diligence slots?

**Open:** [the screening report](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html)
([file](screening-report.html)) · [the full study](../../examples/nz_venture_screening/README.md) ·
in the app, **Venture screening** on the start page.

[![The top of the screening report](report-preview.png)](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html)

> Eight real companies, public information read on 4 November 2026, rated by the study author
> against written rubrics. The ratings were drafted with AI assistance. Not investment advice, not a
> valuation and not a prediction of success. The companies were not contacted and are not affiliated.

## The companies

| Company | Sector | Stage |
| --- | --- | --- |
| Captivate Technology | Climate and energy | Seed |
| Wellumio | Health and medtech | Seed |
| Scentian Bio | Agritech and food | Seed |
| Hectre | Agritech and food | Series A |
| Wych | Fintech and B2B software | Seed (judgement) |
| Upstock | Consumer and marketplaces | Seed (judgement) |
| Kea Aerospace | Space and advanced hardware | Series A (judgement) |
| Hnry | Fintech and B2B software | Series B or later |

## The model

This case uses the **seed to Series A framework** ([screening frameworks](../../docs/design/screening-frameworks.md)).

- **Mandate, screened and not scored:** head office in New Zealand, stage at most Series A, and a
  sector on the fund's list. A failure is shown beside the ranking; no score offsets it.
- **Sixteen scored criteria in four groups** (team, problem and solution, market, traction), each
  with a written rubric. Market size and growth are the median of named third-party publishers'
  estimates.
- **Two partners:** a Technical/IP-led and a Commercial/traction-led weighting, shown side by side.
- **Classes fixed before any rating:** Prioritise for diligence (value ≥ 0.60), Monitor (≥ 0.40),
  Not now. On fixed scales where every rubric's middle level maps to 0.5, 0.60 is clearly above
  the middle on the weighted whole and 0.40 is below it (owner judgement, fixed before scoring;
  rationale in [the study design note](../../docs/design/vc-screening-study.md)).
- **Evidence:** 154 sourced claims. Two disputed claims are left open, and 33 sources older than
  12 months are marked outdated.

## What the screen shows

- **Upstock leads under both partners** and is the only company in *Prioritise for diligence*
  (0.6616 under the Technical/IP-led weighting). At the 4 November 2026 snapshot, 12 of Upstock's
  19 evidence claims are marked outdated. The other seven use market estimates dated 31 July 2026
  or undated pages retrieved on 4 November 2026. Refresh the outdated evidence before diligence.
- **The middle of the queue is close.** Neighbours swap places for 0.01–0.04 of the total weight.
- **Partners disagree.** Under the Commercial/traction-led weighting, Hectre rises to second and
  sits less than 0.001 below the *Prioritise* boundary.
- **Hnry fails the mandate** (Series C against a seed/Series A mandate). It keeps its place in
  every ranking, with the failure beside it.
- **Kea Aerospace** is in *Not now*; everyone else is in *Monitor*.
- **71 of the 128 scored ratings rest on judgement alone.** The report shows which ones.
- **The cross-checks agree on the leader.** PROMETHEE II also puts Upstock first. SMAA-2 ranks it
  first in most draws of the stated uncertainty and in every draw across the two partners'
  weights. These are preference values under stated assumptions, not probabilities of success.

## Readings of confidence

Upstock's share of first places depends on what the run lets move. All rows use SMAA-2's
defaults (10,000 draws, seed 0) and come from `mcda evaluate <project> --method smaa2 --profile
<profile> [--uncertainty <run>]`.

| Reading | What varies | Technical/IP-led | Commercial/traction-led |
| --- | --- | ---: | ---: |
| Default (`combined`) | 71 judgement-only ratings by one level; 16 market estimates (size and growth) across publishers; top-level swing ratings within stated intervals spanning both partners' ratings, in place of each partner's own | 97.20% | 97.87% |
| Ratings only (`--uncertainty performance`) | The same 71 ratings and 16 market estimates; each partner's own weights | 93.94% | 97.95% |
| Weights only (`--uncertainty preference`) | Top-level weights only | 100% | 100% |
| Company claims shaken ([`nz_venture_screening_claims_shaken`](../../examples/nz_venture_screening_claims_shaken/README.md), default run) | Also the 25 company-reported or outdated ratings, by one level | 78.61% | 86.15% |

Under the claims-shaken reading Upstock's 80% rank range is 1–2 under Technical/IP-led, which
reaches the middle group, and 1–1 under Commercial/traction-led, where Wych's 1–4 still reaches
rank 1 and keeps Upstock in one group with the middle six. Each shaken claim moves to a neighbouring
level, so 15 of the 25 can move either way, 9 sit at the top of their scale and can only fall (3 of
Upstock's, 2 of Hectre's and 4 of Hnry's), and 1 sits at the bottom and can only rise.
The [claims-haircut reading](../../examples/nz_venture_screening_claims_haircut/README.md)
sets each of those claims one level lower instead (24 move; Wellumio's commercial stage is already
on the lowest level). Upstock still ranks first on each partner's weights. Under Technical/IP-led
its value falls from 0.662 to 0.545 (*Monitor*, with Captivate second at 0.529). Under
Commercial/traction-led it falls from 0.724 to 0.624, still above the 0.60 *Prioritise* boundary
on that partner's own weights. That class is not secure: with the stated uncertainty added,
Upstock is in *Prioritise* in only 36% of the default run's draws. Its shares of draws are:

| Haircut reading | Technical/IP-led | Commercial/traction-led |
| --- | ---: | ---: |
| Upstock first, default run | 40.76% (Wych 43.53%) | 81.01% |
| Upstock first, partner's weights held | 34.82% | 76.02% |
| Upstock in *Prioritise*, default run | 9.95% | 36.02% |
| Upstock in *Prioritise*, partner's weights held | 2.79% | 60.84% |

Reproduce with `mcda evaluate examples/nz_venture_screening_claims_haircut/project.json --method
smaa2 --profile <profile> [--uncertainty performance]`.

A group of *linked rank ranges* is a chain, not pairwise overlap: each range overlaps another
in the group, but two members can have ranges that do not touch. Under Technical/IP-led, Hectre
(2–4) and Captivate (5–7) are in the same group. Read each company's own range.

## Limits

- Public, mostly company-published information; a quiet company scores lower than a loud one with
  the same substance.
- Not checked against what later happened to these companies.
- One person rated every cell. A blind rating kit for a second person exists, but no second rating
  has been made yet.
- The ratings were drafted with AI assistance. `examples/nz_venture_screening/evidence.json`
  records each claim as a tool proposal (`origin.kind` `"tool"`, "Study author, drafting with AI
  assistance offline"; until 21 December 2026 it said `"human"`). Its 152 accepted claims share one
  review, "Study author (illustrative review)", timestamped 2026-11-04 12:00 NZDT, not a claim-by-claim
  review. The evidence tags therefore show them as reviewed; they are the author's own reading, not
  an independent check.

The [six-minute walkthrough](../../docs/vc-demo-walkthrough.md) is a click path through this case
in the app.
