# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Nested, single-parameter closure hiding sensitivity; no selected recovery result."""

import numpy as np

from .v2_power import fit_rows


def sensitivity(rows, truth):
    config = truth["config"]
    data = rows["closed"]
    uniforms = np.array([truth["closure_hiding_uniforms"][vid] for vid in data["ids"]])
    baseline = fit_rows(data)
    result = []
    for level in config["closure_hiding_sweep"]:
        keep = (data["y"] == 0) | (uniforms >= level)
        subset = {key: value[keep] for key, value in data.items() if key != "ids"}
        fit = fit_rows(subset)
        fit.update(
            hiding_probability=level,
            coefficient_l1=float(
                np.abs(np.asarray(fit["estimate"][1:]) - config["closure_coef"]).sum()
            ),
            intercept_distortion=fit["estimate"][0] - baseline["estimate"][0],
            bias_direction_pass=fit["estimate"][0] < baseline["estimate"][0],
        )
        result.append(fit)
    return dict(
        complete=baseline,
        sweep=result,
        chosen_hiding_probability=config["closure_hiding_probability"],
        mechanism=(
            "Only event-dependent closure hiding; "
            "non-events fully observed in this controlled sweep."
        ),
        warning=(
            "Single-seed selection distortion, not a Monte Carlo bias estimate; "
            "error need not be monotone."
        ),
    )


def visible_closures(shared, truth):
    complete = sum(r["endpoint"] == "closed" and r["status"] == "event" for r in truth["outcomes"])
    visible = sum(r["endpoint"] == "closed" and r["status"] == "event" for r in shared["outcomes"])
    count = dict(
        true_closure_endpoint_events=complete,
        visible_closure_endpoint_events=visible,
        hiding_probability=truth["config"]["closure_hiding_probability"],
        minimum_required=truth["config"]["visible_closure_min"],
    )
    if visible < count["minimum_required"]:
        raise RuntimeError(f"Visible closure gate failed before MNAR fits: {count}")
    return count
