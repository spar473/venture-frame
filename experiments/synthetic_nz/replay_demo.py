# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Public-only temporal replay; engine refusal remains an unavailable comparison."""

import argparse
import hashlib
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

from mcda_studio.domain.errors import McdaError, ValidationFailed
from mcda_studio.domain.preferences import AnalysisConfiguration
from mcda_studio.domain.project import Project
from mcda_studio.domain.uncertainty import GroupUncertainty, SmaaModel
from mcda_studio.methods.smaa.engine import MAX_WORK
from mcda_studio.methods.smaa.intervals import clopper_pearson
from mcda_studio.methods.smaa.validation import SmaaParameters
from mcda_studio.services.analysis_service import evaluate_project
from mcda_studio.services.tradeoff_service import build_prior
from mcda_studio.storage.json_repository import to_json_text

from .build import add_months, rubric
from .build_v21 import PANELS, V2_ROOT, v2_output
from .common import LABEL, read_csv, read_json, write_json
from .config_v21 import CONFIG
from .text import rating_from_text
from .to_project import definitions

CUTOFFS = ("2020-07-01", "2022-07-01", "2025-07-01")
PROFILE = "technical_ip"
SEED = CONFIG["recovery_seed"]
BOOTSTRAPS = 2000
CONFIDENCE = 0.95
ENDPOINTS = ("next_priced_round_36m", "closed", "exited")
ACTION_ORDER = {"pass": 0, "watch": 1, "advance": 2}


def public_project(ventures, evidence, cutoff):
    """No decisions, outcomes, observations or truth can enter this constructor."""
    eligible = {v["venture_id"]: v for v in ventures if v["first_tracked_date"] < cutoff}
    criteria, profiles = definitions()
    specs = {r["id"]: r for r in rubric()}
    latest = {}
    for snippet in evidence:
        if snippet["venture_id"] not in eligible or snippet["reported_date"] >= cutoff:
            continue
        rating = rating_from_text(snippet["text"], specs[snippet["criterion_id"]])
        if rating == "missing":
            continue
        key = snippet["venture_id"], snippet["criterion_id"]
        old = latest.get(key)
        if old is None or (snippet["reported_date"], snippet["snippet_id"]) > (
            old[0]["reported_date"],
            old[0]["snippet_id"],
        ):
            latest[key] = (snippet, rating)
    performances, provenance = [], []
    for (vid, cid), (snippet, rating) in sorted(latest.items()):
        spec = specs[cid]
        value = float(rating) if spec["numeric"] else spec["labels"][int(rating) - 1]
        performances.append(dict(alternative_id=vid, criterion_id=cid, value=value))
        provenance.append(
            dict(
                venture_id=vid,
                criterion_id=cid,
                snippet_id=snippet["snippet_id"],
                reported_date=snippet["reported_date"],
            )
        )
    project = Project.model_validate(
        dict(
            id="synthetic_replay_" + cutoff.replace("-", ""),
            title="Synthetic public-only replay " + cutoff,
            description=LABEL + " Only public snippets reported strictly before " + cutoff + ".",
            decision_maker="Synthetic reference screen",
            alternatives=[dict(id=k, name=v["name"]) for k, v in eligible.items()],
            criteria=criteria,
            weight_profiles=profiles,
            performances=performances,
        )
    )
    return project, provenance


def configure_screen(project):
    profile = next(p for p in project.weight_profiles if p.id == PROFILE)
    prior, _ = build_prior(project, profile, "ranking")
    groups = [
        GroupUncertainty(
            parent_id=g.parent_id, kind="ranking", order=list(g.children), held=list(g.held)
        )
        for g in prior.groups
    ]
    configuration = AnalysisConfiguration(
        method="smaa2", weight_profile_id=PROFILE, parameters={"seed": SEED}
    )
    return project.model_copy(
        deep=True, update={"smaa": SmaaModel(groups=groups), "analysis": configuration}
    )


