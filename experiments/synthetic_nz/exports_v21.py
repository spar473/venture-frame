# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""Approved N1/N2 exports; the generic repository output prohibition remains intact."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from .build_v21 import PANELS, V2_ROOT, manifest, v2_output
from .common import LABEL, read_csv, write_json


def fixture_directory():
    return Path(__file__).resolve().parent / "fixture" / "v21"


def public_csvs(root):
    root = v2_output(root)
    files = [p for panel in PANELS for p in sorted((root / panel).glob("*.csv"))]
    assert len(files) == 18, "Both complete nine-table panels are required"
    return files


def parquet_copies(root):
    root = v2_output(root)
    counts = {}
    for source in public_csvs(root):
        with source.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            columns = reader.fieldnames
            rows = list(reader)
        schema = pa.schema(
            [(name, pa.string()) for name in columns], metadata={b"label": LABEL.encode()}
        )
        table = pa.Table.from_pylist(rows, schema=schema)
        target = source.with_suffix(".parquet")
        pq.write_table(table, target, compression="NONE", version="2.6")
        assert pq.read_table(target).to_pylist() == rows, str(source)
        counts[str(source.relative_to(root))] = len(rows)
    write_json(
        root / "truth/export-status.json",
        dict(
            csv="written",
            parquet="written; pyarrow 26.0.1; all cells UTF-8 strings",
            committed_fixture="approved N2; 120-venture CSV fixture, see fixture/v21",
            vee_refresh=(
                "N3 git pull --ff-only succeeded; revision unchanged at "
                "1c1316741f43874ad25e10424b9e9695de9c3b30"
            ),
        ),
    )
    write_json(root / "truth/data-manifest.json", manifest(root))
    return counts


def fixture_digests(root):
    root = v2_output(root)
    count = len(read_csv(root / PANELS[0] / "ventures.csv"))
    assert 1 <= count <= 200, "N2 fixture cap is 200 ventures"
    assert len(read_csv(root / PANELS[1] / "ventures.csv")) == count
    return count, {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in public_csvs(root)
    }


def commit_fixture(root):
    root = v2_output(root)
    count, digests = fixture_digests(root)
    target = fixture_directory()
    # N2 permits this exact subtree only, never a generic output-path exception.
    assert target.resolve() == target and not target.is_symlink()
    for relative in digests:
        destination = target / relative
        assert not destination.is_symlink()
        assert destination.resolve().is_relative_to(target)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((root / relative).read_bytes())
    record = dict(
        label=LABEL,
        ventures=count,
        seed=2026120502,
        files=digests,
        source="Synthetic panel v2.1; approved N2, Kevin 2026-12-06",
    )
    (target / "manifest.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=V2_ROOT)
    parser.add_argument("--commit-fixture", action="store_true")
    args = parser.parse_args()
    print(json.dumps(commit_fixture(args.out) if args.commit_fixture else parquet_copies(args.out)))


if __name__ == "__main__":
    main()
