# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""Run original assertions with only output destinations redirected from immutable v1/v2."""

import pytest

from . import build_v2
from .build_v21 import V2_ROOT
from .common import read_json, write_json
from .config_v21 import CONFIG
from .v2_replicates import require_preflight


def main():
    require_preflight(V2_ROOT, CONFIG)
    compatibility = V2_ROOT / "compat-v2"
    build_v2.V2_ROOT = compatibility

    class Destinations:
        def pytest_collection_modifyitems(self, items):
            for item in items:
                if item.path.name == "test_panel.py":
                    item.module.OUTPUT_ROOT = V2_ROOT / "compat-v1"
                if item.path.name == "test_v2.py":
                    item.module.V2_ROOT = compatibility

    target = V2_ROOT / "analysis/tests.json"
    previous = read_json(target) if target.exists() else None
    status = pytest.main(
        [
            "experiments/synthetic_nz/tests",
            "tests/unit/test_synthetic_nz_boundary.py",
            "tests/unit/test_calibration_boundaries.py",
            "-q",
            "-p",
            "no:cacheprovider",
            "--basetemp=" + str(V2_ROOT / "test-temp-correct-path"),
        ],
        plugins=[Destinations()],
    )
    write_json(
        target,
        dict(
            exit_code=status,
            previous_invocation=previous,
            environment=(
                "Existing main .venv Python; PYTHONPATH=.:src plus "
                "synthetic-nz site-packages; no bytecode"
            ),
            destinations_only_redirected=True,
        ),
    )
    raise SystemExit(status)


if __name__ == "__main__":
    main()
