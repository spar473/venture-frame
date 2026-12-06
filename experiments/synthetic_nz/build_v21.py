# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Versioned external-only panel v2.1, with a mandatory oracle information gate."""

import argparse
import hashlib
import json
import subprocess
from copy import deepcopy
from pathlib import Path

from .build import panel, simulate
from .common import OUTPUT_ROOT, REFERENCE, read_json, validate_output, write_csv, write_json
from .config_v21 import CONFIG
from .names_v2 import NameGuardV2
from .v2_mnar import visible_closures
from .v2_power import endpoint_rows, expected_power

V2_ROOT = OUTPUT_ROOT / "v2.1"
PANELS = ("panel-v21-info25", "panel-v21-info08")
PINNED_VEE_COMMIT = "1c1316741f43874ad25e10424b9e9695de9c3b30"


def v2_output(path):
    resolved = validate_output(path)
    base = V2_ROOT.resolve()
    if resolved != base and base not in resolved.parents:
        raise ValueError("Panel v2 cannot write outside ~/synthetic-nz-out/v2.1 or overwrite v1")
    return resolved


def manifest(root, include_analysis=False):
    root = v2_output(root)
    folders = [*PANELS, "truth"]
    if include_analysis:
        folders += ["analysis", "project"]
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for folder in folders
        for path in sorted((root / folder).rglob("*"))
        if path.is_file() and path.name not in {"manifest.json", "data-manifest.json"}
    }


def load_truth(root):
    names = (
        "config",
        "ventures",
        "events",
        "risk_intervals",
        "outcomes",
        "internal_assessments",
        "decider_weights",
        "decision_intentions",
        "closure_hiding_uniforms",
    )
    return {name: read_json(root / "truth" / f"{name}.json") for name in names}


def build(out, seed=None, n=None, fixture=False):
    out = v2_output(out)
    config = deepcopy(CONFIG)
    if config["funding_base_by_year"] is None:
        raise RuntimeError("Freeze and commit the visible-only calibration before building v2")
    if fixture and (n is None or not 1 <= n <= 200):
        raise ValueError("External fixture must explicitly request 1..200 ventures")
    if n is not None:
        config["ventures"] = n
    seed = config["seed"] if seed is None else seed
    actual_commit = subprocess.run(
        ["git", "-C", str(REFERENCE), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if actual_commit != PINNED_VEE_COMMIT:
        raise RuntimeError(
            "VEE revision differs from registered clone; "
            "N3 pull 2026-12-06 confirmed the pinned revision"
        )
    shared, truth, opportunities, judgments, gates = simulate(
        config, seed, REFERENCE, name_guard=NameGuardV2(REFERENCE)
    )
    shared["deciders"] = [
        dict(
            id=f"d{d}",
            decider_label=f"Simulated partner {d}",
            note="Simulated decider. Weights are in truth/decider_weights.json.",
        )
        for d in range(3)
    ]
    truth["names"].update(vee_commit=actual_commit, bare_token_checked=True)
    power = expected_power(endpoint_rows(truth), config)
    truth["power"] = power
    truth["gate"] = dict(
        pass_gate=all(r["pass_gate"] for r in power),
        fixture_only=fixture,
        interpretation="Oracle power only; observed MNAR recovery not promised",
    )
    if not fixture and not truth["gate"]["pass_gate"]:
        write_json(out / "analysis/power-gate-failure.json", power)
        raise RuntimeError("V2 oracle power gate failed; no recovery allowed")
    if not fixture:
        truth["closure_visibility"] = visible_closures(shared, truth)
    for rate, directory in zip(
        (config["informative_rate"], config["sparse_rate"]), PANELS, strict=True
    ):
        tables, flags, links = panel(shared, opportunities, judgments, gates, rate)
        for name, rows in tables.items():
            schema = json.loads(
                (Path(__file__).parent / "schemas" / f"{name}.schema.json").read_text()
            )
            write_csv(
                out / directory / f"{name}.csv",
                rows,
                [key for key in schema["properties"] if key != "label"],
            )
        write_json(out / "truth" / f"snippets-{directory}.json", flags)
        write_json(out / "truth" / f"links-{directory}.json", links)
    for name, value in truth.items():
        write_json(out / "truth" / f"{name}.json", value)
    write_json(
        out / "truth/export-status.json",
        dict(
            csv="written",
            parquet="deferred: approved N1, Block 2 after Gate 1",
            committed_fixture="deferred: approved N2, Block 2 after Gate 1",
            vee_refresh="deferred: approved N3, Block 2 after Gate 1",
        ),
    )
    write_json(out / "truth/data-manifest.json", manifest(out))
    write_json(out / "truth/manifest.json", manifest(out))
    return dict(
        ventures=len(shared["ventures"]),
        oracle_power_pass=truth["gate"]["pass_gate"],
        weak_by_design="all four rare-exit effects",
        names=truth["names"],
        fixture=fixture,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=V2_ROOT)
    parser.add_argument("--seed", type=int, default=CONFIG["seed"])
    parser.add_argument("--n", type=int)
    parser.add_argument("--fixture", action="store_true")
    args = parser.parse_args()
    print(json.dumps(build(args.out, args.seed, args.n, args.fixture)))


if __name__ == "__main__":
    main()
