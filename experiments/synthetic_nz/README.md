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
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src ~/venvs/synthetic-nz/bin/python -B -m pytest experiments/synthetic_nz/tests tests/unit/test_synthetic_nz_boundary.py -q -p no:cacheprovider --basetemp="$HOME/synthetic-nz-out/test-temp"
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
