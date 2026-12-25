# Changelog

## Unreleased

## 0.3.0 — 26 December 2026

A plain first layer. The two start-page examples open in **Read**, which says what to do; **Workings** shows
why, and **Edit** changes the model. No value, rank, class or stored schema changes, and no pinned
portable-output hash changes. To know before upgrading:

- **Two views were renamed.** "Analyst view" is now Workings and "Builder view" is Edit (#113).
- **Memos and reports round like the app** (#109), so one published number changed, and a tiny value no longer
  reads as zero (#111).
- **Some old decision records are refused.** A version 1 record whose parts do not belong together no longer
  opens as verified (#112).
- **The features are frozen from here.** Later versions carry only corrections to facts and real bugs.

The version is `0.3.0` in the package, the API description and `CITATION.cff`, and in the footers of the
published reports, memos and reference reports. Nothing else changes in them, except the one number in the
Velocity analyst report (#109).

### A first visit meets the two real cases, in plain words

- The start page shows the two real cases first, then **Blank**. The invented-data starter moved to
  **Examples…**, where it opens as before.
- The project list and Examples… count "8 companies" and "19 criteria". The list said "8" and "19 of 24
  nodes"; Examples… said "8 alternatives" and "24 criteria nodes".
  Only the bundled venture cases say companies: a project of your own may compare anything, so it says
  alternatives.
- The Decision page says what a company was chosen for: "Upstock was chosen for due diligence". A record that
  came with an example says "An illustration, not a real decision or investment advice."
- The website opens with the shortlist, a company page and the points behind its number. The Velocity
  walkthrough's pictures are retaken, and two that showed a loading screen now show their subject.
- In Examples…, a button's spoken name now contains the words on it: "Add to my projects: …".
- API: `leaves`, the number of measured criteria, on each entry of `GET /api/examples`. No value, rank, class,
  saved file or report changes.

### Read: a plain first layer with a shortlist and company pages

- The two start-page examples now open in **Read**. The shortlist gives one sentence, such as "Upstock comes
  first. The next six are too close to call.", and one chart. A company page says where it stands, how firm
  that is, what the ratings rest on, what to ask first and what would change the call. Your own projects
  still open where they did.
- Numbers are whole numbers out of 100. One that would round over a class boundary keeps a decimal, so
  Hectre's 59.91 reads 59.9 and not 60. When ratings are unknown there is no order: each company shows a
  range and how many ratings are unknown.
- First place is shown under three readings of the main case: 97, 79 and 41 in 100 re-runs for the technical
  partner. The installed app now includes the two sibling examples behind the last two, folded away in
  Examples….
- Each number links to its exact working. Two new Workings pages show the points each rating earned out of
  the points available, and how each reading and partner changes the re-runs. Other links open Sensitivity
  at the weight where the call changes, and the sources of one rating.
- **Questions** puts at most three questions for every company on one page. **Decision** shows a decision
  record opened or exported in the session, or "No decision recorded yet". The installed app now includes
  the main case's own illustrative record, which its Decision page shows.
- API: `include_readings` on the screening summary, and read-only `GET /api/examples/{name}/project` and
  `/decision`.
  Existing responses and saved files are unchanged.

### The two views become layers, and Workings looks like one

- "Analyst view" is now called **Workings** and "Builder view" is called **Edit**. What is inside them is
  unchanged. Workings has a dark strip across the top, a grey page and a link back to where you came from.
- Each layer has an address that can be linked, such as `#/p/<project>/workings/sensitivity`. The plain
  project address still opens the layer you last used. The browser's Back button leaves Workings in one step.
- Moving between the layers of one project never asks about unsaved changes and never loses them.
- Workings changes nothing: Undo, Redo and Save are disabled there, and "Use viewed method as saved default"
  takes you to Edit and makes the change there.

### Old-format decision records are checked against their own contents (#112)

- A version 1 decision record, the format `mcda decision record` writes, opened as verified when its digest
  matched and its chosen alternative existed. The app, a memo and a revision now also refuse one whose
  project, analyses or evidence do not belong together, as they do for version 2, and say what does not
  match. Records are not changed.

### Memos never show a small value, contribution or weight as zero (#111)

- A value, contribution or weight too small to show at a memo's precision read "0.000" or "0.0%", as if it
  were nothing. It now reads "< 0.001", "< 0.1%" or "< 1%". A true zero still reads as zero. The attainable
  ranges and covered weights in the screening report follow the same rule. Intervals around shares of draws
  are still widened outward to whole percents, so one can start at 0%. No published memo or report changes.

### Differently ranked companies no longer look tied (#110)

- The Analyst view shows values, margins and contributions to four decimals, as the Builder view does, with
  the full value still on hover. At three decimals, two companies with different ranks could show the same
  value: 0.507 for Wellumio and Wych in the claims-haircut example, which had one such pair under each
  weighting. At four, no example has one. Values, ranks and classes are unchanged. The user guide and the
  demo walkthrough follow.

### Memos and reports round like the app (#109)

- A number exactly halfway between two decimals was rounded to the even digit in memos and reports and
  away from zero in the app: 0.3125 read 0.312 in a memo and 0.313 in the app, and a 12.5% share of draws
  read 12% in a report and 13% in the app. Memos, reports and Open Questions now round as the app does.
  Every other number reads as before.
- One published number changes: in the Velocity analyst report, the top of Deployable Space Optics'
  attainable range (exactly 0.53125) reads 0.5313 instead of 0.5312. The example's README, which prints
  the same range, follows: the scripts that write the example READMEs use the same rounding. Stored values,
  results, exports and digests are unchanged. The command-line tables, and the sentences of the method
  comparison and the break-even check, keep Python's rounding.

## 0.2.0 — 24 December 2026

Fixes from a review of `v0.1.1` and what followed it. No value, rank, class or stored schema changes,
and no pinned portable-output hash changes. The entries below are in the order they were merged. The
ones to know before upgrading:

- **Files are safer.** `mcda new` and `mcda duplicate` no longer replace an existing file, and results are
  not written over the project they came from (#91). One damaged file no longer hides the library (#86).
- **Failed mandates are always shown.** Memos and reports left them out when any rating was unknown
  (#85, #94).
- **Some results and defaults differ.** Sensitivity results change when alternatives tie (#100, #101,
  #102). A rating that a person's review contradicts is tagged *Differs from review* (#99).
  `mcda compare-methods` starts from the project's saved profile and scenario (#98).
- **Case 2 was refreshed.** Its description, and so its fingerprint, changed (#84). A decision record or
  evidence file saved against the earlier Case 2 project no longer matches it.

### Release package (#108)

- The wheel now carries the licence notices of the software built into the app (React, React DOM and
  scheduler), in `THIRD-PARTY-LICENSES.md`, which the app also serves. The `v0.1.0` and `v0.1.1` wheels
  left them out. It no longer carries a 2.6 MB source map, or a preload helper from Vite that the app
  never used. `scripts/build_release.py` refuses a wheel without the notices, or with a source map or
  that helper, and checks that the Case 2 example is included.
- The source package now includes the examples' evidence files, so a wheel built from it has Case 2's
  evidence like the published wheel. `scripts/build_release.py` checks that both wheels hold the same files.
- The version is `0.2.0` in the package, the API description and `CITATION.cff`, and in the footers of
  the published reports, memos and reference reports. Nothing else changes in them, except in the
  Case 1 report: its header still said "Evidence reviewed as of: not stated", and now has the "Latest
  source date" and "Latest recorded review" the other reports already had. No number changes.
- New tests check that every file states the same version and that the published reports of Cases 1 to 3
  are what the engine writes now.

### Case 2 headline wording (#76)

- The README, landing page, Case 2 brief and walkthrough now say what SMAA-2's default run varies: the
  71 judgement-only ratings, 16 market estimates (size and growth for each company) and the top-level
  swing ratings. The README had named only the judgement ratings.
- The user guide explains that groups of rank ranges chain.
- Upstock's first-place share is given per profile (97.20% under Technical/IP-led, 97.87% under
  Commercial/traction-led) and with each partner's own weights held (93.94% and 97.95%).
- The claims-shaken reading is described as built: of its 25 added ratings, 15 can move either way, 9
  can only fall and 1 can only rise. Under Commercial/traction-led, Upstock's own rank range is 1–1;
  Wych's 1–4 is what links it to the middle six.

### Portable digest independent of the NumPy version (#77)

- `scripts/byte_identity.py --portable` and the pinned-output test hold the recorded NumPy version
  string fixed, so a NumPy patch release that draws the same numbers no longer fails the check. The
  installed NumPy still draws every number, and saved results still record its real version.
- The README gains a hash-locked install for a release wheel.

### Claims-haircut reading of Case 2 (#78)

- New example `examples/nz_venture_screening_claims_haircut`, built by the Case 2 `build.py`. It sets
  each of the 25 company-reported or outdated ratings one level lower (24 move; one is already on the
  lowest level).
- Under Technical/IP-led, Upstock still ranks first but falls from 0.662 to 0.545 (*Monitor*), and in
  the default run Wych is first in 43.53% of draws to Upstock's 40.76%. Under Commercial/traction-led,
  Upstock's value (0.624) keeps it in *Prioritise for diligence* on that partner's own weights and it
  is first in 81.01% of draws, but it is in that class in only 36.02% of draws.
- Regression tests check its values, classes and first-place shares against the independent oracles,
  and pin the *Prioritise* shares.

### Case 2 claims recorded as tool proposals (#79)

- All 154 claims in the Case 2 evidence file, and in its claims-shaken and starter-template copies, now
  say `origin.kind = "tool"` ("Study author, drafting with AI assistance offline") instead of
  `"human"`. Only the `origin` fields changed.
- The Case 2 screening reports, the eight memos, the starter template's manifest hashes and the
  starter-catalog fixture were regenerated to match. Each report and memo prints the new evidence
  digest; the reports, and the Kea Aerospace and Scentian Bio memos, also print the new origin text
  for their disputed claims.

### Linked rank ranges (#80)

- "Overlapping rank ranges" becomes *linked rank ranges* in the app, the screening report and the docs.
  A group is a chain: each range shares a rank with at least one other in the group, not necessarily
  with every other. The grouping rule is unchanged.
- The two Case 2 HTML reports were regenerated (wording only). Two of the four Linux screenshot
  baselines (analyst summary and company drawer) and the README hero image were replaced.
- `scripts/capture_case2_screens.mjs` works again with the one-click Case 2 start card.

### Deleted copies are never overwritten

- Deleting, recreating and deleting the same project id within one clock tick (about a millisecond on
  Windows) gave both deleted copies the same file name, so the second replaced the first. `delete` now
  advances the name's time a microsecond at a time until the name is free. The name format is
  unchanged, so existing deleted copies and backups still work.

### Accuracy fixes in the docs

- The Case 2 docs now say how often Upstock reaches *Prioritise for diligence* under the claims-haircut
  reading: 36.02% of default draws under Commercial/traction-led (60.84% with that partner's weights
  held). They had said only that it stays in that class. Regression tests now pin these shares, and the
  pinned study's shares they are compared with.
- `v0.1.1` is dated 20 December 2026, the day it was tagged and published, here and in `CITATION.cff`.
- The platform statements in `known-limitations.md`, `AGENTS.md`, `requirements/README.md`,
  `frontend/README.md` and the landing page match what CI runs (browser tests run on Linux only) and the
  Node versions the frontend tests need. The roadmap covers `v0.1.1` and later work, and `SECURITY.md`
  says private reporting is on.
- `known-limitations.md` and the demo walkthrough give Case 2's judgement-only count as 71 of the 128
  scored ratings, as the report and README do.
- The Velocity walkthrough's Results screenshot shows the *Linked rank ranges* label, and the unused
  `case2-drawer.jpg` is removed. `scripts/capture_readme_screens.mjs` waits for the example list to load
  and runs on Windows.

### Case 2 descriptions and a rebuild that does not depend on the machine (#84)

- The Case 2 project description, printed at the top of its report and memos, now says the ratings
  were drafted with AI assistance. The claims-haircut description says one of the 25 ratings is already
  on the lowest level; it had said "the rest".
- A description is part of a project's fingerprint, so the three Case 2 fingerprints changed. The
  evidence files, decision record, reports, memos, starter template and test fixtures were
  regenerated. Only descriptions, fingerprints, digests and file hashes differ in them: no rating,
  weight, value, rank or class changed. A decision record or evidence file saved against the earlier
  description no longer matches the current Case 2 project.
- `examples/nz_venture_screening/build.py` holds the Python version and system recorded in
  `decision.json` at the values already there (Python 3.12.3 on Linux x86_64), so rebuilding on another
  computer with the same NumPy version gives the same file. A regression test checks it.

### A missing rating no longer hides a failed mandate in the memo (#85)

- When any company in a project had an unknown rating, every company's Screening memo printed "none
  stated" under Mandate (or no mandate at all, when the unknown rating was a number), and a failed
  requirement was left out of its risks. The memo now shows each
  company's own mandate check (*Fails*, *Unknown* or *Meets all*), which needs no ranking.
- A company whose own ratings are complete now reads "all rated; others have unknown ratings" instead
  of "0 ratings unknown". Memos of fully rated projects, and the published ones, are unchanged.

### One damaged file no longer hides the whole library (#86)

- Some malformed project files (a list replaced by a number, very deep nesting, an integer thousands of
  digits long, or text that is not valid Unicode) made the Projects list, Recently deleted, backup or
  import fail with a server error. Each is now reported as unreadable by name, and the rest still load.
- Swing ratings too large to add up are reported as an invalid judgement instead of a server error. An
  import that failed this way had already saved the file.

### Clearer error messages (#87)

- Errors in Model comparisons and the starter gallery show the server's message with its details. They had
  started with "ApiError:" and left the details out. A file that is not JSON is described as that.
- When the server has stopped, downloads (analysis, screening report, memo, method comparison,
  feasibility and starter materials) now say that it cannot be reached, as saving already did. They had
  shown "Failed to fetch".

### Browser protections and testing notes (#88)

- Pages and API answers now tell the browser not to show the app inside another site's frame, not to
  guess content types, and not to send the app's address to the sites it links to.
- `testing.md` and `frontend/README.md` say how to leave out the slow Python tests for a quick run, and that
  the four screenshot comparisons can pass only on Linux.

### Weekly NumPy compatibility check (#89)

- A separate workflow runs the quick Python suite each Monday on the oldest NumPy the package accepts
  (1.26) and on the newest release. The main checks still use one locked version. On 23 December 2026 the
  pinned outputs and the Case 2 tests passed on Windows with NumPy 1.26.4 and 2.5.5, and the quick suite
  with 1.26.4.

### Case 2 demo figures match the app again (#90)

- The six-minute walkthrough quoted figures from before the 11 December ratings update: Upstock moves to
  *Monitor* when problem severity gains 9.1 points of weight (it said 6.1), its margin widens from 0.062 to
  0.124 (0.041 to 0.103), the close middle ranks swap for 0.5 to 1.7 points (1 to 4), and there are 59 or
  63 open questions without the dossier and 100 or 102 with it (65 or 64, and 104 or 105). A regression test
  now checks these against the study.

### Safer file commands (#91)

- Saving into a folder that refuses new files now fails at once. On Windows it kept trying for minutes, with
  no message, in the commands, the server and the backup. The API answers `STORAGE_NOT_WRITABLE`.
- `mcda new` and `mcda duplicate` refuse an output file that already exists. Both used to replace it, so
  `mcda duplicate p.json -o p.json` lost the original. `evaluate`, `compare-methods`, `sensitivity` and
  `feasibility` refuse to write a result over the project it came from.
- Saving or deleting a project file that is read-only or open in another program gives a plain error instead
  of a traceback, or a bare server error in the app. The stored file is unchanged.
- A screening report asked for over the API for a project with criteria and no alternatives no longer fails
  with a server error.
- An empty title or name is a one-line error instead of a traceback. `mcda serve --store` given a file says so
  before it announces an address, and says when it creates a new library.

### Small screens and clearer wording (#92)

- On a narrow window the start page no longer scrolls sideways: the project table scrolls in its own box and
  keeps readable titles. **Compare** scrolls too, instead of breaking names into fragments.
- Leaving in the moment before an edit is applied now asks first. It used to leave at once and lose the edit.
- After **Keep editing**, the browser's Back button leads to the project list instead of leaving the app.
- Messages point to **Model checks**, the panel's real name (they said "Problems panel"), and the two optional
  file inputs in **Open Questions** no longer run into each other.

### Date and notes on the downloaded report (#93)

- Beside **Download screening report** you can type a date and notes, one per line, for that file; the memo
  takes a date. Before, only the command line could. Both start empty, so the files stay reproducible, and
  neither is saved in the project. They stay while the project is open, and a half-typed date is refused
  instead of left out.

### Failed mandates in a report with missing ratings (#94)

- When any rating was unknown, the screening report said only that the ranking was unavailable and left out
  every failed mandate. It now lists each alternative that fails or leaves unknown a requirement, without a
  rank, as the memo does since #85. Reports of fully rated projects are unchanged.
- When a requirement itself has an error, the report says the requirements are not checked. It used to say that
  no alternative fails.

### Faster analysis of large projects (#95)

- Checking the value model copied every rating each time, over a thousand times for one report. It now copies
  only the criteria it changes. On one Windows machine a generated project of 100 companies went from about
  13 to 6 seconds for the summary and from 86 to 48 for the report. Results are unchanged: 878 outputs of
  the example and test projects are byte-identical before and after.

### Dark mode and high zoom (#96)

- In dark mode the preference profiles, swing cards, weight tree, judgement badges, charts and delete buttons
  used light-theme colours, and some text could not be read. They now follow the theme, and a browser test
  checks the contrast of every tab. Light mode is unchanged.
- At high zoom the name and reason fields keep a readable width.
- The Velocity walkthrough said its ratings were unreviewed under rubric v2. It now states the owner's review
  of 15 December and rubric v3.

### Typed work is not lost in the editor (#97)

- **Present** no longer clears a typed decision or unexported calculation changes.
- Changes typed in Requirements, Classes, Uncertainty, Outranking or Pairwise but not applied stay when you
  open another tab. The header names the tab, and closing the project asks first. **Save and leave** then opens
  that tab, because only you can decide to apply or cancel them. When criteria or alternatives change
  meanwhile, typed entries about the ones that remain are kept.
- **Ctrl+S** first stores the field you are typing in.
- In **Judgement**, Tab moves to the next reason and keeps what you type there. **Elicited on** is stored when the
  date is finished; it used to store the year 0002 after the first digit.
- After an undo that changes the tree, **Uncertainty** no longer labels a group with another group's name and
  stores the setting there.
- A refused draft says why. Requirements used to stop at "project has 1 validation error(s):".
- An empty audit seed or a removed audit cut-off class is asked for instead of replaced without a word, and an
  imported AHP answer between two steps is shown instead of "Not answered".

### Documents say what they were read under (#98)

- The memo and the screening report name the active scenario near the top. They used to print its ranks and
  scores with only an ID in the footer. Base-model documents are unchanged.
- `mcda evaluate` and `mcda compare-methods` name an active scenario too. `compare-methods` now starts from the
  project's saved profile and scenario, as `evaluate` does; the app always opens on the base model. The help for `report brief` and
  `report screening` says that the saved scenario is the default.
- A decision record from another project is labelled as such in the memo and in **Decision**, with the names it
  was recorded with. The memo used to show it as this project's decision.
- When a supplied evidence dossier does not match the project, the report's first box says so. It used to say
  that none was supplied.

### A rating that differs from its reviewed claim says so (#99)

- When a person reviews a claim and settles on another value than the rating, the rating is now tagged
  **Differs from review** in the evidence view, the company detail and the memo. It used to keep the claim's
  tag, so a rating the review had contradicted could read "Independent source".
- The memo also lists these ratings under **Risks and what would change the reading**. The screening report
  no longer counts them as resting on judgement alone, and the decision impact says that no accepted claim
  supports them.
- Among the shipped examples only the evidence demonstrations (`examples/evidence_demo`) and the reviewed
  external proposals (`examples/external_proposals`) have such ratings. Committed memos and reports are unchanged, and so are the stored schema and all values.

### Sensitivity: a tie broken by a zero-weight criterion (#100)

- When alternatives tie and a criterion with weight 0 tells them apart, giving it any weight changes the
  ranks. The sensitivity result said the full ranking was unchanged over the whole range. It now gives the
  single point 0 and a `BASELINE_TIE_SEPARATES` message, in the app, the CLI and the API.
- This changes a reported result, with the owner's approval; the specification (§5) states the rule.
  Scores, ranks, crossovers and winner changes are the same. No shipped example is affected.

### Sensitivity: joint leaders (#101)

- "Winner unchanged over" and the first winner changes now follow everyone in first place. They followed
  whichever joint leader the project lists first, so a tie for first that breaks at once could read as
  "the whole range", depending on that order. The probe already compared everyone in first place.
- This changes a reported result, with the owner's approval; the specification (§5) states the rule.
  Results with a single leader are the same, and no shipped example is affected. Break-even weights and
  Open Questions ask when one named leader stops being first, and are unchanged.

### Sensitivity: near-identical scores (#102)

- When two alternatives tie at the current weight and their scores stay almost equal as it changes,
  rounding could place their swap just beside the current weight. "Unchanged over" then reached past a
  swap, and break-even weights and Open Questions could miss that the leader is beaten. Ties at the
  current weight are now read from the scores, and such a pair is reported as crossing exactly there.
- A tie at one end of the range that breaks from a weight just inside that end is now caught too.
- This changes a reported result, with the owner's approval; the specification (§5) states the rule.
  No shipped example is affected.

### Sensitivity and break-even: wording (#103)

- "Winner unchanged over 0.2 – 0.7" now reads "Winner unchanged between 0.2 and 0.7", or "only at" one
  weight. A note says that alternatives can be tied at an end point, and that these intervals do not
  count a tie formed exactly at 0 or 1, though a probe there shows it. The CLI column follows.
- When criteria have no weight, "No change of weights makes another alternative tie…" now says that it
  holds while those stay at 0.
- With joint leaders, the nearest-change sentence names who already ties for first place, and
  `mcda evaluate --break-even` names every leader. `BreakEven` gains `tied_with`. No other number changes.

### Closest change: "no one-way change" (#104)

- "No one-way change in range" in the app, and "no one-way change in [0, 1]" in reports and memos, now
  read "no one-way change strictly between 0 and 1". The summary never counted a tie that forms only
  when a weight reaches exactly 0 or 1. Reports and memos also say when criteria weighted zero were not
  varied. No number changes.
- The published Velocity all-winners evidence report is regenerated: only Pollsport's two "Closest
  change" cells differ.

### Memos: missing contributions explained (#105)

- When a ranking is unavailable, a memo's "Main contributions" section now says that the largest
  contributions are not shown, and why. It used to leave them out without a word. When a value is 0,
  it says that no criterion adds to it.
- The six published Velocity memos are regenerated: each gains that one sentence. No number changes.

### Memos: the evidence legend uses the tags' names (#106)

- The legend under a memo's ratings said "Verified", "Self-reported" and "Unreviewed" where the tags
  say "Independent source", "Company-reported" and "Unreviewed draft". It now takes its names from the
  tags. "Verified" could suggest that the facts had been checked; the tag means only that a person
  accepted an independent source.
- All 14 published memos are regenerated: only those three names change. No rating, tag or number
  changes.

### Memos and app: what "Unreviewed draft" means (#107)

- The memo legend explained this tag as "no person has reviewed the claim yet". A rating takes its
  weakest claim's tag, and all 9 published ratings with this tag had one reviewed claim and one draft.
  The legend now says "at least one claim for this rating has not been reviewed by a person yet, or it
  has none". The app's tooltip and the user guide agree.
- All 14 published memos are regenerated: only that explanation changes.

## 0.1.1 — 20 December 2026

### Post-release fixes and documentation

- Fixed `frontend/e2e/screening-report.spec.ts` to convert the `decision.json` fixture URL with `fileURLToPath` from `node:url` instead of `.pathname`, fixing the `C:\C:\...` path failure on native Windows (#73).
- Updated `docs/story.md` (Part 17, Appendix C) and `docs/development/known-limitations.md` (`Roadmap → Done`) through Release `v0.1.0` and PRs #69–#72 (#74).
- Bumped package version from `0.1.0` to `0.1.1` across `pyproject.toml`, `src/mcda_studio/__init__.py`, `frontend/package.json`, `frontend/package-lock.json`, `CITATION.cff`, `docs/api/openapi.json`, and provenance version footers in the golden fixtures, published reports, and screening memos.

### Dependency updates

- Updated frontend dev dependencies (`vite`, `eslint`, `typescript-eslint`, `overrides.cross-spawn`) to clear all 12 `npm audit` findings (#70).
- Bumped `filelock` from `4.2.4` to `4.3.0` in `/requirements` (#71).

### Velocity weight reasons sign-off

- Signed off on all 39 swing-phrased weight reasons in `examples/velocity_100k_winners_analyst_2026/weight_reasons.json` (kept 33 as drafted; updated `generalist` `team` and `traction`, `commercial` `problem_solution`, and `market.opportunity` across all three profiles; no weights, conviction, ratings, or bounds changed), and rebuilt the Velocity example and screening memos (#72).

### Post-freeze housekeeping

- Extended `.gitignore` from `.venv/` to `.venv*/` so Windows virtual environments such as `.venv-win/` stay untracked.
- Updated `docs/story.md` Part 17 and Appendix C through `main` = `8515f90` (PRs #66–#68, tagged `v0.1.0`), moved the knowledge graph refresh and `v0.1.0` tag to done, and updated section 17.4 wording to *overlapping rank ranges*.
- Updated `docs/development/known-limitations.md` to note that `windows-python312` passes on every push to `main`, retitled the roadmap section to `## Roadmap`, and grouped items into Done, Open and Cut at `v0.1.0`.
- Rewrote 41 development-record and 11 historical-record parenthetical references (2 in `docs/development/known-limitations.md`, 9 in `docs/design/`) across 23 documentation and example files so they read naturally without unlinked citations.
- Clarified in `README.md` and `AGENTS.md` that Linux and Windows are tested in CI while macOS is expected to work but is not tested in CI.
- Added `SECURITY.md` (vulnerability reporting and 14-day company correction/removal route) and `CITATION.cff` (`0.1.0`, `2026-12-17`, MIT).

## 0.1.0 — 17 December 2026

### Pre-freeze polish, Velocity weight reasons, and knowledge graph refresh

- Moved agent instructions from `CLAUDE.md` to `AGENTS.md` (`CLAUDE.md` imports it).
- Rewrote four availability-phrased reasons in `examples/velocity_100k_winners_analyst_2026/weight_reasons.json` as pure swing-importance comparisons, rebuilt Velocity and showcase memos, and refreshed `docs/images/readme/case2-summary.jpg` from Linux CI.
- Documented inward-only boundary-cell truncation in `docs/development/known-limitations.md`, Node 26 CI in `README.md`, and the `86%` Commercial claims-shaken figure in `index.html`.
- Added a one-click Case 2 start card on the start page, simplified starter gallery wording, renamed `(automatic)` to `(default)` in the profile selector, updated unit/browser tests, and refreshed all four Linux Playwright baselines.
- Updated `docs/story.md` through the pre-freeze wrap-up and refreshed `graphify-out/` (`12,486` nodes, `36,963` edges, `364` communities).

### Method clarity: class boundaries, overlapping rank ranges, Velocity weight reasons

- Documented where Case 2's class boundaries (`0.60`, `0.40`) come from—owner judgement anchored
  to the fixed scale (0.5 is the middle level on every rubric), set before scoring—in the user
  guide, known limitations and Case 2 brief.
- Replaced "too close to separate" with "overlapping rank ranges" across the engine's robustness
  and screening-report wording, the Results UI, the unit and browser tests, the README, the
  landing page and the docs, and regenerated the two Case 2 HTML reports (wording lines only).
- Labelled the Velocity analyst profiles as *illustrative weights, owner's reasons* across the
  builder, memos, report and docs, and rephrased `weight_reasons.json` as explicit worst-to-best
  swing comparisons (drafted for owner review; no weights, ratings or bounds changed).

### Shorter README; what is core

- The README is cut by about a third (to about 200 lines): Case 2 and Velocity each in one screen,
  one paragraph each for method and architecture, one install block with a Windows note. The full
  click paths stay in the walkthroughs, and the dated test count is replaced by a link to CI.
- `docs/architecture/overview.md` gains *What is core*, which sorts every service into the
  screening path, weight aids, cross-checks, proposal intake and research modules, and *Where it
  would go next*, with a diagram for ingestion, multi-user use and how experiments would graduate.
  The landing page links it.
- Seven design notes that describe finished implementation slices move to `docs/archive/`, and the
  design-note index is grouped by role. All relative links were checked.
- The Case 2 walkthrough's Case 3 add-on gives the re-rated order (RosterLab third, Argo Navis
  fourth) and no longer calls Croptide and Argo Navis almost tied.

### Case 3 off the public pages; "What this cannot show yet"

- The README and landing page no longer mention Case 3 (owner decision, 15 December 2026); its
  brief, report and example stay in the repository. A new section, *What this cannot show yet*,
  says that nothing here tests predictive validity and that a look-back cannot, because the rater
  knows the outcomes. The landing page's limits now say the Velocity ratings carry the owner's
  review.
- The Case 3 brief no longer warns about a "0 of 80" report line: the report already shows the
  judgement-only count as pending review while all 95 claims are unreviewed.
- The backup test for case-only duplicate member names uses fixed ids, so it no longer fails when
  a random project id has no letters to change case.

### Velocity ratings carry the owner's review; rubric v3 for advantage and buyer

- The owner reviewed all 42 Velocity ratings claim by claim against their sources on 15 December
  2026 (`examples/velocity_100k_winners_analyst_2026/reviews.json`): 40 accepted, 2 corrected
  (Breast MRI expertise 5 to 4; Space Optics problem significance 3 to 2). A proposed raise of
  IVF expertise to 4 was not recorded, because level 4 needs an industry delivery record and the
  source shows none. The builder writes each review onto the rating's first claim (the engine
  accepts one claim per cell); the 8 second sources stay supporting drafts. Tags now read
  *Judgement* for the 42 reviewed ratings instead of *Unreviewed draft*.
- Rubric v3 rewrites two ladders that put five of six ventures on one rung. Solution advantage:
  level 1 also covers an incumbent already offering the core benefit, and level 2 needs a named
  gap against alternatives (IVF 2 to 1). Buyer: a new level 3, the payer type already pays in the
  venture's own channel (NextPlay 2 to 3; named buyer-side parties move from 3 to 4 with the same
  meaning). The change log is in `reviews.json`.
- Generalist ranges are now Breast MRI 0.4375–0.5875, Space Optics 0.4250–0.5750, NextPlay
  0.4200–0.5700, IVF 0.3500–0.5000, Tango 0.2200–0.3700 and Scentsation 0.1750–0.3250. The same two
  tiers are certified; inside the top tier no order is. README, landing page, walkthrough, memos,
  report and screenshots are updated.

### Screening memo

- The memo is now titled **Screening memo** in the app and the showcase memos, since it is written
  before any term sheet. The download button reads "Download screening memo".
- A memo with no recorded thesis no longer prints "Thesis: not recorded"; its section is headed
  "Main contributions". Contributions read against the total, for example "0.092 of the 0.662
  total".
- The rank-range column is labelled **80% rank band**, and the note says what that means.
- A memo can show a person's signed, dated thesis kept outside the project
  (`cases/memos/theses.json`, `alternative_brief(..., thesis=)`, `mcda report brief --thesis`),
  so the project and its decision record are untouched. The Upstock showcase memo carries the
  owner's thesis of 14 December 2026.

### Case 2 gets a second reading: what if company claims are one level off

- Case 2's headline, Upstock first in 97% of draws, lets only judgement ratings move and holds
  company-reported and outdated claims fixed. A sibling example,
  `examples/nz_venture_screening_claims_shaken`, also lets those 25 ratings move one level by the
  study's own rule. Upstock is still first in 78.6% of draws under Technical/IP-led and 86.2%
  under Commercial/traction-led (in Prioritise for diligence in 85.0% and 91.1%), but its rank
  range now overlaps the middle group.
- The pinned Case 2 project, dossier, decision record and report are unchanged. The sibling is
  built by the same `build.py` and differs only in its id, title, description and SMAA-2 cells;
  regression tests check that, the figures above, and agreement with the independent sampler.
- The README and landing page quote both readings.

### Velocity reads as unknown, not broken

- Results lists alternatives with unknown ratings by the lowest score each can still reach,
  highest first (engine field `listing_order`, a listing order for reading, not a rank). Velocity
  now opens with Breast MRI first and Scentsation last instead of in file order.
- The dashboard counts unknown ratings on their own: Velocity shows a blue "12 unknown" pill, and
  the red pill counts only problems to fix (`ValidationSummary.unknown`).
- The CLI says when ratings are unknown, that unknown is not zero, and where to see the score
  ranges, instead of only reporting a validation failure. The exit code is unchanged.

### README and landing page corrections

- Case 2's close group has six companies, not five: Hnry overlaps in rank with Wellumio, Hectre,
  Wych, Captivate and Scentian, as the app already showed.
- Byte identity is checked across Linux and native Windows; macOS is not tested in CI. The test
  count is dated 13 December 2026 (2,872 passed, 21 skipped) and points to the latest CI run.
- "A draft is only a proposal until a person accepts it" now says what is stored: drafts are
  labelled *Unreviewed draft*, and the Velocity and Case 3 ratings are drafts today.
- The Velocity disclosure link has a readable name; prerequisites say CI uses Node 26.

### Evidence tags say what was reviewed, not more

- A claim no person has accepted or corrected is now always **Unreviewed draft**, even when its
  source description starts with "Judgement". Before, all 50 Velocity claims (drafted with a
  model, not yet reviewed) and all 95 Case 3 claims showed **Judgement**, which hid that they are
  drafts. Case 2 now shows 82 Judgement, 40 Independent source, 30 Company-reported and 2
  Unreviewed draft claims.
- **Verified** is renamed **Independent source** (engine tag `independent`): it names the kind of
  source a person reviewed, not an independent fact-check. In Case 2 that person is the study
  author. **Self-reported** reads **Company-reported** in the app and the memos.
- The memo lists ratings not yet reviewed by a person beside those resting on judgement, and a
  product can name tags in its own words (`BriefWording.tag_labels`).
- The user guide explains each tag.

### Decision records open in the app with their seal intact

- Opening a decision record file in **Decision** sent the browser's parsed copy, and a browser's
  JSON parser turns -0.0 into 0, which changes the record's digest. The shipped Case 2 record
  (`examples/nz_venture_screening/decision.json`) failed with "decision record digest does not
  match". Records and predecessors now travel as their files' own text: `POST
  /api/decisions/inspect` takes `record_text` and `predecessor_text`, and `POST
  /api/decisions/preview` takes `predecessor_text`, parsed in Python. The object fields still work.
- **Export decision record** saves Python's own response text instead of a re-serialised copy, so
  an exported record with -0.0 values (PROMETHEE II explanations) verifies when reopened.
- A browser test opens the shipped Case 2 record and expects it to verify.

### Investment memo: one printable page per company

- New engine report **alternative brief** (`mcda report brief FILE --alternative ID`, `POST
  /api/alternative-brief`): one self-contained HTML page about one alternative. It shows the
  reading under each weight profile (rank, value or attainable range, class, rank range, first-place
  share, mandate), the recorded decision, the largest contributions, every scored rating with its
  evidence tag, sources and weight reason, the closest change, unknown and judgement-only ratings,
  open questions and evidence quality. Every number comes from existing services; nothing is
  computed for the page.
- A recommendation appears only from a decision record the caller supplies, which is verified
  first (an altered record is refused). Without one the page says "No decision recorded".
- The engine's wording is neutral. Venture Frame supplies its own (`cases/memos/wording.json`,
  `MEMO_WORDING` in `product.ts`): the title "Investment memo", a framing line, and four topics
  printed as **Not assessed** (financials, terms, exit scenarios, portfolio fit).
- Analyst view → Results gains **Memo for** a company and **Download investment memo**, with an
  optional decision record file. The file is sent as its own text, because a browser's JSON parser
  turns -0.0 into 0 and would break the record's seal.
- Showcase memos for all eight case 2 companies and the six Velocity ventures in `cases/memos/`,
  rebuilt by `scripts/build_memos.py`; two are pinned by tests.

### Weight reasons and conviction recorded

- Every weight in the Velocity analyst example and in Case 2 now carries a one-line reason, and
  each profile states the owner's conviction (12 December 2026): Velocity generalist high,
  technical low, commercial medium; Case 2 Technical/IP-led and Commercial/traction-led both
  medium. They are stored in each profile's elicitation record, read from a `weight_reasons.json`
  beside each builder, and shown in Judgement. Case 3 shares Case 2's profiles, so it carries the
  same record.
- No swing rating, value, rank or class changes. Fingerprints change, and the Case 2 and Case 3
  project files move from schema version 6 to 7 because they now hold an elicitation record. The
  Case 2 golden report changes in its fingerprint only. Conviction feeds only the optional
  weight-uncertainty proposals and previews, never the stored results.
- Tests that used Case 2 as a sample with nothing recorded now clear the record first; each also
  checks that the study's record is present.

### Range chart, one current Velocity example, plainer wording

- Results draws the engine's attainable score ranges as a chart on the full 0–1 value scale, above
  the table, in the engine's row order. Drawing only: no midpoint, order or overlap is computed in
  the interface.
- When the only gaps are unknown ratings, the summary now reads "No single order yet: N ratings are
  unknown, so each alternative is shown as the range of scores it can reach." instead of
  "Ranking unavailable: N measurement(s) are missing.". The engine's own text and the committed
  reports are unchanged.
- A bundled example that ships an `evidence.json` now offers it in Evidence (**Open the study's
  evidence**) for an unchanged copy of the example, as the Case 2 starter already did. New read-only
  endpoint `GET /api/examples/{name}/evidence`; `ExampleInfo` gains `has_evidence`. The dossier is
  served as shipped; nothing is stored.
- Examples… folds the four earlier Velocity builds under "Historical snapshots", so the current
  analyst assessment is the one Velocity example a visitor sees first. All stay addable.

### Unknown ratings are an open state, and Velocity opens on Results

- A missing measurement is now shown as **unknown**, not as an error: a blue "N unknown" badge in
  Model checks, entries named by company and criterion instead of ids, blue cells in Measurements
  and "Ratings unknown" in the model tree. Real errors stay red and open. The engine's validation
  is unchanged; this is display only.
- In Analyst view, a model whose only gaps are unknown ratings shows an information banner pointing
  to the ranges in Results and to Open Questions, instead of "This model is incomplete".
- New start-page card **Pre-seed screening: Velocity winners** adds the Velocity analyst example and
  opens it in Analyst view on Results; adding it from Examples… does the same.

### README refresh: Case 2 leads, Velocity second

- The README is rewritten in layers: a 30-second summary, what makes the method different, a Case 2
  tour with four new screenshots, a short Velocity section on ranges for unknowns, the case table,
  methodology for analysts and an architecture section for engineers. Owner decision, 11 December
  2026: Case 2 is the showcase and Velocity is second.
- The full Velocity seven-step tour, the award-day tour and the December 2026 comparison move
  unchanged to `docs/velocity-walkthrough.md`.
- New `scripts/capture_case2_screens.mjs` captures the Case 2 screenshots; the Velocity analyst
  screenshots are recaptured after the pre-seed rubric v2.

### Whole-team rubric for team completeness; case 3 re-rated

- The team-completeness rubric shared by cases 2 and 3 (the seed to Series A framework) now asks
  whether the team as a whole covers build, sell and domain, with one person allowed to cover two.
  Labels: One function covered, Two functions covered, All three, one thin, All three full-time,
  Plus next-stage leads. Owner decision, 11 December 2026.
- Case 2: Scentian Bio and Kea Aerospace move from 2 to 3 and Upstock from 3 to 4. Upstock is
  0.6616 (Technical/IP-led) and first in 0.972 of the stated-uncertainty draws; no class changes;
  under Commercial/traction-led, Scentian Bio passes Captivate Technology into sixth.
- Case 3: eight cells re-rated from new in-window sources (NZ Herald 14 December 2021, University
  of Auckland news 1 November 2021 and 27 January 2022, Croptide's patent application). A second
  owner-approved window exception covers Croptide's defensibility. Order is now Vertus Energy,
  Croptide, RosterLab, Argo Navis Aerospace, Helico; neighbours are 2.4 to 11.5 points apart.
- Regenerated: both example builds, the starter template, the golden report, the frontend
  fixtures, and the case 2 and 3 reports and previews.

### Two named screening frameworks

- Documented the pre-seed framework (Case 5, nine criteria) and the seed to Series A framework
  (Cases 2 and 3, sixteen criteria plus a mandate check), with a crosswalk to each other and to
  Case 1. No model, rating or output changes. Design:
  [screening frameworks](docs/design/screening-frameworks.md).

### Velocity rubric v2: rungs set for pre-seed evidence

- The current Velocity analyst assessment uses rubric v2 (11 December 2026). Its rungs describe
  evidence a pre-seed venture can show (for example "a product shipped to outside users", "named
  co-development partner", "paid pilot or contract"), so rungs 1 to 5 all occur. The old rungs
  were Series A evidence and bunched every venture at rungs 1 to 3.
- Ratings were reviewed with the owner and re-sourced: 42 sourced draft judgements and 12
  explained unknowns (economics and reachable opportunity for all six). Two new sources: the
  Breast MRI team's Volpara co-founder and the ABI breast-workflow project (a continuity lead).
- Each unknown carries a disclosed judgement rung. The example README adds a labelled
  judgement reading beside the evidence-only ranges; the ranges are unchanged in kind.
- Results now certifies two tiers under Generalist. Engine, schema and MAVT maths are unchanged;
  the award-day and first December snapshots stay fixed.

### Venture screening with unknown evidence

- A current Velocity analyst assessment keeps six ventures and nine criteria, 38 sourced draft
  judgements, 16 explained unknowns and Generalist/Technical/Commercial weight profiles.
- Results now shows attainable fixed-weight ranges for incomplete qualitative models, entered-weight
  coverage and conditional pairwise order. Missing cells are never saved as defaults or removed.
- The report download includes ranges and commercial briefs. Old reports retain their default
  output; the new report content is opt-in. Stored project schema and normal MAVT maths are unchanged.
- Updated research, README tour and current report; award-day and first December models stay fixed.
  Design: [Velocity analyst screen](docs/design/velocity-analyst-screen.md).

### The true conviction prior and samples in SMAA-2 (schema 8)

- **The conviction prior.** `mcda calibrate prior` draws a profile's weights from Dirichlet(κ·w0)
  per sibling group, with κ moment-matched to the DD3 conviction (555 / 136 / 47 on case 2's top
  level) or stated. It writes a `weight-samples` sidecar with the new `basis: "prior"`.
- **SMAA-2's `samples` weight source.** The new parameters `weight_source`, `weight_samples_sha256`
  and `resample` let a run read its weights from a sidecar.
  - S ≤ N uses distinct vectors; S > N is allowed only with `resample`, and every output says so.
  - Every refusal has a code; the result records the source.
  - A saved samples configuration is schema 8. Every other project keeps its version and bytes.
  - `mcda evaluate --weight-samples`; `POST /api/evaluate` takes `weight_samples`.
- **The Judgement tab.** The decision-confidence comparison gains a true-conviction column with
  the κ used, and a "Weight uncertainty" choice.
- **Byte identity.** All 969 existing outputs are byte-identical. Design:
  [sampled weights in SMAA-2](docs/design/sampled-weights-in-smaa.md).

### Reference rating (deep dive 6)

- A new opt-in sidecar, `rating-proposals` version 1: proposed labels for reference cases, each
  with one dated public source, a locator and an excerpt of at most 25 words. "Not enough evidence"
  is a proposal of its own and leaves a criterion unrated.
- `mcda reference-cases packets` writes per-case packets without outcome information (context rows
  only from a whitelist). `review-sheet` writes a UTF-8 CSV with a byte-order mark and a companion
  page of labels, rubrics and sources. `import-reviews` writes only accepted and edited rows into a
  new version 2 set as reviewed ratings: it is atomic and idempotent, re-checks the snapshot guard,
  never changes an existing reviewed rating without `--replace`, and validates the result.
- `examples/reference_rating`: the VEE pilot (a seeded sample over case ids; packets that withhold
  VEE's commentary and every source dated after the snapshot). Design:
  [reference rating](docs/design/reference-rating.md).

### Calibration on synthetic data (deep dive 5)

- `src/mcda_studio/calibration/`: an offline, domain-neutral module. It fits a censoring-aware
  constant-hazard outcome model to a version 2 reference set, with a nested Dirichlet prior centred
  on a profile's stated weights (κ moment-matched to the DD3 conviction bands: 555 / 136 / 47 on
  case 2's top level). It uses its own NumPy sampler (adaptive random-walk Metropolis within Gibbs,
  four chains, PCG64), rank-normalised split-R-hat and bulk ESS, and a fixed convergence gate
  (R-hat < 1.01, ESS ≥ 400).
- Only reviewed ratings count. `--include-proposed` is diagnostic only and says so. Missing is never
  zero, and unknown follow-up is excluded under a stated missing-at-random assumption.
- `mcda calibrate fit` writes a new opt-in sidecar, `weight-samples` version 1, and only for a
  converged run. `mcda calibrate synthetic-check` plants weights and checks recovery. Neither the
  API nor the interface imports the module.
- Validated on synthetic data only: recovery improves with the number of cases, interval coverage,
  simulation-based calibration, and a censoring-bias regression. Nothing is claimed about real
  outcomes. Design: [calibration](docs/design/calibration.md). Proposal (not implemented):
  [sampled weights in SMAA-2](docs/design/sampled-weights-in-smaa.md).
- `examples/vee_bridge/convert.py` now writes its output as UTF-8, so it no longer fails on Windows
  with a non-UTF-8 code page.

### Reference sets version 2 (proposed; needs the owner's approval)

- A second `reference-cases` format with **observation-aware outcomes**: named outcome definitions
  with a window, and per case `event`, `competing_event`, `no_event`, `censored` or `unknown`, so
  what was not watched is never read as what did not happen. Partial dates (`YYYY`, `YYYY-Qn`,
  `YYYY-MM`) for sources and events; the snapshot guard uses the latest day a date can mean.
  Every rating says whether it is `proposed` or `reviewed`.
- `mcda reference-cases outcomes`: counts by status, the share among fully observed cases with a
  Clopper–Pearson interval, the range over every case, and rating coverage per labelled leaf.
  `mcda reference-cases validate` reads either version. Version 1 is unchanged.
- `examples/vee_bridge`: converts a Venture Evidence Explorer cohort audit into a version 2 set,
  mapping only exact rubric equivalences and marking every rating proposed. Design:
  [reference cases, version 2](docs/design/reference-cases.md#version-2-observation-aware-outcomes-proposed).

### Structured judgement (schema 7)

- A weight profile may carry an **elicitation record**: who gave the judgement and when, a
  conviction level, an order per sibling group, optional AHP answers and one reason per weight. It
  stores judgements only; the swing ratings stay the judgement of record.
- **Checks** (read-only): swing, rank-order (ROC) and AHP weights on one footing, orders the
  ratings contradict, AHP consistency ratio and most inconsistent triad, the largest swing-AHP gap,
  missing reasons, and a suggested order. `POST /api/elicitation/check`,
  `mcda elicitation-check`.
- **Proposals**: *conviction* (each nonzero rating within ±15/30/50%) and *ranking only*, each a
  complete SMAA-2 section applied by a person; `POST /api/elicitation/preview` gives decision
  confidence under each before anything is applied.
- **SMAA-2**: a `ranking` weight kind (uniform on the ordered region; mean = ROC weights) and
  `held` children on any group (kept at the profile's weight). Earlier outputs are byte-identical
  (969 of 969).
- **App**: a Judgement tab in Build; the Uncertainty tab states rankings and held children.
- Schema version 7, written only when one of these is used; version-6 files cannot hold them.
  `mcda uncertainty group --rank … --hold …`. Design:
  [structured judgement](docs/design/structured-judgement.md).

### Decision confidence

- Each robustness-band row gains `first`, `top_ranks` and `classes`: the share of SMAA-2 draws in
  which the alternative is first (ties included), in the top `top_k` ranks (`min(3, alternatives)`)
  and in each class, with SMAA-2's exact Clopper–Pearson interval at its `confidence` level, or
  exact probabilities under enumeration. The response adds `top_k`, `confidence` and
  `confidence_label`. Read from SMAA-2's acceptabilities; nothing is sampled again and no method
  output changes.
- The screening summary shows a Decision confidence table under the summary table, and the HTML
  screening report gains a "Decision confidence by profile" section. The venture study's golden
  report is regenerated (owner-approved); the supplier report is unchanged.
- Shares are labelled as shares of draws under the stated uncertainty, never as probabilities of
  success. Design: [robustness bands](docs/design/robustness-bands.md#decision-confidence).

### Native Windows

- The engine, command line, `mcda serve` and the project library run on native Windows. The
  "macOS/Linux only" refusal of library ownership is removed.
- Platform-specific file operations are in one module, `mcda_studio.storage.fs_platform`. On
  macOS and Linux it makes the same system calls as before. On Windows it uses a `msvcrt`
  byte-range lock and link, reparse-point and identity checks in place of `flock`, `O_NOFOLLOW`
  and `dir_fd`; the differences are listed in
  [known limitations](docs/development/known-limitations.md).
- `mcda serve` binds with `SO_EXCLUSIVEADDRUSE` on Windows, so no other process can take its port.
- Every text file is written with LF line endings on every platform, and `.gitattributes` checks
  text files out with LF, so a Windows checkout and its saved projects match the POSIX bytes.
- `scripts/build_release.py` checks wheel member names with `/` and finds `npm.cmd`, so both
  build routes run on Windows. `scripts/smoke_install.py` understands the Windows
  virtual-environment layout and Playwright cache, and pins pipx to its pip backend.
- The typed-proposal runner spaces requests from the end of the previous one (so a slow local
  connection on Windows cannot bring two requests closer than the interval) and retries a refused
  rename of its snapshot index briefly on Windows.
- The hash locks install on Windows: each gains `colorama==0.4.6` (pip-compile's Windows output)
  behind a `sys_platform == "win32"` marker, so macOS and Linux install exactly what they did.
- CI gains a `windows-python312` job (Python and frontend gates, serve smoke, installed smoke over
  HTTP and the CLI) and a job comparing the Linux and Windows byte-identity manifests.
- The Linux CI job's time limit rises from 25 to 35 minutes, the same as the Windows job. It takes
  about 18–24 minutes, and the 25-minute limit cancelled passing runs on slower runners.

### Explicit cross-site check

- Every `POST`, `PUT`, `PATCH` and `DELETE` now checks `Origin` and `Sec-Fetch-Site`. A request
  from a page on another site is refused with HTTP 403 and the new error code
  `CROSS_ORIGIN_REFUSED`. Before, such a write was refused only indirectly, because the API accepts
  JSON only and browsers preflight cross-origin JSON. Requests without these browser headers (the
  CLI, scripts, `curl`) are unaffected, and so are `GET`, `HEAD` and `OPTIONS`.
- The development server (`npm run dev`) presents proxied API requests with the backend's origin,
  so the guard accepts them.

### Partner view

- **Venture Frame in the interface.** The page title, wordmark and connection error name Venture
  Frame, from one frontend product configuration (`frontend/src/product.ts`). The Python package
  `mcda_studio`, the CLI `mcda`, the API title, Python's error messages and the backup manifest
  are unchanged.
- **Start page.** "Screen companies for due diligence", with three starters: Blank, Venture
  screening and the evidence-and-model workflows. Every other starter stays in **New project… →
  Starter gallery**, linked under the cards.
- **Analyst view.** The header leads with **Partner weighting**; Method, Set up and Scenario sit
  in a collapsed **Advanced** section whose label still names a non-default method or scenario.
  Values, margins and contributions in the screening summary, company detail and partner
  comparison show three decimals ("< 0.001" below that), with the full value on hover. The closest
  change reads "Moves to Monitor if Problem severity and willingness to pay gains 6.1 pts of
  weight". The Builder view, every export, the screening report and all JSON and CSV keep their
  exact text and precision.
- **Open-question counts** say whether they come from the model only or include the evidence
  dossier, and offer to load the study's evidence. How questions are counted is unchanged.
- **Robustness bands** (new read-only output; [design](docs/design/robustness-bands.md)). From
  SMAA-2's rank acceptabilities under the uncertainty a project states: each alternative's rank
  range (the shortest run of ranks holding at least 80 % of draws) and the groups whose ranges
  overlap, shown as "Too close to separate". `POST /api/screening-summary/robustness` and the
  stored-project route, behind the cross-site check. The screening summary shows `2 (2–6)`, a
  group marker and one lead sentence; the bands load after the summary and are hidden during a
  what-if trial. SMAA-2, the screening summary response and its fixture are unchanged.
- **Screening report** (version 3) adds each rank range and one line per too-close group, or one
  line saying why there are none. The case reports, their previews and the two golden reports are
  regenerated; nothing else in them changed.
- Development: `@axe-core/playwright` (MPL-2.0, development only) for an accessibility scan in the
  new browser spec;
  `scripts/mutation_check.py` gains nine robustness mutants and two report mutants, and finds
  `npm.cmd`/`npx.cmd` on Windows.

### Initial public snapshot — 17 November 2026

First public release of Venture Frame: the `mcda_studio` engine, command line and local interface,
with four venture case studies in [`cases/`](cases/README.md).
