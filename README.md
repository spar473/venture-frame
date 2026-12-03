# Venture Frame

**Decision support for early-stage venture screening.** Venture Frame helps an investment team
decide which companies deserve the next due-diligence slots, with every rating tied to dated
evidence and every call shown with how close it is.

[![CI](https://github.com/spar473/venture-frame/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/spar473/venture-frame/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)

> Venture Frame screens and prioritises. Decision confidence is the share of draws under the
> stated uncertainty in which a company finishes first, reaches a top rank or falls in a screening
> class. Draws can vary weights, ratings or both. Investment recommendations, the chance of
> investment or success, and forecasts of returns are outside the scope of the screen.

![Results screen of the Case 2 venture screen: Upstock is first in 93% of draws, six companies from Wellumio to Hnry are marked too close to separate, and each row shows rank range, overall value, class and margin, mandate status, largest contributions, closest change and open questions](docs/images/readme/hero-screening-summary.jpg)

[Step by step](#venture-screening-step-by-step) · [Case studies](#case-studies) ·
[Getting started](#getting-started) · [Methodology](#methodology) ·
[Testing](#testing-and-reproducibility) · [Scope and limitations](#scope-and-limitations)

## What it does

- **Criteria and rubrics:** a criteria tree with written rubric rungs and partner swing weights.
- **Mandate checks:** stage, geography and sector rules beside the ranking; no score offsets a failure.
- **Sourced evidence:** each rating linked to a dated, cited claim with its review status.
- **Open cells stay open:** missing ratings are never zero, and they become diligence questions.
- **Decision confidence:** shares of draws, too-close-to-call groups and the closest change.
- **Shareable reports:** one self-contained HTML file per screen.

## Venture screening, step by step

The tour uses two examples. **Case 5** (Velocity $100k Challenge winners) shows the evidence
workflow with open ratings; **Case 2** (eight NZ startups) is a complete model, used where a
ranking is needed.

### Step 1 · Projects

![Projects page listing the Velocity winners project with 25 cells to fix and the Case 2 venture screening project marked complete](docs/images/readme/step-01-projects.jpg)

<sub>On screen: both examples, added with **Examples…**.</sub><br>
**What it does:** start a blank screen, open a starter, or import a project file.<br>
**Result:** Case 5 opens with 6 ventures, 10 criteria and 2 weight profiles.

### Step 2 · Model

![Model outline of the Velocity project with Solution viability and readiness selected, showing its four written rungs from Concept described to Deployment evidenced](docs/images/readme/step-02-model.jpg)

<sub>On screen: Case 5.</sub><br>
**What it does:** shows the criteria tree and each criterion's written rubric rungs.<br>
**Result:** 4 groups (Team, Problem and solution, Market, Traction) and 10 criteria.

### Step 3 · Mandate

![Requirements result for Case 2: seven companies pass all three requirements and Hnry fails Stage at most Series A because it is Series B or later](docs/images/readme/step-03-mandate.jpg)

<sub>On screen: Case 2.</sub><br>
**What it does:** tests stage, geography and sector rules on their own measurements.<br>
**Result:** Hnry fails "Stage at most Series A" and keeps its place (7th) beside the ranking.

### Step 4 · Evidence

![Evidence workspace with the Velocity dossier loaded and Scentsation's claims open, each unreviewed, with its proposed rung, source, date and rationale](docs/images/readme/step-04-evidence.jpg)

<sub>On screen: Case 5, with its evidence dossier loaded.</sub><br>
**What it does:** lists each sourced claim, its date and its review status.<br>
**Result:** 35 unreviewed claims citing 4 sources, all dated on or before their cutoffs.

### Step 5 · Measurements

![Measurements grid for the six Velocity ventures, with open cells shown empty and highlighted](docs/images/readme/step-05-measurements.jpg)

<sub>On screen: Case 5.</sub><br>
**What it does:** holds the rating grid; an unknown cell stays empty.<br>
**Result:** 35 of 60 ratings entered and 25 left open.

### Step 6 · Weights and judgement

![Judgement tab for Case 2's Technical/IP-led profile comparing decision confidence under the stated weight intervals and under ranking only](docs/images/readme/step-06-judgement.jpg)

<sub>On screen: Case 2, Technical/IP-led profile, top level ranked from its swing ratings.</sub><br>
**What it does:** records who gave the weights and how sure they are, then compares proposals.<br>
**Result:** Upstock is first in 93% of draws with the stated weights and 40% with only their order.

### Step 7 · Open questions

![Open Questions for the Velocity project, starting with IVF Decision Support Tool's missing ratings for addressable market, customer validation and milestone delivery](docs/images/readme/step-07-open-questions.jpg)

<sub>On screen: Case 5.</sub><br>
**What it does:** turns missing ratings and unreviewed evidence into a diligence agenda.<br>
**Result:** 95 questions, including 25 blocking ones such as IVF Decision Support Tool's market size.

### Step 8 · Results

![Velocity Results screen withholding the ranking because 25 measurements are missing](docs/images/readme/step-08-results.jpg)

<sub>On screen: Case 5. Case 2's complete results are in the image at the top of this page.</sub><br>
**What it does:** shows ranks, classes, margins and too-close groups when the model is complete.<br>
**Result:** Case 5's ranking is withheld while 25 ratings are open. In Case 2, Upstock leads, Hectre
is second under Commercial/traction-led (0.0009 below *Prioritise*) and six companies are too close to separate.

### Step 9 · Decision confidence and sensitivity

![Decision confidence table for Case 2: Upstock first in 93% of draws, in the top three in more than 99% and in Prioritise for diligence in 97%](docs/images/readme/step-09-decision-confidence.jpg)

<sub>On screen: Case 2, Technical/IP-led profile, 10,000 draws.</sub><br>
**What it does:** reports shares of draws by rank and class, and the closest change that moves a company.<br>
**Result:** Upstock: first 0.9302, top three 0.9991, *Prioritise* 0.9744. +0.0615 of total weight on
problem severity would move it to *Monitor*.

### Step 10 · Report

![Top of the Velocity screening report: summary, read-this-first notes and the ranking marked unavailable under both profiles](docs/images/readme/step-10-report.jpg)

<sub>On screen: the committed Case 5 report.</sub><br>
**What it does:** exports the current inputs, gaps and results as one self-contained HTML file.<br>
**Result:** [Case 5 report](cases/5-velocity-100k-winners/screening-report.html) ·
[Case 2 report](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html).

## Case studies

| Case | Brief | Report |
| --- | --- | --- |
| **1 · Venture screening: four NZ deep-tech startups**, the author's September 2026 DECERNS study reproduced; its numbers anchor the engine's regression tests | [Brief](cases/1-original-deep-tech-study/README.md) | [Open](https://spar473.github.io/venture-frame/cases/1-original-deep-tech-study/screening-report.html) |
| **2 · Venture screening: eight NZ startups**, public information as of 4 November 2026 | [Brief](cases/2-venture-screening/README.md) | [Open](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html) |
| **3 · Venture screening: five NZ first rounds**, sources from 12 months before to 180 days after each anchor date; one later source (SatNews, 13 March 2023) used only for Argo Navis Aerospace's stage; AI-assisted draft ratings beside later outcomes; it does not test predictive validity | [Brief](cases/3-first-round-retrospective/README.md) | [Open](https://spar473.github.io/venture-frame/cases/3-first-round-retrospective/screening-report.html) |
| **4 · Model suggestions, reviewed by a person** (invented data) | [Brief](cases/4-model-proposals-reviewed/README.md) | — |
| **5 · Venture screening: Velocity $100k Challenge winners (2025–2026)**, dated public snapshots and diligence questions | [Brief and sources](cases/5-velocity-100k-winners/README.md) | [Open](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/screening-report.html) |

Cases 1–3 and 5 use public information about real ventures. The ventures were not contacted and
are not affiliated with this project. Nothing here is investment advice or a statement about any
company beyond what its cited source says. Award placement records the competition result and
does not establish investment merit.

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

The application opens at <http://127.0.0.1:8765>. For the tour, choose **Examples…** and add
**Velocity winners: early venture diligence**, then load its
[evidence dossier](examples/velocity_100k_winners/evidence.json) in **Evidence**. For a complete
screen, select **Venture screening** on the start page to open Case 2.

The server listens on the local machine only and has no authentication. The
[user guide](docs/user-guide.md) covers every screen.

The same engine is available from the command line (with `.venv/bin`, or `.venv\Scripts` on
Windows, on your `PATH`):

```sh
python cases/5-velocity-100k-winners/build.py --check
python examples/velocity_100k_winners/build.py --check
mcda evaluate examples/nz_venture_screening/project.json             # ranking and contributions
mcda sensitivity examples/nz_venture_screening/project.json --all    # exact crossovers
mcda feasibility examples/nz_venture_screening/project.json          # mandate checks
mcda report screening examples/nz_venture_screening/project.json \
  --evidence examples/nz_venture_screening/evidence.json -o report.html
```

## Methodology

A screen is a criteria tree, a value scale with a written rubric for each criterion, and each
partner's swing weights. The Python engine applies multi-attribute value theory with
value-based sorting, one-way sensitivity, SMAA-2, PROMETHEE II and AHP. Each method is reported
on its own terms and no consensus score is formed. Values in [0, 1] express preference under
stated weights; they are not probabilities, forecasts or expected returns. The interface only
displays what the engine computes, and the application never calls a model.

[Mathematical specification](docs/mathematics/specification.md) ·
[Method limitations](docs/mathematics/method-limitations.md) ·
[Robustness bands](docs/design/robustness-bands.md) ·
[Structured judgement](docs/design/structured-judgement.md) ·
[Screening summary](docs/design/screening-summary.md) ·
[Feasibility check](docs/design/feasibility-check.md) ·
[Evidence workspace](docs/design/evidence-workspace.md) ·
[Architecture](docs/architecture/overview.md)

## Testing and reproducibility

Measured on 4 December 2026 at commit `03cd82f` (Python 3.12, macOS):

- **Tests:** 2798 passed, 21 skipped (native Windows only) and 10 slow tests deselected in the
  non-slow Python suite (`pytest -m "not slow"`, 7 min 41 s).
- **Byte identity:** 969 of 969 engine outputs byte-identical to `main` at `adf8054`,
  from `scripts/byte_identity.py`.
- **Mutation anchors:** 766 of 766 anchors valid (`scripts/mutation_check.py --check-anchors`).
  The full mutation run is local and is not part of CI.
- **Golden reports:** the Case 2 and supplier-qualification reports are regenerated byte for byte
  in the test suite, and both Case 5 builders pass `--check`.

CI runs the Python and frontend checks on Linux and native Windows, plus browser workflows, slow
statistical tests and cross-platform byte-identity comparisons. See
[testing](docs/development/testing.md) for every command.

## Scope and limitations

- **AI-assisted inputs.** Case 5's 35 draft ratings and Case 3's ratings were drafted with AI
  assistance and await human review. Model output enters only as a proposal that a person accepts,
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
  [13](https://www.auckland.ac.nz/en/news/2026/10/22/entrepreneurship-velocity-100k-winners-auckland.html).
  This case uses public sources only and no information from running the programme. The ventures
  were not contacted.
- **Origin.** The project grew out of the author's September 2026 DECERNS study (Case 1). It is not
  affiliated with, endorsed by or derived from DECERNS.

Further limits: [known limitations](docs/development/known-limitations.md).
[ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) credits data sources, open-source dependencies and AI
assistance. Released under the [MIT licence](LICENSE); third-party names and software keep their
own terms. Venture Frame is built on the domain-neutral `mcda_studio` engine (CLI `mcda`).
