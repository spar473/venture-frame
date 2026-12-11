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

![Current Velocity analyst screen with all six ventures, full-weight score ranges and explicit unknowns](docs/images/readme/current-results.jpg)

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

The current [Velocity analyst assessment](examples/velocity_100k_winners_analyst_2026/README.md)
screens all six 2025-2026 winners for a hypothetical **generalist pre-seed/seed fund** as of
11 December 2026. It retains all nine criteria, **42 draft judgements and 12 explicit unknowns**,
rated against a rubric set for pre-seed evidence (v2, 11 December), so rungs 1 to 5 all occur.
[Commercial research](cases/5-velocity-100k-winners/december-2026/ANALYST-REVIEW.md) supplies
buyers, alternatives, hypotheses and falsifiers. All ratings remain unreviewed proposals; programme
involvement is disclosed in the case brief.

### 1 · Start with the decision and rubric

Add **Venture screening: Velocity winners (analyst assessment)** from **Projects → Examples…**.
The Model tab keeps four branches: Team, Problem and solution, Market, Traction. Problem severity
is separate from customer commitment; comparative advantage is separate from maturity.

![The current analyst model with its full criteria structure](docs/images/readme/current-model.jpg)

### 2 · Inspect the evidence

Load the example's [evidence dossier](examples/velocity_100k_winners_analyst_2026/evidence.json)
in **Evidence**. Every entered rating has a source, an analyst rationale, a date basis and source
classification. A self-reported trial is visible as such; it is not a paid renewal.

![The current analyst evidence workspace](docs/images/readme/current-evidence.jpg)

### 3 · Make unknowns explicit

**Measurements** labels unresolved cells **Unknown — evidence needed**. Scalable economics and
reachable opportunity remain unknown for every venture. Missing information is neither zero nor
an excuse to delete a criterion. Open Questions carries the gaps into diligence.

![Measurements with explicit unknown labels](docs/images/readme/current-measurements.jpg)

### 4 · State the trade-offs

**Judgement** exposes the default Generalist profile: Team **25%**, Problem and solution **30%**,
Market **25%**, Traction **20%**. Technical (**30/35/15/20**) and Commercial (**20/25/30/25**)
are alternative preference scenarios. These exact swings are illustrative analyst proposals under
the owner's selected mandate; no partner elicitation is claimed.

![The generalist weight profile in Judgement](docs/images/readme/current-weights.jpg)

### 5 · Read ranges before claiming an order

**Results** shows an attainable score range, entered-weight coverage and unknown criteria for all
six. Each range varies only unknown ratings across their qualitative scales, retaining the full
weights and entered ratings. It is not a confidence interval or probability of success.

| Venture | Generalist range | Covered weight |
| --- | ---: | ---: |
| IVF Decision Support Tool | 0.3625–0.5125 | 85% |
| Deployable Space Optics | 0.4375–0.5875 | 85% |
| NextPlay (Pollsport) | 0.3950–0.5450 | 85% |
| Scentsation | 0.1750–0.3250 | 85% |
| Tango | 0.2200–0.3700 | 85% |
| Automated Breast MRI Reporting | 0.4500–0.6000 | 85% |

**Two tiers are certified under Generalist:** Breast MRI, Space Optics and NextPlay are above
Scentsation and Tango for every unknown completion, and IVF is above Scentsation. Inside the top
tier no order is certified. Under Technical, Breast MRI is also above IVF. These relations are
conditional on the entered ratings. Do not rank by interval midpoints.

A second, labelled **judgement reading** fills the two unknown criteria with disclosed analyst
rungs (Generalist: Breast MRI 0.4875, Space Optics 0.4750, NextPlay 0.4325, IVF 0.4000, Tango
0.2575, Scentsation 0.1875). It sits beside the ranges and never replaces them; the closest pair,
Breast MRI and Space Optics, turns on whether Space Optics' baffle has flown.

![All six ventures with score ranges at the generalist weights](docs/images/readme/current-results.jpg)

### 6 · Turn the assessment into a diligence action

Each venture has a commercial thesis, published-evidence summary, main falsifier, proposed action
and evidence request. IVF, Space Optics and NextPlay have focused diligence leads; the other three
have specific validation work. These are analyst actions, not a numerical ranking.

![Commercial assessment and concrete diligence requests](docs/images/readme/current-brief.jpg)

### 7 · Export the same assessment

**Download screening report** retains every profile's ranges and all six briefs. The standalone
[current report](cases/5-velocity-100k-winners/analyst-2026/screening-report.html) also includes
source claims and open questions. It does not require a completed point ranking.

![The current report with full-criteria bounds](docs/images/readme/current-report.jpg)

