# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""Pre-registered quiet hiding and an equal-event-count homogeneous control."""

import numpy as np

from .closure_hiding import probability
from .v2_mnar import visible_closures as visible_closures
from .v2_power import fit_rows


def sensitivity(rows, truth):
    config = truth["config"]
    data = rows["closed"]
    uniforms = np.array([truth["closure_hiding_uniforms"][vid] for vid in data["ids"]])
    quiet = np.array([truth["ventures"][vid]["quiet"] for vid in data["ids"]])
    event = data["y"] == 1
    baseline = fit_rows(data)
    result = []
    for level in config["closure_hiding_sweep"]:
        limits = np.array([probability(config, q, level) for q in quiet])
        heterogeneous = event & (uniforms < limits)
        hidden_count = int(heterogeneous.sum())
        control = np.zeros(len(event), dtype=bool)
        event_indices = np.flatnonzero(event)
        control[
            event_indices[np.argsort(uniforms[event_indices], kind="stable")[:hidden_count]]
        ] = True
        pair = []
        for mechanism, hidden in (
            ("quiet_multiplier", heterogeneous),
            ("homogeneous_equal_count", control),
        ):
            keep = ~hidden
            subset = {key: value[keep] for key, value in data.items() if key != "ids"}
            fit = fit_rows(subset)
            fit.update(
                mechanism=mechanism,
                hiding_probability=level,
                hidden_events=int(hidden.sum()),
                hidden_quiet=int((hidden & quiet).sum()),
                hidden_nonquiet=int((hidden & ~quiet).sum()),
                coefficient_l1=float(
                    np.abs(np.asarray(fit["estimate"][1:]) - config["closure_coef"]).sum()
                ),
                intercept_distortion=fit["estimate"][0] - baseline["estimate"][0],
                bias_direction_pass=fit["estimate"][0] < baseline["estimate"][0],
            )
            pair.append(fit)
        assert pair[0]["events"] == pair[1]["events"]
        result.append(
            dict(
                level=level,
                fits=pair,
                slope_difference=(
                    np.array(pair[0]["estimate"])[1:] - np.array(pair[1]["estimate"])[1:]
                ).tolist(),
                changed_hidden_identities=int(np.count_nonzero(heterogeneous != control)),
            )
        )
    return dict(
        complete=baseline,
        sweep=result,
        chosen_hiding_probability=config["closure_hiding_probability"],
        quiet_multiplier=config["closure_quiet_multiplier"],
        warning=(
            "Synthetic single-cohort sensitivity, not a Monte Carlo bias estimate; "
            "equal counts isolate who is hidden."
        ),
    )
