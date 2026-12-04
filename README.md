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

![Results screen of the Velocity evidence-only view: IVF Decision Support Tool and Deployable Space Optics share first place at 0.2708, Scentsation and Automated Breast MRI Reporting tie third at 0.1250, each row shows its closest change, and decision confidence under ranking-only weights is 100% first for the leading pair](docs/images/readme/step-08-results.jpg)

[Step by step](#venture-screening-step-by-step) · [Case studies](#case-studies) ·
[Getting started](#getting-started) · [Methodology](#methodology) ·
[Testing](#testing-and-reproducibility) · [Scope and limitations](#scope-and-limitations)

## What it does

- **Criteria and rubrics:** a criteria tree with written rubric rungs and partner swing weights.
- **Sourced evidence:** each rating linked to a dated, cited claim with its review status.
- **Open cells stay open:** missing ratings are never zero, and they become diligence questions.
- **Decision confidence:** shares of draws, too-close-to-call groups and the closest change.
- **Shareable reports:** one self-contained HTML file per screen.
- **Mandate checks and screening classes** also exist (stage, geography and sector rules beside
  the ranking, and classes such as *Prioritise for diligence*); the
  [Case 2 brief](cases/2-venture-screening/README.md) shows them.

## Venture screening, step by step

Every screen below is the Velocity $100k Challenge winners case (Case 5). Two projects are used:
the **main project**, with 36 of 60 ratings entered, and the **evidence-only view**, a second,
clearly labelled project that keeps only the criteria and ventures for which every cell has an
entered rating. The evidence-only view is a demonstration of the workflow on the ratings that
public award-day sources support. It ranks five of the six winners. The sixth, Pollsport (later
NextPlay; the rename is a follow-up lead), is shown as **Not ranked yet**, because no public
source dated by its snapshot supports two of its ratings. The view is not a ranking of the six
winners, it leaves out traction and market size, award placement is not investment merit, and
nothing here judges the teams
([author disclosure](cases/5-velocity-100k-winners/README.md#executive-summary)).

### Step 1 · Projects

![Projects page listing Velocity winners: evidence-only view, complete with 5 alternatives and 6 criteria, and Velocity winners: early venture diligence, with 6 alternatives, 10 criteria and 24 cells to fix](docs/images/readme/step-01-projects.jpg)

<sub>On screen: both Velocity projects, added with **Examples…**.</sub><br>
**What it does:** start a blank screen, open a starter, or import a project file.<br>
**Result:** the main project has all six winners, 10 criteria and 2 weight profiles, with 24 cells
to fix; the evidence-only view has 5 ventures and 6 criteria and is complete. Pollsport is in the
main project only.

### Step 2 · Model

![Model outline of the main Velocity project with Solution viability and readiness selected, showing its four written rungs from Concept described to Deployment evidenced](docs/images/readme/step-02-model.jpg)

<sub>On screen: the main Velocity project.</sub><br>
**What it does:** shows the criteria tree and each criterion's written rubric rungs.<br>
**Result:** 4 groups (Team, Problem and solution, Market, Traction) and 10 criteria, each with 3
or 4 rungs.

### Step 3 · Evidence

![Evidence workspace with the Velocity dossier loaded and Tango's claims open, each unreviewed, including its team coverage claim with the proposed rung, source, date and rationale](docs/images/readme/step-03-evidence.jpg)

<sub>On screen: the main Velocity project, with its evidence dossier loaded and Tango's claims open.</sub><br>
**What it does:** lists each sourced claim, its date and its review status.<br>
**Result:** 37 unreviewed claims citing 5 sources, all dated on or before their cutoffs. Each of
the 36 ratings has a claim, including Tango's team coverage (2026 award article, "One key function
evidenced"). Automated Breast MRI Reporting's founder–problem expertise also cites a 2023 arXiv
study whose authors match team members by name.

### Step 4 · Measurements

![Measurements grid for the six Velocity ventures, with open cells shown empty and highlighted](docs/images/readme/step-04-measurements.jpg)

<sub>On screen: the main Velocity project.</sub><br>
**What it does:** holds the rating grid; an unknown cell stays empty.<br>
**Result:** 36 of 60 ratings entered and 24 left open. Addressable market, customer validation and
milestone delivery have no rating for any venture, and Pollsport has none for founder–problem
expertise or differentiation and defensibility.

### Step 5 · Open questions

![Open Questions for the main Velocity project, starting with IVF Decision Support Tool's missing ratings for addressable market, customer validation and milestone delivery](docs/images/readme/step-05-open-questions.jpg)

<sub>On screen: the main Velocity project.</sub><br>
**What it does:** turns missing ratings and unreviewed evidence into a diligence agenda.<br>
**Result:** 97 questions: 24 blocking (the open ratings, such as IVF Decision Support Tool's
market size and Pollsport's founder–problem expertise) and 73 on evidence quality. The engine
withholds the main project's ranking until every cell is rated.

### Step 6 · Evidence-only view

![Model outline of the Velocity evidence-only view with its project description: Team, Problem and solution and Market groups with six criteria, five alternatives and two weight profiles, and the description naming Pollsport as not ranked yet](docs/images/readme/step-06-evidence-only.jpg)

<sub>On screen: the evidence-only view.</sub><br>
**What it does:** a derived project, built by
[a script](examples/velocity_100k_winners_evidence_only/build.py) from the main project, keeps
each criterion rated for more than half the ventures, then each venture rated on every kept
criterion. Every rating is copied from the main project, and nothing is invented.<br>
**Result:** 6 criteria and 5 ventures, 30 cells (IVF Decision Support Tool, Deployable Space
Optics, Scentsation, Tango, Automated Breast MRI Reporting). Dropped criteria: the whole Traction
group and addressable market. **Not ranked yet:** Pollsport, with no rating for founder–problem
expertise or differentiation and defensibility. The project description and the report name it. A
rating needs a public source dated by its snapshot (17 October 2025), and the search found none
that states either fact, so both cells stay open.

### Step 7 · Weights and judgement

![Judgement tab of the evidence-only view for the Technical and execution emphasis profile: no stated uncertainty now, and under ranking only IVF Decision Support Tool and Deployable Space Optics are first in 100% of draws](docs/images/readme/step-07-judgement.jpg)

<sub>On screen: the evidence-only view, Technical and execution emphasis.</sub><br>
**What it does:** compares decision confidence under the stated swing weights (no variation)
with **ranking only**: every split of the weights that keeps the profile's stated order. The
order is recorded only where the swing ratings are strictly ordered, because the engine allows no
ties in a ranking.<br>
**Result:** both profiles keep their swing ratings for the kept criteria. Removing Traction moves
its share to the remaining groups, so this is not the case's full weighting: Technical becomes
Team 3/8, Problem and solution 4/8, Market 1/8. Under ranking only, IVF Decision Support Tool and
Deployable Space Optics are first in 100% of draws, and Scentsation, Automated Breast MRI
Reporting and Tango in 0%. Every group in the Commercial and traction
emphasis profile has tied swing ratings, so it has no ranking-only proposal.

### Step 8 · Results

![Results of the evidence-only view: IVF Decision Support Tool and Deployable Space Optics share first place at 0.2708, Scentsation and Automated Breast MRI Reporting tie third at 0.1250, each tied pair marked too close to separate, and Tango fifth at 0.0000](docs/images/readme/step-08-results.jpg)

<sub>On screen: the evidence-only view, Technical and execution emphasis.</sub><br>
**What it does:** shows ranks, rank ranges, overall values, largest contributions and the closest
change.<br>
**Result:** two exact ties. IVF Decision Support Tool and Deployable Space Optics (0.2708) share
first place, and Scentsation and Automated Breast MRI Reporting (0.1250) share third. Tango is
fifth at 0.0000: each of its six entered ratings is the lowest rung, so this is a low score on the
ratings that exist, not a missing one. Under Commercial and traction emphasis the values are
0.1667, 0.0714 and 0.0000, with the same ties and order. Each tied pair has identical ratings on
all six criteria. Award-day evidence is too coarse to separate those teams; this is a finding
about the evidence, not an error. Pollsport is not ranked yet and does not appear here.

### Step 9 · Decision confidence and sensitivity

![Decision confidence of the evidence-only view under ranking-only weights: IVF Decision Support Tool and Deployable Space Optics first in 100% of draws, Scentsation, Automated Breast MRI Reporting and Tango in 0%, the first four also in the top three, above the overall-value chart](docs/images/readme/step-09-decision-confidence.jpg)

<sub>On screen: the evidence-only view, Technical and execution emphasis, ranking-only weights
used as the weight uncertainty, 10,000 draws, seed 0.</sub><br>
**What it does:** reports the share of weight draws in which each venture is first or in the top
three. A share of draws, never a probability of success.<br>
**Result:** IVF Decision Support Tool and Deployable Space Optics are first in 100% of draws (tied
in every draw); Scentsation, Automated Breast MRI Reporting and Tango in 0%. Every venture
keeps the same rank in all 10,000 draws (1, 1, 3, 3, 5), so Tango is outside the top three in
every draw and the other four are inside it. The leading pair are at or
above every other venture on every kept criterion, so no positive weighting changes the order.<br>
**To get this screen:** the evidence-only project stores no weight uncertainty. Open it, select the
Technical and execution emphasis profile, and in **Judgement** choose **Use as the weight
uncertainty** under the **Ranking only** proposal; then open **Results**. The footnote "uncertainty
stated in the project" then refers to that applied proposal. The capture script does the same in
a temporary store.

### Step 10 · Report

![Top of the Velocity evidence-only screening report: description, read-this-first notes on what was kept, the Not ranked yet entry for Pollsport with its missing cells, diligence question and evidence to request, and the ranking-only shares](docs/images/readme/step-10-report.jpg)

<sub>On screen: the committed evidence-only report.</sub><br>
**What it does:** exports the current inputs, gaps and results as one self-contained HTML file.<br>
**Result:** the [evidence-only report](cases/5-velocity-100k-winners/evidence-only-report.html)
ranks five winners and lists Pollsport as Not ranked yet, with its two missing cells, the case's
diligence question and the evidence to request. The
[main Case 5 report](cases/5-velocity-100k-winners/screening-report.html) withholds the ranking
under both profiles while 24 ratings are open.

## Case studies

| Case | Brief | Report |
| --- | --- | --- |
| **1 · Venture screening: four NZ deep-tech startups**, the author's September 2026 DECERNS study reproduced; its numbers anchor the engine's regression tests | [Brief](cases/1-original-deep-tech-study/README.md) | [Open](https://spar473.github.io/venture-frame/cases/1-original-deep-tech-study/screening-report.html) |
| **2 · Venture screening: eight NZ startups**, public information as of 4 November 2026 | [Brief](cases/2-venture-screening/README.md) | [Open](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html) |
| **3 · Venture screening: five NZ first rounds**, sources from 12 months before to 180 days after each anchor date; one later source (SatNews, 13 March 2023) used only for Argo Navis Aerospace's stage; AI-assisted draft ratings beside later outcomes; it does not test predictive validity | [Brief](cases/3-first-round-retrospective/README.md) | [Open](https://spar473.github.io/venture-frame/cases/3-first-round-retrospective/screening-report.html) |
| **4 · Model suggestions, reviewed by a person** (invented data) | [Brief](cases/4-model-proposals-reviewed/README.md) | — |
| **5 · Venture screening: Velocity $100k Challenge winners (2025–2026)**, dated public snapshots and diligence questions | [Brief and sources](cases/5-velocity-100k-winners/README.md) | [Open](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/screening-report.html) · [evidence-only view](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/evidence-only-report.html) |

Cases 1–3 and 5 use public information about real ventures. The ventures were not contacted and
are not affiliated with this project (see the author's
[disclosure](#scope-and-limitations)). Nothing here is investment advice or a statement about any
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
**Velocity winners: early venture diligence** and **Velocity winners: evidence-only view**, then
load the main project's [evidence dossier](examples/velocity_100k_winners/evidence.json) in
**Evidence**. For a screen with mandate checks and classes, select **Venture screening** on the
start page to open Case 2.

The server listens on the local machine only and has no authentication. The
[user guide](docs/user-guide.md) covers every screen.

The same engine is available from the command line (with `.venv/bin`, or `.venv\Scripts` on
Windows, on your `PATH`):

```sh
python cases/5-velocity-100k-winners/build.py --check
python examples/velocity_100k_winners/build.py --check
python examples/velocity_100k_winners_evidence_only/build.py --check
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

Measured on 4 December 2026 on this branch (Python 3.12, macOS):

- **Tests:** 2809 passed, 21 skipped (native Windows only) and 10 slow tests deselected in the
  non-slow Python suite (`pytest -m "not slow"`, 7 min 14 s).
- **Byte identity:** 969 of 969 engine outputs byte-identical to `main` at `adf8054`,
  from `scripts/byte_identity.py`.
- **Mutation anchors:** 766 of 766 anchors valid (`scripts/mutation_check.py --check-anchors`).
  The full mutation run is local and is not part of CI.
- **Golden reports:** the Case 2 and supplier-qualification reports are regenerated byte for byte
  in the test suite, and all three Case 5 builders pass `--check`.

CI runs the Python and frontend checks on Linux and native Windows, plus browser workflows, slow
statistical tests and cross-platform byte-identity comparisons. See
[testing](docs/development/testing.md) for every command.

## Scope and limitations

- **AI-assisted inputs.** Case 5's 36 draft ratings and Case 3's ratings were drafted with AI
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
