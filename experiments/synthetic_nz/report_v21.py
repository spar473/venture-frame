# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""Append v2.1 results without rewriting either historical report section."""

import subprocess

import numpy as np

from .build_v21 import V2_ROOT
from .common import read_json


def table(headers, rows):
    def cell(value):
        return f"{value:.6f}" if isinstance(value, float) else str(value)

    return "\n".join(
        [
            "| " + " | ".join(headers) + " |",
            "| " + " | ".join(["---"] * len(headers)) + " |",
            *["| " + " | ".join(map(cell, row)) + " |" for row in rows],
        ]
    )


def render(root=V2_ROOT):
    previous = subprocess.run(
        ["git", "show", "f87c152:experiments/synthetic_nz/REPORT.md"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    old = root.parent
    r1 = read_json(old / "analysis/realism.json")
    r2 = read_json(old / "v2/analysis/realism.json")
    r3 = read_json(root / "analysis/realism.json")
    cards = [{r["metric"]: r for r in report["scorecard"]} for report in (r1, r2, r3)]
    preflight = read_json(root / "analysis/preflight.json")
    hazards = read_json(root / "analysis/outcomes.json")
    mnar = read_json(root / "analysis/mnar.json")
    choices = [
        r
        for seed in preflight["seeds"]
        for r in read_json(root / "analysis/choices" / f"seed-{seed['generator_seed']}.json")
    ]
    dd = read_json(root / "analysis/tradeoffs.json")
    historic_hazards = [
        read_json(old / "analysis/outcome-recovery.json"),
        read_json(old / "v2/analysis/outcomes.json"),
    ]
    historic_choices = read_json(old / "analysis/choice-recovery.json")
    v2_choices = [
        r
        for seed in preflight["seeds"]
        for r in read_json(old / "v2/analysis/choices" / f"seed-{seed['generator_seed']}.json")
    ]
    side_by_side = [
        "## Recovery comparison across versions",
        "",
        "V1/v2 columns are preserved historical results, not new reruns. Hazard errors "
        "use each version's registered truth. V1 choice is one base cohort; v2/v2.1 "
        "choice columns are eight-cohort medians, so they are descriptive comparisons.",
        "",
        table(
            ["Endpoint", "Mode", "V1 L1", "V2 L1", "V2.1 L1"],
            [
                (
                    row["endpoint"],
                    row["mode"],
                    *[
                        next(
                            r["l1_error"]
                            for r in records
                            if r["endpoint"] == row["endpoint"] and r["mode"] == row["mode"]
                        )
                        for records in [*historic_hazards, hazards]
                    ],
                )
                for row in hazards
            ],
        ),
        "",
        table(
            ["Capacity decider", "V1 base L1", "V2 median L1", "V2.1 median L1"],
            [
                (
                    d,
                    next(
                        r["l1_error"]
                        for r in historic_choices
                        if r["decider"] == d and r["mode"] == "capacity_and_selection"
                    ),
                    *[
                        float(
                            np.median(
                                [
                                    r["l1_error"]
                                    for r in records
                                    if r["decider"] == d and r["mode"] == "capacity_and_selection"
                                ]
                            )
                        )
                        for records in (v2_choices, choices)
                    ],
                )
                for d in ("d0", "d1", "d2")
            ],
        ),
        "",
        table(
            ["DD11 d2", "V1 single ratio", "V2 median ratio", "V2.1 median ratio"],
            [
                (
                    "Different replication counts",
                    read_json(old / "analysis/tradeoff.json")["ratio_at_last"],
                    float(
                        np.median(
                            [
                                r["ratio"]
                                for r in read_json(old / "v2/analysis/tradeoffs.json")
                                if r["partner"] == "d2"
                            ]
                        )
                    ),
                    float(np.median([r["ratio"] for r in dd if r["partner"] == "d2"])),
                )
            ],
        ),
        "",
    ]
    lines = [
        "",
        "# Panel v2.1: registered quiet hiding, 2026-12-06",
        "",
        "All results below are synthetic. Earlier v1/v2 text above is preserved byte for byte.",
        "Design committed at accfc5e before generation. Base closure hiding .78; quiet "
        "multiplier 15/13, inherited from v1 (.78+.12)/.78. No calibration, seed, prior, "
        "bar or tolerance changed. Two held-out targets remained excluded from parameter "
        "choices; scoring followed all registered recovery runs.",
        "",
        "## Realism side by side",
        "",
    ]
    for held in (False, True):
        lines += [
            "Held-out targets" if held else "Design-visible targets",
            "",
            table(
                ["Metric", "V1", "V2", "V2.1", "Allowed band", "V1/V2/V2.1"],
                [
                    (
                        key,
                        cards[0][key]["generated"],
                        cards[1][key]["generated"],
                        row["generated"],
                        f"[{row['low']}, {row['high']}]",
                        "/".join(c[key]["status"] for c in cards),
                    )
                    for key, row in cards[2].items()
                    if row["held_out"] == held
                ],
            ),
            "",
        ]
    lines += [
        "## Expected power before recovery",
        "",
        table(
            ["Version", "Funding events", "Closure events", "Minimum recoverable power"],
            [
                (
                    version,
                    next(r["events"] for r in data if r["endpoint"] == "next_priced_round_36m"),
                    next(r["events"] for r in data if r["endpoint"] == "closed"),
                    min(r["power"] for r in data if r["endpoint"] != "exited"),
                )
                for version, data in (
                    ("v1", read_json(root / "analysis/power-v1.json")),
                    ("v2", read_json(old / "v2/truth/power.json")),
                    ("v2.1", read_json(root / "truth/power.json")),
                )
            ],
        ),
        "",
        table(
            [
                "Seed",
                "Endpoint",
                "Trait",
                "Planted",
                "SE",
                "Power",
                "SD",
                "Events",
                "Expected events",
                "Declaration",
                "Gate",
            ],
            [
                (
                    seed["generator_seed"],
                    r["endpoint"],
                    r["criterion"],
                    r["planted"],
                    r["se"],
                    r["power"],
                    r["trait_sd"],
                    r["events"],
                    r["expected_events"],
                    r["declaration"],
                    r["pass_gate"],
                )
                for seed in preflight["seeds"]
                for r in seed["power"]
            ],
        ),
        "",
        "## Hazards and five-level MNAR sensitivity",
        "",
        table(
            ["Endpoint", "Mode", "Estimates (intercept then slopes)", "L1", "Optimizer"],
            [
                (r["endpoint"], r["mode"], r["estimate"], r["l1_error"], r["optimizer_success"])
                for r in hazards
            ],
        ),
        "",
        f"Visible closure events: {mnar['visibility']['visible_closure_endpoint_events']} / "
        f"{mnar['visibility']['true_closure_endpoint_events']}; minimum 30.",
        "",
        table(
            [
                "Level",
                "Mechanism",
                "Visible events",
                "Hidden quiet",
                "Hidden nonquiet",
                "Intercept distortion",
                "Slope L1",
                "Direction",
            ],
            [
                (
                    row["level"],
                    r["mechanism"],
                    r["events"],
                    r["hidden_quiet"],
                    r["hidden_nonquiet"],
                    r["intercept_distortion"],
                    r["coefficient_l1"],
                    r["bias_direction_pass"],
                )
                for row in mnar["sweep"]
                for r in row["fits"]
            ],
        ),
        "",
        table(
            ["Level", "Changed hidden identities", "Difference in fitted slopes at equal counts"],
            [
                (row["level"], row["changed_hidden_identities"], row["slope_difference"])
                for row in mnar["sweep"]
            ],
        ),
        "",
        "The equal-count controls isolate composition in this synthetic cohort. Differences "
        "in slopes may be small and nonmonotone; these are not Monte Carlo bias estimates. "
        "Quiet status is independent of substance at generation. Hiding composition also "
        "changes the primary endpoint's quiet-versus-raised unknown ordering. This check "
        "retains its original band whether it passes or fails.",
        "",
        "## Choice with capacity and same-selection control",
        "",
        table(
            ["Mode", "Decider", "Median L1", "Worst L1", "Passes", "Converged"],
            [
                (
                    mode,
                    d,
                    float(
                        np.median(
                            [
                                r["l1_error"]
                                for r in choices
                                if r["mode"] == mode and r["decider"] == d
                            ]
                        )
                    ),
                    max(r["l1_error"] for r in choices if r["mode"] == mode and r["decider"] == d),
                    str(
                        sum(
                            r["pass_bar"]
                            for r in choices
                            if r["mode"] == mode and r["decider"] == d
                        )
                    )
                    + "/8",
                    str(
                        sum(
                            r["diagnostics"]["converged"]
                            for r in choices
                            if r["mode"] == mode and r["decider"] == d
                        )
                    )
                    + "/8",
                )
                for mode in ("capacity_and_selection", "no_capacity_same_selection")
                for d in ("d0", "d1", "d2")
            ],
        ),
        "",
        table(
            ["Seed", "Mode", "Decider", "L1", "Pass"],
            [
                (r["generator_seed"], r["mode"], r["decider"], r["l1_error"], r["pass_bar"])
                for r in choices
            ],
        ),
        "",
        "## DD11 unchanged bar and prior controls",
        "",
        table(
            ["Truth", "Median ratio", "Worst ratio", "Passes"],
            [
                (
                    partner,
                    float(np.median([r["ratio"] for r in dd if r["partner"] == partner])),
                    max(r["ratio"] for r in dd if r["partner"] == partner),
                    f"{sum(r['pass_bar'] for r in dd if r['partner'] == partner)}/10",
                )
                for partner in ("d0", "d1", "d2", "prior_draw")
            ],
        ),
        "",
        "The repo reference .56 is quoted, not rerun; .50 by question 15 stays the bar. "
        "Original partner truths and priors remain mismatched in places. Failures remain failures.",
        "",
        table(
            ["Truth", "SMC seed", "Draw", "Ratio", "Pass"],
            [
                (r["partner"], r["smc_seed"], r.get("draw", ""), r["ratio"], r["pass_bar"])
                for r in dd
            ],
        ),
        "",
    ]
    return previous + "\n".join(lines + side_by_side) + "\n"


if __name__ == "__main__":
    print(render(), end="")
