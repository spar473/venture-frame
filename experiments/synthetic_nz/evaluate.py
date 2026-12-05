# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This
# checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Registered recovery and realism diagnostics. Never edits generator parameters."""

import argparse
import json
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

from .build import add_months
from .common import OUTPUT_ROOT, digest_manifest, read_csv, read_json, validate_output, write_json
from .config import CONFIG


def choice_recovery(root):
    from mcda_studio.calibration import choices, report, sampler
    from mcda_studio.methods.nested_dirichlet import make_prior

    assessments = read_json(root / "truth/internal_assessments.json")
    planted = read_json(root / "truth/decider_weights.json")
    outputs = []
    for mode, records in (
        ("capacity_and_selection", read_csv(root / "panel-v1-info25/decisions.csv")),
        ("unconstrained_no_selection", read_json(root / "truth/unconstrained_decisions.json")),
    ):
        for d, truth in enumerate(planted):
            rows = [r for r in records if r["decider_id"] == f"d{d}"]
            x = np.array(
                [np.array(assessments[r["venture_id"]]).reshape(4, 4).mean(axis=1) for r in rows]
            )
            y = np.array([r["action"] == "advance" for r in rows], dtype=float)
            ids = ["team", "problem_solution", "market", "traction"]
            prior = make_prior(
                ids, {None: ids}, {k: 0.25 for k in ids}, {None: CONFIG["choice_prior_kappa"]}
            )
            data = choices.ChoiceData.build(x, np.ones_like(x), y, list(range(4)))
            settings = sampler.SamplerSettings(seed=CONFIG["recovery_seed"] + d)
            chains = sampler.run(
                choices.choice_problem(prior, data, float(np.clip(y.mean(), 0.001, 0.999))),
                settings,
            )
            diag = report.diagnose(prior, chains)
            mean = chains.weights.mean(axis=(0, 1))
            error = float(np.abs(mean - np.asarray(truth)).sum())
            outputs.append(
                dict(
                    mode=mode,
                    decider=f"d{d}",
                    cases=len(rows),
                    accept_rate=float(y.mean()),
                    truth=truth,
                    estimated=mean.tolist(),
                    l1_error=error,
                    bar=CONFIG["recovery_l1_bar"],
                    pass_bar=error <= CONFIG["recovery_l1_bar"] and diag.converged,
                    diagnostics=diag.model_dump(mode="json"),
                    note=(
                        "Four group weights fit to stored internal assessments; "
                        "within-group weights fixed equal. Provisional posterior "
                        "when not converged; no sidecar is written."
                    ),
                )
            )
            write_json(root / "analysis/choice-recovery.json", outputs)
            print(f"choice {mode} d{d}: L1={error:.4f}, converged={diag.converged}", flush=True)
    return outputs


