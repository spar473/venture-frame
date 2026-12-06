# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Run frozen v2 checks; no held-out scoring before recovery completion."""

import argparse
from pathlib import Path

import numpy as np

from .build_v21 import PANELS, V2_ROOT, load_truth, manifest, v2_output
from .common import read_csv, read_json, write_json
from .evaluate import classifier_check, realism
from .v2_power import KINDS, endpoint_rows, expected_power, fit_rows
from .v2_replicates import choice_seed, preflight, require_preflight, tradeoffs
from .v2_validate import names_v2, validate_v2
from .v21_mnar import sensitivity, visible_closures
from .validate import load_panel


def outcomes(root, truth):
    from mcda_studio.domain.weight_samples import LIMITATIONS

    config = truth["config"]
    require_preflight(root, config)
    complete = endpoint_rows(truth)
    public = read_csv(root / PANELS[0] / "outcomes.csv")
    known = {(r["venture_id"], r["endpoint"]): r["status"] != "unknown" for r in public}
    output = []
    for endpoint, rows in complete.items():
        for mode in ("oracle_complete", "observed_MNAR"):
            keep = (
                np.ones(len(rows["ids"]), dtype=bool)
                if mode == "oracle_complete"
                else np.array([known[vid, endpoint] for vid in rows["ids"]])
            )
            selected = {key: values[keep] for key, values in rows.items() if key != "ids"}
            fit = fit_rows(selected)
            planted = config[f"{KINDS[endpoint]}_coef"]
            output.append(
                fit
                | dict(
                    endpoint=endpoint,
                    mode=mode,
                    planted=planted,
                    l1_error=float(np.abs(np.asarray(fit["estimate"][1:]) - planted).sum()),
                    limitations=list(LIMITATIONS),
                    recovery_rule=(
                        "Unchanged v1 estimates/optimizer/L1; "
                        "no numeric hazard error bar was registered"
                    ),
                )
            )
    write_json(root / "analysis/outcomes.json", output)
    shared = {"outcomes": public}
    visibility = visible_closures(shared, truth)
    write_json(
        root / "analysis/mnar.json", sensitivity(complete, truth) | {"visibility": visibility}
    )
    return output


def final_realism(root, config):
    require_preflight(root, config)
    # Held-out scoring is intentionally unavailable until every registered fit is complete.
    choices = [
        read_json(root / "analysis/choices" / f"seed-{seed}.json")
        for seed in config["choice_generator_seeds"]
    ]
    assert all(len(rows) == 6 for rows in choices), (
        "Complete all 48 choice fits before held-out scoring"
    )
    assert len(read_json(root / "analysis/tradeoffs.json")) == 40
    assert len(read_json(root / "analysis/outcomes.json")) == 6
    return realism(root, panel=PANELS[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=V2_ROOT)
    parser.add_argument(
        "--checks",
        nargs="+",
        required=True,
        choices=[
            "preflight",
            "choices",
            "tradeoffs",
            "outcomes",
            "validate",
            "classifier",
            "realism",
            "import",
        ],
    )
    parser.add_argument("--seed-index", type=int, choices=range(8))
    args = parser.parse_args()
    root = v2_output(args.out)
    truth = load_truth(root)
    config = truth["config"]
    for check in args.checks:
        if check == "preflight":
            shared = load_panel(root, PANELS[0])
            before_root = V2_ROOT.parent
            before = {
                name: read_json(before_root / "truth" / f"{name}.json")
                for name in ("config", "ventures", "risk_intervals", "outcomes")
            }
            write_json(
                root / "analysis/power-v1.json",
                expected_power(endpoint_rows(before), before["config"]),
            )
            preflight(root, config, shared, truth)
        elif check == "choices":
            indexes = [args.seed_index] if args.seed_index is not None else range(8)
            for index in indexes:
                choice_seed(root, config, index)
        elif check == "tradeoffs":
            tradeoffs(root, config)
        elif check == "outcomes":
            outcomes(root, truth)
        elif check == "validate":
            result = {panel: validate_v2(root, panel) for panel in PANELS}
            result["names"] = names_v2(load_panel(root, PANELS[0]))
            write_json(root / "analysis/validation.json", result)
        elif check == "classifier":
            require_preflight(root, config)
            classifier_check(root, panel_names=PANELS)
        elif check == "realism":
            final_realism(root, config)
        else:
            from .to_project import build_project

            build_project(root, panel=PANELS[0])
        print(f"completed {check}", flush=True)
    write_json(root / "truth/manifest.json", manifest(root, include_analysis=True))


if __name__ == "__main__":
    main()
