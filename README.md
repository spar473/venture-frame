# Venture Frame

[![CI](https://github.com/spar473/venture-frame/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/spar473/venture-frame/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)

**Evidence-backed decision support for early-stage venture screening.** Venture Frame helps
analysts make their criteria, evidence and judgements explicit before discussing which companies
to diligence. It brings together sourced ratings, partner preferences, sensitivity analysis and
shareable screening reports in a local application.

> Venture Frame screens and prioritises. Decision confidence is the share of draws under the
> stated uncertainty in which a company finishes first, reaches a top rank or falls in a screening
> class. Draws can vary weights, ratings or both. Investment recommendations, the chance of
> investment or success, and forecasts of returns are outside the scope of the screen.

[Two ways in](#two-ways-in) · [Product tour](#product-tour) · [Case studies](#case-studies) ·
[Getting started](#getting-started) · [Methodology](#methodology) ·
[Scope and limitations](#scope-and-limitations)

## Two ways in

**Velocity winners (Case 5).** From dated public evidence to diligence questions, with open
ratings kept visible. Six podium teams from the 2025 and 2026 Velocity $100k Challenge are rated
against a venture rubric using only sources dated by each prize announcement.
[Product tour](#product-tour) · [Brief and sources](cases/5-velocity-100k-winners/README.md) ·
[Worked example](examples/velocity_100k_winners/README.md)

**Venture screening (Case 2).** The full engine: ranking, partner profiles, decision confidence,
too-close-to-call groups and the closest change. Eight NZ startups are screened from public
information as of 4 November 2026 for a hypothetical seed/Series A fund.
[Brief](cases/2-venture-screening/README.md) ·
[Screening report](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html) ·
[Six-minute walkthrough](docs/vc-demo-walkthrough.md)

![Screening summary of the venture study: rank and rank range, class and margin, mandate status, largest contributions, closest change and open questions for each company, with the six middle companies marked too close to separate](docs/images/screening-summary.png)

## What the application does

| Workflow | What the analyst can inspect |
| --- | --- |
| **Define the screen** | A criteria hierarchy, written value scales and swing weights that express the fund's preferences. |
| **Check the mandate** | Stage, geography and sector requirements beside the ranking. A score cannot offset a failed requirement. |
| **Review evidence** | Dated source claims, review status and links to individual ratings. Missing, disputed and outdated evidence stays visible. |
| **Compare preferences** | Separate partner profiles, rankings and screening classes. Each profile retains its own result. |
| **Explore uncertainty** | Exact weight crossovers and sampled rank acceptability under stated assumptions. |
| **Plan further diligence** | Open questions about missing measurements and evidence, with links back to the relevant inputs. |
| **Share the reasoning** | A self-contained HTML screening report that can be read without installing the application. |

Capabilities depend on the inputs and method configured for a case. A complete model supports
ranking, class boundaries and sensitivity analysis. The Velocity example deliberately leaves
25 ratings open, so its standard report withholds the overall ranking.

## Product tour

Follow the **Velocity winners: early venture diligence** example from public sources to open
diligence questions. The six teams are IVF Decision Support Tool, Deployable Space Optics,
Pollsport, Scentsation, Tango and Automated Breast MRI Reporting.

1. **Import the case.** After [starting the app](#getting-started), choose **Import file…** on
   Projects and select [project.json](examples/velocity_100k_winners/project.json).
2. **Inspect the criteria.** In Builder view, open **Model**. Ten criteria sit under **Team**,
   **Problem and solution**, **Market** and **Traction**, adapted from Cases 1–3. The
   [worked example](examples/velocity_100k_winners/README.md#how-the-criteria-were-adapted)
   explains their origins.
3. **Load the evidence.** In **Evidence**, choose
   [evidence.json](examples/velocity_100k_winners/evidence.json) under **Evidence dossier or
   review workspace**. The 35 entered ratings have source-linked draft claims awaiting human
   review. The [case brief and source register](cases/5-velocity-100k-winners/README.md)
   records 18 public references and separates award-date evidence from later follow-up.

| Inspect the draft assessments | Inspect the preferences |
| --- | --- |
| ![Velocity Measurements screen with six ventures, explicit rubric levels and empty ratings](docs/images/velocity-measurements.jpg) | ![Velocity Weights screen showing the technical and execution profile and swing-weight controls](docs/images/velocity-weights.jpg) |
| **4 · Measurements.** Review 35 entered assessments out of 60 possible cells. Empty cells remain unknown. Read the [rubric and rationales](examples/velocity_100k_winners/assessment.md) before changing a level. | **5 · Weights.** Inspect **Technical and execution emphasis** and **Commercial and traction emphasis**. These are illustrative profiles for discussing preferences. |
| ![Velocity Open Questions screen asking for market, customer validation and milestone evidence for the IVF team](docs/images/velocity-questions.jpg) | ![Velocity Results screen withholding the ranking because 25 measurements are missing](docs/images/velocity-results.jpg) |
| **6 · Open Questions.** Turn the missing ratings into a diligence agenda. Market size, customer validation and delivery evidence remain open where the snapshot sources do not support a rating. | **7 · Results and report.** The app explains why the ranking is unavailable. Download the screening report to retain the current inputs and gaps, or inspect the [committed HTML report](cases/5-velocity-100k-winners/screening-report.html). |

The companion [draft assessment](examples/velocity_100k_winners/assessment.md) shows **conditional
score bounds** under both profiles. Its Python builder holds the entered ratings fixed and
varies each missing rating across its full rubric range using the existing additive engine.
These are bounds under those assumptions, not confidence intervals or probabilities. They are
currently a generated companion analysis, rather than an interactive app panel.

For a complete ranking, partner comparison and sensitivity walkthrough, use
[Case 2's venture screening example](cases/2-venture-screening/README.md) and its
[six-minute walkthrough](docs/vc-demo-walkthrough.md).

## Case studies

| Case | Purpose | Explore |
| --- | --- | --- |
| **1 · Original deep-tech study** | Reproduce the author's September 2026 DECERNS study of four NZ deep-tech startups. Its numerical results anchor engine regression tests. | [Brief](cases/1-original-deep-tech-study/README.md) · [Report](https://spar473.github.io/venture-frame/cases/1-original-deep-tech-study/screening-report.html) |
| **2 · Venture screening** | Eight NZ startups across six sectors, using public information as of 4 November 2026. Includes mandate checks, two partner profiles, three screening classes and 154 sourced claims. | [Brief](cases/2-venture-screening/README.md) · [Report](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html) |
| **3 · First-round retrospective** | Five NZ companies rated around their first funding rounds, using sources from 12 months before to 180 days after each anchor date and earlier captures of company websites. One later source, SatNews on 13 March 2023, was used only to establish Argo Navis Aerospace's funding stage for its 20 March 2021 snapshot. The showcase presents AI-assisted draft ratings alongside later outcomes. It does not test predictive validity. | [Brief and snapshot rules](cases/3-first-round-retrospective/README.md) · [Report](https://spar473.github.io/venture-frame/cases/3-first-round-retrospective/screening-report.html) |
| **4 · Model suggestions, reviewed by a person** | Invented data demonstrates accepting, correcting or rejecting proposed ratings. Model confidence never becomes a criterion weight. | [Brief](cases/4-model-proposals-reviewed/README.md) |
| **5 · Velocity $100k Challenge winners** | Six podium teams from 2025–2026, 18 public references, award-date snapshots, 35 draft assessments, 25 open ratings and two illustrative preference profiles. | [Brief and sources](cases/5-velocity-100k-winners/README.md) · [Worked example](examples/velocity_100k_winners/README.md) · [Report](cases/5-velocity-100k-winners/screening-report.html) |

Cases 1–3 and 5 use public information about real ventures. The ventures were not contacted and
are not affiliated with this project. Nothing here is investment advice or a statement about any
company beyond what its cited source says. Award placement records the competition result and
does not establish investment merit.

> The author was CEO of the 2026 Velocity Student Leadership Committee, which presented the 2026
> Velocity $100k Challenge with the University of Auckland's Centre for Innovation and
> Entrepreneurship
> [13](https://www.auckland.ac.nz/en/news/2026/10/22/entrepreneurship-velocity-100k-winners-auckland.html).
> This case uses public sources only and no information from running the programme. The ventures
> were not contacted.

## Getting started

**Prerequisites:** Python 3.12 and Node.js 20.19 or later, on macOS, Linux or Windows.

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

The application opens at <http://127.0.0.1:8765>. For the Product Tour, use **Import file…**
and select [the Velocity project](examples/velocity_100k_winners/project.json), then load its
[evidence dossier](examples/velocity_100k_winners/evidence.json) in **Evidence**. For a complete
screen, select **Venture screening** on the start page to open Case 2.

The server listens on the local machine only and has no authentication. The
[user guide](docs/user-guide.md) covers every screen.

The same engine is available from the command line (with `.venv/bin`, or `.venv\Scripts` on
Windows, on your `PATH`). Reproduce the Velocity artifacts and export its current draft:

```sh
python cases/5-velocity-100k-winners/build.py --check
python examples/velocity_100k_winners/build.py --check
mcda report screening examples/velocity_100k_winners/project.json \
  --evidence examples/velocity_100k_winners/evidence.json -o velocity-report.html
```

To exercise ranking and sensitivity with the complete Case 2 model:

```sh
mcda evaluate examples/nz_venture_screening/project.json             # ranking and contributions
mcda sensitivity examples/nz_venture_screening/project.json --all    # exact crossovers
mcda compare-methods examples/nz_venture_screening/project.json      # every method side by side
mcda report screening examples/nz_venture_screening/project.json \
  --evidence examples/nz_venture_screening/evidence.json -o report.html
```

## Methodology

A screen is defined by its criteria (for example team, problem, market and traction), a value
scale for each criterion with a written rubric, and each partner's swing weights. The engine then
applies several established multi-criteria decision analysis methods. Each method is reported on
its own terms; no consensus score is formed.

| Method | Question it answers |
| --- | --- |
| Multi-attribute value theory (MAVT) with swing weighting | How do the companies rank under each partner's stated preferences? |
| Value-based sorting | Which class does each company fall in, and how far is it from the boundary? |
| One-way sensitivity | At exactly what weight does the ranking or a class change? |
| SMAA-2 | How often does each company take each rank when ratings and weights vary within stated ranges? |
| PROMETHEE II | Does the order hold when strong criteria cannot simply compensate for weak ones? |
| AHP | What do pairwise judgements imply, as an alternative way of eliciting priorities? |

Values lie in [0, 1] and express preference under stated weights. They are not probabilities,
forecasts or expected returns. The [mathematical specification](docs/mathematics/specification.md)
gives every formula, and [method limitations](docs/mathematics/method-limitations.md) explains
when each method misleads.

The Velocity data pipeline keeps the [public-source ledger](cases/5-velocity-100k-winners/evidence.json)
and [draft rubric inputs](examples/velocity_100k_winners/rubric.json) inspectable. Deterministic
Python builders enforce snapshot dates and regenerate the project, evidence dossier, assessment
and HTML report. This separates source collection, analyst judgement and derived calculations,
with regression checks for reproducibility and missing data.

The [Venture Evidence Explorer (VEE) bridge](examples/vee_bridge/README.md) converts VEE's entry
cohort into reference cases. Its ratings remain proposed until a person reviews them against
the Venture Frame rubric at the snapshot date; outcome calibration is gated on that reviewed
coverage. Real cohort data stays outside this repository.

## Architecture

```mermaid
flowchart LR
    P["Project file<br/>criteria, ratings, weights"] --> E["Python engine<br/>MAVT, sorting, SMAA-2,<br/>PROMETHEE II, AHP"]
    D["Evidence dossier<br/>sourced claims"] --> E
    E --> A["Local API<br/>FastAPI"] --> U["Web interface<br/>React, display only"]
    E --> C["Command line"]
    E --> R["HTML screening report"]
    M["Model runner<br/>outside the application"] -. proposals .-> H["Analyst review"] --> P
```

- **One source of numbers.** All calculation happens in the Python engine. The interface only
  displays results.
- **Judgements are stored, results are derived.** Viewing a profile or method never changes the
  saved project.
- **Offline by design.** The application never calls a model or an external service. Model output
  enters only as proposals that a person reviews, and the model never sees the analyst's ratings.
- **Domain-neutral engine.** Venture content lives entirely in the example data. This is why
  `examples/` also contains non-venture projects used by the test suite.

## Verification

The [CI workflow](.github/workflows/ci.yml) runs Python and frontend checks on Linux and native
Windows, browser workflows on Linux, slow statistical tests on both platforms, installed-package
smoke checks and cross-platform byte-identity comparisons. The badge above tracks `main`;
individual pull requests have their own checks.

The Velocity regression tests check deterministic regeneration, source-date cutoffs, preservation
of missing ratings and conditional score bounds. Both case builders also provide `--check` to
verify that the committed artifacts match their inputs.

The mathematical methods are checked against independent oracles, including published
PROMETHEE II and AHP examples reproduced in exact fractions. See
[testing](docs/development/testing.md) for commands and verification evidence.

## Scope and limitations

- **Research prototype.** Built and tested by one author. No external user study has been run.
- **Public evidence has gaps.** Coverage differs between ventures. Missing information does not
  establish weak performance, and the Velocity case leaves unsupported cells unrated.
- **Draft judgements need review.** The Velocity ratings and illustrative weights are transparent
  starting points for discussion. They have not been validated by the founders or an investment team.
- **Scores express preferences.** Values in [0, 1], screening classes and sampled rank acceptability
  depend on the stated rubric, weights and uncertainty. They do not estimate investment success
  or returns and do not constitute investment advice.
- **Predictive validity is unestablished.** Five selected first-round cases and a winners-only
  Velocity cohort cannot establish that the model predicts venture outcomes.
- **Model suggestions remain proposals.** Human review is required before accepting suggested
  ratings. The showcase does not establish reliable model accuracy for investment diligence.

Further limits are listed in [known limitations](docs/development/known-limitations.md).

## Documentation

| Topic | Location |
| --- | --- |
| Using the application | [User guide](docs/user-guide.md) |
| Case studies | [cases/](cases/README.md) |
| Mathematics | [Specification](docs/mathematics/specification.md) · [Method limitations](docs/mathematics/method-limitations.md) |
| Architecture and file format | [Overview](docs/architecture/overview.md) · [Project schema](docs/architecture/project-schema.md) |
| HTTP API | [API contract](docs/api/contract.md) · [OpenAPI](docs/api/openapi.json) |
| Feature specifications | [Design notes](docs/design/) |
| Testing | [Testing](docs/development/testing.md) |

Venture Frame is built on the domain-neutral `mcda_studio` engine (CLI `mcda`).

## Origin

Venture Frame grew out of the author's study *Prioritising New Zealand Deep-Tech Startups for
Venture Capital Due Diligence* (September 2026), carried out in DECERNS (case 1). The report is
not distributed here; [its citation and a summary](docs/reference/original-study/) are. The
project is not affiliated with, endorsed by or derived from DECERNS, and contains no DECERNS code,
assets or file formats. [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) credits data sources,
open-source dependencies and AI assistance.

## Feedback

Feedback from investors and analysts is especially welcome: what a screen like this gets wrong in
practice, what is missing, and what you would remove. Please open an issue.

## Licence

Released under the [MIT licence](LICENSE). Third-party names and software keep their own terms.