The earlier award-day tour below is preserved as a historical workflow demonstration. Its reduced
view and zero scores are not the current analyst assessment.

<details>
<summary>Historical award-day tour and reduced comparison</summary>

## Historical award-day walkthrough

Every screen below is the Velocity $100k Challenge winners case (Case 5). Two projects are used:
the **main project**, with 36 of 60 ratings entered, and the **all-winners evidence view**, a
second, clearly labelled project that keeps only the criteria for which every winner has an
entered rating. The view is a demonstration of the workflow on the ratings that public award-day
sources support. It ranks all six winners on the four criteria every winner has award-day
evidence for, including Pollsport (later NextPlay; the rename is a follow-up lead); it is not a
judgement of the teams. The rule was chosen so that all six winners appear, at the cost of
leaving out traction and market size, founder expertise and differentiation. Award placement is
not investment merit, and nothing here judges the teams
([author disclosure](cases/5-velocity-100k-winners/README.md#executive-summary)).

### Step 1 · Projects

![Projects page listing Velocity winners: all-winners evidence view, complete with 6 alternatives and 4 criteria, and Velocity winners: early venture diligence, with 6 alternatives, 10 criteria and 24 cells to fix](docs/images/readme/step-01-projects.jpg)

<sub>On screen: both Velocity projects, added with **Examples…**.</sub><br>
**What it does:** start a blank screen, open a starter, or import a project file.<br>
**Result:** the main project has all six winners, 10 criteria and 2 weight profiles, with 24 cells
to fix; the all-winners evidence view has all six winners and 4 criteria and is complete.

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

### Step 6 · All-winners evidence view

![Model outline of the Velocity all-winners evidence view with its project description: Team, Problem and solution and Market groups with four criteria, six alternatives and two weight profiles, and the description saying all six winners are ranked](docs/images/readme/step-06-evidence-only.jpg)

<sub>On screen: the all-winners evidence view.</sub><br>
**What it does:** a derived project, built by
[a script](examples/velocity_100k_winners_evidence_only/build.py) from the main project, keeps
each criterion that every venture has a rating for, and all six ventures. Every rating is copied
from the main project, and nothing is invented. The script computes the kept criteria; none are
listed by hand.<br>
**Result:** 4 criteria (team coverage, problem significance, solution viability and readiness,
buyer and route to market), 6 ventures, 24 cells. Dropped for everyone: founder–problem
expertise, differentiation and defensibility, addressable market and growth, and the whole
Traction group. The rule was chosen so that all six winners appear, at the cost of leaving out
founder expertise and differentiation. Pollsport appears because its two open cells (founder–problem
expertise, differentiation and defensibility) are for criteria the view drops; this view fills no
open cell. If a winner were missing a kept rating, the report would list it as **Not ranked yet**,
with the missing cells, the case's diligence question and the evidence to request. Today that list is empty and nothing is printed.

### Step 7 · Weights and judgement

![Judgement tab of the all-winners evidence view for the Technical and execution emphasis profile: no stated uncertainty now, and under ranking only IVF Decision Support Tool and Deployable Space Optics are first in 100% of draws and the other four in 0%](docs/images/readme/step-07-judgement.jpg)

<sub>On screen: the all-winners evidence view, Technical and execution emphasis.</sub><br>
**What it does:** compares decision confidence under the stated swing weights (no variation)
with **ranking only**: every split of the weights that keeps the profile's stated order. The
order is recorded only where the swing ratings are strictly ordered, because the engine allows no
ties in a ranking.<br>
**Result:** both profiles keep their swing ratings for the kept nodes. Removing groups and
criteria moves their share to what remains, so this is not the case's full weighting. Technical:
Team 3/8, Problem and solution 4/8, Market 1/8 at the top level; inside Problem and solution,
solution viability and readiness 3/4 and problem significance 1/4. Team now holds team coverage
only. Under ranking only, IVF Decision Support Tool and Deployable Space Optics are first in
100% of draws and the other four in 0%. Commercial and traction emphasis: Team 2/7, Problem and
solution 2/7, Market 3/7, with problem significance 2/3 and readiness 1/3. Its top-level swing
ratings are tied, so the top level has no order to vary; only the Problem and solution split is
strictly ordered, so its ranking-only proposal varies that split alone. No tie is broken.

### Step 8 · Results

![Results of the all-winners evidence view: IVF Decision Support Tool and Deployable Space Optics share first place at 0.3125, Pollsport is third at 0.1875, and Scentsation, Tango and Automated Breast MRI Reporting share fourth at 0.0000, all six rows shown](docs/images/readme/step-08-results.jpg)

<sub>On screen: the all-winners evidence view, Technical and execution emphasis.</sub><br>
**What it does:** shows ranks, rank ranges, overall values, largest contributions and the closest
change.<br>
**Result:** IVF Decision Support Tool and Deployable Space Optics (0.3125) share first place,
Pollsport (0.1875) is third, and Scentsation, Tango and Automated Breast MRI Reporting share
fourth at 0.0000. Under Commercial and traction emphasis the values are 0.1746, 0.1429 and
0.0000, with the same ties and order. The leading pair have identical ratings on all four
criteria. The bottom three sit at the lowest rung on all four kept criteria, so they score 0:
a low score on existing ratings, not a missing value. Award-day evidence is too coarse to
separate those teams; this is a finding about the evidence, not an error.

### Step 9 · Decision confidence and sensitivity

![Decision confidence of the all-winners evidence view under ranking-only weights: IVF Decision Support Tool and Deployable Space Optics first in 100% of draws, Pollsport in the top three in 100%, and the other three in 0%, above the overall-value chart](docs/images/readme/step-09-decision-confidence.jpg)

<sub>On screen: the all-winners evidence view, Technical and execution emphasis, ranking-only
weights used as the weight uncertainty, 10,000 draws, seed 0.</sub><br>
**What it does:** reports the share of weight draws in which each venture is first or in the top
three. A share of draws, never a probability of success.<br>
**Result:** IVF Decision Support Tool and Deployable Space Optics are first in 100% of draws (tied
in every draw); Pollsport, Scentsation, Tango and Automated Breast MRI Reporting in 0%. Pollsport
is in the top three in 100% of draws and the other three in 0%. Every venture keeps the same rank
in all 10,000 draws (1, 1, 3, 4, 4, 4), because each venture is at or above the next on every
kept criterion, so no positive weighting changes the order. The Commercial profile gives the same
shares, varying only its Problem and solution split.<br>
**To get this screen:** the view stores no weight uncertainty. Open it, select the Technical and
execution emphasis profile, and in **Judgement** choose **Use as the weight uncertainty** under
the **Ranking only** proposal; then open **Results**. The footnote "uncertainty stated in the
project" then refers to that applied proposal. The capture script does the same in a temporary
store.

### Step 10 · Report

![Top of the Velocity all-winners evidence screening report: description, read-this-first notes on what was kept, the three winners that score 0 and the ranking-only shares](docs/images/readme/step-10-report.jpg)

<sub>On screen: the committed all-winners evidence report.</sub><br>
**What it does:** exports the current inputs, gaps and results as one self-contained HTML file.<br>
**Result:** the [all-winners evidence report](cases/5-velocity-100k-winners/evidence-only-report.html)
ranks all six winners and says why the three at the bottom score 0. The
[main Case 5 report](cases/5-velocity-100k-winners/screening-report.html) withholds the ranking
under both profiles while 24 ratings are open.


</details>

## Award day vs December 2026

The [current analyst review](cases/5-velocity-100k-winners/december-2026/ANALYST-REVIEW.md)
adds six commercial assessments: buyers, alternatives, opportunity hypotheses, risks and the
evidence that would change a diligence decision. Its [model audit](cases/5-velocity-100k-winners/december-2026/MODEL-AUDIT.md)
shows why the reduced view below is insufficient for that decision: it keeps 4 of 13 criteria
and redistributes their weights. These briefs use new research observed on 4 December; the
numerical snapshots and screenshots below remain the earlier frozen build.

![Screening summary of the Velocity December 2026 all-winners report: under Technical, IVF Decision Support Tool, Deployable Space Optics and Pollsport tie first at 0.3125, and Scentsation, Tango and Automated Breast MRI Reporting score 0](docs/images/readme/december-2026-all-winners.jpg)

**Award day** (all-winners evidence view, Technical): IVF Decision Support Tool and Deployable Space Optics tie first at 0.3125, Pollsport is third at 0.1875, and the other three score 0.<br>
**December 2026** (all-winners view, Technical): Pollsport joins the tie at 0.3125 after its readiness rises one rung; no sector criterion enters, so nothing else moves.

The [December 2026 snapshot](examples/velocity_100k_winners_december_2026/README.md) tries three
Sector conditions criteria: segment growth, funding climate and path-to-market burden. **These
are conditions in each venture's market as of 4 December 2026, not a forecast of its performance,
its chance of success or returns.** Segment size is recorded as context and not scored.

**None met the evidence bar for all six winners**, so the
[December all-winners view](examples/velocity_100k_winners_december_2026_all_winners/README.md)
keeps the award-day criteria:

- **Segment growth:** there's no independent second source for Scentsation's growth.
- **Funding climate:** no period-on-period funding reports were found for scent marketing or
  sleep devices.
- **Path-to-market burden:** in that build, the regulator pages were unreadable for IVF Decision Support Tool,
  Deployable Space Optics and Automated Breast MRI Reporting.

The later analyst review reads the TGA guidance and distinguishes available regulatory rules
from unresolved product classification. It also reads NextPlay's live KiwiNet profile; this does
not establish what the earlier archive capture contained.

Had segment growth entered, it would have been the only sector criterion in the view, carrying the
whole Sector conditions weight, and it would have put Automated Breast MRI Reporting first under
the Commercial profile on a single growth band. All the sector ratings stay in the full December
project. Sources and quotes are in the
[research notes](cases/5-velocity-100k-winners/december-2026/RESEARCH.md); the reports are the
[December snapshot report](cases/5-velocity-100k-winners/december-2026/screening-report.html) and
the [December all-winners report](cases/5-velocity-100k-winners/december-2026/all-winners-report.html).

## Case studies

| Case | Brief | Report |
| --- | --- | --- |
| **1 · Venture screening: four NZ deep-tech startups**, the author's September 2026 DECERNS study reproduced; its numbers anchor the engine's regression tests | [Brief](cases/1-original-deep-tech-study/README.md) | [Open](https://spar473.github.io/venture-frame/cases/1-original-deep-tech-study/screening-report.html) |
| **2 · Venture screening: eight NZ startups**, public information as of 4 November 2026 | [Brief](cases/2-venture-screening/README.md) | [Open](https://spar473.github.io/venture-frame/cases/2-venture-screening/screening-report.html) |
| **3 · Venture screening: five NZ first rounds**, sources from 12 months before to 180 days after each anchor date; two later sources used for one cell each (SatNews, 13 March 2023, for Argo Navis Aerospace's stage; Croptide's patent application, published 2024, filed six days after its round); AI-assisted draft ratings beside later outcomes; it does not test predictive validity | [Brief](cases/3-first-round-retrospective/README.md) | [Open](https://spar473.github.io/venture-frame/cases/3-first-round-retrospective/screening-report.html) |
| **4 · Model suggestions, reviewed by a person** (invented data) | [Brief](cases/4-model-proposals-reviewed/README.md) | — |
| **5 · Venture screening: Velocity $100k Challenge winners (2025–2026)**, current analyst assessment with full-weight uncertainty, plus historical snapshots | [Brief and sources](cases/5-velocity-100k-winners/README.md) | [Current analyst report](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/analyst-2026/screening-report.html) · [award-day archive](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/screening-report.html) · [all-winners evidence view](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/evidence-only-report.html) · [December 2026 all-winners view](https://spar473.github.io/venture-frame/cases/5-velocity-100k-winners/december-2026/all-winners-report.html) |

The venture cases use **two screening frameworks**, chosen by stage: a nine-criterion
**pre-seed** set (Case 5) and a sixteen-criterion **seed to Series A** set with a mandate check
(Cases 2 and 3). Both share the same four branches; Case 1 keeps the coursework study's eight
criteria. [Screening frameworks](docs/design/screening-frameworks.md) explains why, with a
crosswalk between them.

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
**Venture screening: Velocity winners (analyst assessment)**, then
load its [evidence dossier](examples/velocity_100k_winners_analyst_2026/evidence.json) in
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
python examples/velocity_100k_winners_december_2026/build.py --check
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

The following recorded baseline predates the analyst-screen update (4 December 2026,
Python 3.12, macOS). Current validation is reported in the pull request:

- **Tests:** 2811 passed, 21 skipped (native Windows only) and 10 slow tests deselected in the
  non-slow Python suite (`pytest -m "not slow"`, 7 min 6 s).
- **Byte identity:** 969 of 969 engine outputs byte-identical to `main` at `adf8054`,
  from `scripts/byte_identity.py`.
- **Mutation anchors:** 766 of 766 anchors valid (`scripts/mutation_check.py --check-anchors`).
  The full mutation run is local and is not part of CI.
- **Golden reports:** the Case 2 and supplier-qualification reports are regenerated byte for byte
  in the test suite. Case 5 now has five builders, including the current analyst assessment.

CI runs the Python and frontend checks on Linux and native Windows, plus browser workflows, slow
statistical tests and cross-platform byte-identity comparisons. See
[testing](docs/development/testing.md) for every command.

## Scope and limitations

- **AI-assisted inputs.** The current Case 5 has 42 draft ratings, checked with the owner on
  11 December but not yet reviewed claim by claim; its award-day archive has 36.
  These and Case 3's ratings were drafted with AI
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
