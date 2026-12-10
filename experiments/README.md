# experiments/

> Research experiment on VCBench founder data. It tests a method. It says nothing about New
> Zealand deals, and it is not used by the Venture Frame ranking.

This folder holds research code that sits **beside** Venture Frame, not inside it.

## What this is

- `vcbench/`: a harness for testing text and structured-data classifiers on the public VCBench
  founder file, under a protocol frozen before any model runs (`vcbench/PROTOCOL.md`).

## What this is not

- Not part of the product. The engine (`src/mcda_studio/`), the API and the app (`frontend/`)
  import nothing from here, and `pyproject.toml` gains no dependency for it.
  `tests/unit/test_experiments_boundary.py` enforces both.
- Not evidence about New Zealand ventures. VCBench labels founder-level outcomes in an enriched,
  non-NZ sample; the task, the label and the sample differ from any NZ screening question.
- Not leaderboard results. The VCBench leaderboard scores private labels we do not have.
- No data. The VCBench files live only in `$MCDA_DATA/vcbench/` and never enter this
  repository, a commit, a pull request or a screenshot. `vcbench/load.py` refuses any input or
  output path that resolves (symlinks included) inside the repository checkout.

## Environment

The experiments use their own virtual environment, separate from the repository `.venv`:

```sh
python3.12 -m venv experiments/.venv          # ignored by git (.venv/ in .gitignore)
experiments/.venv/bin/python -m pip install pytest
experiments/.venv/bin/python -m pip install -r experiments/requirements-ml.txt   # only once approved
cd experiments && .venv/bin/python -m pytest
```

`requirements-ml.txt` lists the machine-learning packages the protocol needs. They are installed
only into `experiments/.venv`, and only once the owner has approved them.

## Data location

`$MCDA_DATA/vcbench/` holds the two input files (read-only). Outputs go to
`$MCDA_DATA/vcbench/out/` and logs to `$MCDA_DATA/vcbench/logs/`. File digests and row counts are
recorded in `$MCDA_DATA/HANDOFF-VCBENCH.md`, not here.

## synthetic_nz/

`synthetic_nz/` is a synthetic New Zealand venture panel (v2.1 to v2.3) with a replay demo.
Every venture, founder and investor is invented, and the generator plants its own rules.

- Experiment code only. The engine, API and app never import it
  (`tests/unit/test_synthetic_nz_boundary.py` enforces this). Its data stays in `~/synthetic-nz-out/`.
- Its numbers measure the generator's own assumptions. They are not evidence about New Zealand
  ventures, and they say nothing about whether Venture Frame is valid.
- Start with `synthetic_nz/REPORT.md`, then `synthetic_nz/LOADER_GAPS.md`.
- Tests use the alternate recipe in `synthetic_nz/README.md` ("Existing engine diagnostics"): the main
  `.venv` Python with the synthetic venv's `site-packages` on `PYTHONPATH`, run from the repo root:
  `PYTHONPATH=.:src:$HOME/venvs/synthetic-nz/lib/python3.12/site-packages <main .venv python> -B -m pytest experiments/synthetic_nz/tests -q -p no:cacheprovider`
