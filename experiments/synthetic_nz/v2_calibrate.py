# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Bounded calibration to design-visible marginals only, before any recovery."""

import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np

from .build import simulate
from .common import OUTPUT_ROOT, REFERENCE, write_json
from .config_v2 import CONFIG


def counts(events, config):
    return np.asarray(
        [
            [
                sum(
                    e["event_type"] == "funding_round"
                    and e["event_date"].startswith(str(year))
                    and e["stage_label"] == stage
                    for e in events
                )
                for stage in config["stages"]
            ]
            for year in config["calibration_years"]
        ],
        dtype=float,
    )


def calibrate(config):
    config = deepcopy(config)
    config["round_scale_by_year"] = np.ones((6, 4)).tolist()
    # Start from the pre-registered v1 bases, even when a frozen v2 grid is present.
    grid = np.asarray(config["annual_funding_multiplier"])[:, None] * config["funding_base"]
    grid[5] = grid[2:5].mean(axis=0)
    target = (
        np.asarray(config["calibration_annual_counts"])[:, None]
        * config["calibration_stage_shares"]
    )
    best, best_loss, trace = None, float("inf"), []
    lower, upper = config["calibration_rate_bounds"]
    for iteration in range(config["calibration_max_iterations"]):
        config["funding_base_by_year"] = grid.tolist()
        _, _, events, _ = simulate(config, config["seed"], REFERENCE, core_only=True)
        actual = counts(events, config)
        violation = np.maximum(
            np.abs(actual / target - 1) - config["calibration_count_tolerance"], 0
        )
        loss = float(np.square(violation).sum())
        trace.append(
            dict(
                iteration=iteration,
                loss=loss,
                counts=actual.tolist(),
                grid=grid.tolist(),
                failing_cells=int((violation > 0).sum()),
            )
        )
        print(
            f"calibration {iteration}: visible-count failures={(violation > 0).sum()}, "
            f"loss={loss:.5f}",
            flush=True,
        )
        if loss < best_loss:
            best, best_loss = grid.copy(), loss
        if loss == 0:
            break
        grid[:5] = np.clip(
            grid[:5] * (target / np.maximum(actual, 1)) ** config["calibration_damping"],
            lower,
            upper,
        )
        # ALL 2025 counts are excluded: their stage targets leak the held-out annual total.
        grid[5] = grid[2:5].mean(axis=0)
    config["funding_base_by_year"] = best.tolist()
    _, _, events, _ = simulate(config, config["seed"], REFERENCE, core_only=True)
    scales = np.ones((6, 4))
    for y, year in enumerate(config["calibration_years"]):
        for stage, label in enumerate(config["stages"]):
            amounts = [
                int(e["amount_nzd"])
                for e in events
                if e["event_type"] == "funding_round"
                and e["stage_label"] == label
                and e["event_date"].startswith(str(year))
            ]
            if amounts:
                scales[y, stage] = np.clip(
                    config["round_medians"][stage] / np.median(amounts),
                    *config["calibration_amount_scale_bounds"],
                )
    config["round_scale_by_year"] = scales.tolist()
    return config, dict(
        trace=trace,
        selected_loss=best_loss,
        selected_grid=best.tolist(),
        round_scales=scales.tolist(),
        exclusion="No 2025 count or clean/health-share target was evaluated or used.",
        recovery_used=False,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUTPUT_ROOT / "v2")
    args = parser.parse_args()
    config, trace = calibrate(CONFIG)
    write_json(args.out / "analysis/calibration.json", trace)
    write_json(args.out / "analysis/calibrated-config.json", config)


if __name__ == "__main__":
    main()
