"""The published brief must reproduce without letting later claims into a snapshot."""

import runpy
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

BUILD = Path(__file__).resolve().parents[2] / "cases/5-velocity-100k-winners/build.py"
pytestmark = pytest.mark.skipif(not BUILD.is_file(), reason="Case lives in the Git checkout")


@pytest.mark.parametrize(
    ("published_on", "observed_by", "field", "eligible"),
    [
        ("2025-10-17", "2025-10-17", "offering", True),
        ("2025-10-18", "2025-10-15", "offering", False),
        ("2025-10-17", "2025-10-18", "offering", False),
        (None, "2025-10-15", "offering", False),
        ("2025-10-15", "2025-10-15", None, False),
    ],
)
def test_snapshot_requires_both_dates_and_a_direct_claim(
    published_on: str | None, observed_by: str, field: str | None, eligible: bool
) -> None:
    claim = {"observed_by": observed_by}
    if field is not None:
        claim["field"] = field
    snapshot_claim = runpy.run_path(str(BUILD))["snapshot_claim"]
    assert snapshot_claim(claim, {"published_on": published_on}, date(2025, 10, 17)) is eligible


def test_published_velocity_brief_matches_its_source_notes() -> None:
    subprocess.run([sys.executable, str(BUILD), "--check"], check=True)
