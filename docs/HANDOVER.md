# Handover: where the work stands and what comes next

*Written 16 December 2026, against `main` = `0ff88dc` (merge of PR #55). No pull request was open
at that time. This file is for any developer or coding agent who picks the work up with nothing
but this repository. It replaces chat history and private notes: everything you need to continue
is here or linked from here. Read it as a dated snapshot: the code, the tests and `git log` win
where they disagree with it.*

## 1. Read these first, in this order

1. **This file.**
2. **[`CLAUDE.md`](../CLAUDE.md)** at the repository root. Despite its name it is the project's
   rule file for *every* contributor, human or agent. Its ten rules are binding (summary in
   section 4).
3. **[`README.md`](../README.md)**: what the product shows today (Case 2 leads, Velocity second).
4. **[`docs/architecture/overview.md`](architecture/overview.md)**: layers, "What is core",
   "Where it would go next".
5. **[`docs/development/testing.md`](development/testing.md)**: the full quality gate.
6. **[`docs/story.md`](story.md)**: the long history. It is a snapshot from 10 December 2026 and
   is **stale** (PRs #41 to #55 are missing; see section 7, item 4).

## 2. What the project is, and the goal

Venture Frame is a local, offline decision-support tool for the first screen of early-stage
ventures. A team states criteria, a rubric per criterion, dated public evidence per rating, and
weights. The Python engine (`src/mcda_studio/`, domain-neutral, CLI `mcda`) ranks, sorts into
classes, checks a mandate, and says **how settled each call is** (SMAA-2 draws, rank ranges,
one-way sensitivity). A thin FastAPI layer serves a React UI (`frontend/`). It never predicts
success and never calls a model.

**The current goal:** make the project ready to show to experienced venture investors and
engineering leads by **mid-January 2027**: honest about its evidence, short to read, and easy to
demo from a laptop. The wrap-up plan below (P1 to P14) serves that goal. The owner (GitHub
`spar473`) makes every product and method decision.

## 3. State of `main` on 16 December 2026

All merges were made at the owner's explicit OK, with all 7 CI checks green.

| PR | Merge commit | What it did |
| --- | --- | --- |
| #41 | b0fe2cb | Velocity analyst case rated against a pre-seed rubric (v2): 42 rated, 12 unknown |
| #42 | d71af6f | Two named frameworks (pre-seed; seed to Series A); whole-team "team completeness" rubric shared by Cases 2 and 3 |
| #43 | 1eaeffd | Layered README: Case 2 leads, Velocity second; Velocity tours moved to `docs/velocity-walkthrough.md` |
| #44 | d2604f5 | Unknown ratings shown as an open "unknown" state, not ERROR; Velocity start card opens Analyst Results |
| #45 | f1b36cd | Range chart on Results; "No single order yet"; historical Velocity examples folded; `GET /api/examples/{name}/evidence` |
| #46 | 8d4e79c | Root `index.html` landing page for GitHub Pages; one product name ("Venture Frame") |
| #47 | 75ac2cf | Case 1 evidence review notes (no number changes) |
| #48 | 5c43cc5 | An evidence tag on every rating, derived (no schema change) |
| #49 | 5484ead | Weight reasons and conviction (`weight_reasons.json` beside each builder) |
| #50 | 4700395 | One printable memo per company: engine `brief_service`, `mcda report brief`, `POST /api/alternative-brief`, memos in `cases/memos/` |
| #51 | 53dbc3e | Decision record opens (raw text to the API, fixes the `-0.0` seal bug); honest tags: `independent` / `self_reported` / `judgement` / `unreviewed` / `unknown` (Unreviewed beats Judgement); README fixes; Velocity sort + "12 unknown" |
| #52 | 958b5c7 | Second, labelled reading of Case 2: `examples/nz_venture_screening_claims_shaken` (Upstock first in 0.7861 / 0.8615 of draws); pinned files untouched |
| #53 | 69ed539 | "Screening memo" title; owner's signed Upstock thesis in `cases/memos/theses.json`; `mcda report brief --thesis`; "80% rank band" |
| #54 | 177abe5 | Owner's review of the Velocity claims (`examples/velocity_100k_winners_analyst_2026/reviews.json`: 40 accepted, 2 corrected) and rubric v3 (advantage, buyer) |
| #55 | 0ff88dc | Case 3 removed from README and `index.html`; README ~200 lines; "What is core" in the overview; 7 finished design notes to `docs/archive/`; flaky backup test fixed |

Headline numbers now on `main` (do not change them without sign-off, see section 4):

- **Case 2** (`examples/nz_venture_screening/`, eight NZ startups): Upstock 0.6616, the only
  company in *Prioritise for diligence*, first in 0.972 of draws when judgement ratings vary.
- **Velocity analyst case** (`examples/velocity_100k_winners_analyst_2026/`), generalist rank
  ranges: Breast MRI .4375-.5875, Space Optics .425-.575, NextPlay .42-.57, IVF .35-.50,
  Tango .22-.37, Scentsation .175-.325.
- **Case 1** (`examples/nz_deeptech_vc/`): the original coursework study; pinned reference.

## 4. Hard rules (summary of `CLAUDE.md` plus the owner's standing decisions)

Ask the owner and wait for an explicit "yes" before any of these:

- **Merging any pull request.** Open PRs freely; never merge, push to `main`, tag or release
  without the owner's OK in that session (rule 9).
- **Changing pinned numbers or files.** Case 1 and Case 2 numbers are reference fixtures:
  `examples/nz_deeptech_vc/`, `examples/nz_venture_screening/` (including `decision.json`, whose
  digest seals the project), `tests/fixtures/screening_report_nz_venture_screening.html` (the
  Case 2 report golden is byte-pinned), anything under `tests/regression/`, and every output
  `scripts/byte_identity.py` hashes. Also method maths, the stored schema and historical outputs
  (rule 3).
- **Adding any account, paid service, key or trial** (rule 8).

Never, whatever the reason:

- Compute values, ranks, classes or groups in React. Python is the only source of maths (rule 1).
- Treat a missing rating as zero (rule 2).
- Weaken a test, oracle, tolerance, mutant or timeout to get a pass (rule 4). Fix the cause.
- Put venture wording in the engine. Venture text lives in examples, `frontend/src/product.ts`
  and `cases/memos/wording.json` (rule 5).
- Call a model from the app, or accept model output without a person's review (rule 6).
- Commit real or licensed data. **VCBench files never enter the repository**, a commit, a PR or a
  screenshot; they live in `$MCDA_DATA/vcbench/` (rule 7, and `experiments/vcbench/load.py`
  refuses paths inside the checkout).
- Put machine-learning code anywhere but `experiments/`. The engine, API and app import nothing
  from it (`tests/unit/test_experiments_boundary.py` enforces this). VCBench and synthetic-panel
  numbers are never evidence about NZ ventures.
- Name private individuals or describe meetings in any file in this repository.
- Claim a check passed that you did not run in your session (rule 10).

## 5. The owner's decisions already made (do not re-ask)

- **D1** Tags are derived from claim source class and review status, not stored. Labels:
  *Independent source*, *Company-reported*, *Judgement*, *Unreviewed draft*, *Unknown*.
  Unreviewed beats Judgement.
- **D2** The Decision panel sends a record to the API as raw text (browser `JSON.parse` turns
  `-0.0` into `0` and breaks the digest).
- **D3** Cut: feasible weight ranges, contradiction finder, ranged sensitivity/what-if, the
  synthetic-panel v2.3 independent review, feature 8. Open-cell priority folded into Open Questions.
- **D4** Case 2 gets a second, labelled reading (claims shaken) beside the pinned one.
- **D5** Memo retitled "Screening memo", with the owner's own Upstock thesis.
- **D6** Velocity company names and per-company memos stay public.
- **D7** **No hosted demo.** Free Hugging Face accounts no longer run Docker/Gradio Spaces, so the
  plan is: GitHub Pages reports, memos and screenshots for readers; a live demo from the owner's
  laptop. Do not build a demo mode or a hosted deployment.
- **D8** Case 3 (first-round retrospective) is off the README and landing page, because its
  ratings were made with outcomes known. Its brief, report and example stay in the repository.
- Showcase order: Case 2 leads, Velocity second, Case 3 never leads.
- Velocity: IVF rated 3 on expertise, plus rubric v3.

## 6. Review findings and their status

A critical review of `main` at `4700395` (13 December) raised six high findings:

| # | Finding | Status |
| --- | --- | --- |
| H1 | "Verified" tag came from the author's own illustrative review | Renamed *Independent source*, derived honestly (#48, #51). Case 2's reviews are still the author's own; say so if asked |
| H2 | Unreviewed AI drafts showed as "Judgement" | Fixed (#51) |
| H3 | Opening Case 2's `decision.json` in the Decision panel failed the seal (`-0.0`) | Fixed (#51) |
| H4 | Case 2's 97% held self-reported and outdated claims fixed | Second reading added (#52) |
| H5 | Case 3 rated missing as lowest, re-rated with outcomes known | Taken off public pages (#55, D8); loose ends below |
| H6 | README said five in the close group (app shows six) and claimed macOS byte identity | Fixed (#51) |

An earlier six-perspective review (10 December) asked for: Analyst Results as the demo entry,
unknown shown as a state, a range chart, one Velocity example, weight reasons, human review of
AI-drafted claims, and less README. All of these were done in #41 to #55.

## 7. What is left, in priority order

1. **Ask the owner about Case 3 leftovers** (quick). Case 3 is still described in
   `docs/vc-demo-walkthrough.md` (lines ~51-62), `docs/user-guide.md` (~509),
   `cases/README.md` (row 3) and `examples/README.md` (row for `nz_first_round_retrospective`).
   D8 covered only README and `index.html`. Ask whether to drop these too. The top-level
   `examples/README.md` is hand-written, but each example's own README is generated by its
   `build.py`: change the builder, not the file.
2. **P12 method clarity** (doc-only parts need no OK):
   - Write down where the class boundaries come from (an anchor for *Prioritise for diligence*
     etc.). Writing it into a pinned project file needs OK; a doc does not.
   - Wording: "too close to separate" becomes "overlapping rank ranges". Wording only. It appears
     in `src/mcda_studio/services/screening_robustness_service.py`,
     `screening_report_service.py` and `frontend/src/components/results/RobustnessBands.tsx`.
     Changing engine text may change the byte-pinned Case 2 report and byte-identity outputs:
     check first, and ask if a pinned file would move. A pairwise test would be a method change
     (ask).
   - Velocity weights: call them "illustrative weights, owner's reasons" everywhere, and phrase
     reasons as swings ("moving X from worst to best matters more than Y").
3. **P11 one outside user session** (owner-led, early January). Prepare drafts for the owner:
   a script with three tasks (find the top company and say why; find what would change the call;
   open a memo), a one-page consent note, a feedback sheet. Ask the owner where these should live;
   do not put participant details in the repository. Fix what the session finds in the same week.
4. **P13 re-review and freeze** (mid-January): re-run a multi-perspective review (analyst,
   associate, principal, investment committee, data lead, external senior engineer) against
   `main`, plus the H1-H6 checklist above. Update `docs/story.md` with PRs #41 to #55 and later
   (keep it public-safe). Tag a release only if the owner says so.
5. **P14 rehearsal material** (late January): a 90-second framing, a demo click path with
   timings, hard questions with answers (including "why is Case 3 not shown?"), and a fallback if
   the laptop fails (the GitHub Pages reports). This is for the owner and may not belong in the
   repository: ask.

Optional, each needs the owner's OK because it moves pinned files:
- Evidence tags inside the Case 2 screening report (golden is byte-pinned).
- Owner review of Upstock's 16 Case 2 claims (changes the pinned dossier).
- Reviewing the 8 second-source Velocity claims (the engine accepts one claim per cell, so these
  stay unreviewed today).

## 8. How to set up, run and test

Python 3.12, Node 20.19 or later (CI uses Node 26.12.1). From the repository root:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements/build-py312.txt -r requirements/dev-py312.txt
.venv/bin/python -m pip install --no-deps --no-build-isolation -e '.[dev]'
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/mcda serve --open        # the app on 127.0.0.1
```

What CI runs (`.github/workflows/ci.yml`, 7 checks: Linux, Windows, slow shards, byte identity
across platforms):

```sh
.venv/bin/python scripts/mutation_check.py --check-anchors   # fails on a stale mutation anchor
.venv/bin/python -m pytest -q -m "not slow"                  # ~15 min; run in the background
.venv/bin/ruff check src tests scripts hatch_build.py        # not examples/ (old long lines)
.venv/bin/ruff format --check src tests scripts hatch_build.py
.venv/bin/mypy
.venv/bin/python scripts/export_openapi.py --check
.venv/bin/python scripts/acceptance_demo.py
.venv/bin/python scripts/acceptance_evidence.py /tmp/mcda-evidence
npm --prefix frontend run check                              # tsc, ESLint, types, Vitest, build
MCDA_PYTHON="$PWD/.venv/bin/python" npm --prefix frontend run test:e2e
.venv/bin/python scripts/byte_identity.py --root . --out /tmp/linux.json --portable
```

Practical notes learned the hard way:

- **Never run `tests/regression` without `-m "not slow"` locally**: the slow shards take over
  30 minutes. CI runs them in two shards.
- **Playwright serves `frontend/dist`**, so run `npm --prefix frontend run build` after any UI
  change, before e2e. If Playwright cannot download a browser, set `MCDA_CHROMIUM` to an
  installed Chrome or Chromium.
- **Screenshot baselines** must match CI's Linux rendering. If your fonts differ (for example a
  system Inter font), screenshot specs fail locally while CI passes. Do not update baselines from
  a machine that does not match CI; regenerate only the ones your change affects.
- **Examples and memos are generated.** Edit the builder (`examples/<name>/build.py`,
  `scripts/build_memos.py`), rebuild, then run `build.py --check` (where the
  builder offers it) and `scripts/build_memos.py --check`. Never hand-edit generated JSON, READMEs or reports.
- **After an API change:** `python scripts/export_openapi.py`, then
  `npm --prefix frontend run gen:types`, and commit both.
- **After editing an engine or frontend line that a mutant anchors on:** run
  `scripts/mutation_check.py --check-anchors` and update the anchor in the same PR.
- **Byte identity:** if your change should not move outputs, compare manifests from the old and
  new tree (instructions at the top of `scripts/byte_identity.py`).
- **Known flake:** on Windows CI `test_origin_guard` can fail once with WinError 10053 (a network
  blip). One re-run of a failed job is acceptable; find the root cause either way.
- **Reports** are published by GitHub Pages from `main` (root, Jekyll off):
  `https://spar473.github.io/venture-frame/cases/...`.
- **Experiments** have their own venv and test run: see [`experiments/README.md`](../experiments/README.md).
- **graphify:** `CLAUDE.md` asks contributors to query and refresh the knowledge graph in
  `graphify-out/` (`graphify query`, `graphify update .`). If the `graphify` command is not
  available to you, skip it, say so in the PR, and do not hand-edit `graphify-out/`.

## 9. Branch, commit and pull request conventions

- Work on a short-lived feature branch from the latest `origin/main`
  (`git checkout -B <branch> origin/main`). Restart it from `main` after each merge.
- Commit as the owner's noreply identity: `Kevin Park <162388637+spar473@users.noreply.github.com>`
  (any commit email must end in `@users.noreply.github.com`). Add a trailer naming the agent or
  tool that wrote the change.
- One plan item per PR where possible. In the PR body: what changed, why, which plan item, what
  you ran and its result, what you did not verify, and whether any pinned file moved (it should
  not, unless the owner agreed).
- Wait for all 7 CI checks to pass, then ask the owner to merge. The owner merges with a merge
  commit (not squash).
- Keep `docs/story.md` and this file up to date as work merges: add a line to section 3 and tick
  items in section 7.

## 10. Where things live

| What | Where |
| --- | --- |
| Engine (domain-neutral) | `src/mcda_studio/` (services, domain, storage, api) |
| UI | `frontend/src/`; venture wording in `frontend/src/product.ts` |
| Case briefs and published reports | `cases/` |
| Screening memos and thesis | `cases/memos/` (`theses.json`, `wording.json`) |
| Example projects and their builders | `examples/` |
| Rubrics | `examples/<case>/rubrics.json` or `inputs.json` |
| Weight reasons | `examples/<case>/weight_reasons.json` |
| Owner's claim reviews (Velocity) | `examples/velocity_100k_winners_analyst_2026/reviews.json` |
| Method maths | `docs/mathematics/` |
| Design notes (current / finished) | `docs/design/` / `docs/archive/` |
| Known limitations | `docs/development/known-limitations.md` |
| Research experiments (VCBench, synthetic NZ panel) | `experiments/` |
| Sister project (sourced comparisons, static demo) | `spar473/venture_evidence_explorer` |