def screen_project(project):
    """Invoke the real engine, never substitute a proxy or complete an open cell."""
    try:
        result = evaluate_project(project)
    except ValidationFailed as exc:
        return dict(
            status="blocked",
            exception="ValidationFailed",
            error_codes=dict(Counter(i.code for i in exc.report.errors)),
            example_paths=[i.path for i in exc.report.errors[:8]],
            reason="Existing SMAA-2 validation refused this incomplete public-evidence project",
            rank1=None,
            expected_rank=None,
            leader=None,
        )
    except McdaError as exc:
        return dict(
            status="blocked",
            exception=type(exc).__name__,
            error_codes={},
            reason=str(exc),
            rank1=None,
            expected_rank=None,
            leader=None,
        )
    rank1 = {row.alternative_id: row.ranks[0].frequency for row in result.acceptability}
    expected = {
        row.alternative_id: sum((i + 1) * r.frequency for i, r in enumerate(row.ranks))
        for row in result.acceptability
    }
    return dict(
        status="available",
        leader=result.leader_id,
        rank1=rank1,
        expected_rank=expected,
        result=result.model_dump(mode="json"),
    )


def unavailable(reason):
    return dict(estimate=None, interval_95=None, reason=reason)


def spearman_interval(x, y):
    """Paired venture bootstrap; conditional on recorded inputs/cohort, not causal."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if len(x) < 2 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return unavailable("Fewer than two paired observations or a constant variable")
    a, b = rankdata(x), rankdata(y)
    a, b = a - a.mean(), b - b.mean()
    point = float(np.clip(a @ b / np.sqrt((a @ a) * (b @ b)), -1, 1))
    rng = np.random.default_rng(SEED)
    estimates = []
    for start in range(0, BOOTSTRAPS, 100):
        indexes = rng.integers(0, len(x), size=(min(100, BOOTSTRAPS - start), len(x)))
        a, b = rankdata(x[indexes], axis=1), rankdata(y[indexes], axis=1)
        a -= a.mean(axis=1)[:, None]
        b -= b.mean(axis=1)[:, None]
        denominator = np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))
        valid = denominator > 0
        estimates.extend(np.clip((a * b).sum(axis=1)[valid] / denominator[valid], -1, 1))
    return dict(
        estimate=point,
        interval_95=(np.quantile(estimates, [0.025, 0.975]).tolist() if estimates else None),
        bootstrap_replicates=BOOTSTRAPS,
        undefined_bootstraps=BOOTSTRAPS - len(estimates),
        reason=None,
        interval_scope="Conditional paired-venture percentile bootstrap",
    )


def set_agreement(ids, actual, picks):
    advanced = np.array([vid in actual for vid in ids])
    predicted = np.array([vid in picks for vid in ids])
    intersection = advanced & predicted
    union = advanced | predicted
    rng = np.random.default_rng(SEED)
    samples = {"overlap_at_k": [], "jaccard": []}
    for start in range(0, BOOTSTRAPS, 100):
        ix = rng.integers(0, len(ids), size=(min(100, BOOTSTRAPS - start), len(ids)))
        hit = intersection[ix].sum(axis=1)
        for key, den in (
            ("overlap_at_k", predicted[ix].sum(axis=1)),
            ("jaccard", union[ix].sum(axis=1)),
        ):
            samples[key].extend(hit[den > 0] / den[den > 0])
    output = {}
    for key, den in (("overlap_at_k", predicted.sum()), ("jaccard", union.sum())):
        output[key] = (
            dict(
                estimate=float(intersection.sum() / den),
                interval_95=np.quantile(samples[key], [0.025, 0.975]).tolist(),
                bootstrap_replicates=BOOTSTRAPS,
                undefined_bootstraps=BOOTSTRAPS - len(samples[key]),
                reason=None,
            )
            if den
            else unavailable("No predicted advances or an empty union")
        )
    return output


def future_exclusion(row, cutoff):
    if add_months(date.fromisoformat(row["anchor_date"]), 36) <= date.fromisoformat(cutoff):
        return "window_ended_before_cutoff"
    if row["status"] in {"event", "competing_event"} and row["event_date"] < cutoff:
        return "public_endpoint_settled_before_cutoff"
    return None


def fraction(count, total):
    return dict(
        count=count,
        n=total,
        estimate=count / total if total else None,
        interval_95=list(clopper_pearson(count, total, CONFIDENCE)) if total else None,
    )


def outcome_summary(rows):
    counts = Counter(r["status"] for r in rows)
    total = len(rows)
    resolved = sum(counts[k] for k in ("event", "no_event", "competing_event"))
    unresolved = counts["unknown"] + counts["censored"]
    return dict(
        n=total,
        status_counts=dict(counts),
        observed_followup=fraction(total - counts["unknown"], total),
        resolved=resolved,
        event_share_among_resolved=fraction(counts["event"], resolved),
        possible_event_share_bounds=(
            [counts["event"] / total, (counts["event"] + unresolved) / total] if total else None
        ),
    )


def decider_comparison(records, outcomes, cutoff, screen):
    ids = [r["venture_id"] for r in records]
    assert len(set(ids)) == len(ids)
    actual = {r["venture_id"] for r in records if r["action"] == "advance"}
    actions = {r["venture_id"]: ACTION_ORDER[r["action"]] for r in records}
    output = dict(
        considered=len(ids),
        action_counts=dict(Counter(r["action"] for r in records)),
        actual_advance=sorted(actual),
    )
    if screen["status"] == "available":
        ordered = sorted(ids, key=lambda v: (-screen["rank1"][v], screen["expected_rank"][v], v))
        picks = set(ordered[: len(actual)])
        output.update(
            engine_top_k=ordered[: len(actual)],
            would_advance=sorted(picks - actual),
            would_drop=sorted(actual - picks),
            agreement=set_agreement(ids, actual, picks),
            screen_vs_action_spearman=spearman_interval(
                [-screen["expected_rank"][v] for v in ids], [actions[v] for v in ids]
            ),
            change_status="Available conditional comparison, not a causal effect",
        )
    else:
        reason = "No engine ranking: SMAA-2 blocked; no counterfactual advance set is invented"
        output.update(
            engine_top_k=None,
            would_advance=None,
            would_drop=None,
            agreement={k: unavailable(reason) for k in ("overlap_at_k", "jaccard")},
            screen_vs_action_spearman=unavailable(reason),
            change_status=reason,
        )
    eligible_outcomes = [r for r in outcomes if r["venture_id"] in actions]
    endpoint_results = {}
    for endpoint in ENDPOINTS:
        rows = [r for r in eligible_outcomes if r["endpoint"] == endpoint]
        kept = [r for r in rows if future_exclusion(r, cutoff) is None]
        advanced = [r for r in kept if r["venture_id"] in actual]
        other = [r for r in kept if r["venture_id"] not in actual]
        a, b = outcome_summary(advanced), outcome_summary(other)
        estimates = [g["observed_followup"]["estimate"] for g in (a, b)]
        resolved = [r for r in kept if r["status"] in {"event", "no_event", "competing_event"}]
        x, y = (
            [actions[r["venture_id"]] for r in resolved],
            [r["status"] == "event" for r in resolved],
        )
        correlation = spearman_interval(x, y)
        if screen["status"] == "available":
            screen_correlation = spearman_interval(
                [-screen["expected_rank"][r["venture_id"]] for r in resolved], y
            )
        else:
            screen_correlation = unavailable("SMAA-2 blocked; no screen/outcome rank correlation")
        endpoint_results[endpoint] = dict(
            excluded=dict(
                Counter(
                    future_exclusion(r, cutoff)
                    for r in rows
                    if future_exclusion(r, cutoff) is not None
                )
            ),
            advance=a,
            not_advance=b,
            observed_followup_gap_advance_minus_other=(
                estimates[0] - estimates[1] if all(v is not None for v in estimates) else None
            ),
            action_vs_future_event_spearman=correlation,
            screen_vs_future_event_spearman=screen_correlation,
            resolved_correlation_n=len(resolved),
        )
    output["later_outcomes"] = endpoint_results
    return output


def estimate_text(value):
    if value["estimate"] is None:
        return "unavailable"
    text = f"{value['estimate']:.4f}"
    if value.get("interval_95") is not None:
        text += " [" + ", ".join(f"{v:.4f}" for v in value["interval_95"]) + "]"
    return text


def render(summary):
    lines = [
        LABEL,
        "",
        "# Synthetic public-only replay demo",
        "",
        "The actual SMAA-2 engine is called. A blocked run produces no top picks, "
        "agreement, screen correlation, or counterfactual changes. Unavailable does not "
        "mean zero agreement, an empty advance set, or no change.",
        "",
        "| Cutoff / decision gate | Tracked ventures | Publicly rated cells | "
        "Open cells | SMAA-2 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for gate in summary["gates"]:
        lines.append(
            f"| {gate['cutoff']} / {gate['decision_gate']} | {gate['ventures']} | "
            f"{gate['publicly_rated_cells']} | {gate['missing_cells']} | "
            f"{gate['screen']['status']} |"
        )
    lines += [
        "",
        "## Engine comparisons and observed actions",
        "",
        "| Cutoff | Decider | Considered | Actual advance | Overlap/k (95% CI) | "
        "Jaccard (95% CI) | Screen/action Spearman (95% CI) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for gate in summary["gates"]:
        for decider, row in gate["deciders"].items():
            lines.append(
                f"| {gate['cutoff']} | {decider} | {row['considered']} | "
                f"{len(row['actual_advance'])} | "
                f"{estimate_text(row['agreement']['overlap_at_k'])} | "
                f"{estimate_text(row['agreement']['jaccard'])} | "
                f"{estimate_text(row['screen_vs_action_spearman'])} |"
            )
    lines += [
        "",
        "Actual advance IDs, blocked error codes and any proposed replacement/drop "
        "IDs are in summary.json. No replacement/drop is estimated for a blocked screen.",
        "",
        "## Later public outcomes: original 36-month windows",
        "",
        "| Cutoff | Decider | Endpoint | Action | Potential follow-up n | "
        "Status observed (95% CI) | Resolved n | Events / resolved (95% CI) | "
        "Bounds retaining unknown/censored |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for gate in summary["gates"]:
        for decider, row in gate["deciders"].items():
            for endpoint, endpoints in row["later_outcomes"].items():
                for action in ("advance", "not_advance"):
                    r = endpoints[action]
                    lines.append(
                        f"| {gate['cutoff']} | {decider} | {endpoint} | {action} | "
                        f"{r['n']} | {estimate_text(r['observed_followup'])} | {r['resolved']} | "
                        f"{estimate_text(r['event_share_among_resolved'])} | "
                        f"{r['possible_event_share_bounds']} |"
                    )
    lines += [
        "",
        "## Action/future-funding association, where measurable",
        "",
        "Ordinal action is advance=2, watch=1, pass=0. Only resolved, potentially "
        "post-cutoff funding outcomes enter this association. This is selected follow-up.",
        "",
        "| Cutoff | Decider | Resolved n | Action/event Spearman (95% CI) | "
        "Observed-follow-up gap, advance minus other |",
        "| --- | --- | --- | --- | --- |",
    ]
    for gate in summary["gates"]:
        for decider, row in gate["deciders"].items():
            r = row["later_outcomes"][ENDPOINTS[0]]
            lines.append(
                f"| {gate['cutoff']} | {decider} | {r['resolved_correlation_n']} | "
                f"{estimate_text(r['action_vs_future_event_spearman'])} | "
                f"{r['observed_followup_gap_advance_minus_other']} |"
            )
    lines += [
        "",
        "## Limits and frozen defaults",
        "",
        *["- " + limitation for limitation in summary["limitations"]],
        "",
        "Settings: " + json.dumps(summary["settings"], sort_keys=True),
        "",
    ]
    return "\n".join(lines)


def run(out):
    out = v2_output(out)
    folder = V2_ROOT / PANELS[0]
    inputs = {
        name: folder / f"{name}.csv" for name in ("ventures", "evidence", "decisions", "outcomes")
    }
    before = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in inputs.items()}
    data = {name: read_csv(path) for name, path in inputs.items()}
    assert all(r["label"] == LABEL for rows in data.values() for r in rows)
    summary = dict(
        settings=dict(
            cutoffs=list(CUTOFFS),
            profile=PROFILE,
            seed=SEED,
            smaa_parameters=SmaaParameters(seed=SEED).model_dump(),
            bootstrap_replicates=BOOTSTRAPS,
            confidence=CONFIDENCE,
            top_k="Actual advances per decider within considered cohort",
        ),
        input_sha256=before,
        input_panel=PANELS[0],
        reads_truth=False,
        gates=[],
        limitations=[
            "Only ventures and parseable public snippets before each cutoff enter ratings; "
            "no observations/judgements, internal assessments, true traits/weights, "
            "or oracle outcomes.",
            "Missing cells remain absent. Existing SMAA-2 refuses them; no "
            "uncertainty distribution "
            "fills an absent measurement. Numerical screen agreement and changed "
            "calls can remain unavailable.",
            "Native 10,000-sample defaults are unchanged. If measurements were "
            "completed, full cohorts "
            "also exceed the existing 10^8 draws x alternatives x leaves work cap; no "
            "smaller cohort "
            "or sample count is substituted to obtain a result.",
            "One Technical/IP-led ranking reference is used for all three heterogeneous deciders; "
            "it is not fitted to their actions. Top picks would use rank-1 acceptability, not the "
            "result's deterministic MAVT reference ranking.",
            "The generator multiplies later non-closure reporting by .45 after a venture's "
            "first non-advance; closures use the separate registered hiding mechanism. "
            "Current-gate/current-decider coverage contrasts do not isolate that causal effect and "
            "may reverse. Ventures not advanced are less observed by the planted "
            "reporting mechanism.",
            "Public outcomes retain the original first-tracked 36-month window. Ended windows and "
            "public pre-cutoff endpoints are excluded; unknown cases can hide earlier events. "
            "Thus potential follow-up is not a verified risk set. No outcome is "
            "reanchored to a gate.",
            "Unknown and censored are not negative outcomes. Resolved-only shares/correlations are "
            "selected; bounds show unresolved cases. Follow-up ends 2025-12-31, "
            "especially limiting 2025.",
            "Intervals are descriptive conditional intervals under "
            "independent-venture assumptions: "
            "Clopper-Pearson for counts; 2,000 paired bootstrap resamples for "
            "correlations/agreement. "
            "They omit shared sources, model uncertainty, repeated-venture and decider dependence.",
            "No empirical NZ accuracy, success probability, causal selection "
            "correction, counterfactual "
            "fund return or benefit from replacing a decider is established. Blocked screens are "
            "pipeline failures, not evidence of good or bad ranking agreement.",
        ],
    )
    (out / "projects").mkdir(parents=True, exist_ok=True)
    for cutoff in CUTOFFS:
        project, provenance = public_project(data["ventures"], data["evidence"], cutoff)
        project = configure_screen(project)
        name = f"projects/{cutoff}.json"
        (out / name).write_text(to_json_text(project))
        screen = screen_project(project)
        decision_gate = (date.fromisoformat(cutoff) - timedelta(days=1)).isoformat()
        records = [r for r in data["decisions"] if r["gate_date"] == decision_gate]
        assert records, "Registered preceding H1 decision gate is absent"
        assert {r["venture_id"] for r in records} <= set(project.alternative_ids())
        gate = dict(
            cutoff=cutoff,
            decision_gate=decision_gate,
            project_file=name,
            ventures=len(project.alternatives),
            publicly_rated_cells=len(project.performances),
            missing_cells=16 * len(project.alternatives) - len(project.performances),
            evidence_cutoff_check=all(r["reported_date"] < cutoff for r in provenance),
            work_if_complete=SmaaParameters().samples * 16 * len(project.alternatives),
            existing_work_limit=MAX_WORK,
            screen=screen,
            deciders={},
        )
        write_json(out / f"provenance-{cutoff}.json", provenance)
        for decider in ("d0", "d1", "d2"):
            gate["deciders"][decider] = decider_comparison(
                [r for r in records if r["decider_id"] == decider], data["outcomes"], cutoff, screen
            )
        summary["gates"].append(gate)
        print(
            f"synthetic replay {cutoff}: SMAA-2 {screen['status']}, "
            f"{gate['missing_cells']} missing public-only cells",
            flush=True,
        )
    assert before == {
        name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in inputs.items()
    }
    write_json(out / "summary.json", summary)
    (out / "REPORT.md").write_text(render(summary))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=V2_ROOT / "replay-demo")
    args = parser.parse_args()
    assert read_json(V2_ROOT / "analysis/gate3-amended.json")["pass_gate"], (
        "Amended Gate 3 must pass first"
    )
    run(args.out)


if __name__ == "__main__":
    main()