def outcome_recovery(root):
    from mcda_studio.calibration import likelihood
    from mcda_studio.domain.weight_samples import LIMITATIONS as CALIBRATION_LIMITATIONS

    config = read_json(root / "truth/config.json")
    latent = read_json(root / "truth/ventures.json")
    true = read_json(root / "truth/outcomes.json")
    known = {
        (r["venture_id"], r["endpoint"]): r for r in read_csv(root / "panel-v1-info25/outcomes.csv")
    }
    intervals = read_json(root / "truth/risk_intervals.json")
    by_vid = {vid: [] for vid in latent}
    for row in intervals:
        by_vid[row["venture_id"]].append(row)
    end = date.fromisoformat(config["end"])
    outputs = []
    for endpoint, kind in (
        ("next_priced_round_36m", "funding"),
        ("closed", "closure"),
        ("exited", "exit"),
    ):
        full = []
        for row in true:
            if row["endpoint"] != endpoint:
                continue
            vid = row["venture_id"]
            anchor = date.fromisoformat(row["anchor_date"])
            stop = (
                date.fromisoformat(row["event_date"])
                if row["event_date"]
                else min(add_months(anchor, 36), end)
            )
            integrated = 0.0
            for segment in by_vid[vid]:
                lower = max(anchor, date.fromisoformat(segment["start"]))
                upper = min(stop, date.fromisoformat(segment["end"]))
                if upper > lower:
                    base = config[f"{kind}_base"][segment["stage"]]
                    if kind == "funding":
                        base *= config["annual_funding_multiplier"][lower.year - 2020]
                    integrated += (
                        base
                        * np.exp(latent[vid]["sector_shift"] + latent[vid]["frailty"])
                        * (upper - lower).days
                        / 365.25
                    )
            full.append(
                (vid, np.array(latent[vid]["traits"]) - 0.5, row["status"] == "event", integrated)
            )
        for mode in ("oracle_complete", "observed_MNAR"):
            selected = [
                r
                for r in full
                if mode == "oracle_complete" or known[r[0], endpoint]["status"] != "unknown"
            ]
            x = np.array([r[1] for r in selected])
            y = np.array([r[2] for r in selected], dtype=float)
            exposure = np.array([r[3] for r in selected])

            # Existing likelihood reads this as a one-column linear predictor; offsets are
            # integrated separately in the exposure. No engine likelihood is changed.
            def objective(b, x=x, y=y, exposure=exposure):
                data = likelihood.OutcomeData.build(
                    (b[0] + x @ b[1:])[:, None],
                    np.ones((len(x), 1)),
                    [likelihood.Observation(d, t, 0) for d, t in zip(y, exposure, strict=True)],
                    [0],
                )
                value = likelihood.log_likelihood(data, np.ones((1, 1)), np.zeros(1), np.ones(1))[0]
                residual = y - np.exp(b[0] + x @ b[1:]) * exposure
                gradient = -np.r_[residual.sum(), x.T @ residual]
                return -float(value), gradient

            fit = minimize(objective, np.zeros(5), jac=True, method="BFGS", options={"gtol": 1e-6})
            truth = np.asarray(config[f"{kind}_coef"])
            error = float(np.abs(fit.x[1:] - truth).sum())
            outputs.append(
                dict(
                    endpoint=endpoint,
                    mode=mode,
                    cases=len(x),
                    events=int(y.sum()),
                    true_coefficients=truth.tolist(),
                    estimated_coefficients=fit.x[1:].tolist(),
                    intercept=float(fit.x[0]),
                    l1_error=error,
                    optimizer_success=bool(fit.success),
                    optimizer_message=str(fit.message),
                    limitations=list(CALIBRATION_LIMITATIONS),
                    note=(
                        "Auxiliary signed-coefficient MLE calls existing repo cause-specific "
                        "likelihood; oracle stage/year/sector/frailty exposure offsets are known. "
                        "This is not the repo Bayesian weight calibration service."
                    ),
                )
            )
    write_json(root / "analysis/outcome-recovery.json", outputs)
    return outputs


