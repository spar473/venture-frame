# Venture Frame

**Decision support for early-stage venture screening.** Venture Frame helps an investment team
decide which companies deserve the next due-diligence slots, with every rating tied to dated
evidence and every call shown with how close it is.

**Website:** <https://spar473.github.io/venture-frame/>, the same story in layers, from one line to the architecture.

[![CI](https://github.com/spar473/venture-frame/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/spar473/venture-frame/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)

![Case 2 screening summary: eight NZ startups, Upstock first in 97% of draws, rank ranges, classes and mandate checks side by side](docs/images/readme/case2-summary.jpg)

[In 30 seconds](#in-30-seconds) · [Case 2 tour](#the-showcase-case-2-eight-nz-startups) ·
[Velocity](#pre-seed-with-unknowns-velocity-winners) · [Case studies](#case-studies) ·
[Methodology](#methodology) · [Architecture](#architecture) ·
[Getting started](#getting-started) · [Scope and limitations](#scope-and-limitations)

## In 30 seconds

A fund sees more startups than it can investigate. Partners usually rank them by feel, and the
reasons are lost. Venture Frame makes the ranking explicit:

1. **Write down what matters**: criteria such as team, product readiness and customer validation,
   each with a written scale ("Unpaid trial", "Paying customers", ...) and each partner's weights.
2. **Rate every company against evidence**: each rating cites a dated source and says whether it
   rests on an independent source, the company's own claim or a judgement call, or is still an
   unreviewed draft.
3. **Read the result honestly**: the screen shows which company leads, how often it would still
   lead if the weights or ratings were a little different, and which calls are too close to make.
4. **Turn gaps into questions**: anything unknown stays unknown and becomes a diligence question.

> Venture Frame screens and prioritises. Decision confidence is the share of draws under the
> stated uncertainty in which a company finishes first, reaches a top rank or falls in a screening
> class. Draws can vary weights, ratings or both. Investment recommendations, the chance of
> investment or success, and forecasts of returns are outside the scope of the screen.

## What makes it different

- **Missing is not zero.** An unrated cell is an open question, never a low score. Where ratings
  are missing, the screen shows the range a company could reach, not a made-up point.
- **Ranges before order.** Every rank comes with a rank range and a share of draws (for example,
  *first in 97% of draws*). Companies that cannot be separated are labelled *too close to separate*.
- **Every rating is sourced.** Claims carry a source, date, review status and source class, so a
  reviewer can see what rests on independent evidence and what rests on judgement.
- **The app never calls a model.** All maths runs in a tested Python engine. AI may draft
  ratings offline; a draft is labelled *Unreviewed draft* until a person accepts, corrects or
  rejects it. The Velocity ratings carry the owner's review of 15 December 2026.

## The showcase: Case 2, eight NZ startups

[Case 2](cases/2-venture-screening/README.md) asks which of eight real New Zealand startups a
hypothetical generalist seed to Series A fund should put into due diligence next. Public
information was read on 4 November 2026 and rated against the sixteen-criterion
**seed to Series A framework**, plus a mandate check (head office, stage, sector). In the app,
choose **Venture screening** on the start page.

**1 · The screening summary.** Upstock leads under both partner weightings and is the only
company in *Prioritise for diligence* (0.662 under the Technical/IP-led weighting). The next six
overlap in rank: Wellumio, Hectre, Wych, Captivate, Scentian and Hnry are labelled *too close to
separate*. Hnry also fails the stage mandate (Series C against a seed/Series A fund) and keeps its
place, with the failure shown beside it rather than netted off.

**2 · Decision confidence.** Under the stated uncertainty, Upstock is first in 97% of draws. The
table shows, for each company, the share of draws in which it is first, in the top three and in
each screening class, each with an interval for the sampling error.

That 97% lets only the judgement ratings move and holds the company's own claims fixed. A second
reading, [`nz_venture_screening_claims_shaken`](examples/nz_venture_screening_claims_shaken/README.md),
also lets the 25 ratings that rest on company-reported or outdated sources move one level. There
Upstock is still first in 79% of draws (86% under Commercial/traction-led) and in *Prioritise for
diligence* in 85% (91%), but its rank range now reaches the middle group, so it no longer stands
apart. The first diligence task is to refresh that evidence.

![Decision confidence for Case 2: share of draws first, top-three and in-class for each company](docs/images/readme/case2-confidence.jpg)

**3 · Why a company scores what it scores.** Clicking a company opens its detail: mandate checks,
the margin to the nearest class boundary and every criterion's contribution, largest first.

![Upstock's company detail with requirements and all scored contributions](docs/images/readme/case2-drawer.jpg)

**4 · Partners disagree, and the screen says so.** Under the Commercial/traction-led weighting,
Hectre rises to second and sits 0.0009 below the *Prioritise* boundary. **Compare partners** shows
both weightings side by side.

**5 · Gaps become questions.** Open Questions lists, per company, the judgements and evidence that
could change the call, such as the weight at which first place or a class would flip, and can be
sorted by decision impact.

![Open Questions for Case 2, the judgements per company that could change its class or first place](docs/images/readme/case2-open-questions.jpg)

**Honest limits of this case:** one person rated every cell, 71 of the 128 scored ratings rest on
judgement alone (the report shows which), and the results were not checked against what later
happened to these companies. The [six-minute walkthrough](docs/vc-demo-walkthrough.md) is the
click path; the [screening report](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html)
is the same screen as one HTML file.

## Pre-seed with unknowns: Velocity winners

[Case 5](cases/5-velocity-100k-winners/README.md) screens all six 2025–2026 Velocity $100k
Challenge winners for a hypothetical generalist pre-seed/seed fund, using the nine-criterion
**pre-seed framework**. At pre-seed most evidence does not exist yet, so this case shows the other
half of the method: **42 owner-reviewed ratings and 12 explicit unknowns**, with scalable economics and
reachable opportunity unknown for every venture.

Instead of forcing a ranking, Results shows each venture's **attainable score range**: the lowest
and highest score it could reach as the unknown ratings vary over their scales.

![Velocity analyst Results: attainable score ranges, covered weight, unknown criteria and the ventures each is certified above](docs/images/readme/current-results.jpg)

| Venture | Generalist range |
| --- | ---: |
| Automated Breast MRI Reporting | 0.4375–0.5875 |
| Deployable Space Optics | 0.4250–0.5750 |
| NextPlay (Pollsport) | 0.4200–0.5700 |
| IVF Decision Support Tool | 0.3500–0.5000 |
| Tango | 0.2200–0.3700 |
| Scentsation | 0.1750–0.3250 |

Two tiers are certified for every possible completion of the unknowns: Breast MRI, Space Optics and
NextPlay sit above Tango and Scentsation, and IVF sits above Scentsation. Inside the top tier no
order is certified, and the screen does not pretend otherwise. Each venture also has a commercial
thesis, main falsifier and a concrete evidence request.

**Honest limits of this case:** the 42 ratings are AI-assisted drafts that the owner reviewed claim
by claim against their sources on 15 December 2026 (40 accepted, 2 corrected; rubric v3 for
solution advantage and buyer). That is the author's review, not an independent one, and the author
has a disclosed link to the programme (see [scope and limitations](#scope-and-limitations)). The full seven-step tour, the
award-day tour and the December 2026 snapshot are in the
[Velocity walkthrough](docs/velocity-walkthrough.md).

## Case studies

| Case | Brief | Report |
| --- | --- | --- |
| **2 · Eight NZ startups (seed to Series A)**, public information as of 4 November 2026. The showcase | [Brief](cases/2-venture-screening/README.md) | [Open](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html) · [memo: Upstock](https://spar473.github.io/venture-frame/cases/memos/case-2/upstock.html) · [all memos](cases/memos/README.md) |
| **5 · Velocity $100k Challenge winners, 2025–2026 (pre-seed)**, current analyst assessment with ranges for unknowns, plus historical snapshots | [Brief and sources](cases/5-velocity-100k-winners/README.md) | [Current report](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/analyst-2026/screening-report.html) · [history](docs/velocity-walkthrough.md) |
| **1 · Four NZ deep-tech startups**, the author's September 2026 DECERNS study reproduced; its numbers anchor the engine's regression tests | [Brief](cases/1-original-deep-tech-study/README.md) | [Open](https://spar473.github.io/venture-frame/cases/1-original-deep-tech-study/screening-report.html) |
| **4 · Model suggestions, reviewed by a person** (invented data) | [Brief](cases/4-model-proposals-reviewed/README.md) | — |

The venture cases use **two screening frameworks**, chosen by stage: a nine-criterion
**pre-seed** set (Case 5) and a sixteen-criterion **seed to Series A** set with a mandate check
(Cases 2 and 3). Both share the same four branches (team, problem and solution, market, traction);
Case 1 keeps the coursework study's eight criteria. [Screening frameworks](docs/design/screening-frameworks.md)
explains why, with a crosswalk between them.

Cases 1–3 and 5 use public information about real ventures. The ventures were not contacted and
are not affiliated with this project. Nothing here is investment advice or a statement about any
company beyond what its cited source says. Award placement records the competition result and
does not establish investment merit.

## What this cannot show yet

- **Whether the screen predicts success.** Case 3 rates five NZ companies as they stood around
  their first rounds (2021–2023), using only sources from that time, and sets the result beside
  what happened next. The order matches the outcomes, but the ratings were drafted, and later
  re-rated, by people who knew those outcomes, and thin public records score low, which favours
  companies that survived. So it is a worked look-back, not evidence. Showing predictive validity
  needs a study whose deals are rated before their outcomes are known, then followed.
  [Case 3 brief](cases/3-first-round-retrospective/README.md) ·
  [report](https://spar473.github.io/venture-frame/cases/3-first-round-retrospective/screening-report.html)
- **Whether reviewers other than the author agree.** Every rating so far was drafted with AI
  assistance and reviewed, where reviewed at all, by the author. Case 3's 95 claims are still
  unreviewed drafts.

## Methodology

*For analysts.* A screen is a criteria tree, a value scale with a written rubric for each
criterion, and each partner's swing weights. The engine applies multi-attribute value theory
(MAVT) with value-based sorting into screening classes, one-way sensitivity and exact crossovers,
SMAA-2 for decision confidence under uncertain weights and ratings, PROMETHEE II and AHP as
cross-checks. Each method is reported on its own terms and no consensus score is formed. Values in
[0, 1] express preference under stated weights; they are not probabilities, forecasts or expected
returns. Shares of draws come with Clopper–Pearson intervals.

[Mathematical specification](docs/mathematics/specification.md) ·
[Method limitations](docs/mathematics/method-limitations.md) ·
[Robustness bands](docs/design/robustness-bands.md) ·
[Structured judgement](docs/design/structured-judgement.md) ·
[Screening summary](docs/design/screening-summary.md) ·
[Feasibility check](docs/design/feasibility-check.md) ·
[Evidence workspace](docs/design/evidence-workspace.md)

## Architecture

*For engineers.* Three parts, with one rule: **Python is the only source of maths.**

```
React + TypeScript UI ──HTTP──► FastAPI (thin) ──► services ──► methods ──► domain
   displays only                                       │                     ▲
                                                       └──► storage ─────────┘
```

- **`mcda_studio` engine** (Python 3.12, Pydantic): domain-neutral. Venture content lives only in
  examples, product configuration and wording, so the same engine also runs the supplier and procurement examples.
  Dependencies point down only; `methods/` never touch files and `storage/` never calculates.
- **FastAPI layer**: immutable edit operations, previews and completed analysis records. Every
  result carries a SHA-256 fingerprint of the exact project evaluated, so any number is traceable.
- **React frontend**: never computes a value, rank, class or group; it renders what the engine
  returns. Looking never changes the project.
- **Store judgements, not results**: projects hold ratings, rubrics and weights. Results are
  recomputed, and every example is generated by its own `build.py`.
- **Testing**: Python unit, property, integration and regression tests (reference fixtures pin the
  Case 1 numbers and the Case 2 golden report byte for byte), Vitest component tests, Playwright
  browser tests with screenshot baselines, a mutation-testing harness with checked anchors, and a
  byte-identity check that engine outputs match across Linux and native Windows.
- **CI** runs all of it on every pull request, on Linux and native Windows (macOS is not tested
  in CI). On 13 December 2026, 2,872 Python tests passed and 21 were skipped
  (native-Windows-only); the [latest CI run](https://github.com/spar473/venture-frame/actions/workflows/ci.yml)
  shows the current state.

[Architecture overview](docs/architecture/overview.md) ·
[Project schema](docs/architecture/project-schema.md) ·
[Testing](docs/development/testing.md)

## Getting started

**Prerequisites:** Python 3.12 and Node.js 20.19 or later (CI uses Node 26), on macOS, Linux or
Windows.

macOS and Linux:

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

Windows (PowerShell):

```powershell
git clone https://github.com/spar473/venture-frame.git
cd venture-frame
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install --require-hashes -r requirements/build-py312.txt -r requirements/dev-py312.txt
.venv\Scripts\python -m pip install --no-deps --no-build-isolation -e '.[dev]'
npm --prefix frontend ci
npm --prefix frontend run build
.venv\Scripts\mcda serve --open
```

The application opens at <http://127.0.0.1:8765>. For the tour, select **Venture screening**
on the start page to open Case 2, then follow the [six-minute walkthrough](docs/vc-demo-walkthrough.md).
For the pre-seed case, choose **Pre-seed screening: Velocity winners** on the start page; it opens
in Analyst view on Results. In **Evidence**, **Open the study's evidence** loads its
[evidence dossier](examples/velocity_100k_winners_analyst_2026/evidence.json) in one click.

The server listens on the local machine only and has no authentication. The
[user guide](docs/user-guide.md) covers every screen.

The same engine is available from the command line (with `.venv/bin`, or `.venv\Scripts` on
Windows, on your `PATH`):

```sh
python cases/5-velocity-100k-winners/build.py --check
python examples/velocity_100k_winners/build.py --check
python examples/velocity_100k_winners_evidence_only/build.py --check
python examples/velocity_100k_winners_december_2026/build.py --check
mcda evaluate examples/nz_venture_screening/project.json             # ranking and contributions
mcda sensitivity examples/nz_venture_screening/project.json --all    # exact crossovers
mcda feasibility examples/nz_venture_screening/project.json          # mandate checks
mcda report screening examples/nz_venture_screening/project.json \
  --evidence examples/nz_venture_screening/evidence.json -o report.html
```

## Scope and limitations

- **AI-assisted inputs.** The current Case 5 has 42 ratings drafted with AI assistance; the owner
  reviewed them claim by claim on 15 December 2026 (not an independent review). Its award-day
  archive has 36 drafts, and Case 3's ratings were also drafted with AI assistance and await human
  review. Model output enters only as a proposal that a person accepts,
  corrects or rejects.
- **Judgement-only ratings.** In Case 2, 71 of 128 scored ratings rest on judgement alone.
- **Public evidence has gaps.** Missing information is not weak performance; open cells stay open.
- **Scores express preferences.** Values, classes and shares of draws depend on the stated rubric,
  weights and uncertainty. They do not estimate investment success or returns.
- **Research prototype.** Built and tested by one author. No external user study has been run, and
  five first-round cases and a winners-only cohort cannot establish predictive validity.
- **Disclosure.** The author was CEO of the 2026 Velocity Student Leadership Committee, which
  presented the 2026 Velocity $100k Challenge with the University of Auckland's Centre for
  Innovation and Entrepreneurship
  ([University of Auckland news, 22 October 2026](https://www.auckland.ac.nz/en/news/2026/10/22/entrepreneurship-velocity-100k-winners-auckland.html)).
  This case uses public sources only and no information from running the programme. The ventures
  were not contacted.
- **Origin.** The project grew out of the author's September 2026 DECERNS study (Case 1). It is not
  affiliated with, endorsed by or derived from DECERNS.

Further limits: [known limitations](docs/development/known-limitations.md).
[ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) credits data sources, open-source dependencies and AI
assistance. Released under the [MIT licence](LICENSE); third-party names and software keep their
own terms. Venture Frame is built on the domain-neutral `mcda_studio` engine (CLI `mcda`).
