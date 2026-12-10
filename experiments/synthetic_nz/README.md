Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# Synthetic NZ panel experiment

Offline deterministic population, events, public evidence, missing observations and decision logs. Read RESEARCH.md, PARAMETERS.md, SCHEMA.md, GENERATOR.md and REPORT.md before interpreting results. Most mechanisms are assumptions. No real entity facts are included in generated or committed artifacts.

## Build
Use Python 3.12 in the approved external environment. Run from this worktree:

```sh
PYTHONDONTWRITEBYTECODE=1 ~/venvs/synthetic-nz/bin/python -B -m experiments.synthetic_nz.build --out ~/synthetic-nz-out --seed 2026120502
```

Options: `--n 120` for the external fixture, `--preset base|sparse-evidence|high-attrition`. Both information panels are always emitted; sparse-evidence marks the low-rate panel as the focus. Data writes are restricted to resolved paths under ~/synthetic-nz-out and refused inside any checkout, including symlink aliases. Use a distinct empty output subdirectory for each experiment; rerunning a build overwrites that build's CSV/truth files. Do not mix old analysis artifacts with a new seed: rerun diagnostics afterward. The digest manifest covers only known generated panel/truth/analysis/project folders, never ref/ or the handoff.

The read-only VEE clone must exist at ~/synthetic-nz-out/ref/venture_evidence_explorer. It is consulted for vocabulary and a conservative in-memory name blocklist; the list is never saved. No generator network or model calls. No extra package installation beyond the approved requirements. CSV export works. Parquet is NOT RUN: no authorized/available Parquet backend. Do not disguise CSV as Parquet.

## Checks

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src ~/venvs/synthetic-nz/bin/python -B -m pytest experiments/synthetic_nz/tests tests/unit/test_synthetic_nz_boundary.py -q -p no:cacheprovider --basetemp="${TMPDIR:-/tmp}/synthetic-nz-test-temp"
~/venvs/synthetic-nz/bin/ruff check --no-cache experiments/synthetic_nz tests/unit/test_synthetic_nz_boundary.py
~/venvs/synthetic-nz/bin/ruff format --no-cache --check experiments/synthetic_nz tests/unit/test_synthetic_nz_boundary.py
```

Fixture rows stay external because the hard data boundary takes precedence over the conflicting committed-fixture request. The fixture/ directory contains only the recipe. The tests build 120 ventures twice. Negative controls plant prohibited imports, in-checkout output defaults and future evidence in external scratch objects; all must fail and plants are removed. Byte determinism is established on this platform/environment at fixture scale, not promised across NumPy versions.

## Existing engine diagnostics
Use the existing main-checkout Python environment for engine dependencies; expose only this worktree's source and the approved scientific environment. No packages were installed into the existing environment.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.evaluate --out ~/synthetic-nz-out
```

`--checks choices outcomes tradeoff classifier realism import` selects diagnostics. Choices call the existing sampler with its default settings and gate. Signed outcome MLE uses the existing cause-specific likelihood with oracle exposure offsets; it is not the existing Bayesian calibration service. Trade-offs use the existing Case 2 ranking prior, candidates and exact SMC. The classifier is deliberately minimal and nested by venture. Diagnostics never tune the generator. Full raw diagnostic tables stay in ~/synthetic-nz-out/analysis; REPORT.md contains synthetic summary numbers.

`python -m experiments.synthetic_nz.to_project --out ~/synthetic-nz-out --gate 2025-12-31` creates a project and proposed-claim dossier using existing schema versions. It loads and passes structural validation; absent ratings remain absent, so full evaluation correctly reports missing measurements. The mandate branch is excluded rather than inventing a sector mapping. No historical events, partner capacity or outcomes are embedded into the project format. No human review is fabricated.

No engine, API, frontend, existing schema or fixture was changed. The graph was deliberately left unchanged, and graphify update was not run. No push, PR, tag or release.

The loader reads only public panel CSVs and Case 2 definitions. It reconstructs supporting assertions with a strict deterministic template parser; it never reads truth/ or the informative flags. The parser is tested against all fixture snippets.

## Panel v2 workflow (v1 preserved)

V2_DESIGN.md and config_v2.py were committed before v2 data or recovery. The visible-only calibration is frozen; rebuilding does not recalibrate. V1's original report is preserved byte-for-byte as REPORT_V1.md, and its data/manifests remain unchanged. Do not rerun v1 commands against the historical output root.

```sh
PYTHONDONTWRITEBYTECODE=1 ~/venvs/synthetic-nz/bin/python -B -m experiments.synthetic_nz.build_v2
```

The default destination is ~/synthetic-nz-out/v2. V2 refuses the v1 output root, uses the existing pinned VEE clone, checks full names and bare tokens, adds the public deciders foreign key, and enforces expected oracle power before recovery. `--out ~/synthetic-nz-out/v2/replay` creates an independent replay. `--fixture --n 120 --out ~/synthetic-nz-out/v2/fixture-a` creates an external structural fixture; it is not declared powered for recovery. N1/N2/N3 are unticked: no Parquet backend installation/export, no generated fixture commit, and no reference-clone refresh.