def tradeoff_recovery(root, project):
    from mcda_studio.domain.project import Project
    from mcda_studio.methods import tradeoff as tm
    from mcda_studio.services import tradeoff_service as service

    # Complete neutral reference performances for question construction only, never backfilled
    # into the import artifact. Questions use actual Case 2 value-function levels.
    data = project.model_dump(mode="json")
    data["alternatives"] = data["alternatives"][:2]
    data["performances"] = []
    for alt in data["alternatives"]:
        for c in data["criteria"]:
            if c["scale"] is not None:
                scale = c["scale"]
                value = (
                    scale["labels"][len(scale["labels"]) // 2]
                    if scale["labels"]
                    else (scale["lower"] + scale["upper"]) / 2
                )
                data["performances"].append(
                    dict(alternative_id=alt["id"], criterion_id=c["id"], value=value)
                )
    model = Project.model_validate(data)
    ctx = service.context(model, "technical_ip", "ranking")
    candidates = service.candidates(ctx)
    contrasts = np.array([c.contrast for c in candidates])
    planted = np.repeat(np.asarray(read_json(root / "truth/decider_weights.json")[2]) / 4, 4)
    groups = ["team", "problem_solution", "market", "traction"]
    # Map explicitly; the Case 2 tree order may differ from the public rubric order.
    cid_group = {c.id: c.parent_id for c in model.criteria if c.scale is not None}
    truth = np.array([planted[groups.index(cid_group[leaf]) * 4] for leaf in ctx.prior.leaf_ids])
    write_json(
        root / "truth/elicitation-partner.json",
        dict(
            decider="d2",
            leaf_ids=list(ctx.prior.leaf_ids),
            weights=truth.tolist(),
            note="Truthful synthetic respondent; no human judgements.",
        ),
    )
    settings = tm.SmcSettings(seed=CONFIG["recovery_seed"])
    state = tm.SmcState.start(ctx.prior, settings)
    asked = set()
    curve = []
    for question in range(CONFIG["dd11_questions"] + 1):
        error = float(np.abs(state.weights.mean(axis=0) - truth).sum())
        curve.append(dict(questions=question, l1_error=error))
        if question == CONFIG["dd11_questions"]:
            break
        index = tm.select_question(tm.answer_probabilities(state.weights, contrasts), asked)
        if index is None:
            break
        asked.add(index)
        contrast = contrasts[index]
        answer = contrast if truth @ contrast >= 0 else -contrast
        assert state.add(answer, settings.moves) > 0, "Truthful answer emptied SMC particles"
    ratio = curve[-1]["l1_error"] / curve[0]["l1_error"]
    result = dict(
        curve=curve,
        ratio_at_last=ratio,
        bar=CONFIG["dd11_ratio_bar"],
        pass_bar=curve[-1]["questions"] == 15 and ratio <= 0.5,
        particles=settings.particles,
        moves=settings.moves,
        partner="d2",
        note=(
            "Single-partner error curve; not DD11's 40-truth replication. "
            "Truth is on some ranking-prior boundaries."
        ),
    )
    write_json(root / "analysis/tradeoff.json", result)
    return result


def classifier_check(root, panel_names=("panel-v1-info25", "panel-v1-info08")):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import balanced_accuracy_score, precision_score, recall_score
    from sklearn.model_selection import GridSearchCV, GroupKFold
    from sklearn.pipeline import Pipeline

    results = []
    for panel in panel_names:
        rows = read_csv(root / panel / "evidence.csv")
        flags = {
            r["snippet_id"]: r["informative"]
            for r in read_json(root / "truth" / f"snippets-{panel}.json")
        }
        x = np.array([r["text"] for r in rows])
        y = np.array([flags[r["snippet_id"]] for r in rows], dtype=int)
        groups = np.array([r["venture_id"] for r in rows])
        folds = CONFIG["classifier_folds"]
        pipe = Pipeline(
            [
                ("text", TfidfVectorizer()),
                (
                    "clf",
                    LogisticRegression(
                        max_iter=CONFIG["classifier_max_iter"], random_state=CONFIG["recovery_seed"]
                    ),
                ),
            ]
        )
        # Explicit outer loop passes only training-venture groups into the inner search.
        prediction = np.zeros_like(y)
        chosen = []
        for train, test in GroupKFold(folds[0]).split(x, y, groups):
            assert not set(groups[train]) & set(groups[test])
            search = GridSearchCV(
                pipe,
                {"clf__C": CONFIG["classifier_C"]},
                cv=GroupKFold(folds[1]),
                scoring="balanced_accuracy",
                n_jobs=1,
            )
            search.fit(x[train], y[train], groups=groups[train])
            prediction[test] = search.predict(x[test])
            chosen.append(search.best_params_["clf__C"])
        results.append(
            dict(
                panel=panel,
                snippets=len(y),
                informative=int(y.sum()),
                informative_rate=float(y.mean()),
                recall=float(recall_score(y, prediction, zero_division=0)),
                precision=float(precision_score(y, prediction, zero_division=0)),
                balanced_accuracy=float(balanced_accuracy_score(y, prediction)),
                chosen_C=chosen,
                nesting="3 outer / 3 inner GroupKFold by venture",
                note=(
                    "Deterministic template syntax is learnable; "
                    "no claim about real public-data recall."
                ),
            )
        )
        print(f"classifier {panel}: recall={results[-1]['recall']:.4f}", flush=True)
    write_json(root / "analysis/classifier.json", results)
    return results


def realism(root, panel="panel-v1-info25"):
    config = read_json(root / "truth/config.json")
    tables = {t: read_csv(root / panel / f"{t}.csv") for t in ("ventures", "events", "outcomes")}
    all_events = read_json(root / "truth/events.json")
    latent = read_json(root / "truth/ventures.json")
    truth = read_json(root / "truth/outcomes.json")
    rows = []

    def add(metric, generated, target, low, high, basis, held_out=False):
        rows.append(
            dict(
                metric=metric,
                generated=generated,
                target=target,
                low=low,
                high=high,
                basis=basis,
                held_out=held_out,
                status="pass" if low <= generated <= high else "fail",
            )
        )

    for year in range(2020, 2026):
        subset = [
            e
            for e in all_events
            if e["event_type"] == "funding_round" and e["event_date"].startswith(str(year))
        ]
        target = {2020: 140, 2021: 175, 2022: 135, 2023: 144, 2024: 146, 2025: 166}[year]
        basis = {2023: "R05 different coverage", 2024: "R01", 2025: "R03"}.get(year, "assumption")
        tolerance = 0.30 if year == 2025 else 0.35
        add(
            f"funding_count_{year}",
            len(subset),
            target,
            target * (1 - tolerance),
            target * (1 + tolerance),
            basis,
            year == 2025,
        )
        shares = [0.16, 0.65, 0.11, 0.08]
        for j, stage in enumerate(config["stages"]):
            rounds = [e for e in subset if e["stage_label"] == stage]
            stage_target = target * shares[j]
            add(
                f"funding_count_{year}_{stage}",
                len(rounds),
                stage_target,
                stage_target * 0.65,
                stage_target * 1.35,
                "assumption: R01 H2 shares transferred to other years",
            )
            median = float(np.median([int(e["amount_nzd"]) for e in rounds])) if rounds else 0.0
            amount = config["round_medians"][j]
            add(
                f"median_nzd_{year}_{stage}",
                median,
                amount,
                amount * 0.6,
                amount * 1.4,
                "assumption; R04 magnitude only",
            )
    ventures = {v["venture_id"]: v for v in tables["ventures"]}
    seed = [
        v
        for v in ventures.values()
        if v["entry_stage"] == "Seed" and v["first_tracked_date"] <= "2022-12-31"
    ]
    for months, target in ((24, 0.18), (36, 0.26)):
        successes = []
        for v in seed:
            anchor = date.fromisoformat(v["first_tracked_date"])
            eligible = [
                e
                for e in all_events
                if e["venture_id"] == v["venture_id"]
                and anchor < date.fromisoformat(e["event_date"]) <= add_months(anchor, months)
                and e["event_type"] in {"funding_round", "closure", "exit"}
            ]
            successes.append(bool(eligible and eligible[0]["event_type"] == "funding_round"))
        add(
            f"seed_next_priced_{months}m",
            float(np.mean(successes)),
            target,
            target - 0.10,
            target + 0.10,
            "assumption; next-priced includes same-stage rounds, not seed-to-A",
        )
    complete = [r for r in truth if r["endpoint"] == "closed" and r["anchor_date"] <= "2022-12-31"]
    add(
        "closed_36m",
        sum(r["status"] == "event" for r in complete) / len(complete),
        0.20,
        0.10,
        0.30,
        "assumption bounded qualitatively by R06",
    )
    exited = [r for r in truth if r["endpoint"] == "exited" and r["anchor_date"] <= "2022-12-31"]
    add(
        "exited_36m",
        sum(r["status"] == "event" for r in exited) / len(exited),
        0.04,
        0,
        0.14,
        "assumption",
    )
    funded = [
        e
        for e in all_events
        if e["event_type"] == "funding_round" and e["event_date"].startswith("2024")
    ]
    share = sum(
        ventures[e["venture_id"]]["sector"] in {"cleantech", "healthtech"} for e in funded
    ) / max(1, len(funded))
    add("clean_health_2024_deal_share", share, 0.28, 0.18, 0.38, "R01", True)
    vocab = [
        s
        for family in json.loads(
            (
                __import__("experiments.synthetic_nz.common", fromlist=["REFERENCE"]).REFERENCE
                / "schema/vocabulary/general-b1.json"
            ).read_text()
        )["fields"]["sector_normalised"]["families"].values()
        for s in family
    ]
    probs = np.asarray(config["sector_p"]) / sum(config["sector_p"])
    for sector, p in zip(vocab, probs, strict=True):
        add(
            f"population_sector_{sector}",
            sum(v["sector"] == sector for v in ventures.values()) / len(ventures),
            float(p),
            max(0, float(p) - 0.10),
            min(1, float(p) + 0.10),
            "assumption; population mix differs from deal mix",
        )
    lag = [
        (date.fromisoformat(e["reported_date"]) - date.fromisoformat(e["event_date"])).days
        for e in all_events
        if not e["intake"] and e["ever_reported"]
    ]
    add(
        "reporting_lag_median_nonintake_days",
        float(np.median(lag)),
        35,
        15,
        90,
        "assumption; no verified individual disclosure-lag target",
    )
    primary = [r for r in tables["outcomes"] if r["endpoint"] == "next_priced_round_36m"]
    add(
        "unknown_share",
        sum(r["status"] == "unknown" for r in primary) / len(primary),
        0.40,
        0.25,
        0.55,
        "assumption",
    )
    quiet_closure = {
        r["venture_id"]
        for r in truth
        if r["endpoint"] == "closed" and r["status"] == "event" and latent[r["venture_id"]]["quiet"]
    }
    raised = {
        r["venture_id"]
        for r in truth
        if r["endpoint"] == "next_priced_round_36m" and r["status"] == "event"
    }
    qrate = np.mean([r["status"] == "unknown" for r in primary if r["venture_id"] in quiet_closure])
    rrate = np.mean([r["status"] == "unknown" for r in primary if r["venture_id"] in raised])
    add(
        "quiet_closure_unknown_minus_raised_unknown",
        float(qrate - rrate),
        0.30,
        0.10,
        1.0,
        "assumption: MNAR visibility ordering",
    )
    balance = {
        endpoint: dict(
            Counter(r["status"] for r in tables["outcomes"] if r["endpoint"] == endpoint)
        )
        for endpoint in ("next_priced_round_36m", "closed", "exited")
    }
    result = dict(
        scorecard=rows,
        class_balance=balance,
        quiet_closure_unknown=float(qrate),
        raised_unknown=float(rrate),
        seed_cohort=len(seed),
        note=(
            "Year counts include true unreported events; public counts reported separately. "
            "No post-recovery calibration. Comparison to national funded counts is "
            "imperfect in coverage. 2019 not generated."
        ),
    )
    write_json(root / "analysis/realism.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUTPUT_ROOT)
    parser.add_argument(
        "--checks",
        nargs="+",
        choices=["choices", "outcomes", "tradeoff", "classifier", "realism", "import"],
        default=["choices", "outcomes", "tradeoff", "classifier", "realism", "import"],
    )
    args = parser.parse_args()
    root = validate_output(args.out)
    for check in args.checks:
        if check == "choices":
            choice_recovery(root)
        elif check == "outcomes":
            outcome_recovery(root)
        elif check == "classifier":
            classifier_check(root)
        elif check == "realism":
            realism(root)
        else:
            from .to_project import build_project

            project, _ = build_project(root)
            if check == "tradeoff":
                tradeoff_recovery(root, project)
        print(f"completed {check}", flush=True)
    write_json(root / "truth/manifest.json", digest_manifest(root))


if __name__ == "__main__":
    main()
