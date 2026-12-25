# Venture Frame

**Decision support for early-stage venture screening.** Venture Frame helps an investment team
decide which companies deserve the next due-diligence slots, with every rating tied to dated
evidence and every call shown with how close it is.

**Website:** <https://spar473.github.io/venture-frame/>, the same story in layers, from one line to the architecture.

[![CI](https://github.com/spar473/venture-frame/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/spar473/venture-frame/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)

![The shortlist for Case 2: Upstock comes first, the next six are too close to call, and Hnry has a hollow dot because it is past the fund's stage limit](docs/images/readme/read-shortlist.jpg)

[In 30 seconds](#in-30-seconds) · [Case 2](#the-showcase-case-2-eight-nz-startups) ·
[Velocity](#pre-seed-with-unknowns-velocity-winners) · [Case studies](#case-studies) ·
[What this cannot show yet](#what-this-cannot-show-yet) · [Method](#methodology) ·
[Architecture](#architecture) · [Getting started](#getting-started) ·
[Limitations](#scope-and-limitations)

## In 30 seconds

A fund sees more startups than it can investigate, and the ranking usually lives in partners'
heads. Venture Frame makes it explicit:

1. **Write down what matters**: criteria with written rubrics ("Unpaid trial", "Paying
   customers", ...) and each partner's weights.
2. **Rate every company against evidence**: each rating cites a dated source and says whether it
   rests on an independent source, the company's own claim or a judgement, or is still an
   unreviewed draft.
3. **Read the result honestly**: a plain shortlist first, with which company leads, how often it would
   still lead if weights or ratings were a little different, and which are too close to call. The
   workings behind every number are one click away.
4. **Turn gaps into questions**: unknowns stay unknown, never zero, and become diligence questions.

The app never calls a model, and all maths runs in a tested Python engine. It screens and
prioritises. It does not recommend investments, estimate the chance of success or forecast
returns.

## The showcase: Case 2, eight NZ startups

[Case 2](cases/2-venture-screening/README.md) asks which of eight real New Zealand startups a
hypothetical seed to Series A fund should put into due diligence next. It uses public information
read on 4 November 2026, the sixteen-criterion **seed to Series A framework** and a mandate check.

- **Upstock leads under both partner weightings** and is the only company in *Prioritise for
  diligence*. The next six form one group of *linked rank ranges*: each range shares a
  rank with another in the group, though not every pair overlaps (under Technical/IP-led, Hectre's 2–4 does
  not reach Captivate's or Hnry's 5–7). Hnry fails the stage mandate and keeps its place, with the
  failure shown beside it rather than netted off.
- **Readings of confidence.** In SMAA-2's default run Upstock is first in 97% of draws under
  Technical/IP-led (98% under Commercial/traction-led). That run moves three things at once: the
  71 judgement-only ratings by one level, 16 market estimates (size and growth for each company)
  across their publishers' range, and the top-level swing ratings within stated intervals that
  span both partners' ratings, in place of each partner's own. With each partner's weights held
  fixed (`--uncertainty performance`), Upstock is first in 94% of draws under Technical/IP-led
  and 98% under Commercial/traction-led.
- **Company claims shaken.** In
  [`nz_venture_screening_claims_shaken`](examples/nz_venture_screening_claims_shaken/README.md),
  the 25 ratings that rest on company-reported or outdated sources can also move by one level. A
  rating at the end of its scale can move only one way, so 9 of the 25, including 3 of Upstock's,
  can only fall. There Upstock is first in 79% of draws (86% under Commercial/traction-led). Under
  Technical/IP-led its rank range (1–2) reaches the middle group. Under Commercial/traction-led its
  own range stays 1–1, but Wych's 1–4 reaches rank 1, so Upstock still sits in one group with the
  middle six.
- **Company claims one level too generous.** In
  [`nz_venture_screening_claims_haircut`](examples/nz_venture_screening_claims_haircut/README.md)
  each of those ratings is set one level lower (24 move; one is already on the lowest level).
  Upstock still ranks first on each partner's weights, but under Technical/IP-led its value falls
  to 0.545, below the 0.60 *Prioritise* boundary, and in SMAA-2's default run Wych is first in 44%
  of draws to Upstock's 41%. Under Commercial/traction-led Upstock's value (0.624) stays above the
  boundary on that partner's own weights and it is first in 81% of draws, but it is
  in *Prioritise* in only 36% of draws (61% with that partner's weights held fixed). Reproduce the
  values with `mcda evaluate examples/nz_venture_screening_claims_haircut/project.json --profile
  technical_ip`, and the draws by adding `--method smaa2` (and `--uncertainty performance` for
  weights held fixed). Use `--profile commercial_traction` for the other partner.
  The lead rests on Upstock's own claims, so the first diligence task is to refresh that evidence.
- **Partners disagree, and the screen says so.** Under Commercial/traction-led, Hectre rises to
  second and sits 0.0009 below the *Prioritise* boundary. **Compare partners** shows both.
- **Gaps become questions.** Open Questions lists what could change each call, sortable by
  decision impact. The [screening memo](https://spar473.github.io/venture-frame/cases/memos/case-2/upstock.html)
  and a sealed decision record close the loop.

![Decision confidence for Case 2: share of draws first, top-three and in-class for each company](docs/images/readme/case2-confidence.jpg)

A company's page gives the same answer in plain words, and each number on it links to its working:

![Upstock's page: 66 out of 100, first in 97, 79 and 41 of 100 re-runs under three readings of the evidence, what its 16 ratings rest on, and three questions to ask first](docs/images/readme/read-company.jpg)

One person rated every cell, and 71 of the 128 scored ratings rest on judgement alone. The ratings
were drafted with AI assistance, and Case 2's evidence file records each claim as a tool proposal
("Study author, drafting with AI assistance offline"). Its 152 accepted claims share one review
entry, "Study author (illustrative review)", with one timestamp, so the evidence tags show them as
reviewed. Read them as the author's own reading, not an independent check. The
[six-minute walkthrough](docs/vc-demo-walkthrough.md) is the click path, and the
[screening report](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html)
puts the app's results in one self-contained HTML file.

## Pre-seed with unknowns: Velocity winners

[Case 5](cases/5-velocity-100k-winners/README.md) screens the six 2025–2026 Velocity $100k
Challenge winners for a hypothetical pre-seed fund, using the nine-criterion **pre-seed
framework**. Most evidence does not exist yet at pre-seed. So the case has 42 owner-reviewed
ratings and 12 explicit unknowns, and Results shows each venture's **attainable score range**
instead of forcing an order.

![Velocity analyst Results: attainable score ranges, covered weight, unknown criteria and the ventures each is certified above](docs/images/readme/current-results.jpg)

| Venture | Generalist range |
| --- | ---: |
| Automated Breast MRI Reporting | 0.4375–0.5875 |
| Deployable Space Optics | 0.4250–0.5750 |
| NextPlay (Pollsport) | 0.4200–0.5700 |
| IVF Decision Support Tool | 0.3500–0.5000 |
| Tango | 0.2200–0.3700 |
| Scentsation | 0.1750–0.3250 |

Two tiers hold for every completion of the unknowns. Breast MRI, Space Optics and NextPlay sit
above Tango and Scentsation, and IVF sits above Scentsation. Inside the top tier no order is
certified, and the screen does not invent one. The three profiles use *illustrative weights,
owner's reasons*, not partner-elicited preferences. The owner reviewed the 42 ratings claim by
claim on 15 December 2026 (40 accepted, 2 corrected); the file records one review time for all
42. That is the author's own review, not an
independent one, and the author has a [disclosed link](#scope-and-limitations) to the programme.
Tours and history are in the [Velocity walkthrough](docs/velocity-walkthrough.md).

## Case studies

| Case | Brief | Report |
| --- | --- | --- |
| **2 · Eight NZ startups (seed to Series A)**, as of 4 November 2026. The showcase | [Brief](cases/2-venture-screening/README.md) | [Open](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html) · [memos](cases/memos/README.md) |
| **5 · Velocity $100k winners, 2025–2026 (pre-seed)**, ranges for unknowns | [Brief and sources](cases/5-velocity-100k-winners/README.md) | [Open](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/analyst-2026/screening-report.html) · [history](docs/velocity-walkthrough.md) |
| **1 · Four NZ deep-tech startups**, the author's September 2026 DECERNS study reproduced; its numbers anchor the regression tests | [Brief](cases/1-original-deep-tech-study/README.md) | [Open](https://spar473.github.io/venture-frame/cases/1-original-deep-tech-study/screening-report.html) |
| **4 · Model suggestions, reviewed by a person** (invented data) | [Brief](cases/4-model-proposals-reviewed/README.md) | — |

The two venture frameworks share four branches (team, problem and solution, market, traction).
[Screening frameworks](docs/design/screening-frameworks.md) explains the choice, with a crosswalk.
The real ventures were not contacted and are not affiliated with this project. Nothing here is
investment advice or a statement about any company beyond what its cited source says.

## What this cannot show yet

- **Whether the screen predicts success.** No case here rates deals before their outcomes are
  known and then follows them, so nothing here tests predictive validity. A look-back at past
  companies cannot do it either, because whoever rates them already knows what happened. That
  needs a pre-registered study.
- **Whether reviewers other than the author agree.** Every rating so far was drafted with AI
  assistance and reviewed, where reviewed at all, by the author.

## Methodology

Multi-attribute value theory (MAVT) with written rubrics and swing weights, value-based sorting
into screening classes, exact one-way sensitivity, and SMAA-2 for decision confidence under stated
uncertainty, with Clopper–Pearson intervals on every share of draws. PROMETHEE II and AHP run as
cross-checks and are never averaged in. Values in [0, 1] express preference under stated weights,
not probabilities or returns.
[Specification](docs/mathematics/specification.md) ·
[method limitations](docs/mathematics/method-limitations.md) ·
[all design notes](docs/README.md#design-notes)

## Architecture

```
React + TypeScript UI ──HTTP──► FastAPI (thin) ──► services ──► methods ──► domain
   displays only                                       │                     ▲
                                                       └──► storage ─────────┘
```

- **Python is the only source of maths.** The React UI renders what the engine returns and never
  computes a value, rank or class. The engine, `mcda_studio`, is domain-neutral: venture content
  lives in examples and product configuration.
- **Store judgements, not results.** Projects hold ratings, rubrics and weights. Every result
  carries a SHA-256 fingerprint of the exact project evaluated, and every example is rebuilt by
  its own `build.py`.
- **Tested in layers.** Python unit, property, integration and regression tests (Case 1 numbers and
  the Case 2 report are pinned byte for byte), Vitest, Playwright with screenshot baselines,
  mutation anchors, and a byte-identity check across Linux and native Windows. CI runs all of it on
  every pull request ([latest run](https://github.com/spar473/venture-frame/actions/workflows/ci.yml)).
- **Core and research kept apart.** About twenty services make up the screening path. The rest are
  research modules (calibration, trade-off elicitation, reference cases) and `experiments/`, which
  the app never imports. [What is core](docs/architecture/overview.md#what-is-core) draws the line
  and sketches ingestion and multi-user next steps.

## Getting started

Python 3.12 and Node.js (tested on Node 26 in CI; 20.19 or later should work), on Linux or Windows, both tested in CI. macOS is expected to work but is not tested in CI.

```sh
git clone https://github.com/spar473/venture-frame.git
cd venture-frame
python3.12 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements/build-py312.txt -r requirements/dev-py312.txt
.venv/bin/python -m pip install --no-deps --no-build-isolation -e '.[dev]'
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/mcda serve --open
```

On Windows (PowerShell), create the environment with `py -3.12 -m venv .venv` and use
`.venv\Scripts\` in place of `.venv/bin/`.

To run a release wheel without a checkout, install the hash-locked runtime requirements first, then
the wheel with `--no-deps`, so pip resolves nothing newer than the tested versions:

```sh
python3.12 -m venv vf
vf/bin/python -m pip install --require-hashes -r https://raw.githubusercontent.com/spar473/venture-frame/v0.2.0/requirements/runtime-py312.txt
vf/bin/python -m pip install --no-deps https://github.com/spar473/venture-frame/releases/download/v0.2.0/mcda_studio-0.2.0-py3-none-any.whl
vf/bin/python -m pip check
vf/bin/mcda serve --open
```

On Windows, use `py -3.12 -m venv vf` and `vf\Scripts\` in place of `vf/bin/`.

A plain `pip install 'mcda_studio-0.2.0-py3-none-any.whl[api]'` also works, but resolves the newest
matching NumPy, FastAPI and pydantic rather than the tested ones. Use the same tag in both URLs.

The app opens at <http://127.0.0.1:8765>, on the local machine only and without authentication.
Choose **Venture screening** for Case 2 or **Pre-seed screening: Velocity winners** for Case 5.
The [user guide](docs/user-guide.md) covers every screen. The same engine runs from the command
line:

```sh
mcda evaluate examples/nz_venture_screening/project.json            # ranking and contributions
mcda sensitivity examples/nz_venture_screening/project.json --all   # exact crossovers
mcda report screening examples/nz_venture_screening/project.json \
  --evidence examples/nz_venture_screening/evidence.json -o report.html
```

## Scope and limitations

- **AI-assisted, author-reviewed inputs.** Ratings were drafted with AI assistance offline. A draft
  enters only as a proposal and is labelled *Unreviewed draft* until a person accepts, corrects or
  rejects it. Case 2's claims record that origin, but were accepted in one illustrative review
  with a single timestamp, not claim by claim (see
  [Case 2](#the-showcase-case-2-eight-nz-startups)). No independent reviewer has checked any case.
- **Scores express preferences.** Values, classes and shares of draws depend on the stated rubric,
  weights and uncertainty. Public evidence has gaps, and open cells stay open.
- **Research prototype.** Built and tested by one author, with no external user study yet.
- **Disclosure.** The author was CEO of the 2026 Velocity Student Leadership Committee, which
  presented the 2026 Velocity $100k Challenge with the University of Auckland's Centre for
  Innovation and Entrepreneurship
  ([University of Auckland news, 22 October 2026](https://www.auckland.ac.nz/en/news/2026/10/22/entrepreneurship-velocity-100k-winners-auckland.html)).
  Case 5 uses public sources only and no information from running the programme.
- **Origin.** The project grew out of the author's September 2026 DECERNS study (Case 1). It is not
  affiliated with, endorsed by or derived from DECERNS.

Further limits: [known limitations](docs/development/known-limitations.md).
[ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) credits data sources, dependencies and AI assistance.
Released under the [MIT licence](LICENSE); third-party names and software keep their own terms.