With the existing engine environment and the approved scientific packages on PYTHONPATH:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.evaluate_v2 --checks preflight
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.evaluate_v2 --checks choices outcomes tradeoffs classifier validate import realism
```

Preflight checks all eight fixed generator seeds before any recovery, storing compact labelled NPZ decision inputs rather than eight large panels. Choices have 48 unchanged default-sampler fits and a pure no-capacity control on the same selected cohorts. DD11 has 10 SMC seeds per original partner and 10 prior-truth controls. Exit effects stay weak by design. The controlled five-level closure sweep uses one hiding mechanism. Held-out scoring is blocked until all registered recovery fits are complete; 2025 stage-count targets are excluded from calibration because they reveal the held-out annual total.

The public information-rate panels differ in snippet text **and derived observations**, with the seven other tables shared. Main v2 truth/manifest.json inventories final data and analysis. truth/data-manifest.json inventories the immutable generator data for byte-identity checks, excluding itself and both manifest files. All oracle/point-recovery errors and failed bars remain visible in REPORT.md.

To run the original tests without overwriting historical v1 test artifacts, use a pytest collection plugin that only redirects test_panel.py's OUTPUT_ROOT to ~/synthetic-nz-out/v2/v1-compatibility-tests. No test assertions or statistical settings change. Run the v2 tests and the existing boundary file with bytecode/cache disabled and basetemp under the v2 directory; the final handoff records the exact invocation.


## V2.1 (2026-12-06)

Read V2_1_DESIGN.md first; committed before generation at accfc5e. The four approvals
N1/N2/N3/P1 are now ticked. Historical v1/v2 approval statements above describe those
runs only. V2.1 uses its own ~/synthetic-nz-out/v2.1 directory, config_v21.py,
build_v21.py and evaluate_v21.py. Closure hiding is base .78 times 15/13 for quiet
ventures (capped at 1), with equal-count controls across the original five levels.

```sh
PYTHONDONTWRITEBYTECODE=1 ~/venvs/synthetic-nz/bin/python -B -m experiments.synthetic_nz.build_v21
PYTHONDONTWRITEBYTECODE=1 ~/venvs/synthetic-nz/bin/python -B -m experiments.synthetic_nz.build_v21 --out ~/synthetic-nz-out/v2.1/replay
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.evaluate_v21 --checks preflight
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.evaluate_v21 --checks choices tradeoffs outcomes validate classifier realism
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.run_tests_v21
```

The existing main-checkout Python provides engine dependencies; the scientific venv
on PYTHONPATH supplies the recorded numpy/scipy versions. Run no recovery before all
eight preflight cohorts pass. The test runner changes output destinations only, to
avoid rewriting v1/v2 files. No tests, bars, seeds or tolerances are weakened.


Block 2 infrastructure is approved: pyarrow 26.0.1 is installed only in the synthetic
venv. `python -m experiments.synthetic_nz.exports_v21` writes 18 Parquet copies and
checks all rows. Every Parquet field is UTF-8 text, retaining the CSV spelling,
empty strings and fixed synthetic label; no implicit numeric/null conversion.
The export uses no compression and Parquet format 2.6. Repeat for the replay folder
before comparing manifests. The committed fixture is 120 unique ventures, CSV only,
under fixture/v21; see its manifest and test_v21_exports.py.

N3 `git pull --ff-only` completed successfully on 2026-12-06 and returned Already
up to date. Public VEE revision: `1c1316741f43874ad25e10424b9e9695de9c3b30`.
The blocklist was rebuilt after the pull (5,692 normalized strings, 286 text files),
and all 4,231 full names and bare invented tokens passed case/accent-insensitive
edit-distance-2 checks. Both paired panels have identical name tables. Binary and
image names are not covered. The public deciders table/schema and its decision FK
check already existed; v2.1 full-panel foreign keys are checked again.


Current v2.1 status: Gates 1 and 2 pass; Gate 3 fails. The 2022 H1 project loads and
Open Questions runs, but mcda validate returns 13,733 missing-measurement errors.
See LOADER_GAPS.md and v2.1/analysis/loader-2022-H1.json. Block 4 was not started
because the gate failed, despite its approval. No push/PR/merge; wait for review.


2026-12-06 update: Kevin approved a dated Gate 3 amendment AFTER seeing the result.
All four amended conditions pass. The original failure remains historical; full
completeness still fails. `check_gate3_amendment.py` verifies exact missing-cell
identity and count against observations, validation, and CLI Open Questions, and
explains the pre-tracking and historical-version differences. GATE-3.md now records
PASS under the amended conditions; proceed to Block 4. No tests/bars/seeds changed.


Final Block 4 status: the replay is deterministic and the three proposal notes are
written. All three actual SMAA-2 screens are blocked by missing public ratings;
no engine picks, agreement, or counterfactual improvements are fabricated. Gate 4
passes its original execution/limits conditions, not a screening-performance bar.
39 targeted tests pass. See REPORT.md, REPLAY_DESIGN.md, proposals/, and the external
v2.1/replay-demo/REPORT.md. No engine/schema/test-bar/seed changes; wait for review.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.check_gate3_amendment
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.replay_demo
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.replay_demo --out ~/synthetic-nz-out/v2.1/replay-demo-repeat
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages $HOME/Documents/venture-frame/.venv/bin/python -B -m experiments.synthetic_nz.run_tests_v21
```

`check_gate3_amendment` preserves and supersedes the historical strict-completeness
failure in loader_v21.py; it does not make that full validation pass. The amended
gate record explains raw pre-tracking missing cells and corrects the historical
15,202 count to v1, with v2 at 13,796 for 2025 H2. No old reports/data are rewritten.
