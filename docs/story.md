# Venture Frame: the story so far

**Research, decisions, processes and methods, from the first DECERNS study to 22 December 2026**

*A dated snapshot, as of 22 December 2026 (`main` = `5ce4e4c`, merge of PR #80, after Release `v0.1.1` on `70752fc`; PRs #39 to #80). The body through 10 December (`bd9413d`, PR #38) was compiled from the repository, its design notes and the project's planning records; later updates (#39 to #80) record what shipped in December. Where a figure was an owner's report of an agent's work and not something checked independently, it says so. Read it as history: the code and the design notes under `docs/design/` are the source of truth.*

---

## How to read this document

The document is written so that someone with no background in decision analysis, statistics or venture capital can follow it from start to finish. Every technical term is explained the first time it appears, every formula comes with a small worked example, and every result says how far it can be trusted.

If you only have ten minutes, read **Part 1** (the story on one page) and **Part 16** (what has and has not been shown). If you want the maths, **Parts 5 and 8** carry it, with worked examples you can redo with a calculator.

| Part | What it covers |
| --- | --- |
| 1 | The story on one page, and a timeline |
| 2 | Where it came from: the ENGSCI 755 study, MCDA Studio, and why Venture Frame exists |
| 3 | The problem, the stance ("screen, never predict") and the ten rules |
| 4 | How the software is built |
| 5 | The core mathematics, explained from scratch |
| 6 | Evidence: how a rating is tied to a dated source |
| 7 | The five case studies |
| 8 | The evidence-backed weighting programme (deep dives 1 to 12) |
| 9 | How the work is verified (tests, oracles, byte identity, mutation, pre-registration) |
| 10 | The research landscape and where Venture Frame fits |
| 11 | The Velocity case in depth (the second showcase: pre-seed with unknowns) |
| 12 | Experiments beside the product: VCBench and the synthetic NZ panel |
| 13 | The sister project, Venture Evidence Explorer (VEE) |
| 14 | How the work was run: people, AI agents and process |
| 15 | Decision log (dated) |
| 16 | What has been shown, what has not, and honest limitations |
| 17 | Where things stand on 22 December 2026 |
| A | Glossary |
| B | Key numbers cheat sheet |
| C | Pull request history |
| D | Where everything lives |

---

# Part 1. The story on one page

**What Venture Frame is.** A local, offline decision-support tool for the first screen of early-stage ventures. An investment team states its criteria, writes a rubric for each one, attaches every rating to a dated public source, and states how much each criterion matters. The tool then ranks the ventures, sorts them into classes such as *Prioritise for diligence*, checks hard mandate rules beside the ranking, and, most importantly, says **how settled each call is**: whether a lead is solid, whether a group of ventures has linked rank ranges, and exactly which weight or rating would flip the order.

**What it is not.** It does not recommend investments, estimate the chance that a company succeeds, or forecast returns. Every number it shows is a statement about the stated preferences and the stated evidence, never a prediction. The app never calls an AI model. A model's output can enter only as a proposal that a person accepts, edits or rejects.

**How it started.** In September 2026 the author, an Engineering Science student at the University of Auckland, wrote an ENGSCI 755 coursework study that prioritised four New Zealand deep-tech startups for due diligence, using the commercial decision-analysis package DECERNS. In late October the owner rebuilt that analysis from scratch as an open, tested Python engine called **MCDA Studio**. By mid-November it had grown into a general decision-analysis platform with six methods, an evidence system and a browser interface. On 17 November 2026 a clean, venture-focused version was published as **Venture Frame**.

**Why.** The author wanted a worked, tested example of structured screening for New Zealand early-stage investing. An early conversation with a venture firm's data team raised a question that became the centre of the project: how should the weights of screening criteria be set and justified?

**The big idea of the weighting work.** Keep the engine's methods unchanged and change *where the weights come from*. Three layers of evidence can inform a weight: (1) a partner's own **judgement**, (2) a fund's **behaviour**, meaning its logged advance or pass decisions, and (3) **outcomes**, meaning what later happened to past ventures. A reliability guard (a second, blind rater) caps what any layer can claim. Twelve "deep dives" (DD1 to DD12) built and tested this between 25 November and 2 December.

**The headline findings.**
- **How weights are written down changes the answer more than anything else.** On Case 2 (eight NZ startups), Upstock is first in 93% of draws under the author's stated weight ranges, but in only about 40% when a partner states only the *order* of the criteria (figures from before the 11 December rubric change). So the real question for a fund is how much its partners know beyond ranking their criteria.
- **"Conviction" bands are tighter than they sound.** A partner who says their weights could move by ±50% is, mathematically, as confident as a Dirichlet distribution with concentration κ ≈ 47; ±30% ≈ 136; ±15% ≈ 555 (checked here).
- **The learning methods work on synthetic data.** Outcome calibration recovers planted weights (error 0.111 → 0.021 as cases rise from 50 to 2,000), its 90% intervals cover the truth about 88% of the time, and handling censored cases properly matters (shortcuts bias a planted effect of 3.0 down to about 1).
- **Real public data is far too thin to learn from.** The VEE cohort has 2 qualifying events among 16 resolved cases (12.5%, 95% interval 1.6–38%). In a 12-company pilot, 69% of team-criterion proposals were "not enough evidence". In an evidence classifier study, 289 of 310 labelled snippets (93%) were "not enough evidence". **The binding constraint is evidence coverage, not modelling.**
- **So the informative data is a fund's own decision log.** On synthetic data, several hundred to about 1,000 logged calls per decision-maker are needed to move weights meaningfully away from a stated prior. That became the concrete ask of any fund that wants to take the method further: an anonymised log of its own advance and pass decisions.
- **Failures are reported, not hidden.** The trade-off questionnaire missed its pre-registered bar (0.564 against 0.5). No classifier rung beat a simple baseline. On VCBench (an external founder-success benchmark), nothing beat TF-IDF plus logistic regression (average precision 0.289).

**Where it is now (22 December 2026).** `v0.1.1` is the latest release, and `main` adds the fixes from a review of it (#76–#80). **Case 2** (eight NZ startups, seed to Series A) leads the showcase (`README.md` and the root `index.html` GitHub Pages landing page): Upstock leads under both partner profiles (`0.6616` under Technical/IP-led, *Prioritise for diligence*). In SMAA-2's default run, which varies the 71 judgement-only ratings, 16 market estimates and the top-level swing ratings together, it is first in 97% of draws under Technical/IP-led and 98% under Commercial/traction-led; with each partner's own weights held, in 94% and 98%. The lead leans on Upstock's own claims: when company-reported and outdated ratings can also move one level (*claims-shaken*) the shares are 79% and 86%, and when each is set one level lower (*claims-haircut*) Upstock drops to *Monitor* under Technical/IP-led and Wych is first slightly more often. Hnry fails the stage mandate beside its ranking. **Velocity** (Case 5, six Auckland pre-seed winners) comes second: 42 owner-reviewed ratings (rubric v3) and 12 explicit unknowns, shown as attainable score ranges instead of a fake point ranking, with two tiers certified. Every rating carries an honest derived evidence tag (*Independent source*, *Company-reported*, *Judgement*, *Unreviewed draft*, *Unknown*), weights carry one-line reasons and conviction, and each company has a one-page **Screening memo** (`cases/memos/`). **Case 3** (the first-round retrospective) was taken off the README and landing page because its ratings were drafted with outcomes known, and **no hosted demo** will be built (GitHub Pages reports/memos plus a local laptop demo). Ready for external showcase and live feedback (the owner chose to showcase directly to external reviewers rather than run an intermediate staged user test).

## Timeline

| When (2026) | What happened |
| --- | --- |
| September | ENGSCI 755 study in DECERNS: four NZ deep-tech startups, MAVT with swing weights (now Case 1) |
| ~5 Oct | Background research; the Jev and Laya classifiers identified |
| 23–25 Oct | **MCDA Studio Stage 1**: generic MAVT engine, strict data model, JSON storage, `mcda` command line; reproduces the coursework numbers to printed precision. **Stage 2A**: FastAPI service and React editor. A real numerical defect found by property tests and fixed |
| 26 Oct | Version 0.1.0 commit. A cloud overnight run failed (its fetch tool failed on every host), so work moved to local Claude Code |
| 28–31 Oct | Method seam; value-based sorting; SMAA-2; PROMETHEE II; AHP; method comparison; feasibility (mandate) check |
| 1–2 Nov | Evidence workspace, decision records, calculation workspace, external proposals, market-research models, classifier agreement benchmark |
| 4–5 Nov | VC demo baseline: the eight-company NZ study (now Case 2), screening summary |
| 5–7 Nov | Showcase polish: Analyst and Builder views, company drawer, partner comparison, what-if trial |
| 7 Nov | Unattended Claude Code runs: blind rater kit, screening report, typed-proposal runner, name-swap check, decision impact, first free local model run (Qwen2.5-1.5B) |
| 12–14 Nov | Reference cases format; five-company first-round retrospective (now Case 3) |
| 16 Nov | Laya classifier comparison; byte-identical outputs on every platform; development moved to a Windows desktop |
| **17 Nov** | **Venture Frame 0.1.0, first public release** |
| 23–24 Nov | Native Windows support (#1), explicit cross-site check (#2), partner view and robustness bands (#4) |
| 25 Nov | The **evidence-backed weighting plan** finalised after a conversation about how screening weights are set: three layers, eight deep dives |
| 25–26 Nov | DD1 decision confidence, DD3 structured judgement, DD4 censoring-aware reference sets, DD5 calibration, DD6 reference-rating workflow, conviction prior and sampled weights (schema 8), UTF-8 everywhere; all merged 26 Nov |
| 26 Nov | DD7 reachability check: 1 of 12 pilot companies has enough public evidence, so the plan **pivots to Layer 2** (decision logs). DD8 revealed preference built on synthetic data |
| 27–28 Nov | Owner's hands-on test on a Mac: every command-line number matched the reference run exactly |
| 28–30 Nov | DD10 (prior-pull analysis, fixes), DD11 trade-off questionnaire (pre-registered bar missed), DD12 evidence classifier (no rung beats baseline) |
| 1 Dec | The owner's 20 trade-off answers fitted; knowledge graph (graphify) added |
| 2 Dec | **Full review day**: run-and-verify, plan trace, six expert lenses. 7 blockers found and fixed (#28–#33). Mutation drift found and guarded |
| 3 Dec | Feature shortlist from global VC tools |
| 4 Dec | **Velocity winners case** merged (#34, #35); Velocity becomes the primary demo |
| 5 Dec | December 2026 Velocity snapshot with sector conditions (#36); analyst assessment with attainable ranges. VCBench experiment protocol frozen; synthetic NZ panel started |
| 6–10 Dec | Synthetic NZ panel v2.1 → v2.2 → v2.3 with independent review; VCBench ladder finished |
| **10 Dec** | **PR #37 (VCBench baselines) and PR #38 (synthetic NZ panel) merged into `main`** (#39 tidy-ups follow) |
| 11 Dec | Velocity rubric v2 (42 rated, 12 unknown, #41); two named frameworks & whole-team rubric (#42: Upstock 0.6616, 97.2% first) |
| 12 Dec | Layered README with Case 2 leading & Velocity second (#43); unknown ratings as open state (#44); range chart & one-click evidence (#45); `index.html` GitHub Pages landing page (#46); Case 1 review notes (#47); derived evidence tags (#48) |
| 13 Dec | Weight reasons & conviction (#49); printable memos per company (#50); raw-text decision record `-0.0` fix, honest *Unreviewed draft* / *Independent source* tags, Velocity listing order (#51) |
| 14 Dec | Case 2 *claims-shaken* second reading (#52: Upstock 78.6% / 86.2% first); *Screening memo* retitle & signed Upstock thesis (#53) |
| **15 Dec** | **Velocity owner claim review (40 accepted, 2 corrected) & rubric v3 (#54); Case 3 off README/`index.html`, shorter README, "What is core", 7 archived design notes (#55)** |
| **16 Dec** | **Case 3 off remaining reader docs (#57); P12 method clarity — class boundaries, "overlapping rank ranges" (the wording of its day; *linked rank ranges* since #80), Velocity swing-phrased reasons (#58); `docs/story.md` refresh (#59); rules moved to `AGENTS.md` (#60)** |
| 17 Dec | Story and knowledge graph refreshed, `CHANGELOG.md` finalised (#66–#68); `v0.1.0` tagged on `8515f90` |
| **18 Dec** | **Release `v0.1.0` published**; `SECURITY.md` and `CITATION.cff` (#69); frontend `npm audit` cleared (#70); branch protection and security settings turned on (18–19 December) |
| 19 Dec | `filelock` bump (#71); owner sign-off on all 39 Velocity weight reasons (#72); Windows browser-test path fix (#73); story update (#74) |
| **20 Dec** | **Release `v0.1.1` published** (#75) |
| **21–22 Dec** | **Review of `v0.1.1` and its fixes, merged 22 December: headline wording corrected (#76); portable digest no longer moves with the NumPy version (#77); *claims-haircut* example (#78); Case 2 claims recorded as tool proposals (#79); groups renamed *linked rank ranges* (#80)** |

---

# Part 2. Where it came from

## 2.1 The coursework study (Case 1)

The project's root is an 11-page report, *Prioritising New Zealand Deep-Tech Startups for Venture Capital Due Diligence* (Sooyoung Park, September 2026), written for ENGSCI 755, a decision-science course. The analysis was done in DECERNS, a commercial multi-criteria decision tool.

The decision was framed as **screening for further due diligence, not an investment decision**. Four startups (Hyades, Forever Harvest, Kura Dynamics, Outlier Space) were compared on four objectives (Team, Problem & Solution, Market, Traction) split into eight criteria. Most criteria were rated on five-level rubrics mapped to 0, 0.25, 0.5, 0.75, 1. Market size used a concave curve elicited by bisection (each extra billion dollars of market is worth less than the last), market growth a straight line, and the weights came from **swing weighting** (explained in Part 5). The report's swing ratings for the four objectives were 100, 90, 80 and 70.

Its result: Forever Harvest 0.7227, Outlier Space 0.6599, Kura Dynamics 0.5986, Hyades 0.5734. Two sensitivity findings mattered: switching market size to a straight line swaps third and fourth place, and raising Team's weight to 0.569 makes Outlier Space first.

This study is now Case 1 and the engine's main regression test: the software must reproduce its printed numbers. One discrepancy (the report printed market-size control points to 3 decimal places but partial values to 6) was investigated by searching the rounding interval, never by loosening a tolerance. DECERNS itself was never examined or copied; it was used only as a functional reference, and the project states it is not affiliated with or derived from DECERNS.

## 2.2 MCDA Studio (23 October to 16 November)

The author then rebuilt the analysis from scratch with Claude and Claude Code as an independent, reusable, domain-neutral engine: **MCDA Studio** (MCDA = multi-criteria decision analysis). The stated goals were a portfolio piece, something to demo to venture investors, and a record to come back to.

In about three weeks it gained: arbitrary-depth criteria trees, four scale types and four value-function kinds, exact closed-form sensitivity, scenarios and profiles, value-based sorting into classes, SMAA-2, PROMETHEE II, AHP, a method comparison view that never averages methods, a mandate check outside every score, an evidence workspace with review status, decision records, external proposal intake with mandatory human review, a blind rater kit, a typed-proposal runner for offline classifiers, and an HTML screening report. By 16 November it had 99 commits, about 26,000 lines of Python source and 31,800 lines of tests, 2,363 Python tests, 573 frontend unit tests and 134 browser tests, and 969 historical outputs that were byte-identical on Mac, Linux and Windows (figures from the repository's own records at the time).

Two lessons from this period shaped everything after:
- **Cloud agents failed; local agents worked.** A cloud overnight research run on 26 October failed because its web fetch tool failed on every host, so building moved to Claude Code on the owner's own machines, with a chat Claude checking the agent's work independently.
- **Independent checking catches real problems.** Checking agent claims against the repository found a venture-specific disclaimer hard-coded into domain-neutral code, a free model that mostly followed the order in which options were listed, a stale git commit email, and gaps in a release checklist.

## 2.3 Venture Frame (17 November onward)

On 17 November a clean, venture-focused repository was published as **Venture Frame**, built on the unchanged `mcda_studio` engine (the Python package and the `mcda` command keep the engine's name; only the interface and examples carry venture wording). The full-history MCDA Studio repository stays private because its history holds material that must not be public.

## 2.4 Why: the goal

The ultimate ambition, stated early, was "NBA rookie comps" for ventures: best case like a star, worst case like a journeyman, based on how similar past ventures turned out. A conversation with an investment analyst about recalling how past portfolio companies looked at the same stage is the root of the sister project VEE (Part 13); a conversation with a venture firm's data team about criteria weights is the root of the weighting programme (Part 8). Part 10 explains why the project concluded that New Zealand data is far too thin for outcome forecasting today, and why the honest output of such a comparison is a wide range.

---

# Part 3. The problem, the stance and the rules

## 3.1 The problem

A seed or Series A fund sees many more companies than it can investigate. Partners must decide which few deserve scarce due-diligence time next. In practice that decision rests on a few criteria (team, problem, market, traction), on evidence of very uneven quality, and on weights that live in partners' heads. Three things go wrong:

1. **Weights are implicit.** Nobody writes down how much team matters relative to market, so two partners can disagree without knowing why.
2. **Missing evidence is read as weakness.** A quiet company scores like a weak one; a loud company with the same substance scores higher.
3. **Close calls look decisive.** A ranked list hides that positions 2 to 6 might swap with a tiny change of weight.

## 3.2 The stance

Venture Frame **screens and prioritises**. It answers "where should we spend diligence time next, and how sure is that ordering?" It never answers "will this company succeed?" The README states the boundary in one line: decision confidence is the share of draws under the stated uncertainty in which a company finishes first, reaches a top rank or falls in a screening class; investment recommendations, the chance of investment or success, and forecasts of returns are outside the scope.

Values between 0 and 1 express preference under stated weights. They are not probabilities: do not read 0.72 as a 72% chance of anything.

## 3.3 The ten rules (from `AGENTS.md`), and why each exists

| # | Rule | Why |
| --- | --- | --- |
| 1 | Python is the only source of maths. React never computes values, ranks, classes or groups. | The command line, the API and the screen can then never disagree. |
| 2 | Store judgements, not results. Looking never changes the project. Missing is not zero. | Results are recomputed and fingerprinted every time, so a stale stored result can never mislead. A missing rating stays missing. |
| 3 | Ask the owner before changing method maths, the stored schema, reference fixtures, pinned digests or historical outputs. | Old reports must keep reproducing byte for byte. |
| 4 | Never weaken a test, oracle, tolerance, mutant or timeout to get a pass. | A red result is a finding, not an obstacle. |
| 5 | The engine stays domain-neutral. Venture content lives in examples, configuration and wording. | The maths can be audited without venture assumptions hidden in it. |
| 6 | The app never calls a model. Model output is a proposal until a person reviews it. | Every rating must trace to a person and a dated source. |
| 7 | Real data stays outside the repository (in `$MCDA_DATA`). | Privacy, licences and the public repository. |
| 8 | Stay free: no accounts, trials, keys or paid services without the owner's say-so. | Anyone can reproduce it; this is why the paid Jev classifier was never used. |
| 9 | Short-lived feature branches, merged by pull request. No push, tag or release without the owner's say-so in that session. | The owner keeps control of anything public. |
| 10 | Report only what was run in the session, and say what was not verified. | Honest records; agent summaries are never trusted blindly. |

Further standing rules grew out of the work: partners are never averaged; every new method must recover a planted synthetic truth before it touches real data; synthetic proof shows code works, not that a method is valid; unknown and censored outcomes are never counted as failures; persona or simulated answers are never saved as a partner's weights.

---

# Part 4. How the software is built

## 4.1 Layers

```
React interface (displays, sends edits; never calculates)      CLI "mcda" (same services)
                 |                                                      |
        FastAPI (thin, immutable edit operations)                       |
                 |______________________________________________________|
                                     |
        services: analysis entry point, evidence workspace, proposal import,
                  decision impact, screening summary and robustness, reports
                                     |
        methods (all maths): MAVT, sorting, SMAA-2, PROMETHEE II, AHP, trade-off   |  calibration (CLI only;
                                                                                    |  API and app may not import it)
        domain: strict Pydantic models and validation  |  storage: versioned JSON, fingerprints
```

- **Engine:** Python 3.12, NumPy for sampling. The engine has its own portable functions (for example a portable `lgamma`) so results repeat across platforms. SciPy is a development dependency used only as an independent oracle in tests.
- **API:** FastAPI, local only, no authentication, bound to `127.0.0.1`. Since PR #2, every write request checks the `Origin` and `Sec-Fetch-Site` headers, and a request from another site is refused with HTTP 403 `CROSS_ORIGIN_REFUSED`.
- **Interface:** React and TypeScript. Product wording lives in one configuration file (`frontend/src/product.ts`).
- **Platforms:** macOS, Linux and native Windows. Platform-specific file operations sit in one module (`storage/fs_platform.py`): POSIX `flock`, `O_NOFOLLOW` and `dir_fd` on Mac and Linux; a `msvcrt` byte-range lock and reparse-point checks on Windows. All text files are written with LF line endings so a Windows checkout produces the same bytes. PR #9 made 413 text reads and writes explicitly UTF-8 after the owner's Korean-locale Windows machine (code page cp949) broke them.

## 4.2 Projects, sidecars and schema versions

A **project** is one JSON file: alternatives (the ventures), the criteria tree, measurements, weight profiles, scenarios and optional sections (sorting classes, SMAA-2 uncertainty, PROMETHEE, requirements). It stores judgements only.

Larger or optional data lives in **sidecars**, separate JSON files with strict formats, never inside a project: the evidence dossier, `reference-cases` (v1, v2), `rating-proposals` v1, `weight-samples` v1, `tradeoff-answers` v1, and others. Each sidecar refuses unknown fields and any version it does not support.

The project schema follows a **lowest-sufficient-version rule**: a file is written at the lowest version that can hold what it uses, so adding a feature never changes the bytes of a project that does not use it. Version 7 (25 November) added elicitation records and new SMAA-2 weight kinds; version 8 (26 November) added a saved samples configuration. A reader refuses a version newer than it understands.

Every result carries a **fingerprint** of the project it was computed from, so a result can always be traced to its exact inputs.

---

# Part 5. The core mathematics, explained from scratch

This part explains every method the engine uses. Each section says what the method does in plain words, gives the formula, and works a small example. The exact specification is `docs/mathematics/specification.md`.

**Vocabulary.** An *alternative* is a thing being compared (here, a venture). A *criterion* is something you care about (team, market...). Criteria form a *tree*: objectives at the top (Team, Market), measurable *leaf criteria* underneath (Team completeness, Market growth). A *measurement* is an alternative's entry on a leaf: a number or a rubric label.

## 5.1 Scales and value functions: turning evidence into a 0-to-1 score

Different criteria are measured in different units (US$ billions, % growth, rubric labels). Before they can be combined, each measurement is turned into a **partial value** between 0 (worst level considered) and 1 (best level considered) by a **value function**.

**Four scale types.**
- *Categorical:* unordered labels (sector names).
- *Ordinal:* ordered labels, with **no** assumption that the steps are equal (Very Low < Low < Moderate...).
- *Interval:* numbers with an arbitrary zero.
- *Ratio:* numbers with a true zero, never negative (market size).

**Four value-function kinds.**
- *Linear:* `v(x) = (x − L) / (U − L)` if more is better, `(U − x)/(U − L)` if less is better. L and U are the anchors, either fixed (stated) or local (the lowest and highest value among the alternatives).
- *Piecewise linear:* straight segments between control points, for curves such as "diminishing returns". The worst end must be 0 and the best end 1, and it must not be flat.
- *Qualitative:* an explicit table `label → value`, worst label 0, best label 1, never decreasing along an ordinal scale.
- *Direct rating:* a rating on `[r_min, r_max]` rescaled to [0, 1].

A measurement outside the function's range is an error (`OUT_OF_DOMAIN`), unless the project explicitly chooses to clamp it, in which case the result reports `CLAMPED_MEASUREMENT`. Nothing is extrapolated silently.

**Worked example (Velocity analyst rubric).** Team coverage has five written rungs:

| Rung | Partial value |
| --- | --- |
| One core function evidenced | 0 |
| Complementary functions; key gaps remain | 0.25 |
| Named technical, domain and commercial leads | 0.5 |
| Next-stage operating roles covered | 0.75 |
| Cross-functional delivery demonstrated | 1 |

A venture whose public evidence shows complementary functions with gaps gets 0.25 on this leaf. The equal spacing (0, 0.25, 0.5...) is itself a judgement. The methodology notebook found that **changing rubric spacing alone changes the rank of 6 of 8 companies in Case 2**, which is why the limitations list says "ordinal mappings are judgements and deserve their own sensitivity check".

**Worked example (concave market size, Case 1).** The coursework market-size function passes through (1.38, 0), (2.552, 0.252), (5.077, 0.5), (10.037, 0.748), (26.45, 1.0), in US$ billions. Doubling a market from US$5bn to US$10bn adds about 0.25 of value; going from US$10bn to US$26bn adds about the same again. Bigger is better, with diminishing returns.

**Local anchors cause rank reversal.** If L and U are the lowest and highest values among the alternatives, adding or removing a company changes every partial value on that leaf and can change the order of two others. The engine always warns when local anchors are used, and fixed anchors are preferred when the set of alternatives may change.

## 5.2 Hierarchical swing weights

**What a swing weight means.** Imagine a venture at the worst level on every criterion. You may "swing" one criterion from its worst to its best level. Which swing would you choose first? Give it 100. Rate every other swing relative to it. A swing weight is the importance of moving from worst to best **over the stated range**, not abstract importance. If you change a scale's range, the weight's meaning changes too. Every result stores this sentence (`weight_basis`).

**Formula.** In each sibling group (children of one parent) with raw ratings `r_1 … r_n` (non-negative, not all zero), the local weights are

`λ_i = r_i / Σ_k r_k`.

A leaf's **global weight** is the product of the local weights along its path from the root:

`w_j = Π (local weights on the path to j)`, and the global weights always sum to 1.

An only child gets λ = 1. A zero rating is allowed (that is how a mandate branch is "screened, not scored").

**Worked example (Case 1, checked here).** Objectives rated Team 100, Problem & Solution 90, Market 80, Traction 70. Total 340, so Team's local weight is 100/340 = 0.2941. Inside Team, Founder expertise 100 and Team coverage 65, so Founder expertise has local weight 100/165 = 0.6061. Its global weight is 0.2941 × 0.6061 = **0.1783**. All eight global weights:

| Leaf | Objective share | Within-objective share | Global weight |
| --- | ---: | ---: | ---: |
| Founder expertise | 0.2941 | 0.6061 | 0.1783 |
| Team coverage | 0.2941 | 0.3939 | 0.1159 |
| Problem significance | 0.2647 | 0.4737 | 0.1254 |
| Solution viability | 0.2647 | 0.5263 | 0.1393 |
| Market size | 0.2353 | 0.5556 | 0.1307 |
| Market growth | 0.2353 | 0.4444 | 0.1046 |
| Customer validation | 0.2059 | 0.5882 | 0.1211 |
| Execution maturity | 0.2059 | 0.4118 | 0.0848 |

## 5.3 Additive MAVT: the overall value

MAVT (multi-attribute value theory) adds up weighted partial values:

`V(a) = Σ_j w_j · v_j(z_j(a))`

The sum uses `math.fsum`, an exactly rounded floating-point sum.

**Worked example (Case 1, checked here).** Forever Harvest is Very High (1) on Founder expertise, High (0.75) on five other rubric leaves, at the lowest market size among the four (value 0) and the highest growth (23.1% CAGR, value 1 with local anchors):

`V = 0.1783×1 + 0.75×(0.1159 + 0.1254 + 0.1393 + 0.1211 + 0.0848) + 0.1307×0 + 0.1046×1 = 0.7227`,

exactly the coursework's printed result.

**Ranking.** Competition ranking: `rank(a) = 1 + (number of alternatives with V(b) > V(a) + 10⁻¹²)`. Tied alternatives share a rank (1, 1, 3), and a `TIED_ALTERNATIVES` note is emitted. The tolerance 10⁻¹² treats differences smaller than floating-point noise as ties.

**Dominance (reported, never applied).** A dominates B if A is at least as good on every criterion and strictly better on one. Dominated alternatives are reported but never removed. Dominance matters later: a dominated venture can never be first under any positive weights, which explains several "100%" results.

**The four assumptions** (stored in every result):
1. *Compensatory:* a poor score on one criterion can be offset by a good score on another. That is why hard requirements belong in the separate mandate check.
2. *Preferential independence:* how much you value a level of one criterion does not depend on the levels of the others. Software cannot test this; it is a modelling judgement.
3. Partial values are normalised over the same ranges the swing weights refer to.
4. No imputation of missing data.

A known weakness to say first to VCs: compensatory scoring penalises power-law outliers that are extreme on one dimension and weak on others.

## 5.4 One-way sensitivity with exact crossovers

**Question:** "how far would this weight have to move before the order changes?"

Choose a node k in a sibling group with local weight `λ_k < 1`. Replace it by `t ∈ [0, 1]` and rescale its siblings proportionally:

`λ_k(t) = t`,  `λ_i(t) = λ_i · (1 − t)/(1 − λ_k)` for every sibling i.

Each root path passes through at most one member of that group, so every global weight is a straight-line (affine) function of t. Partial values do not depend on t. Therefore each `V_a(t)` is a straight line, and so is the difference `D_ab(t) = V_a(t) − V_b(t)`. A straight line crosses zero at one point, found directly from its ends:

`t* = D_ab(0) / (D_ab(0) − D_ab(1))`, reported when `D_ab(0)` and `D_ab(1)` have opposite signs.

No search or iteration is needed; the tests check it against SciPy's root finder on an independent evaluation path.

**Worked example (toy).** One group with two leaves, λ₁ = 0.6, λ₂ = 0.4. Venture A has partial values (1, 0); venture B has (0.3, 0.9). Then `V_A = 0.6` and `V_B = 0.18 + 0.36 = 0.54`, so A leads. Vary t = λ₁: `V_A(t) = t`, `V_B(t) = 0.3t + 0.9(1 − t) = 0.9 − 0.6t`, so `D(t) = 1.6t − 0.9`. `D(0) = −0.9`, `D(1) = 0.7`, and `t* = −0.9 / (−0.9 − 0.7) = 0.5625`. A stays first while leaf 1's local weight is above 0.5625; below it, B leads.

**Limits.** This varies one weight at a time with proportional redistribution. It cannot vary a node with no siblings, or one that already holds the whole local weight. Stable one-way results do not prove robustness, which is why SMAA-2 (5.7) exists.

**Break-even weights and the nearest change (DD11 Part 3).** The same crossovers are exposed as sentences such as "Upstock stays first unless Team falls below 4.0% or rises above 58%". The **nearest change** is the smallest move of the whole global weight vector (in L1 distance) at which another alternative ties the leader. With `d = v(challenger) − v(leader)` per leaf, moving weight from leaf i to leaf j costs 2 per unit of L1 distance and gains `d_j − d_i`, so the optimum takes weight from the leaf with the smallest d and gives it to the leaf with the largest d. That is exact without a solver and was checked against SciPy's LP solver on 300 random cases.

## 5.5 Value-based sorting into classes

Classes such as *Prioritise for diligence*, *Monitor* and *Not now* are assigned by comparing the overall value with fixed boundaries, set before any rating. With boundaries `b_1 > b_2 > …` and tolerance `τ = 10⁻¹²`:

`class(a) = C_h`, where `h = 1 + (number of boundaries b_k with U(a) < b_k − τ)`.

A value within τ of a boundary goes to the higher class. The **distance** to the nearest boundary is reported as a margin. Under one-way sensitivity, the class changes where `U_a(t) − (b_k − τ)` crosses zero, again a straight line with an exact root.

**Worked example (Case 2).** Boundaries are 0.60 (Prioritise) and 0.40 (Monitor). Upstock's value 0.6616 (Technical/IP-led) is above 0.60, so it is *Prioritise for diligence* with a margin of 0.0616. Under the Commercial profile, Hectre sits less than 0.001 below 0.60: one small judgement could promote it. Class names were made deliberately neutral (no "Invest" or "Pass") to avoid any reputational harm to real companies.

An optional **audit sample** picks n alternatives below a cut-off class for a manual false-negative check, ordered by the SHA-256 hash of `"seed:id"`, so the sample is reproducible and not chosen by hand.

## 5.6 The mandate (feasibility) check

Hard rules ("head office in NZ", "stage at most Series A", "sector on our list") are tested **outside** the score. Each requirement gives pass, fail or unknown (missing measurement or a label the scale lacks). An alternative fails if any requirement fails, is unknown if any is unknown, else passes. Comparisons are exact, with no arithmetic first, and the check reads no weights, so it is the same under every profile. **No score offsets a failure, and a failure removes nothing from the ranking**: it is shown beside it. In Case 2, Hnry (Series C) fails the stage rule by design while scoring well, so the check visibly matters.

## 5.7 SMAA-2: what happens when inputs are uncertain

SMAA-2 (Stochastic Multicriteria Acceptability Analysis, Lahdelma and Salminen, 2001) answers: "if the weights and measurements could be anywhere within stated ranges, how often does each alternative take each rank?" It draws many sets of inputs from stated distributions, ranks the alternatives with ordinary MAVT each time, and counts.

**Stated measurement uncertainty.** Per cell: uniform on [l, u], triangular (l, m, u), or discrete (numbers or labels with probabilities). A missing measurement stays missing; SMAA-2 refuses to invent it. Cells can share one draw (comonotone), for example two estimates from the same source.

**Stated weight uncertainty**, per sibling group:
- *Fixed:* the profile's ratings.
- *Unknown:* local weights drawn uniformly over all possible splits (Dirichlet(1,…,1)). Drawn as normalised exponentials: take k uniforms `u_i`, set `e_i = −log(1 − u_i)`, then `d_i = e_i / Σ e`.
- *Rating intervals:* each raw rating uniform on its interval, then normalised.
- *Ranking* (added in DD3): uniform over all weight splits that keep a stated order. Draw a Dirichlet(1,…,1) vector, sort it in descending order and give the largest share to the top-ranked child. Sorting maps each of the k! equal-volume pieces of the simplex onto the one piece that keeps the order, so the result is uniform there. Its average is the **rank-order centroid**, `w_j = (1/k) Σ_{i=j..k} 1/i`. For four criteria that is 0.521, 0.271, 0.146, 0.063 (checked here).
- *Held children* (DD3): a child kept at the profile's local weight in every draw while the others share what is left. This fixed the "mandate problem": a screened-only branch rated 0 can stay at 0 while its siblings vary.
- *Samples* (schema 8): weight vectors read from a `weight-samples` file (5.7 and Part 8).

**How draws are made.** A seeded random generator (`PCG64(seed)`, default 10,000 draws, seed 0). Each draw takes uniforms in a fixed order (weight groups, then cells, then shared draws) and turns them into values through each distribution's quantile function. Triangular: `l + √(U(u−l)(m−l))` below the mode, `u − √((1−U)(u−l)(u−m))` above. So the same seed always gives the same answer.

**Exactness.** Values are summed fast in bulk, but any draw in which two values (or a value and a class boundary) lie within 10⁻⁹ is re-summed with `math.fsum`, so ties are decided exactly.

**Exact enumeration.** If every uncertain input is discrete and there are at most 100,000 joint outcomes, SMAA-2 computes exact probabilities over all of them instead of sampling.

**Outputs.**
- *Rank acceptability:* the share of draws in which each alternative takes each rank.
- *Class acceptability:* the share in each class.
- *Inputs to check:* for each uncertain input, how much more often the leader is first when that input is in its upper half than in its lower half; the five largest differences. This is association in these draws, not causation.

**Clopper–Pearson intervals.** A share from 10,000 draws has sampling noise. For k events in n draws, the exact two-sided interval at level 1 − α is lower = `B⁻¹(α/2; k, n − k + 1)` and upper = `B⁻¹(1 − α/2; k + 1, n − k)`, where B⁻¹ is the inverse Beta distribution (found by bisection in the engine). **Worked example (checked here):** Upstock first in 9,302 of 10,000 draws gives 0.9302 with 95% interval [0.925, 0.935]. 4,038 of 10,000 gives 0.4038 [0.394, 0.413].

**What it means.** Sampled acceptability under these assumptions: a property of the stated distributions and the model, not a probability of success, and not proof that a conclusion holds for every admissible weight.

## 5.8 Robustness bands and decision confidence

These two outputs are readings of SMAA-2's rank acceptabilities; they add no new maths.

**Rank range.** For each alternative, the shortest run of consecutive ranks holding at least 80% of draws. With integer counts the test is exact: `held × 5 ≥ 4 × draws`. Ties go to the run containing the alternative's MAVT rank.

**Linked rank ranges.** Two rank ranges are linked if they share a rank ([2–4] and [4–7] are linked; [2–3] and [4–5] are not). Linked ranges form one group, so a group is a chain: each range shares a rank with at least one other, not necessarily with every other. The groups are found by sweeping ranges in order of their lowest rank, never in MAVT order (which could wrongly join ranges that share no rank). (Labelled "Too close to separate", then "Overlapping rank ranges", up to and including v0.1.1.)

**Decision confidence (DD1).** Per alternative and profile:
- *First:* share of draws at rank 1 (ties included).
- *Top 3:* share of draws with rank ≤ min(3, number of alternatives).
- *Classes:* share in each class (each row sums to 1).

Each comes with its Clopper–Pearson interval. Displayed shares never round to "0%" or "100%" for a share that is neither ("< 1%", "> 99%"), and interval ends are widened outward to whole percents.

**Case 2 default run (Technical/IP-led), as run before the 11 December rubric change.** Groups: [Upstock] · [Wellumio, Hectre, Wych, Captivate, Scentian Bio, Hnry] · [Kea Aerospace]. Rank ranges in MAVT order: 1–1, 2–6, 2–4, 2–4, 4–7, 3–6, 5–7, 8–8.

| Venture | First | Top 3 | Prioritise | Monitor | Not now |
| --- | ---: | ---: | ---: | ---: | ---: |
| Upstock | 0.9302 | 0.9991 | 0.9744 | 0.0256 | 0 |
| Wellumio | 0.0060 | 0.2800 | 0.0599 | 0.9401 | 0 |
| Hectre | 0.0061 | 0.6907 | 0.1224 | 0.8776 | 0 |
| Wych | 0.0555 | 0.7700 | 0.3570 | 0.6430 | 0 |
| Captivate | 0.0017 | 0.0910 | 0.0156 | 0.9799 | 0.0045 |
| Scentian Bio | 0.0004 | 0.1138 | 0.0064 | 0.9936 | 0 |
| Hnry | 0.0001 | 0.0554 | 0.0072 | 0.9900 | 0.0028 |
| Kea Aerospace | 0 | 0 | 0 | 0.2810 | 0.7190 |

Wych, fourth by MAVT, is in *Prioritise* in about a third of draws; Kea Aerospace, last, is in *Monitor* in more than a quarter. **Crucially, these shares describe the uncertainty the study author typed in** (87 measurement ranges and top-level rating intervals). They become a statement about a partner's real uncertainty only when weights are elicited with ranges, which is what DD3 set out to do. After the rubric change Upstock is first in 0.9720 of draws and the groups are the same; the current table is in [the robustness-bands note](design/robustness-bands.md#case-2-venture-study-default-run).

## 5.9 PROMETHEE II: a cross-check from a different family

PROMETHEE II (Brans and Mareschal) compares alternatives **pairwise** on raw measurements, through preference functions, with its own weights. It never reads swing weights or value functions.

For each criterion j: `d_j(a, b) = s_j (x_aj − x_bj)` (s = +1 to maximise, −1 to minimise) and a preference degree `P_j = F_j(d)`, zero for d ≤ 0. The function F can be *usual* (any advantage counts fully), *U-shape* (counts only above a threshold q), *V-shape* (grows linearly to p) or *linear* (zero up to q, then linear to p).

Aggregated preference `π(a, b) = Σ_j w̄_j P_j(a, b)`, positive flow `Φ⁺(a) = Σ_b π(a, b)/(n − 1)`, negative flow `Φ⁻(a) = Σ_b π(b, a)/(n − 1)`, net flow `Φ = Φ⁺ − Φ⁻`. Net flows always sum to zero (checked on every result).

**Worked example.** One criterion, usual function, values A = 10, B = 7, C = 7. π(A,B) = π(A,C) = 1; every other pair is 0. Φ⁺(A) = 2/2 = 1, Φ⁻(A) = 0, so Φ(A) = 1. For B: Φ⁺ = 0, Φ⁻ = 1/2, Φ = −0.5; C the same. Sum = 0.

When MAVT and PROMETHEE order a pair differently, the engine explains why: value gap and flow gap (each in its own units), the flow gap split into a head-to-head part and a "via other alternatives" part, and per-criterion contributions. **No quantity ever adds or averages a value and a flow.** In Case 2, PROMETHEE II also puts Upstock first. Agreement on shared measurements is not independent validation, and net flows change when alternatives are added or removed.

## 5.10 AHP: pairwise judgements and consistency

AHP (Saaty, 1980) derives priorities from answers like "criterion A is 3 times as important as B". For n items it builds a reciprocal matrix (M[i][i] = 1, M[r][c] = v with 1 ≤ v ≤ 9, M[c][r] = 1/v).

- n = 2: `w = (v/(1+v), 1/(1+v))`. With v = 3, w = (0.75, 0.25).
- n ≥ 3: power iteration `w ← Mw / max(Mw)` until it stops changing, then normalise; λmax = Σ(Mw).
- **Consistency:** `CI = (λmax − n)/(n − 1)`, `CR = CI / RI(n)` with Saaty and Tran's random indices (0.52 for n = 3, 0.89 for 4...). CR > 0.10 is a warning. The **most inconsistent triad** is reported, with the value the third judgement would need to be consistent.

**Worked example.** A is 2× B, B is 2× C, A is 4× C: perfectly consistent, weights 4/7, 2/7, 1/7, CR = 0. If instead A were only 2× C, the triad (A, B, C) would be flagged, because 2 × 2 = 4 ≠ 2.

AHP is deliberately not set up in Case 2 (the interface says so plainly). It is reused in DD3 as a cross-check on a partner's stated weights.

## 5.11 Decision impact and Open Questions

**Decision impact** asks, for every scored rubric cell: "if this one rating were wrong, would the decision change?" Every other label of the scale is tried, one cell at a time, with everything else fixed, using the engine's own evaluator. Each cell reports the labels that change the venture's rank, any rank, its class, or the leader, and the smallest such change in rungs. Cells that can change the decision are listed first, with reasons such as *judgement only*, *disputed*, *outdated* or *missing*. So the next diligence question is the one that matters. At most 20,000 label trials run per request.

**Open Questions** turns every gap into a diligence agenda: missing ratings (blocking), unreviewed, disputed or outdated claims, judgement-only cells, and thresholds near a decision. In the award-day Velocity project it listed 97 questions: 24 blocking (open ratings) and 73 on evidence quality.

## 5.12 Attainable score ranges when ratings are unknown (Velocity, 4 December)

This addition answers a problem central to thin-evidence ventures: what can you say when some cells are honestly unknown?

**Method.** Hold the full weights and every entered rating fixed. For each unknown rubric cell, the partial value could be anything from 0 (worst rung) to 1 (best rung). Because MAVT is a weighted sum, the lowest attainable value sets every unknown to its worst rung and the highest sets every unknown to its best:

`lower(a) = Σ_{known j} w_j v_j(a)`,  `upper(a) = lower(a) + Σ_{unknown j} w_j`.

**Covered weight** = the share of total weight on entered ratings. A strict order "A above B" is **certified** only if A's lower bound exceeds B's upper bound, which holds for every possible completion of the unknowns.

**Worked example (checked here).** The Generalist profile's top-level swings are Team 25, Problem and solution 30, Market 25, Traction 20, with splits 3:2, 1:1, 2:2:1 and 2:3. Global weights: expertise 0.15, coverage 0.10, need 0.15, advantage 0.15, buyer 0.10, economics 0.10, opportunity 0.05, maturity 0.08, validation 0.12. IVF Decision Support Tool's entered partial values are expertise 0.5, coverage 0.25, need 0.5, advantage 0.25, buyer 0.5, maturity 0.5, validation 0.25; economics and opportunity are unknown.

`lower = 0.15×0.5 + 0.10×0.25 + 0.15×0.5 + 0.15×0.25 + 0.10×0.5 + 0.08×0.5 + 0.12×0.25 = 0.3325`
`upper = 0.3325 + 0.10 + 0.05 = 0.4825`, covered weight 85%.

All six, as built on 4 December, before rubrics v2 and v3 (Part 11.3 has the current ranges):

| Venture | Generalist range | Covered weight |
| --- | ---: | ---: |
| IVF Decision Support Tool | 0.3325–0.4825 | 85% |
| Deployable Space Optics | 0.4075–0.5575 | 85% |
| NextPlay (Pollsport) | 0.2450–0.5450 | 70% |
| Scentsation | 0.1750–0.4450 | 73% |
| Tango | 0.2200–0.4900 | 73% |
| Automated Breast MRI Reporting | 0.2000–0.4700 | 73% |

In that build every range overlapped another, so **no strict pairwise order was certified under Generalist**. (Under the Technical profile, Space Optics was above Scentsation and Breast MRI for every completion.) With the current ratings two tiers are certified: Breast MRI, Space Optics and NextPlay are above Tango and Scentsation, and IVF is above Scentsation. The range is not a confidence interval, the lower bound is not a pessimistic forecast, and ranking by midpoints is explicitly discouraged. Unknowns are varied independently; numeric unknowns are refused rather than given invented anchors. The source project is never changed, and the stored schema and normal maths are untouched; the report shows ranges only when asked (`include_incomplete_bounds=True`) so that old report bytes stay identical.

---

# Part 6. Evidence: how a rating is tied to a dated source

## 6.1 Claims and the dossier

Each rating rests on one or more **claims** in an evidence dossier (a sidecar). A claim records the venture and criterion, the proposed rubric rung, the source (title, publisher, link), the source date, the retrieval date, a short excerpt or rationale, the date basis, a source classification (for example "company claim" or "independent"), and a **review status** (unreviewed, accepted, disputed, rejected).

Rules that follow from "missing is not zero":
- **As-of rule.** Every study has an as-of date. A source published after it is not used. Case 2 is as of 4 November 2026; the Velocity award-day snapshots are dated to each prizegiving.
- **Freshness.** A source more than 12 months older than the as-of date is marked *outdated* and stays visible. In Case 2, 33 sources are outdated, including 12 of Upstock's 19 claims, so the report says to refresh them before diligence.
- **Judgement-only cells are counted openly.** "71 of 128 scored ratings rest on judgement alone" is printed in the Case 2 report.
- **Disputed claims stay open.** Two in Case 2.
- **Review provenance is honest.** After the 2 December review, reviews are labelled "Study author (illustrative review)", and "Latest source date" is shown separately from "Latest recorded review", so a self-review is never presented as independent.

## 6.2 Where AI fits: proposals, never decisions

The app never calls a model. Model output enters only through files a person reviews:

- **External proposals** (JSON or CSV intake): each proposed value must be accepted, corrected or rejected by a person before it touches a project.
- **Typed-proposal runner** (`scripts/typed_proposal_runner.py`, outside the app): runs offline classifiers over evidence and writes proposals. Backends: replay, Jev (never run: paid), a local Hugging Face model, and Laya.
- **Blind rater kit:** packets that let a second person rate cells without seeing the first rater's ratings or notes, to measure agreement later (Krippendorff's α). No second rater has been found yet.
- **Name-swap check:** re-runs a proposer with founder names swapped to test whether names change ratings (motivated by Botelho and Wang, 2026, who found GPT models engaged in "symbolic compliance" on founder names).
- **Classifier agreement benchmark:** compares tools with each other on synthetic data, stating that agreement between tools is not accuracy.

**What the free models showed (November, tool-side only, never compared with a human rating):**
- *Qwen2.5-1.5B* (free, local) depended heavily on option position: its top option was the same under every cyclic reordering for only 2 of 112 questions. So scoring was averaged over all cyclic orders. The Mac (MPS, 3,112 s) and the desktop RTX 4060 (CUDA, 776 s) agreed on 111 of 112 top options.
- *Laya* (free, open, about 0.4B parameters, a ModernBERT encoder) was almost blind to option order but unconfident (median top probability about 0.30), so it made almost no proposals at a 0.5 threshold. A "most confident chunk" reading was added. Its agreement with Qwen was only 33 to 48 of 112.
- *Jev* (TypeSafe, paid) was never run: the project stays free.

## 6.3 Reference cases and the snapshot guard

A **reference set** (a sidecar) holds past ventures rated on the same labelled criteria as of a dated **snapshot**, with an optional outcome. For a venture in the project, the engine lists the most similar reference cases.

- *Per-leaf gap:* ordinal `|i − j| / (n − 1)` over label positions; categorical 0 if equal, else 1.
- *Shared leaves:* leaves rated on both sides. A case is comparable only if it shares at least half the compared leaves.
- *Similarity* = 1 − mean gap (equal weighting by default, or weighted by global weights). Exact fractions throughout.
- Outcomes appear only on request. The result always says that similarity is not a forecast, that the set's author knew the outcomes, and that public sources under-report companies that closed.
- The **snapshot guard** refuses any source dated after the snapshot. It checks dates, not knowability: a page with an old date can carry new content, which is why a later feature idea was a "point-in-time evidence stamp".

Version 2 of this format (DD4) is described in Part 8.

---

# Part 7. The five case studies

| Case | What | Status |
| --- | --- | --- |
| 1 | Four NZ deep-tech startups, the September 2026 coursework study | The engine's main regression test |
| 2 | Eight NZ startups, public information as of 4 November 2026 | **Showcase lead** (with *claims-shaken* and *claims-haircut* siblings and Upstock memo) |
| 3 | Five NZ first rounds, beside what happened next | Historical look-back only; off README and landing page (D8) |
| 4 | Model suggestions reviewed by a person (invented data) | Workflow demonstration |
| 5 | Velocity $100k Challenge winners, 2025–2026 | **Second showcase** (pre-seed with unknowns, Part 11) |

## 7.1 Case 1: the original deep-tech study

Described in Part 2. Forever Harvest 0.7227, Outlier Space 0.6599, Kura Dynamics 0.5986, Hyades 0.5734. The order depends on the market-size curve. It had no mandate, classes or evidence dossier; comparing it with Case 2 shows what those additions bring.

## 7.2 Case 2: eight NZ startups (built 4–5 November)

**Question:** which early-stage NZ startups should a hypothetical generalist seed/Series A fund prioritise for its next due-diligence slots?

**Companies:** Captivate Technology (climate), Wellumio (medtech), Scentian Bio (agritech/food), Hectre (agritech, Series A), Wych (fintech), Upstock (marketplace), Kea Aerospace (space hardware), Hnry (fintech, Series C). Each was chosen to exercise something: Hnry fails the stage mandate while scoring well; Upstock's evidence is outdated; Kea's stage label is a disputed judgement; Scentian has a disputed company-stated market size; Hectre's round size differs between sources.

**Model:**
- *Mandate, screened not scored* (weight 0): head office in NZ, stage at most Series A, sector on the fund's list.
- *Sixteen scored leaves in four groups.* Team: founder-problem expertise, team completeness, track record, advisors/board/key hires. Problem and solution: problem severity and willingness to pay, differentiation and defensibility, readiness, regulatory burden (minimise). Market: addressable size, growth (medians of named third-party estimates), competitive intensity (minimise), route to global markets. Traction: customer validation, commercial stage, partnerships, milestone delivery.
- *Two partners.* Technical/IP-led: Team 90, Problem and solution 100, Market 60, Traction 50. Commercial/traction-led: Team 80, Problem and solution 60, Market 80, Traction 100. Each with its own within-group swings.
- *Classes fixed before rating:* Prioritise ≥ 0.60, Monitor ≥ 0.40, Not now.
- *Evidence:* 154 sourced claims, 2 disputed left open, 33 outdated marked.

**Results (original 4–5 November baseline, and 11 December team-rubric update):**
- Upstock leads under both partners and is the only *Prioritise* (0.6414 Technical/IP-led originally; **0.6616** after the 11 December whole-team rubric #42, which also moved Scentian Bio and Kea Aerospace up one team step), but on evidence over a year old, so say that first.
- The middle is close: neighbours swap for 0.01–0.04 of total weight; six companies (including Hnry) form one group of linked rank ranges.
- Under Commercial, Hectre rises to second, less than 0.001 below *Prioritise* (0.0009 in Builder view).
- Hnry fails the mandate and keeps its ranking place with the failure beside it. Kea is *Not now*; everyone else *Monitor*.
- PROMETHEE II also puts Upstock first. In SMAA-2's default run Upstock was first in 93% of draws originally (Technical/IP-led), and since #42 in **97.20%** under Technical/IP-led and **97.87%** under Commercial/traction-led. That run varies three things at once: the 71 judgement-only ratings by one level, 16 market estimates (size and growth for each company) across their publishers' range, and the top-level swing ratings within stated intervals that span both partners' ratings, in place of each partner's own. With each partner's own weights held (`--uncertainty performance`) the shares are **93.94%** and **97.95%**. (The README, until #76, and earlier versions of this page wrongly said that only judgement ratings varied.)
- *Claims shaken* (`examples/nz_venture_screening_claims_shaken/`, #52): the 25 company-reported or outdated ratings can also move one level. Upstock stays first in **78.61%** of draws under Technical/IP-led and **86.15%** under Commercial/traction-led (85.0% and 91.1% in *Prioritise*). Under Technical/IP-led its rank range (1–2) reaches the middle group. Under Commercial/traction-led its own range stays 1–1, but Wych's 1–4 links it to the middle six.
- *Claims haircut* (`examples/nz_venture_screening_claims_haircut/`, #78): each of those 25 ratings is set one level lower (24 move; one is already on the lowest level). Upstock still ranks first on each partner's weights. Under Technical/IP-led its value falls from 0.662 to **0.545** (*Monitor*), and in the default run Wych is first in 43.53% of draws to Upstock's 40.76%. Under Commercial/traction-led it falls from 0.724 to 0.624, still above the *Prioritise* boundary on that partner's own weights, and is first in 81.01% of draws, but it is in *Prioritise* in only 36.02% of draws (60.84% with that partner's weights held). So the lead depends on Upstock's own claims, and refreshing that evidence is the first diligence task.
- 71 of 128 scored ratings rest on judgement alone; 154 sourced claims carry derived tags (82 *Judgement*, 40 *Independent source*, 30 *Company-reported*, 2 *Unreviewed draft* as of #51), weight profiles carry one-line reasons and medium conviction (#49), and Upstock's [screening memo](https://spar473.github.io/venture-frame/cases/memos/case-2/upstock.html) carries the owner's signed thesis (#53). Since #79 every one of the 154 claims is recorded as a tool proposal (`origin.kind = "tool"`, "Study author, drafting with AI assistance offline") instead of as a person's entry. The 152 accepted claims still share one illustrative review with one timestamp, so read the tags as the author's own reading, not an independent check.

**The Scentian correction (2 December).** The review found that the original source (Scoop) never supported "offshore markets named". A source from before the as-of date was found instead: the NZ Tech Podcast of 9 June 2026, where the CEO says pilots are "predominantly in the US" (computer-generated transcript). The rung was kept and the numbers did not change. Open expert question: do US pilots count as a named target market? Scoop sources were also replaced (#27) because their free licence covers personal use only.

## 7.3 Case 3: five NZ first rounds (13–14 November)

**Question:** how would five NZ companies have screened around their first rounds, using only what was public then, and how does that compare with what happened next?

Same rubrics and partners as Case 2. Sources count only if published from 12 months before to 180 days after the first-round anchor (one owner-approved exception). **Outcomes are shown, never used.** Ratings were drafted by AI assistants who knew the outcomes, so every rating is marked *draft; author review pending*.

| Company | Technical/IP | Commercial/traction | What happened next |
| --- | --- | --- | --- |
| Vertus Energy | 1 (0.3565) | 1 (0.2816) | Larger round raised (2024-06-27) |
| Croptide | 2 (0.2895) | 2 (0.2289) | Larger round raised (2023-12-13) |
| Argo Navis Aerospace | 3 (0.2871) | 3 (0.2273) | Liquidator appointed (2023-12-05) |
| RosterLab | 4 (0.2328) | 4 (0.1652) | Larger round raised (2024-11-27) |
| Helico | 5 (0.1921) | 5 (0.1518) | Liquidator appointed (2025-12-19) |

**Note (11–15 December):** The #42 whole-team rubric re-rating (8 cells from new in-window sources) updated Case 3's Technical/IP-led scores to Vertus Energy 0.3969, Croptide 0.3731, RosterLab 0.3432, Argo Navis 0.3073, Helico 0.1921 (neighbours 2.4–11.5 points apart). Because its ratings were drafted with the outcomes known, owner decision **D8** (#55, 15 December) removed Case 3 from the README and landing page; its brief, report, example and tests remain in the repository.

## 7.4 Case 4: model suggestions reviewed by a person

Invented data that shows the proposal workflow: a classifier proposes, a person accepts, edits or rejects, and only reviewed values enter.

## 7.5 Case 5: Velocity $100k Challenge winners

See Part 11.

---

# Part 8. The evidence-backed weighting programme (deep dives 1 to 12)

## 8.1 Where it came from

After the 25 November conversation, the owner decided that the next focus should be methodology and data analysis rather than more software: **judgement-based criteria weights backed by qualitative and quantitative statistical modelling**. Over the chats of 24 to 26 November, a plan was designed and finalised on 25 November (plan page: claude.ai artifact `6SVaFniawjbtyndVGY6GkP`; source of truth: `evidence-backed-weighting-plan.md`).

**Core idea.** Keep every existing method unchanged and change where the weights come from. A calibration layer turns three kinds of evidence into a **weight distribution**, which goes into the existing SMAA-2 input:

| Layer | Evidence | What it gives |
| --- | --- | --- |
| 1. Judgement | A partner's elicited swing ratings, order and conviction | The prior: where the weights start, and how sure |
| 2. Behaviour | A fund's logged advance/pass calls | Revealed preference: what the partner actually weighs |
| 3. Outcomes | The VEE entry cohort: what happened to past ventures | Weights that fit outcomes (gated on data) |
| Guard | A blind second rating, Krippendorff's α | Caps what any layer can claim when ratings are unreliable |

**Probabilities policy.** Decision confidence (P(first), P(top 3), P(class) under the weight distribution) goes into Venture Frame now. Outcome likelihoods go into VEE only after an out-of-time backtest beats the base-rate Brier score and calibration holds.

**Owner's decision (25 November):** skip all second- and third-person work for now (DD2, the blind second rater, and real decision logs). First build a structured, trustworthy, partly automated and statistically tested weighting, then share it with a venture firm for review.

**The eight planned deep dives**, and what happened:

| DD | Topic | Outcome |
| --- | --- | --- |
| 1 | Decision-confidence probabilities | Merged (#5) |
| 2 | Second blind rating + α (guard) | Deferred: needs a second person |
| 3 | Structured judgement (Layer 1) | Merged (#6), schema 7 |
| 4 | Shared rubric and censoring-aware reference sets | Merged (#7) |
| 5 | Calibration module (Layer 3) on synthetic data | Merged (#8) |
| 6 | VEE reference cohort, 12-case pilot | Workflow merged (#10); public-data route paused |
| 7 | Revealed preference (Layer 2) | Built on synthetic data (#13, merged 28 Nov); real data deferred |
| 8 | Outcome likelihoods in VEE | Not started (gated) |

Extra work numbered in the Claude Code prompts: the true conviction prior and samples in SMAA-2 (#11, called "DD7" in the prompts), DD8 (the revealed-preference build), DD9 (hands-on test guide), DD10 (fixes and prior-pull analysis), DD11 (trade-off questionnaire), DD12 (evidence classifier). **Note on numbering:** the plan's "deep dive 7" (revealed preference) was built by the prompt called "DD8"; the prompt called "DD7" built the conviction prior.

All the first stack (#5 to #12, plus #14) was merged on 26 November in plan order with merge commits and green CI, including byte identity. A methodology notebook built in chat (Case 2) produced the early findings:
- With only a ranking of the objectives, Wellumio leads in 55% of draws and Upstock in 42%. Upstock's lead depends on Traction getting about 17%.
- Rubric spacing alone changes the rank of 6 of 8 companies.
- A funded-only reference pool understates Traction (30% against a true 40%).
- At inter-rater reliability α ≈ 0.7, an outcome effect β is attenuated by about 23%.

## 8.2 DD1: decision confidence (PR #5, 25–26 November)

Built the *First / Top 3 / Classes* shares with exact Clopper–Pearson intervals (Part 5.8), shown in the app and in a new report section. No method maths changed. The golden report was regenerated with the owner's approval.

**The finding that drove everything after.** With weights the only uncertainty, Upstock's first-place share depends almost entirely on how the weight uncertainty is written: **100%** (typed intervals), **93%** (Dirichlet κ = 20), **74%** ("unknown", any split equally likely) or **42%** ("ranking only"). Same data, same company. So the weight uncertainty has to be a recorded judgement, not an author's guess.

## 8.3 DD3: structured judgement (PR #6, schema 7)

**What is stored.** A weight profile may carry an **elicitation record**: who gave the judgement and when, a **conviction** level (high, medium, low), for each sibling group an **order** (best first, no ties), optional AHP answers, and one **reason** per child in the person's words. The swing ratings stay the judgement of record; everything else is derived and never stored.

**The check** (read-only), per group: swing weights; rank-order-centroid (ROC) weights for the stated order on the same footing; pairs where the order contradicts the ratings; an AHP cross-check (priorities, CR, most inconsistent triad); the largest swing-versus-AHP gap (above 0.10 asks for a second look); missing reasons; a suggested order.

**Two proposals**, each a complete SMAA-2 section a person can apply:
- **Conviction:** each nonzero rating r becomes the interval [r(1 − h), r(1 + h)] with h = 0.15 / 0.30 / 0.50 for high / medium / low. Children rated 0 are held.
- **Ranking only:** a `ranking` group in the stated order.

A **preview** shows decision confidence under the current uncertainty and under each proposal before anything is applied.

**How wide conviction bands really are (the κ calculation).** Because ratings are normalised inside the group, the resulting weights move less than the ratings do. The project matched each band to a Dirichlet distribution, the standard distribution for a set of shares that sum to 1. A Dirichlet(κ·w) has mean w and variance `w_i(1 − w_i)/(κ + 1)` per component, so a larger κ (concentration) means tighter weights. Matching variances:

`κ = mean over components of [ w_i(1 − w_i) / Var(q_i) ] − 1`,

where `q_i = x_i / Σ x` and each x_i is drawn uniformly from its band. On Case 2's top level (ratings 90 / 100 / 60 / 50, so stated weights 0.30 / 0.33 / 0.20 / 0.17):

| Conviction | Rating band | Weight s.d. | κ (checked here by simulation) |
| --- | --- | --- | --- |
| High | ±15% | 0.014–0.022 | 555 |
| Medium | ±30% | 0.028–0.045 | 136 |
| Low | ±50% | 0.048–0.076 | 47 |

**Even "low" conviction is a confident statement about the weights.** A partner unsure of magnitudes but sure of the order should use ranking only.

**Results on Case 2.** Upstock first: 93% stated, 85% / 82% / 76% under high / medium / low conviction, 40% under ranking only.

**Proof.** Matches theory and an independent rejection sampler; a NumPy replica of SMAA-2 within 99.9% intervals; 969 of 969 earlier outputs byte-identical; 15 of 15 mutants killed.

## 8.4 DD4: reference sets version 2, outcomes that respect what was not watched (PR #7)

**The problem.** If a company's outcome is unknown, counting it as a failure is wrong; so is counting a company that was only watched for 12 months as having "no event in 36 months". This is **censoring**, the standard problem of survival analysis.

**Version 2 adds** named outcome definitions with a window (for example "verified priced Series A or later within 36 months"), and per case one status:
- `event` (it happened, with a date),
- `competing_event` (something else ended the story first, for example closure before Series A),
- `no_event` (watched through the whole window, nothing happened),
- `censored` (watched only to a date, `observed_through`),
- `unknown` (no follow-up at all).

Partial dates (`2024`, `2024-Q2`, `2024-06`) are allowed; the snapshot guard uses the latest day a partial date could mean. Every rating says whether it is `proposed` or `reviewed`.

`mcda reference-cases outcomes` reports counts by status, the event share among fully observed cases with a Clopper–Pearson interval, the range over all cases (as if every unknown were an event or a non-event), and rating coverage per criterion.

**The VEE bridge** converts VEE's cohort audit into a version 2 set, mapping only exact rubric equivalences and marking every rating proposed.

**Real run on VEE (55 entries):** 2 events, 1 competing event, 13 no event at 36 months, 6 censored, 33 unknown. Observed share **2/16 = 12.5% (95% interval 1.6–38%)**; over all 55, anywhere from 2/55 to 41/55 depending on the unknowns. VEE rates only 2 of Venture Frame's 17 labelled criteria (both mandate gates), and none of those ratings is reviewed. **Coverage, not modelling, is the bottleneck.**

## 8.5 DD5: calibration on synthetic data (PR #8, Layer 3)

**Question:** given a partner's stated weights and past cases rated on the same criteria with observation-aware outcomes, which weights fit the outcomes, and how far does the evidence move them from what was stated?

**Score.** For case i, using only the leaves it rates (`R_i`), renormalised:

`s_i = Σ_{j∈R_i} w_j v_ij / Σ_{j∈R_i} w_j`.

A case enters only if it rates at least half the compared leaves. Missing leaves are dropped, never zero. (Integrating over a guessed label distribution was considered and rejected: it would invent ratings the set does not state.)

**Outcome model: a constant hazard.** A *hazard* is the instantaneous rate at which an event happens. Within the window (rescaled to [0, 1]), case i has hazard

`λ_i = exp(α + β s_i)`,

so a higher score means events come sooner when β > 0. Each status contributes to the log-likelihood:

| Status | Contribution | Plain meaning |
| --- | --- | --- |
| event at time t | `log λ − λt` | it happened at t |
| event on a partial date [a, b] | `log(e^{−λa} − e^{−λb})` | it happened sometime in that interval |
| no event | `−λ` | it survived the whole window |
| censored at c | `−λc` | it survived at least to c; after that, unknown |
| competing event at t | `−λt` | censored at t (cause-specific hazard) |
| unknown | excluded | assumed missing at random |

**Why censoring matters (the key synthetic finding).** On synthetic data with a planted β = 3.0, the censoring-aware fit recovered it. **Dropping censored cases gave about 5; counting them as failures gave about 1.** Both shortcuts are badly biased.

**Prior: a nested Dirichlet centred on the stated weights.** Each sibling group's free children get `Dirichlet(κ_g · w0_g)`, with κ_g moment-matched to the partner's conviction as in DD3 (555 / 136 / 47 on Case 2's top level). So the prior mean of every weight is exactly what the partner stated, and conviction sets how hard the data must work to move it. Other priors: α centred on a stated base rate of 15% (`α ~ Normal(log(−log(1 − p0)), 1.5²)`), and `β ~ LogNormal(0, 1)`.

**Why β must be positive.** The value functions already say which direction is better on every leaf. A negative β would read "lower value is better" on every leaf at once, and near β = 0 the weights would not be identified at all. A positive β states the one assumption needed.

**What can be identified.** Only contrasts on leaves whose values vary across cases. A leaf nobody rates moves only by the prior. Two leaves whose values move together are identified only in their sum.

**The sampler (own NumPy code, no PyMC).** Markov chain Monte Carlo (MCMC) explores the posterior by a random walk that is more likely to step toward plausible weights. Here: adaptive random-walk Metropolis within Gibbs blocks (one block per weight group, one for α and log β), four chains, 2,000 warm-up and 3,000 kept iterations per chain, thinned to 4,000 stored vectors. The intercept is centred to remove its correlation with β.

**The convergence gate.** Two standard diagnostics decide whether the chains can be trusted:
- **R̂ (split R-hat, rank-normalised):** compares the spread within each chain with the spread between chains. If all chains have found the same distribution it is close to 1. Gate: below **1.01**.
- **Bulk ESS (effective sample size):** how many independent draws the correlated chain is worth. Gate: at least **400**.

A run that fails either is labelled *not converged* and writes nothing. The thresholds are constants, not options.

**Output.** A `weight-samples` v1 sidecar, only for a converged run, carrying a fixed label: "Calibrated weights describe what fitted the reference set's outcomes under the stated model; they are not a forecast for any alternative." The API and app never import this module (a test enforces it).

**Synthetic proof.**
- Recovery error falls with data: 0.111 / 0.082 / 0.056 / 0.021 at N = 50 / 150 / 500 / 2,000 cases.
- 90% intervals covered the truth 0.879 of the time (99% interval 0.820–0.924).
- **Simulation-based calibration (SBC)** passes. SBC draws a "true" parameter from the prior, simulates data, fits, and records where the truth falls among the posterior draws. If the method is correct, those ranks are uniform.
- 101 tests; 22 of 22 mutants killed.

**Real VEE data:** `fit` refuses (0 reviewed ratings). The diagnostic posterior equals the prior, which is the honest answer.

**At N ≲ 150 cases the outcome prior dominates.**

## 8.6 The conviction prior and sampled weights in SMAA-2 (PR #11, schema 8)

DD3 promised a true Dirichlet(κ·w) conviction but SMAA-2 drew everything through quantile functions and had no portable gamma quantile. DD5 now produced weight vectors as data, so:
- `mcda calibrate prior` draws exact Dirichlet(κ·w0) per group and writes `weight-samples` with `basis: "prior"`.
- SMAA-2 gained a `samples` weight source: with S samples and N draws, S ≤ N uses distinct vectors (a partial Fisher–Yates shuffle on a separate stream, so the main stream is untouched); S > N only with `resample`, and every output says so.
- Schema 8 only for saved samples configurations. 969 of 969 outputs byte-identical.

**Finding:** on Case 2, the true Dirichlet gives the same decision confidence as the DD3 bands at the matching conviction (no move larger than 3× sampling noise). **Only ranking-only changes conclusions.** So the real question is how much partners know beyond the order of their criteria.

## 8.7 DD6: reference rating, and the reachability pivot (PR #10)

**Workflow:** a `rating-proposals` v1 sidecar (proposed labels, each with one dated public source, a locator and an excerpt of at most 25 words; "not enough evidence" is a proposal of its own). `packets` writes per-case packets **without any outcome information**; `review-sheet` writes a CSV and a companion page; `import-reviews` writes only accepted and edited rows into a new reviewed set, atomically and idempotently, and never changes an existing reviewed rating without `--replace`. Leaks found in the packets were closed.

**Pilot** (seed 20261126, 12 of 55 VEE cases): 48 team-criterion proposals, 15 labelled, **33 "not enough evidence" (69%)**; 6 of 12 cases had no usable dated public source. Review flags: Scoop (personal-use licence), a TamoRx PDF created after the snapshot (reject), and a model-knowledge leak reported by the proposer.

**Reachability rule** (fixed before looking): continue on public data only if at least 6 of 12 pilot cases could reach 7 of 14 rated criteria. **Result: 1 of 12** (optimistic bound 5 of 12). So Layer 3 on NZ public data would be capped near 25 entering cases and stay prior-dominated. **The plan pivoted to Layer 2: a fund's own decision log is the informative data.**

## 8.8 DD8: revealed preference from a decision log (PR #13, Layer 2)

**Model.** For decision i with score `s_i` (same renormalised score as DD5):

`P(accept_i) = σ(α + β (s_i − 1/2))`, with `σ(x) = 1/(1 + e^{−x})`.

This is logistic regression on the score. β is the change in log-odds from the worst possible alternative to the best. Priors: the same nested Dirichlet on weights; `α ~ Normal(logit p0, 1.5²)` with a stated base accept rate p0 (0.3 in the bench), recorded and never fitted silently; `β ~ LogNormal(log 8, 1)`, so a typical decider at p0 = 0.3 accepts about 1% of the worst and 96% of the best alternatives.

**Alternatives considered:** probit (nearly the same), a hard threshold (cannot explain any inconsistent call), conditional logit over choice sets (right only if logs record which alternatives competed for one slot), and a lapse mixture (left for a real log that shows the need).

**What it cannot identify.** A log of only accepted deals identifies nothing (the method refuses logs with no declines or no accepts). Selection on which deals arrived is fine; selection on the decision is not. Inconsistent calls act as label noise and attenuate β. Criteria the decider weighs but the model lacks bias the fitted weights. **Partners are never averaged:** one fit per decider, unless pooling is explicitly stated.

**Synthetic proof:** weight error 0.085 / 0.034 / 0.010 at K = 50 / 200 / 2,000 calls; 90% coverage 0.886 (99% interval 0.83–0.93); SBC passes. With 20% of labels flipped, β fell from 11.6 to 5.7 (planted 10) and weights were pulled toward the stated ones. A multi-seed test fixed in advance then passed at 176/200 = 0.880 coverage; but β under 20% noise covered the truth in only 13 of 40 runs: **messy calls still reveal what partners weigh, not how sharply they decide.**

**The decision-log number.** With a low-conviction stated prior, about 400 clean calls move the weights halfway to the truth and about 800 halve the uncertainty; at medium conviction or with 20% inconsistent calls, 800 is not enough. **A fund would need to supply several hundred to about 1,000 logged calls per decider.** This is a synthetic estimate; the real requirement is unknown.

**Storage** for real revealed weights (`decision-log` v1, `weight-samples` basis "revealed") was approved in principle and then deferred: no infrastructure ahead of data.

## 8.9 DD9 and the hands-on test (26–28 November)

DD9 produced a guided hands-on test (`TRY-IT.md`, about 85 minutes). The owner ran a Mac version on a fresh clone of `main` (`3b3de87`) on 27–28 November. **Every command-line number matched the Linux reference run exactly:** Case 2 first-place share 0.9302 stated, 0.8485 high-conviction prior, 0.7632 low; κ 549–567 high and 46–48 low across seeds.

Friction found: `calibrate prior` on a study with weight ranges wrote a sidecar that `evaluate` then refused (`WEIGHT_SOURCE_CONFLICT`); a flaky save-order test (two saves in one Windows clock tick); and in the synthetic check, some weights missed their 90% intervals, with estimates sitting between planted and stated weights.

## 8.10 DD10: fixes and the prior-pull analysis (30 November)

Merged: the save-order fix (#16, modified-time tie-break, test unchanged, 50 of 50 passes), a clearer weight-source message (#17), and a documentation note on prior pull (#18).

**Prior pull is the prior working as designed.** With κ = 47 and 2,000 cases, interval coverage was 0.885 / 0.69 / 0.54 / 0.43 when the true weights were within total-variation distance 0–0.1 / 0.1–0.2 / 0.2–0.3 / 0.3–0.4 of the stated weights. **A conviction is a claim about distance:** if a partner is confidently wrong, data takes a long time to correct them. (Review note: these pooled intervals treat coupled leaf outcomes as independent, so they should not be quoted with confidence intervals.)

## 8.11 DD11: trade-off questions (PR #19, 30 November)

**Why.** Layer 1 only checks whether a judgement agrees with itself. Trade-off questions give a first-person check that needs no fund data.

**Each answer is a linear constraint.** A question shows two hypothetical ventures that differ on exactly two criteria, one better on the first and worse on the second (PAPRIKA style). Answering "A over B" says `w · (v(A) − v(B)) ≥ 0`: a straight cut through the space of possible weights, discarding the half that disagrees.

**Exact mode: sequential Monte Carlo.** Draw 4,000 "particles" (weight vectors) from the prior. After each answer, keep the particles that satisfy it, resample back to 4,000, and rejuvenate with 20 sweeps of random-walk Metropolis that never leave the allowed region. **Noisy mode** allows mistakes: `P(A over B) = σ(β w · (v(A) − v(B)))`, `β ~ LogNormal(log 20, 1)`, fitted with the calibration sampler and its gate.

**Question choice:** the question whose answer splits the particles closest to 50/50 (never one already implied). **Stop** after 30 questions or when every venture's P(first) has stopped moving beyond sampling noise.

**Conflicts:** an answer that leaves no particle is reported with the earlier answers it contradicts (checked exactly by vertex enumeration on the simplex).

**Break-even weights, anchors and a reference profile** (Parts 3–4 of DD11): break-even sentences and the nearest change (Part 5.4); anchors that name the actual worst and best venture on each criterion ("from Kea's level to Upstock's"); and a literature reference profile with ordinal statements only: *stated by VCs* (Gompers, Gornall, Kaplan and Strebulaev: team above business) and *outcome-predictive* (Jang and Kaplan, 2025: team matters most for early funding, market and product for later outcomes).

**Pre-registered result: the bar was missed.** On Case 2 with 40 planted truths, adaptive exact mode reached a median L1 error of 0.199 after 15 questions against 0.353 for the ranking prior alone: **ratio 0.564 against a pre-registered bar of 0.5**. It reached half at 20–25 questions. Adaptive beat random questions at every count. Coverage held with truthful answers, but exact mode did not catch random slips (coverage fell to 0.63 and 0.46 with 10% and 20% flipped answers), while noisy mode kept 0.92–0.96. Against a wrong conviction, 30 answers halved the error but did not restore coverage.

**The owner's own 20 answers (1 December).** The owner answered the 20-question sheet using five AI-written investor personas (T, F, M, C, R) plus a consensus column, knowingly, planning to revise after expert review. Answers with at least 4 of 5 personas agreeing were kept (14); 3 of 5 were skipped (6). Findings: with the Technical/IP ranking prior the 14 consensus answers conflict at Q15 (the committee puts market above team); with a flat prior they fit but weights are weakly identified. Personas T and F are jointly inconsistent: no additive weights reproduce them. M, C and R fit. Upstock stayed first in every fit (0.85 consensus, 0.95 M, 0.98 C, 0.71 R). **These are simulated answers: never saved as a partner's weights, and personas are never averaged.**

## 8.12 DD12: the evidence classifier (outside the repository)

**Task:** read an evidence snippet and a criterion, then say which rubric rung it supports, or abstain. The unit of labelling was (snippet, criterion), split by company to avoid leakage, with abstention, calibration and a pre-registered bar.

**The ladder** (all offline, open weights): keyword rules → TF-IDF + logistic regression → sentence embeddings + logistic regression → zero-shot NLI → (Laya fine-tuned, local LLM: not run).

**Labels:** the owner reviewed an AI-proposed sheet of 310 rows. **289 of 310 (93%) were "not enough evidence"**; only 21 carried a rung, on 6 criteria, and 0 on team or founder criteria.

**Result: no rung beats the baseline.** On the 21 informative rows: TF-IDF + logistic 0, embeddings + logistic 0, zero-shot NLI 2. A classifier that always says "insufficient" is right 93% of the time, so accuracy is a trap; the bar required beating both baselines.

**Lesson: the problem is data, not models.** Public snippets seldom contain rubric-level evidence. A better design (from the explainer page, an assessment) is two-stage: first retrieve passages that bear on a criterion (many positives, so it can be evaluated), then propose a rung with a quoted span that is mechanically checked against the source, then an analyst reviews and the time is measured.

---

# Part 9. How the work is verified

The project's credibility rests on being able to show that every number is what it claims to be. The verification machinery is unusually heavy for a one-person prototype, by design.

## 9.1 Kinds of check

- **Reference reproduction.** Case 1 must reproduce the coursework's printed numbers. Precision is matched to what was printed, never beyond it.
- **Independent oracles.** Key methods are checked against code that does not import the engine: exact crossovers against SciPy's root finder; robustness bands against a separate union-find implementation on 300 generated matrices; the ranking weight kind against a rejection sampler; trade-off constraints against an LP solver on 400 random pairs; the nearest weight change against an LP on 300 cases; SMAA-2 with Dirichlet weights against an independent NumPy replica.
- **Property tests with fresh seeds.** These found a real numerical defect in Stage 2A: cancellation when one weight nears 1.
- **Synthetic recovery before real data.** Every learning method must recover a planted truth (recovery error, interval coverage, SBC) before it touches a real case.
- **Byte identity.** `scripts/byte_identity.py` regenerates 969 engine outputs and checks they are byte-identical to a pinned commit. Every feature up to the 4 December baseline kept 969 of 969. CI compares Linux and Windows manifests.
- **Golden reports.** The Case 2 and supplier-qualification HTML reports are regenerated byte for byte in the test suite. Regenerating a golden needs owner approval; the report command refuses to overwrite, so goldens are generated to a fresh path, compared, then copied.
- **Mutation testing.** `scripts/mutation_check.py` deliberately breaks the code (flip a sign, drop a term) and checks that some test fails. 767 of 767 mutation anchors are valid; groups such as SMAA 15/15, sorting 18/18, reference cases 32/32, PROMETHEE 17/17, calibration 22/22, revealed 16/16 were killed in full. The full unmutated control took 71.75 minutes, so the full campaign runs locally, never in CI.
- **Pre-registration.** For experiments (DD11, DD12, VCBench, the synthetic panel), the question, metric, seeds and success bar are written and committed before the first run, and never changed afterwards. Deviations are appended with dates.
- **The number gate** (learned 2 December). Any change larger than 10⁻¹² to a stored, tested or displayed number, or any change to a rank, class, mandate result or rank-range group, means stop. Changes ≤ 10⁻¹² are floating-point noise: never committed, and the stored file is restored. The historical `decision.json` stays byte-identical to `73a1c27`.

## 9.2 Scale (from the repository's records)

The baseline before the analyst-screen update (4 December, Python 3.12, macOS): 2,811 Python tests passed, 21 skipped (native-Windows only), 10 slow tests deselected; 969 of 969 outputs byte-identical; 766 of 766 mutation anchors valid. CI runs Python and frontend checks on Linux and native Windows, browser workflows, slow statistical tests in their own job, and cross-platform byte identity.

## 9.3 The review day (2 December)

A full review prompt ran four phases: **V** (run and verify everything), **P** (trace the work against the 25 November plan), **R** (six lenses: VC partner, CTO, statistician, analyst, hiring reviewer, claims auditor) and **F** (the end-to-end flow).

- **Phase V found 7 blockers (S1)** on `cbf1960`: a mutation control failure, two dependency advisories, the Scentian rating above its source, an Upstock source-age statement and two README claims. Fixed in #28 (public wording: decision confidence is a share of draws, not a probability of success), #29 (advisories), #30 (Scentian source).
- **Mutation drift found.** An anchor guard discovered **5 stale mutants** whose target code had changed since #11, DD3, DD4 and #27; because the full suite had not completed since 25 November, nobody had noticed. They were re-anchored and the guard now runs in Linux CI (#32). This is a good engineering story: the review caught silent drift in its own testing harness.
- **An over-correction was caught in chat:** a "pending review" label had hidden the "71 of 128" honesty line, and "Human review date" overstated an illustrative self-review. Fixed in #33.
- **Result:** 0 blockers, 7 open S2 items (all questions for experts, not code defects), 7 S3 tidy-ups. Lens scores: weakest **VC time saving (2/5)**; strongest **reproducibility (5/5)**.

The seven expert-agenda items: the meaning of the conviction words; the sample-size claim is synthetic only; DD10's pooled intervals treat coupled outcomes as independent; the operating design for fund data; unmeasured entry cost and decision benefit; one-person maintenance; architecture contract tests.

---

# Part 10. The research landscape and where Venture Frame fits

## 10.1 The theme

Data-driven VC decision support breaks into four separate questions: **what do we know** (evidence), **how does it fit the thesis** (MCDA: Venture Frame), **who faced similar circumstances** (historical analogues: VEE), and **what trajectories are plausible** (probabilistic outlook). Being aligned with a thesis is not the same as being similar to a winner, which is not the same as being likely to hit a milestone. The core empirical lesson: **AI for processing information (classification, extraction, screening) is far easier to justify than AI for predicting outcomes.**

## 10.2 Sources checked (27 November and later)

- **VCBench** (arXiv 2509.14448): 9,000 anonymised founder profiles, about 9% labelled successful (exit or IPO above US$500M, or raised more than US$500M). Metric F0.5. Leaderboard on 27 November: best ensemble F0.5 37.9; tier-1 VCs 10.7; Y Combinator 8.6; random 9.0.
- **Ihlamur, *When Career Data Runs Out*** (arXiv 2604.00339): shows signal limits in founder data.
- **Jev** evaluation (arXiv 2609.37647, 37 datasets): strong and calibrated on many classification tasks, but all models struggle with noisy labels and rubric judgements.
- **Laya** (Apache-2.0, about 0.4B, ModernBERT-large, 1,024 tokens): outputs probabilities, a conformal prediction set and abstain/route flags; trained for four non-VC workflows; the card says it is over-confident.
- **Bonelli, *Data-Driven Investors*** (Review of Financial Studies, 2026): VCs that automate screening drift toward startups resembling past deals and back fewer rare major successes (about 2.5 percentage points, roughly 17% of the base rate). This is the main design risk for any similarity tool.
- **Gompers, Gornall, Kaplan and Strebulaev** (NBER w22587; JFE 2020): VCs say team matters more than business.
- **Jang and Kaplan, *Venture Capital Start-up Selection*** (NBER w33483, 2025; 8,000+ deals at one US fund): team best predicts early funding; market and product explain larger rounds and long-term outcomes; VCs may overweight team.
- **Botelho and Wang** (SMJ, 2026): 26,000 GPT evaluations of identical pitches with only founder names changed.
- Several other references in an imported summary (Flyvbjerg, Startup Cartography, the 537× speed ratio paper, firm tools such as EQT Motherbrain) were **not opened**, and must be checked before being quoted.

## 10.3 What this means for Venture Frame

1. **Coverage is the bottleneck, not modelling.** Learning-to-rank and outcome models need data that do not exist in NZ yet. New Zealand has about 166 deals a year, too few to train a success predictor.
2. **Layer 2 is the informative data.** The concrete ask of a fund is a decision log.
3. **Evidence classification should abstain.** With 69% (pilot) and 93% (DD12) "not enough evidence", selective classification (abstain and route to a human) is the right framing; report coverage-risk curves, Brier, ECE and analyst minutes.
4. **Show distance to precedents, not only matches** (Bonelli).
5. **Forecasting claims stay synthetic.** Survival and quantile models are not identifiable with 2 events. The honest output of reference-class forecasting here is a wide interval, and that is a feature. The NBA comparison breaks on data density.
6. **VCBench is a different question.** It predicts mega-outcomes from founder profiles with an enriched 9% base rate; VEE's label is a verified priced Series A+ within 36 months. Never compare scores across them, and never build a founder-scoring model on thin NZ data (and anonymisation is meaningless in a 55-company NZ pool).
7. **Where Venture Frame can do better than published work:** a point-in-time, censoring-aware NZ reference set with an explicit leakage rule; an evidence → rating → MCDA chain with provenance instead of profile → black-box score; selective prediction with coverage reported; human-against-model comparison against a fund's own decisions.
8. **A Bayesian example checked out:** prior 20%, likelihood ratio 3 → posterior 42.9% (odds 0.25 × 3 = 0.75, so 0.75/1.75). Priors and likelihood ratios must be presented as elicited, not measured.

## 10.4 Features borrowed from global VC tools (shortlist, 3 December)

Filtered from a 67-page *VC Due Diligence Landscape* report:

| # | Feature | Borrowed from |
| --- | --- | --- |
| 1 | Precedent panel: how past NZ companies looked at this stage, with an explicit "no close precedent" state | Bluepoint Partners LATTICE AI (Korea); caution from Bonelli |
| 2 | Pre-committee brief: 3 for, 3 against (by weighted contribution, cited), what flips the rank, founder questions | B Capital Bee Hive; Sugar Capital Arthur; Enterprise Angels; Kakao Ventures |
| 3 | Feasible weight ranges and a contradiction finder (prior-free linear programming) | UTA-GMS (Greco, Mousseau and Słowiński 2008); Siskos and Zopounidis 1991 |
| 4 | Stage-gate decision log with re-review triggers | Kakao Ventures; Jang and Kaplan; Correlation Ventures |
| 5 | Point-in-time evidence stamp | VCBench; Electric Capital; InnoForest |
| 6 | NZBN company ID crosswalk (renames such as Pollsport → NextPlay break name joins) | MBIE NZBN API |
| 7 | Name-swap check on AI-proposed ratings | Botelho and Wang 2026 |
| 8 | Decision-confidence stress scenarios and a five-reader check | Lahdelma and Salminen 2001 |
| 9 | Open-cell priority: which missing rating matters most | Velocity score bounds |

Left out on purpose: founder success scores (different unit, personal-data risk), industrial-scale sourcing, LLM memos inside the app, investor-facing chat (at least one NZ firm already ships one), and talent graphs. A December build plan sequenced these (Part 17); none of them had been merged by 10 December, because the Velocity case and the two experiments took priority.

---

# Part 11. The Velocity case in depth (the second showcase: pre-seed with unknowns)

## 11.1 Why Velocity

On 4 December the author added a case on the six podium teams of the University of Auckland's **Velocity $100k Challenge** (2025 and 2026) and made it the **primary case**, because the author is most confident describing those ventures. An external review had argued that Case 2 should lead; the author disagreed and kept Velocity first, with Case 2 secondary. The author also sees thin-evidence early ventures like these as **the main purpose** of Venture Frame's judging, compared with older companies with long histories, and wanted external market and sector research per venture.

**Disclosure.** The author was CEO of the 2026 Velocity Student Leadership Committee, which presented the 2026 challenge with the university's Centre for Innovation and Entrepreneurship. The case uses public sources only and no information from running the programme. The ventures were not contacted. Award placement records the competition result and does not establish investment merit.

**The six ventures:**

| Cohort | Place | Venture | Later name (status) |
| --- | --- | --- | --- |
| 2025 | 1 (NZ$25k) | IVF Decision Support Tool | WyldBloom (continuity lead) |
| 2025 | 2 (NZ$15k) | Deployable Space Optics | Deployable Dynamics (continuity lead) |
| 2025 | 3 (NZ$5k) | Pollsport | NextPlay (confirmed by the university) |
| 2026 | 1 (NZ$30k) | Scentsation | |
| 2026 | 2 | Tango | |
| 2026 | 3 | Automated Breast MRI Reporting | |

## 11.2 Four builds, in order

**(a) Award-day snapshot (#34, built on an assistant-created branch and finalised 4 December).** Ten criteria, 36 of 60 ratings entered, 24 open. 37 unreviewed claims from 5 sources, all dated on or before the cutoffs. Open Questions: 97 (24 blocking). **The engine withheld the ranking** under both profiles while 24 ratings were open. That refusal is the product working, and it is the harder design decision to defend. A finding: IVF Decision Support Tool and Deployable Space Optics had the same draft rung on all seven rated criteria, so award-day evidence could not separate them.

**(b) All-winners evidence view (#34, revised in #35).** A second, clearly labelled project, built by a script. It started in #34 as an evidence-only view; #35 changed its rule so that all six winners appear, keeping only criteria every venture has a rating for: 4 criteria (team coverage, problem significance, solution viability and readiness, buyer and route to market). Nothing is invented; the script computes which criteria survive. Results under Technical: IVF and Space Optics tie first at 0.3125, Pollsport 0.1875, and Scentsation, Tango and Breast MRI tie at 0.0000 (their kept ratings are all the lowest rung: a low score on existing ratings, not a missing value). Under ranking-only weights, the leading pair are first in **100%** of draws, every venture keeps the same rank in all 10,000 draws, because each venture is at or above the next on every kept criterion: **the 100% is dominance, not confidence.**

**(c) December 2026 snapshot (#36, merged 5 December).** Tried three *Sector conditions* criteria (segment growth, funding climate, path-to-market burden) as conditions in each venture's market as of 4 December, not forecasts. **None met the evidence bar for all six** (no independent second source for Scentsation's growth; no period-on-period funding reports for scent marketing or sleep devices; regulator pages unreadable at that build). Pollsport's readiness rose one rung and it joined the tie at 0.3125. Had segment growth entered alone, it would have carried the whole sector weight and put Breast MRI first under Commercial on a single growth band: a warning about thin criteria.

**(d) Analyst assessment (first build, 4 December, merged with #36 on 5 December; since updated by rubrics v2 and v3, see 11.3).** An analyst review found the reduced view insufficient for a real decision:
- The question had drifted from "which venture deserves diligence?" to "what can be documented at prizegiving?"
- The Velocity "problem significance" scale measured validation depth rather than the underlying need; "viability" had become "readiness".
- **The weakest-covered venture determined the model**: the December all-winners comparison kept 4 of 13 criteria.
- **Deleting criteria silently changes weights**: Technical's Team coverage grows from 8.3% of the full model to 37.5% of the reduced view.
- Public silence was easily read as weakness.

The model audit (`audit_model.py`) kept all weights and varied only the missing ratings: the full December model had 48 of 78 cells rated, and no strict pairwise order could be certified under any profile.

So the owner chose a **hypothetical generalist NZ pre-seed/seed fund** mandate (4 December) and a rebuilt rubric:
- **Nine criteria in four branches.** Team: domain and delivery expertise, team coverage. Problem and solution: problem significance (the need itself) and comparative solution advantage, kept separate from customer commitment and maturity. Market: buyer and route to market, scalable unit economics, reachable opportunity. Traction: technical execution maturity, external customer commitment.
- **Every five-level scale maps to 0 / 0.25 / 0.5 / 0.75 / 1**, with written rungs (for example External customer commitment runs from "Documented user discovery" to "Repeat paid uptake or renewals evidenced").
- **Profiles** (illustrative analyst proposals, not partner elicitation): Generalist 25/30/25/20; Technical 30/35/15/20; Commercial 20/25/30/25. Within groups: expertise:coverage 3:2; need:advantage 1:1; buyer:economics:opportunity 2:2:1; maturity:commitment 2:3.
- **Why those numbers** (from the design note): Team gets a quarter without letting academic credentials dominate; problem and solution 30% because unmet need and a comparative proposition are central before revenue exists; Market gives 20 points to buyer access and economics and only 5 to reachable scale, so a broad headline market cannot dominate; Traction gives 12 points to external commitment and 8 to maturity, avoiding a simple reward for whichever sector deploys fastest.
- **38 sourced draft judgements and 16 explicit unknowns.** Economics and reachable opportunity stay unknown for all six; no market estimate is invented for comparability.
- **Results are attainable ranges** (Part 5.12): no strict order certified under Generalist.
- **Each venture gets a commercial brief:** thesis, published-evidence summary, main falsifier, proposed action and evidence request. IVF, Space Optics and NextPlay have focused diligence leads; the other three have specific validation work. These are analyst actions, not a numerical ranking.
- Disclosed overlap: a named development partner can inform both buyer access and customer commitment; a future elicitation should check preferential independence before giving both high weights. Regulatory, IP, cap-table and capital-to-milestone questions stay as diligence gates, not scored again.

Example diligence questions from the briefs: IVF ("does the decision-support workflow improve how embryologists work across clinics?"), Space Optics ("how much technical and commercial risk remains between ground qualification and paid mission use?"), NextPlay ("does audience engagement repeat across events, and can it support sponsor or broadcaster renewals?").

**Take-away:** the two main cases are the same machine meeting different amounts of evidence. Thin evidence tells you what to ask; denser evidence tells you how to decide. Both are honest.

### 11.3 Mid-December refinements (#41–#55)

Between 11 and 15 December the Velocity analyst case moved from its initial 38/16 build to an owner-reviewed, second-place showcase behind Case 2:
- **Rubric v2 (#41, 11 December):** rewrote the nine scales for pre-seed evidence so rungs 1–5 all occur, yielding **42 rated cells and 12 explicit unknowns** (economics and reachable opportunity) with disclosed judgement rungs for a separate judgement reading, and certifying two tiers under Generalist.
- **UI and wording (#43–#46, #51):** Results opens directly on Analyst view with a range chart on `[0, 1]`, alternatives listed by score floor (`listing_order`, Breast MRI first), and missing ratings shown as a blue **12 unknown** state rather than an error; Case 2 leads the README/landing page and Velocity follows second.
- **Weight reasons, memos and owner review (#49–#50, #53–#54):** added one-line reasons and conviction (`high`/`low`/`medium`) in `weight_reasons.json`, generated printable **Screening memos** (`cases/memos/velocity/`), and recorded the owner's claim-by-claim review on 15 December (`reviews.json`: 40 accepted, 2 corrected) plus **rubric v3** for solution advantage and buyer. The 8 second-source claims remain unreviewed supporting drafts because the engine accepts one claim per cell. Updated Generalist attainable ranges: **Automated Breast MRI Reporting** 0.4375–0.5875, **Deployable Space Optics** 0.4250–0.5750, **NextPlay (Pollsport)** 0.4200–0.5700, **IVF Decision Support Tool** 0.3500–0.5000, **Tango** 0.2200–0.3700, **Scentsation** 0.1750–0.3250.

---

# Part 12. Experiments beside the product

On 4–5 December the owner wanted deeper data and AI engineering tested **without touching the product**, and a synthetic NZ dataset like the one VEE uses for its method lab. Both live in `experiments/`, which the engine, API and app never import (a boundary test enforces it), with their own environment and no data in the repository.

## 12.1 VCBench founder baselines (PR #37, merged 10 December)

**Data.** The public VCBench file: 4,500 founders, 405 successes (9.0%); a private file of 4,500 without labels. Both live only in `$MCDA_DATA/vcbench/`; the loader refuses any path inside the repository. The owner supplies them locally.

**Protocol, frozen 5 December before any model ran.** Base seed 2026120501; 5 repeats of stratified 5-fold cross-validation; every fitted step (vocabulary, scaler, temperature, threshold) inside the training fold only; nested threshold for F0.5; temperature scaling; a paired founder-bootstrap interval on the difference in average precision (AP) against a reference baseline; a model "beats" the baseline only if that interval is above zero. The private file is never used to fit or choose anything.

**Data checks found one real trap:** the public file is **sorted by label in blocks**, so any order-sensitive step leaks. Near-duplicates were rare (about 1.5% of founders, almost all negative). Founders cannot be linked to companies, so co-founder leakage cannot be ruled out. Missing exits fields carry a lower success rate than present-but-empty ones, so missingness is itself informative.

**Results (AP; base rate 0.09):**

| Rung | Model | AP | Beats baseline? |
| --- | --- | ---: | --- |
| — | Majority class | 0.090 | — |
| 1 | Industry prior | 0.167 | no |
| 1 | Structured features, logistic regression | 0.248 | no |
| 1 | Structured, gradient boosting | 0.212 | no |
| **ref** | **TF-IDF + logistic regression (C = 2)** | **0.289** (F0.5 0.337, AUC 0.763) | — |
| 2 | Tuned TF-IDF LR / linear SVM | 0.286–0.288 | no |
| 3 | bge-small sentence embeddings + LR | 0.249 | no |
| 4 | Zero-shot NLI (DeBERTa-v3-large) | 0.143 | no |
| 5 | Laya as shipped | 0.105 | no |
| 6 | Laya fine-tuned | prepared, not run | — |

**Verdict: no rung beats TF-IDF + logistic regression.** Checks on the top models: removing **industry** costs every model 0.04–0.05 AP, more than anything else. Swapping only the school-rank band flips a quarter to a third of the structured model's flags (**proxy risk: school rank and big employers**). The embedding model is fragile to formatting (a bullet layout flips 10% of its flags). Zero-shot NLI's beliefs depend on wording (scores centred at 0.003 for one phrasing and 0.73 for another). **None of this says which founders are good; it says what such scores would reward**, and any use in Venture Frame stays a proposal about which evidence to read next, never a rating.

**Not done:** rung 6 (needs a Kaggle upload), any leaderboard submission. VCBench's terms are still unread, so nothing has been uploaded. VCBench numbers are never presented as evidence about NZ deals.

## 12.2 The synthetic NZ venture panel (PR #38, merged 10 December)

**Purpose.** A fully invented New Zealand venture world with planted rules, so the project's methods (revealed preference, censoring-aware outcomes, trade-offs, classification, the screening pipeline) can be tested at scale against a known truth. **It says nothing about any real company, investor or fund.**

**The generative story (v1, pre-registered).** 1,500 invented ventures founded 2012–2025 and active since 2020; four correlated latent traits (team, problem/solution, market, traction); competing risks for priced funding, closure and exit with small planted coefficients and an unobserved frailty; activity, reporting with delays and quieter reporting by closing firms; template-only evidence snippets at two information rates (25% and 8% informative); three synthetic partners with different weights, noise and finite capacity at semi-annual gates 2020–2025; 36-month follow-up with missing-not-at-random unknowns; artificial names checked against VEE's text so no real name appears. Data writes are restricted to `~/synthetic-nz-out` and refused inside any checkout.

**History.**
- **v1, v2, v2.1 (5–6 December)** were built with an AI coding assistant; an independent review passed v2.1, and work then continued with Claude Code only. v1's acceptance mixed passes and honest failures: revealed-preference recovery passed 5 of 6 bars (with capacity and selection, one partner's weight error 0.309 exceeded the 0.30 bar; without them all errors were 0.03–0.08); hazard recovery failed (weak planted effects and rare exits); a missing-not-at-random demonstration showed known-only follow-up badly distorts estimates; the trade-off bar failed (0.66 against 0.5 for one partner); realism passed 55 of 76 comparators.
- **Gate 3 (v2.1) failed**: projects loaded, but 13,733 missing measurements blocked validation. The owner approved a dated amendment **after seeing the result**; the original failure is kept on record.
- **Block 4 / 4b (7 December):** the replay ran, but **every SMAA-2 screen was blocked by missing public ratings** in all nine cohorts, which the design had predicted. Nothing was fabricated.
- **v2.2 (8 December):** the owner chose to add a synthetic **screener-rating layer** (rating = latent + analyst bias + noise σ, at σ = 0.10 and 0.30). All 54 SMAA-2 runs completed. Spearman correlation between the screen and a later priced round was about 0.13–0.15 in 2020 and 2022 cohorts (intervals about ±0.1).
- **Independent review of v2.2 (9 December): PASS WITH NOTES**, reproduced byte for byte. It found that resolved outcomes depend on the outcome (unreported events become unknown, and top-ranked ventures lose most), that 1.0 first-place shares came from **dominance** (one venture at the ceiling on all 16 criteria), that controls were tested only against zero and were 5 computations, not 6, and that the report wording overstated.
- **v2.3 (10 December)** began with an **erratum** withdrawing the overstated sentences, then made a synthetic-only **oracle check** the main part: against the generator's own truth, the replay ranks better at low rating noise than at high noise in **9 of 9 cohorts** (pooled Spearman difference 0.073 [0.061, 0.087]), every control falls far below the main condition, and the resolved-only outcome used in v2.2 hides 78–83% of true events. Stated rating intervals in standard SMAA-2 turned every dominance 1.0 into 0.24–0.32 (matched width) or about 0.06 (wider): **reported confidence then follows the interval width chosen, not the true noise.** This is built into the generator, not NZ evidence.

**Lessons:** (1) outcome-dependent hiding is the main threat to any backtest on public data; (2) a 100% first-place share needs a dominance explanation before anyone reads it as confidence; (3) stated uncertainty, not true noise, drives SMAA-2 confidence, so the choice of uncertainty must be a recorded judgement (the same lesson as DD1).

**Merge (10 December).** PR #37 merged as `5ec4e91`, the synthetic chain was rebased onto it, and PR #38 merged as `bd9413d` after the owner reviewed the preview and CI was green; the knowledge graph was regenerated once.

---

# Part 13. The sister project: Venture Evidence Explorer (VEE)

**What it is.** A public, sourced comparison library for early NZ ventures: compare a company at its first institutional round with earlier ventures, inspect the sources behind each match, and replay what happened next. Live demo on GitHub Pages; repository `spar473/venture_evidence_explorer` (last merge 23 November). It answers the "who faced similar circumstances?" question.

**Four views:** Company profile (with a Playback date control), Cohort explorer, Scenario lab, Method lab (the estimator demonstrated on a labelled synthetic cohort). The owner chose a figure-led, sports-analytics style with less text, merged the earlier Precedents and Time Machine pages into one Company profile, and kept Partly as the main Time Machine case rather than Supie.

**The entry cohort.** The reference pool is an *entry cohort*: companies at their first institutional seed round, including those that stalled or closed, not only Series B+ survivors (which would bias every comparison). The 21 November audit: **55 confirmed entries, 2 verified Series A or later within 36 months, 1 closed first, 9 observed with no outcome, 10 lost to follow-up, 33 unknown.** The outcome gate stays locked: fewer than 150 companies, fewer than 30 outcomes, coverage below requirement. (DD4's bridge maps the same audit into its own statuses, which is why Part 8 counts 13 "no event" and 6 "censored".)

**The similarity method (pre-registered 22 November, version `general-gower-b1:1`).** A Gower-style similarity over four dimensions with fixed design weights (not fitted): Product and customer 0.35, Market 0.15, Stage evidence 0.30, Funding context 0.20. Within a dimension, only fields observed on both sides are averaged; missing or unknown values never match each other. Controlled vocabularies give partial credit (identical node 1.0, parent/child or meaningful siblings 0.5). Description similarity is IDF-weighted token overlap, with IDF computed only over date-eligible entry snapshots. Admission bars: similarity ≥ 0.35, weighted coverage ≥ 0.35, product-and-customer similarity ≥ 0.25, at least five confirmed fields per venture; keep the top 12; fewer than three qualifying peers means **abstention**. Ceiling, typical and floor peers are chosen with as-of rules, and the subject's own later events sit in a separate reveal block.

**Evidence clocks.** Strict by default: every feature needs a dated source available before the venture's earliest possible entry day, and a current web page with an old date does not count. A lenient mode (labelled) can fill only descriptive fields within 90 days.

**Where it stands.** The strict data gate (15 Partly-eligible peers with five human-confirmed fields) is **not passed** (zero confirmed). On 23 November the owner chose a clearly labelled **provisional preview** using AI-adjudicated field decisions: an AI first reading, a blind Claude second reading of 53 fields, and AI adjudication of 72 fields (61 accept, 7 correct, 3 unsure, 1 reject); 21 archive-based fields have no independent second reading; **human review has not been performed.** With these, 9 Partly-eligible peers reach five fields. Supie has zero qualifying peers on recorded facts; Partly and Halter lack dated entry evidence.

**Link to Venture Frame.** DD4's bridge converts VEE's audit into a `reference-cases` v2 set. The two projects share the NZ focus, the "missing is not zero" rule and the as-of discipline. VEE's synthetic method lab and Venture Frame's synthetic panel follow the same principle: synthetic data shows how an estimator behaves, never what is true about NZ.

---

# Part 14. How the work was run

**Roles.** The owner makes every decision and approval. Claude in chat does research, reviews agent work against the repository, and writes plans and Claude Code prompts. Claude Code (locally, and later in cloud sessions) builds and tests. Other AI coding assistants contributed some work (see `ACKNOWLEDGEMENTS.md`).

**The prompt format that works.** A long, rule-bound prompt with an "Owner notes" block (what is approved and what is not, per branch) and an "Agent instructions" block (ordered phases, stop conditions, and a handoff file the agent must update after every step). The chat then checks the agent's work independently against the repository rather than trusting its summary.

**Practices that emerged:**
- **Incremental handoffs**, because usage limits ended runs partway, and an unattended loop of fresh headless sessions with all state in files.
- **A review workspace** of one worktree per open pull request, so each can be reviewed in an editor.
- **Merge commits, never squash**, for stacked PRs; merge soon after approval and keep one or two PRs open at a time instead of deep stacks.
- **Hands-on testing by the owner** before the next build step.
- **Stop rules** that halt for the owner on any number-gate breach, schema change or failed bar, with standing approvals for diagnostic runs and mechanical lint fixes to reduce round trips.
- **A knowledge graph** (graphify) that agents query before reading code; `graphify-out/` is regenerated whole on each build, so its large diffs are expected.
- **Low-risk work only from a phone:** review and merge, never changes to method maths, schemas or ratings.

---

# Part 15. Decision log (dated)

| Date | Decision |
| --- | --- |
| Oct | Build an independent engine; DECERNS is a functional reference only, never copied |
| 26 Oct | Drop cloud agents for building after the failed overnight run; build locally |
| 4 Nov | Case 2 accepted as proposed; classes neutral ("Prioritise / Monitor / Not now"), never "Invest / Pass"; mandate screened, not scored |
| Nov | Make healthtech the VEE starting sector; use an NZ entry cohort including failures; Partly is VEE's main Time Machine case |
| 17 Nov | Publish Venture Frame as a clean repository; keep the full-history repository private |
| 23 Nov | VEE provisional preview on AI-adjudicated evidence, human review waived for now and adjustable later |
| 25 Nov | Finalise the three-layer evidence-backed weighting plan; skip second- and third-person work for now |
| 25 Nov | Existing method maths stays unchanged; new weight kinds are additive. Partners are never averaged. Every method recovers a planted synthetic truth before real data. Own NumPy sampler rather than PyMC |
| 26 Nov | Approve formats: `reference-cases` v2, `weight-samples` v1, `rating-proposals` v1; approve schema 8. Merge the full stack in plan order with merge commits |
| 26 Nov | Outcome label: VEE's verified priced Series A+ within 36 months. One pooled model across sectors |
| 26 Nov | Reachability rule fixed in advance (≥ 6 of 12); result 1 of 12, so **pivot to Layer 2** |
| 26 Nov | Revealed-weight storage approved in principle, then deferred until a fund shares a log: no infrastructure ahead of data |
| 27 Nov | Open-weight classifiers over Jev (Jev is paid; rule 8) |
| 28 Nov | After the hands-on test: merge #13; fix the save-order flake; reword the weight-source message; analyse prior pull without changing maths |
| 1 Dec | Audience: Venture Frame analysts plus users and investors (more so for VEE) |
| 2 Dec | Number gate (> 10⁻¹² means stop); keep historical `decision.json`; serial Vitest locally |
| 3 Dec | Finish the technical build and understand every method before any expert review; `main` no longer frozen |
| 4 Dec | Velocity is the primary demo (disagreeing with an external review); generalist pre-seed/seed mandate for the analyst screen |
| 4–5 Dec | VCBench data never enters the repository; ML only in `experiments/`; never presented as NZ evidence |
| 6 Dec | Gate 3 amendment approved after seeing the result (disclosed) |
| 8 Dec | Add the screener-rating layer as panel v2.2 with pre-registered noise levels and shuffle controls |
| 9 Dec | v2.3 to start with an erratum and make the oracle check the main part |
| 10 Dec | Merge PR #37, rebase the synthetic chain, merge PR #38, regenerate the graph once |
| 11 Dec | Pre-seed rubric v2 (#41); two named frameworks & whole-team rubric (#42); Case 2 leads the showcase, Velocity second (#43) |
| 12 Dec | Derived evidence tags (**D1**, #48): *Independent source*, *Company-reported*, *Judgement*, *Unreviewed draft*, *Unknown*; weight reasons & conviction (#49); no hosted demo (**D7**, GitHub Pages reports/memos + local laptop demo) |
| 13 Dec | Decision panel reads raw file text so `-0.0` survives the seal (**D2**, #51); unreviewed beats judgement in tag derivation (#51); scope cuts (**D3**: feasible weight ranges, contradiction finder, ranged what-if, panel v2.3 review, feature 8) |
| 14 Dec | Case 2 *claims-shaken* second reading (**D4**, #52); *Screening memo* title & signed Upstock thesis (**D5**, #53); Velocity company names & memos stay public (**D6**) |
| 15 Dec | Owner claim-by-claim review of Velocity + rubric v3 (#54); Case 3 off README & landing page (**D8**, #55) |

---

# Part 16. What has been shown, what has not, and honest limitations

## 16.1 Shown

- The engine computes what it claims: reproduction of the coursework study, independent oracles, 969 byte-identical outputs across Linux and native Windows (`ci.yml`), 767 valid mutation anchors, golden reports, printable screening memos, and claims-shaken and claims-haircut readings of Case 2.
- Decision confidence, robustness bands and attainable ranges are faithful readings of the stated model and uncertainty.
- On synthetic data with known truth, the calibration (DD5), revealed-preference (DD8) and trade-off (DD11) methods recover planted weights with roughly nominal interval coverage, and censoring-aware fitting avoids biases that shortcuts introduce.
- How weight uncertainty is written down changes conclusions far more than the choice between bands and a true Dirichlet.
- Public NZ evidence is too thin for Layer 3 or for rubric-level classification today.

## 16.2 Not shown (do not claim)

- **Nothing predicts success.** No method here has been tested for predictive validity on real outcomes. Five first-round cases and a winners-only cohort cannot establish it.
- **"Validated"** applies only to synthetic proofs: they show the code works, not that the method is right for real partners.
- **The sample-size figure** (several hundred to about 1,000 calls per decider) is synthetic.
- **No independent second rater** has rated any cell, so no inter-rater reliability (α) and no classifier accuracy can be claimed. (Velocity's 42 ratings carry the author's own review of 15 December; Case 2's reviews are the author's own; Case 3 remains unreviewed drafts.)
- **No time saving has been measured.** The weakest review lens was VC time saving (2/5).
- **No outside user** has tested the tool yet (one session planned for early January).
- **Mutation:** no full campaign pass is claimed unless every group finished with 0 survived and 0 invalid.
- DD10's pooled coverage figures should not be quoted with confidence intervals.

## 16.3 Method limitations (from `method-limitations.md` and the reviews)

1. Full compensation: a very poor score can be offset elsewhere (hence the separate mandate check).
2. Preferential independence cannot be tested by software.
3. Weights are tied to scale ranges.
4. Local anchors make scores depend on the set of alternatives (rank reversal).
5. Ordinal mappings are judgements.
6. One-way sensitivity explores one direction at a time.
7. Scores are preference values, not probabilities.
8. No imputation: missing data blocks a point ranking (and now produces ranges instead).
9. Ties within 10⁻¹² share a rank; a numerical lead is not a decisive one.
10. Small alternative sets demonstrate a method but cannot evaluate a decision process.
11. Reproducing the DECERNS study shows agreement with that report, not with DECERNS.
12. Public evidence favours loud companies over quiet ones, and the "nothing public → lowest rung" rule biases against companies that later closed.
13. The ratings in Cases 2, 3 and 5 were drafted with AI assistance. Case 3's still await human review, Case 5's 42 carry the author's own review, and Case 2's 152 accepted claims share one illustrative review; 71 of Case 2's 128 scored ratings rest on judgement alone.
14. Compensatory scoring penalises power-law outliers; say so first to VCs.
15. One-person maintenance.

---

# Part 17. Where things stand on 22 December 2026

## 17.1 State

- `main` = `5ce4e4c` (merge of PR #80). Two GitHub Releases are out: `v0.1.0` (published 18 December on tag `8515f90` with the verified wheel `mcda_studio-0.1.0-py3-none-any.whl`) and `v0.1.1` (published 20 December on tag `70752fc` with `mcda_studio-0.1.1-py3-none-any.whl`), which is the latest. PRs #76–#80 are on `main` but in no release yet.
- **Since `v0.1.0` (#73–#75):** the Windows path fix in the screening-report browser test (#73), the story and roadmap update (#74), and the `v0.1.1` patch release (#75).
- **Review fixes (#76–#80, merged 22 December).** A review of `v0.1.1` found the engine sound and some public wording stronger than the numbers behind it. The fixes change no engine maths, value, rank or class:
  - *Headline wording (#76).* The 97% first-place share had been described as varying only the judgement ratings. The default run also varies 16 market estimates and the top-level swing ratings. The docs now say so, and give the shares per profile (97.20% / 97.87%) and with each partner's weights held (93.94% / 97.95%).
  - *Portable digest (#77).* The pinned SMAA-2 hashes covered the recorded NumPy version string, so a NumPy patch release failed them even when every number was the same. The check now holds that string fixed. No pinned portable hash changed.
  - *Claims-haircut example (#78).* `examples/nz_venture_screening_claims_haircut` sets each company-reported or outdated rating one level lower, tested against the independent oracles. Under Technical/IP-led Upstock falls to 0.545, *Monitor* (Part 7.2).
  - *Provenance (#79).* Case 2's 154 claims now say `origin.kind = "tool"`. The dossier digests, the reports and memos that print them, and the starter template's manifest hashes were regenerated to match.
  - *Linked rank ranges (#80).* The app, the report and the docs no longer call a group "overlapping rank ranges", because a group is a chain and two of its members need not share a rank.
- Key additions from 10 December to `v0.1.0` and just after (#41–#72): Case 2 leads the showcase (`0.6616`, `0.972` first-place share under Technical/IP-led; `0.7861` / `0.8615` *claims-shaken*), Velocity rubric v2 & v3 with owner claim review (42 rated, 12 unknown, Breast MRI `0.4375–0.5875`), derived honest evidence tags, weight reasons and conviction, printable Screening memos with Upstock's signed thesis, raw-text decision record opening, shorter README + `index.html` landing page + *What is core* in `docs/architecture/overview.md`, Case 3 removed from public pages (**D8**, #55/#57), P12 method-clarity wording (*overlapping rank ranges*, the wording of its day; class-boundary origins; Velocity *illustrative weights, owner's reasons* phrased as swings, #58), project rules moved to `AGENTS.md` (#60), refreshed Case 2 README/landing screenshot (#61), PR #58 byte-identity clarification & **D9** (#62), availability-free Velocity swing-importance reasons (#63), inward-only boundary-cell truncation note / Node 26 CI note / `86%` Commercial caption on `index.html` (#64), a one-click Case 2 start card with simpler gallery & `(default)` profile wording (#65), the pre-freeze story update through #65 (#66), the knowledge graph refresh (#67), `CHANGELOG.md` finalised for `0.1.0` (#68), post-freeze housekeeping adding `SECURITY.md` and `CITATION.cff` and cleaning up unlinked record references (#69), frontend dev-dependency audit fixes clearing all 12 `npm audit` findings (#70), Dependabot's `filelock` bump from `4.2.4` to `4.3.0` (#71), and owner sign-off on all 39 Velocity swing weight reasons with rebuilt example and memos (#72).
- **Release and repository hardening (18–19 December):** GitHub Release `v0.1.0` was published with `mcda_studio-0.1.0-py3-none-any.whl` built from a clean detached worktree at `8515f90` and smoke-tested in a fresh Python 3.12 environment. Branch protection on `main` requires pull requests and all 7 CI checks (with force pushes and deletion blocked). Dependabot vulnerability alerts, Dependabot security updates, private vulnerability reporting, GitHub Pages homepage metadata, repository topics and automatic deletion of merged head branches are enabled; 37 stale remote branches were deleted.
- **PR #58 byte-identity clarification (`0ff88dc` → `2dd6e86`):** `scripts/byte_identity.py --portable` confirmed `969 of 969` outputs byte-identical across the 4 classic bundled examples (`nz_deeptech_vc`, `supplier_selection`, `infrastructure_procurement`, `supplier_qualification`), which do not include Case 2, Velocity, screening reports or memos. Direct comparison of `0ff88dc` against `2dd6e86` confirmed that PR #58 changed only the expected wording/prose outputs: 4 wording lines in both Case 2 HTML reports (`tests/fixtures/screening_report_nz_venture_screening.html` and `cases/2-venture-screening/screening-report.html`, owner-approved as **D9**), the two Linux Playwright screenshot baselines, and the Velocity project/report/memo weight-label and swing-reason prose, while all Case 2 scores, ranks, robustness outputs and Velocity attainable score ranges stayed identical.
- Scope cuts (**D3**): feasible weight ranges, contradiction finder, ranged sensitivity/what-if, panel v2.3 independent review and feature 8 were cut; open-cell priority was folded into Open Questions; no hosted demo will be built (**D7**).

## 17.2 Remaining wrap-up items

- Completed a six-lens pre-freeze re-review against `main` (`21c056c`) and landed pre-freeze doc and UI polish fixes (#64–#65).
- **Done at freeze and release:** refreshed `graphify-out/` (#67), finalised `CHANGELOG.md` for `0.1.0` (#68), tagged `v0.1.0` on `8515f90`, landed post-freeze housekeeping (#69), cleared frontend `npm audit` findings (#70), published GitHub Release `v0.1.0` with verified wheel and enabled repository protections/security settings, merged the Dependabot `filelock` bump (#71), and applied owner sign-off to all 39 Velocity weight reasons (#72).
- Owner decision **D10**: skip the intermediate staged user test and showcase directly to external reviewers to gather feedback.
- **Done since:** the `v0.1.1` patch release (#75) and the review fixes (#76–#80).
- Remaining from the review fixes: Case 2's 152 accepted claims still share one review stamp. A weekly check now runs the quick Python suite on the oldest and newest NumPy (#89). The two project descriptions that needed the owner's approval (AI drafting in the Case 2 header, and "one" rather than "the rest" in *claims-haircut*) were corrected on 23 December, and `decision.json` now rebuilds to the same file on any computer with the same NumPy version (#84).
- Remaining: update private records and handover packs outside the repository; decide when #76 onwards go into a release.
- Planned for January 2027: one session with an outside analyst, and one blind second rater (`scripts/rater_kit.py`).
- Kept out of scope: read VCBench terms before any Kaggle/leaderboard submission.

## 17.3 Earlier December feature plan (superseded by D3 cuts)

The 4 December handover's larger feature list was narrowed in **D3** (13 December) to the focused wrap-up above so the core screening path, memos and evidence caveats are crisp and demo-ready for early 2027.

## 17.4 Questions for expert review (planned for early 2027)

**For an engineer:** hosting, authentication and storage for internal data; whether the engine/API/UI split fits a real stack; which proof checks to keep; contract tests; what a decision-log integration would need (format, privacy, per-decider separation); package naming and repository size. Raised unprompted: the mutation drift found and guarded, the macOS floating-point rebuild noise, and the React-side "recorded" check.

**For a venture investor:** the proposed ask is either a **measured 20-deal pilot** (minutes per company to enter evidence, and whether *linked rank ranges* flags change a pipeline decision) or a **per-decider advance/pass log**. Questions: which criteria and weights are used at first screen; would a *linked rank ranges* flag change a meeting; would they log calls, and how; what is missing for seed versus Series A; do US pilots count as a named target market; would they answer the 20 trade-off questions; what do the conviction words mean to a partner?

**One-line description:** a screening second opinion that tells a partner when the ranking is solid and when rank ranges are linked, and exactly which weight or rating would flip it.

**Path to value:** a 20-deal pilot first (measure cost and decision change), then a decision log (revealed preferences per partner, never averaged), then outcome calibration with the VEE entry cohort, gated on data.

**Wording to avoid:** "predicts success"; "validated" (synthetic proofs only); a full mutation pass before it is complete; DD10 coverage figures with confidence intervals.

## 17.5 Later, gated on data or partners

DD2 (second blind rater and α); DD6 on a real cohort; DD7/DD8 on a real decision log; outcome likelihoods in VEE only after an out-of-time backtest beats the base-rate Brier score; classifier follow-ups only if labels gain signal; schema 9 for trade-off answers; VEE's 72 field decisions reviewed by a human before the strict gate opens.

---

# Appendix A. Glossary

| Term | Meaning |
| --- | --- |
| **Alternative** | A thing being compared; here, a venture |
| **AHP** | Analytic Hierarchy Process: priorities from pairwise "how many times more important" judgements, with a consistency ratio |
| **Anchor** | The worst and best levels a value function maps to 0 and 1; fixed (stated) or local (from the alternatives) |
| **AP (average precision)** | Area under the precision-recall curve; for a rare positive class, its chance level equals the base rate |
| **As-of date / snapshot** | The date the evidence is frozen at; later sources are refused |
| **Attainable range** | The lowest and highest overall value a venture can reach when its unknown ratings vary over their scales, with weights fixed |
| **Censoring** | Knowing only that an event had not happened by some date, after which the case was not watched |
| **Clopper–Pearson interval** | An exact interval for a share estimated from k of n draws |
| **Compensatory** | A weakness on one criterion can be offset by strength on another |
| **Competing event** | Something that ends the story before the event of interest (for example closure before Series A) |
| **Conviction** | How far a partner says their swing ratings could reasonably move (high ±15%, medium ±30%, low ±50%) |
| **Decision confidence** | The share of SMAA-2 draws in which a venture is first, in the top 3, or in a class, under the stated uncertainty. Not a probability of success |
| **Dirichlet(κ·w)** | A distribution over shares that sum to 1, centred on w; larger κ means tighter |
| **Dominance** | A is at least as good as B on every criterion and better on one; B can then never beat A under positive weights |
| **ESS** | Effective sample size: how many independent draws a correlated MCMC chain is worth (gate ≥ 400) |
| **F0.5** | A precision-weighted accuracy measure for a flagged set (precision counts more than recall) |
| **Fingerprint** | A hash of a project stored with every result, tying the result to its exact inputs |
| **Hazard** | The instantaneous rate at which an event happens |
| **Held child** | A weight kept at the profile's value while its siblings vary in SMAA-2 |
| **κ (kappa)** | Dirichlet concentration; moment-matched to conviction (555 / 136 / 47 on Case 2's top level) |
| **Layer 1 / 2 / 3** | Judgement / behaviour (decision logs) / outcomes as sources of weight evidence |
| **Mandate (feasibility) check** | Hard rules tested beside the score; no score offsets a failure |
| **MAVT** | Multi-attribute value theory: overall value = weighted sum of partial values |
| **MCMC** | Markov chain Monte Carlo: sampling a posterior by a guided random walk |
| **Mutation testing** | Deliberately breaking the code to check that a test notices |
| **Number gate** | Stop if any stored, tested or displayed number moves by more than 10⁻¹², or any rank or class changes |
| **Linked rank ranges** | A chain of ventures whose 80% rank ranges each share at least one rank with another in the group, not necessarily with every other (labelled "Too close to separate", then "Overlapping rank ranges", up to v0.1.1) |
| **Partial value** | A criterion's measurement turned into a 0-to-1 score by its value function |
| **Pre-registration** | Writing down the question, metric, seeds and pass bar before running |
| **PROMETHEE II** | Outranking method: net flow from pairwise preference degrees |
| **R̂ (R-hat)** | Convergence diagnostic comparing within-chain and between-chain spread (gate < 1.01) |
| **Rank acceptability** | The share of SMAA-2 draws in which an alternative takes a given rank |
| **Ranking-only weights** | Uniform over all weight splits that keep a stated order; mean = rank-order centroid |
| **Rank-order centroid (ROC)** | `w_j = (1/k) Σ_{i=j..k} 1/i`; for k = 4: 0.521, 0.271, 0.146, 0.063 |
| **Reference case / set** | A past venture rated on the same criteria at a dated snapshot, with an optional outcome |
| **Revealed preference** | Weights inferred from what someone actually chose |
| **SBC** | Simulation-based calibration: a check that posterior ranks of planted truths are uniform |
| **Schema version** | The stored project format version (7: elicitation; 8: saved samples) |
| **Sidecar** | A separate strict JSON file next to a project (evidence, reference sets, weight samples...) |
| **SMAA-2** | Stochastic multicriteria acceptability analysis: rank shares under sampled inputs |
| **Swing weight** | The importance of moving one criterion from worst to best over its stated range |
| **Value function** | The mapping from a measurement to a 0-to-1 partial value |

# Appendix B. Key numbers cheat sheet

| Number | What it is |
| --- | --- |
| 0.7227 | Forever Harvest's value in Case 1 (reproduces the coursework) |
| 0.6616 / 0.6414 | Upstock's value, Case 2 Technical/IP-led (after #42 whole-team rubric / original 4 Nov baseline) |
| 0.9720 / 0.9787 | Upstock first-place share, SMAA-2 default run, Technical / Commercial (varies 71 judgement-only ratings, 16 market estimates and the top-level swing ratings; since #42) |
| 0.9394 / 0.9795 | The same with each partner's own weights held (`--uncertainty performance`) |
| 0.7861 / 0.8615 | *Claims-shaken* default run, Technical / Commercial (#52) |
| 0.4076 / 0.8101 | *Claims-haircut* default run, Technical (Wych 0.4353) / Commercial (#78) |
| 0.5455 / 0.6244 | Upstock's value under *claims-haircut*, Technical (*Monitor*) / Commercial (*Prioritise*) |
| 0.9302 / 0.8485 / 0.7632 / 0.4038 | Pre-11-Dec Upstock first-place share: stated / high-conviction prior / low-conviction prior / ranking only |
| 100% / 93% / 74% / 42% | DD1: Upstock first under typed intervals / κ = 20 / unknown / ranking only |
| 555 / 136 / 47 | κ for high / medium / low conviction on Case 2's top level |
| 71 of 128 | Case 2 ratings resting on judgement alone |
| 2 / 16 = 12.5% (1.6–38%) | VEE observed event share |
| 69% | DD6 pilot team proposals that were "not enough evidence" |
| 1 of 12 | Pilot cases able to reach 7 of 14 rated criteria (pivot trigger) |
| 0.111 → 0.021 | DD5 weight recovery error, 50 → 2,000 cases |
| 0.879 | DD5 90% interval coverage |
| β 3.0 vs ≈5 vs ≈1 | Censoring-aware vs dropping censored vs counting censored as failures |
| 0.085 / 0.034 / 0.010 | DD8 weight error at 50 / 200 / 2,000 calls |
| several hundred to ~1,000 | Logged calls per decider needed (synthetic estimate) |
| 0.564 vs 0.5 | DD11 error ratio after 15 questions vs pre-registered bar (missed) |
| 289 of 310 (93%) | DD12 labels that were "not enough evidence" |
| 0.289 | VCBench AP of TF-IDF + logistic regression (nothing beat it) |
| 0.4375–0.5875 | Automated Breast MRI Reporting's attainable range, Velocity Generalist (#54 rubric v3) |
| 42 / 12 | Velocity analyst owner-reviewed ratings / explicit unknowns (#41, #54) |
| 969 of 969 | Byte-identical historical outputs across the 4 classic bundled examples on Linux and native Windows (`scripts/byte_identity.py`; excludes Case 2/Velocity reports and memos) |
| 767 of 767 | Valid mutation anchors |
| 2,918 non-slow Python + 626 Vitest | Tests passed (recorded in #80 on native Windows; the 16 Dec Python baseline was 2,909 and the 4 Dec one 2,811; 10 slow tests covered in CI) |
| 0.073 [0.061, 0.087] | Synthetic panel v2.3: pooled low-minus-high noise contrast against the generator's truth |

# Appendix C. Pull request history (`spar473/venture-frame`)

| PR | Merged | What |
| --- | --- | --- |
| #1 | 23 Nov | Native Windows |
| #2 | 23 Nov | Explicit cross-site check |
| #3 | 24 Nov | Linux CI job timeout |
| #4 | 24 Nov | Partner view, robustness bands, screening report v3 |
| #5 | 26 Nov | DD1 decision confidence |
| #6 | 26 Nov | DD3 structured judgement, schema 7 |
| #7 | 26 Nov | DD4 reference sets v2, VEE bridge |
| #8 | 26 Nov | DD5 calibration on synthetic data |
| #9 | 26 Nov | UTF-8 everywhere |
| #10 | 26 Nov | DD6 reference rating workflow |
| #11 | 26 Nov | Conviction prior, samples in SMAA-2, schema 8 |
| #12 | 26 Nov | Slow tests in their own CI job |
| #13 | 28 Nov | Revealed preference (synthetic) |
| #14 | 26 Nov | Mutation runner UTF-8 under cp949 |
| #16, #17 | 28–30 Nov | Save-order tie-break; clearer weight-source message |
| #18, #19 | 30 Nov | Prior-pull note; DD11 trade-off elicitation, break-even, judgement aids |
| #20, #21 | 30 Nov – 1 Dec | Knowledge graph (graphify) setup and refresh |
| #22–#26 | 1–2 Dec | Jang & Kaplan citation; CI housekeeping; mutation check local-only |
| #27 | 2 Dec | Scoop sources replaced |
| #28–#33 | 2–3 Dec | Review-day fixes: wording, advisories, Scentian source, meeting wording, mutation anchor guard, review-status labels |
| #34 | 4 Dec | Velocity winners case (award-day) |
| #35 | 4 Dec | All six Velocity winners in the all-winners view |
| #36 | 5 Dec | December 2026 snapshot (sector conditions) and the analyst assessment with attainable ranges |
| #37 | 10 Dec | Experiment: VCBench ML baselines |
| #38 | 10 Dec | Synthetic NZ venture panel v2.1 to v2.3 |
| #39 | 10 Dec | `synthetic_nz` README section and temp-folder test scratch |
| #40 | 11 Dec | Dated project story (`docs/story.md`) |
| #41 | 11 Dec | Velocity analyst case rated against pre-seed rubric v2 (42 rated, 12 unknown) |
| #42 | 11 Dec | Two named frameworks (pre-seed; seed to Series A); whole-team rubric for Cases 2 & 3 |
| #43 | 12 Dec | Layered README: Case 2 leads, Velocity second; tours to `docs/velocity-walkthrough.md` |
| #44 | 12 Dec | Unknown ratings shown as open state; Velocity start card opens Analyst Results |
| #45 | 12 Dec | Range chart on Results; "No single order yet"; one-click bundled evidence |
| #46 | 12 Dec | Root `index.html` landing page for GitHub Pages; one product name ("Venture Frame") |
| #47 | 12 Dec | Case 1 evidence review notes (no number changes) |
| #48 | 12 Dec | Derived evidence tag on every rating (no schema change) |
| #49 | 13 Dec | Weight reasons and conviction (`weight_reasons.json` beside each builder) |
| #50 | 13 Dec | Printable memo per company (`brief_service`, `mcda report brief`, `cases/memos/`) |
| #51 | 13 Dec | Raw-text decision record opening (`-0.0` fix); honest tags; README fixes; Velocity listing order & 12 unknown |
| #52 | 14 Dec | Case 2 *claims-shaken* second reading (`nz_venture_screening_claims_shaken`) |
| #53 | 14 Dec | "Screening memo" title; signed Upstock thesis in `theses.json`; "80% rank band" |
| #54 | 15 Dec | Owner's Velocity claim review (`reviews.json`: 40 accepted, 2 corrected) and rubric v3 |
| #55 | 15 Dec | Case 3 off README & `index.html`; shorter README; *What is core* in overview; 7 design notes archived |
| #57 | 16 Dec | Case 3 removed from remaining reader-facing docs (`vc-demo-walkthrough`, `user-guide`, `cases/README`, `examples/README`) |
| #58 | 16 Dec | P12 method clarity: class boundaries, "overlapping rank ranges" wording (of its day; see #80) & Case 2 reports, Velocity swing-phrased weight reasons |
| #59 | 16 Dec | Update `docs/story.md` through PR #55 |
| #60 | 16 Dec | Move project rules from `CLAUDE.md` to `AGENTS.md` |
| #61 | 16 Dec | Refresh Case 2 summary JPEG (*Overlapping rank ranges*, the wording of its day) and update `docs/story.md` through PR #60 |
| #62 | 16 Dec | Clarify PR #58 byte-identity scope (`969` classic outputs vs Case 2/Velocity wording) and **D9** approval in `docs/story.md` |
| #63 | 16 Dec | Refine Velocity swing weight reasons in `weight_reasons.json` to remove availability phrasing and rebuild memos |
| #64 | 16 Dec | Document boundary-cell truncation (**M11**), Node 26 CI (**L4**), and `86%` Commercial claims-shaken in `index.html` |
| #65 | 16 Dec | One-click Case 2 start card (**M3**), simpler gallery wording, `(default)` profile label (**L7**), and refreshed Linux baselines |
| #66 | 17 Dec | Update `docs/story.md` through PR #65 and pre-freeze status |
| #67 | 17 Dec | Refresh `graphify` knowledge graph through PR #66 |
| #68 | 17 Dec | Finalise `CHANGELOG.md` for `v0.1.0` (tagged `v0.1.0`) |
| #69 | 18 Dec | Post-freeze housekeeping: `story.md`, `known-limitations.md`, `SECURITY.md`, `CITATION.cff`, `.venv*/`, dead record references |
| #70 | 18 Dec | Update frontend dev dependencies to clear all 12 `npm audit` findings (followed by GitHub Release `v0.1.0` on tag `8515f90`) |
| #71 | 19 Dec | Dependabot: bump `filelock` from `4.2.4` to `4.3.0` in `/requirements` |
| #72 | 19 Dec | Apply owner sign-off to all 39 Velocity weight reasons and rebuild example and screening memos |
| #73 | 19 Dec | Fix the Windows file-URL path in the screening-report browser test |
| #74 | 19 Dec | Update `docs/story.md` and `known-limitations.md` through `v0.1.0` and PRs #69–#72 |
| #75 | 20 Dec | Prepare patch release `v0.1.1` (tagged `v0.1.1` on `70752fc`; GitHub Release published the same day) |
| #76 | 22 Dec | Correct the Case 2 confidence and claims-shaken wording (docs only) |
| #77 | 22 Dec | Make the portable digest independent of the NumPy version; hash-locked wheel install in the README |
| #78 | 22 Dec | Add the *claims-haircut* reading of Case 2 as a tested example |
| #79 | 22 Dec | Record Case 2's AI-drafted claims as tool proposals; regenerate its reports, memos and starter template |
| #80 | 22 Dec | Rename robustness groups to *linked rank ranges* in the app, report and docs; knowledge graph refresh |

# Appendix D. Where everything lives

| Thing | Location |
| --- | --- |
| Mathematical specification | `docs/mathematics/specification.md`, `method-limitations.md` |
| Design notes per feature | `docs/design/*.md` (one per method or deep dive) |
| Case briefs and reports | `cases/1-…` to `cases/5-…` |
| Examples and build scripts | `examples/` |
| Experiments | `experiments/vcbench/` (PROTOCOL.md, FINDINGS.md), `experiments/synthetic_nz/` (REPORT.md and designs) |
| Agent rules | `AGENTS.md` (imported by `CLAUDE.md`) |
| Real data, handoffs, notebooks | outside the repository, in `$MCDA_DATA` |
| Sister project | `github.com/spar473/venture_evidence_explorer` |
