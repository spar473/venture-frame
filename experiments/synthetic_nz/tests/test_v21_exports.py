# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""CSV/Parquet row equality and the approved byte-regenerating 120-venture fixture."""

import json

import pyarrow.parquet as pq
from experiments.synthetic_nz import build_v21, common
from experiments.synthetic_nz.build_v21 import PANELS, V2_ROOT, build
from experiments.synthetic_nz.common import read_csv
from experiments.synthetic_nz.exports_v21 import fixture_digests, fixture_directory, public_csvs
from experiments.synthetic_nz.v2_validate import validate_deciders
from experiments.synthetic_nz.validate import load_panel


def test_csv_parquet_hold_identical_rows():
    for source in public_csvs(V2_ROOT):
        assert pq.read_table(source.with_suffix(".parquet")).to_pylist() == read_csv(source)


def test_committed_fixture_regenerates_byte_for_byte(tmp_path, monkeypatch):
    # The builder refuses paths outside its authorized roots, so point both at the temporary
    # folder instead of writing into the frozen v2.1 output.
    monkeypatch.setattr(common, "OUTPUT_ROOT", tmp_path)
    monkeypatch.setattr(build_v21, "V2_ROOT", tmp_path)
    root = tmp_path / "fixture-regeneration"
    build(root, n=120, fixture=True)
    count, digests = fixture_digests(root)
    committed = fixture_directory()
    record = json.loads((committed / "manifest.json").read_text())
    assert count == record["ventures"] == 120 and count <= 200
    assert digests == record["files"]
    assert {str(p.relative_to(committed)) for p in committed.rglob("*.csv")} == set(digests)
    for relative in digests:
        assert (root / relative).read_bytes() == (committed / relative).read_bytes()


def test_v21_decider_foreign_keys():
    for panel in PANELS:
        validate_deciders(load_panel(V2_ROOT, panel), read_csv(V2_ROOT / panel / "deciders.csv"))
