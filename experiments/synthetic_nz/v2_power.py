# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Expected information gate; unchanged repo cause-specific likelihood for estimation."""

from datetime import date

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

from .build import add_months

KINDS = {"next_priced_round_36m": "funding", "closed": "closure", "exited": "exit"}
GROUPS = ("team", "problem_solution", "market", "traction")


def true_outcomes(ventures, events, end):
    by_id = {v["venture_id"]: [] for v in ventures}
    for event in events:
        by_id[event["venture_id"]].append(event)
    result = []
    for venture in ventures:
        vid = venture["venture_id"]
        anchor = date.fromisoformat(venture["first_tracked_date"])
        window = add_months(anchor, 36)
        relevant = [
            e
            for e in by_id[vid]
            if anchor < date.fromisoformat(e["event_date"]) <= min(window, end)
        ]
        for endpoint, causes in (
            ("next_priced_round_36m", ["funding_round", "closure", "exit"]),
            ("closed", ["closure", "exit"]),
            ("exited", ["exit", "closure"]),
        ):
            first = next((e for e in relevant if e["event_type"] in causes), None)
            status = (
                ("event" if first["event_type"] == causes[0] else "competing_event")
                if first
                else ("no_event" if window <= end else "censored")
            )
            day = (
                first["event_date"] if first else (end.isoformat() if status == "censored" else "")
            )
            result.append(
                dict(
                    venture_id=vid,
                    anchor_date=anchor.isoformat(),
                    endpoint=endpoint,
                    status=status,
                    event_date=day,
                )
            )
    return result


def endpoint_rows(truth):
    config = truth["config"]
    latent = truth["ventures"]
    intervals = {vid: [] for vid in latent}
    for row in truth["risk_intervals"]:
        intervals[row["venture_id"]].append(row)
    end = date.fromisoformat(config["end"])
    output = {}
    for endpoint, kind in KINDS.items():
        ids, x, y, exposure = [], [], [], []
        for row in truth["outcomes"]:
            if row["endpoint"] != endpoint:
                continue
            vid = row["venture_id"]
            anchor = date.fromisoformat(row["anchor_date"])
            stop = (
                date.fromisoformat(row["event_date"])
                if row["event_date"]
                else min(add_months(anchor, 36), end)
            )
            total = 0.0
            for segment in intervals[vid]:
                lower = max(anchor, date.fromisoformat(segment["start"]))
                upper = min(stop, date.fromisoformat(segment["end"]))
                if upper > lower:
                    if f"{kind}_base" in segment:
                        base = segment[f"{kind}_base"]
                    else:
                        base = config[f"{kind}_base"][segment["stage"]]
                        if kind == "funding":
                            base *= config["annual_funding_multiplier"][lower.year - 2020]
                    total += (
                        base
                        * np.exp(latent[vid]["sector_shift"] + latent[vid]["frailty"])
                        * (upper - lower).days
                        / 365.25
                    )
            ids.append(vid)
            x.append(np.asarray(latent[vid]["traits"]) - 0.5)
            y.append(float(row["status"] == "event"))
            exposure.append(total)
        output[endpoint] = dict(
            ids=ids, x=np.asarray(x), y=np.asarray(y), exposure=np.asarray(exposure)
        )
    return output


def expected_power(rows, config):
    result = []
    alpha = config.get("power_alpha", 0.05)
    critical = norm.ppf(1 - alpha / 2)
    for endpoint, data in rows.items():
        kind = KINDS[endpoint]
        coefficients = np.asarray(config[f"{kind}_coef"])
        design = np.column_stack((np.ones(len(data["x"])), data["x"]))
        mu = data["exposure"] * np.exp(data["x"] @ coefficients)
        information = design.T @ (mu[:, None] * design)
        identified = np.linalg.matrix_rank(information) == 5
        ses = np.sqrt(np.diag(np.linalg.inv(information)))[1:] if identified else [None] * 4
        required = config.get("recoverable_effects", {}).get(kind, [False] * 4)
        for j, (effect, se) in enumerate(zip(coefficients, ses, strict=True)):
            power = (
                float(norm.cdf(-critical - abs(effect) / se) + norm.sf(critical - abs(effect) / se))
                if se
                else None
            )
            result.append(
                dict(
                    endpoint=endpoint,
                    criterion=GROUPS[j],
                    planted=float(effect),
                    se=None if se is None else float(se),
                    power=power,
                    trait_sd=float(data["x"][:, j].std()),
                    events=int(data["y"].sum()),
                    expected_events=float(mu.sum()),
                    declaration="recoverable" if required[j] else "weak by design",
                    pass_gate=(
                        not required[j]
                        or power is not None
                        and power >= config.get("power_required", 0.8)
                    ),
                )
            )
    return result


def require_power(truth):
    rows = endpoint_rows(truth)
    power = expected_power(rows, truth["config"])
    failed = [r for r in power if not r["pass_gate"]]
    if failed:
        raise RuntimeError(f"Power gate failed before recovery: {failed}")
    return rows, power


def fit_rows(data):
    """Same objective, BFGS settings and outputs as v1; no new error tolerance."""
    from mcda_studio.calibration import likelihood

    x, y, exposure = data["x"], data["y"], data["exposure"]

    def objective(b):
        encoded = likelihood.OutcomeData.build(
            (b[0] + x @ b[1:])[:, None],
            np.ones((len(x), 1)),
            [likelihood.Observation(d, t, 0) for d, t in zip(y, exposure, strict=True)],
            [0],
        )
        value = likelihood.log_likelihood(encoded, np.ones((1, 1)), np.zeros(1), np.ones(1))[0]
        residual = y - np.exp(b[0] + x @ b[1:]) * exposure
        return -float(value), -np.r_[residual.sum(), x.T @ residual]

    fit = minimize(objective, np.zeros(5), jac=True, method="BFGS", options={"gtol": 1e-6})
    return dict(
        estimate=fit.x.tolist(),
        optimizer_success=bool(fit.success),
        optimizer_message=str(fit.message),
        cases=len(y),
        events=int(y.sum()),
    )
