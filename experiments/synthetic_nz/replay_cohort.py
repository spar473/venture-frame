# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Block 4b (v2.1b): replay on each gate's considered cohort; see REPLAY_V2_1B_DESIGN.md.

Two existing incomplete-evidence mechanisms are attempted through their existing functions:
the Velocity reduced view (criteria every venture in the cohort has) and the analyst screen's
unknown bounds. Missing cells are never filled. A blocked screen stays blocked.
"""

import argparse
import hashlib
import importlib
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

from mcda_studio.domain.criteria import QualitativeValueFunction
from mcda_studio.domain.errors import McdaError
from mcda_studio.domain.preferences import AnalysisConfiguration
from mcda_studio.methods.smaa.engine import MAX_WORK
from mcda_studio.methods.smaa.validation import SmaaParameters
from mcda_studio.services import project_service as ps
from mcda_studio.services.screening_bounds_service import screening_bounds
from mcda_studio.storage.json_repository import to_json_text

from .build_v21 import PANELS, V2_ROOT
from .common import LABEL, OUTPUT_ROOT, read_csv, validate_output, write_json
from .replay_demo import (
    BOOTSTRAPS,
    CONFIDENCE,
    ENDPOINTS,
    PROFILE,
    SEED,
    configure_screen,
    decider_comparison,
    estimate_text,
    public_project,
    screen_project,
)

# The Velocity all-winners reduced view's own rule, imported unchanged from its example.
complete_case = importlib.import_module(
    "examples.velocity_100k_winners_evidence_only.build"
).complete_case

V21B_ROOT = OUTPUT_ROOT / "v2.1b"
DEMO_GATES = ("2020-06-30", "2022-06-30", "2025-06-30")
DECIDERS = ("d0", "d1", "d2")
LEAVES = 16
SAMPLES = SmaaParameters().samples
REDUCED = "reduced view (criteria every venture in the cohort has)"
BOUNDS = "unknown bounds"
NATIVE = "native SMAA-2 (all 16 criteria)"


class CheckFailedError(Exception):
    """A pipeline invariant failed; the run stops instead of reporting a number."""


def v21b_output(path):
    resolved = validate_output(path)
    base = V21B_ROOT.resolve()
    if resolved != base and base not in resolved.parents:
        raise ValueError("Block 4b writes only under ~/synthetic-nz-out/v2.1b")
    return resolved


def cutoff_for(gate):
    """public_project keeps reported_date < cutoff, so cutoff = gate + 1 day keeps <= gate."""
    return (date.fromisoformat(gate) + timedelta(days=1)).isoformat()


def cohorts(decisions):
    grouped = defaultdict(list)
    for row in decisions:
        grouped[row["cohort_id"]].append(row)
    return {
        cid: sorted(rows, key=lambda r: r["venture_id"]) for cid, rows in sorted(grouped.items())
    }


def check_cohort(project, rows):
    gates = {r["gate_date"] for r in rows}
    ids = [r["venture_id"] for r in rows]
    if len(gates) != 1 or len({r["cohort_id"] for r in rows}) != 1:
        raise CheckFailedError("A cohort must be one cohort_id at one gate")
    if len(set(ids)) != len(ids):
        raise CheckFailedError("A venture appears twice in one cohort")
    if set(project.alternative_ids()) != set(ids) or len(project.alternatives) != len(ids):
        raise CheckFailedError("Cohort project alternatives differ from the decisions cohort")


def check_dates(provenance, gate):
    late = [p for p in provenance if p["reported_date"] > gate]
    if late:
        raise CheckFailedError(f"{len(late)} ratings are dated after the gate {gate}")


def check_no_fill(project, provenance):
    cells = [(p.alternative_id, p.criterion_id) for p in project.performances]
    sourced = [(p["venture_id"], p["criterion_id"]) for p in provenance]
    if len(set(cells)) != len(cells) or set(cells) != set(sourced) or len(cells) != len(sourced):
        raise CheckFailedError("A performance has no public provenance row (a filled cell)")


def cohort_project(rows, ventures_by_id, evidence):
    gate = rows[0]["gate_date"]
    ventures = [ventures_by_id[r["venture_id"]] for r in rows]
    project, provenance = public_project(ventures, evidence, cutoff_for(gate))
    check_cohort(project, rows)
    check_dates(provenance, gate)
    check_no_fill(project, provenance)
    return project, provenance


def structure(project):
    index = project.performance_index()
    leaves = project.tree().leaves()
    alternatives = project.alternative_ids()
    numeric = [
        n.id
        for n in project.criteria
        if n.id in leaves and not isinstance(n.value_function, QualitativeValueFunction)
    ]
    kept, _ = complete_case(project)
    coverage = {leaf: sum((a, leaf) in index for a in alternatives) for leaf in leaves}
    return dict(
        ventures=len(alternatives),
        rated_cells=len(project.performances),
        open_cells=LEAVES * len(alternatives) - len(project.performances),
        complete_rows=sum(all((a, leaf) in index for leaf in leaves) for a in alternatives),
        criteria_rated_by_every_venture=len(kept),
        best_criterion_coverage=max(coverage.values()),
        worst_criterion_coverage=min(coverage.values()),
        numeric_leaves=numeric,
        open_numeric_cells=sum((a, leaf) not in index for a in alternatives for leaf in numeric),
        work_if_complete_16_leaves=SAMPLES * LEAVES * len(alternatives),
        work_limit=MAX_WORK,
        within_work_limit_16_leaves=SAMPLES * LEAVES * len(alternatives) <= MAX_WORK,
    )


def reduced_view(project):
    """complete_case, then the example's own removal order, then the v2.1 screen."""
    criteria, ventures = complete_case(project)
    if not criteria:
        return dict(
            status="blocked",
            reason=(
                "No criterion is publicly rated for every venture in the cohort, so the reduced "
                "view keeps no criterion and there is no project to screen. No cell is filled "
                "and no venture is dropped to create one."
            ),
            kept_criteria=[],
            sub_cohort=None,
            screen=None,
            project=None,
        )
    tree = project.tree()
    reduced = project.model_copy(deep=True)
    for alt in project.alternative_ids():
        if alt not in ventures:
            reduced = ps.remove_alternative(reduced, alt)
    for node in tree.all_ids():
        if (
            node in reduced.tree().all_ids()
            and not tree.is_leaf(node)
            and not any(leaf in criteria for leaf in tree.subtree_ids(node))
        ):
            reduced = ps.remove_criterion(reduced, node)
    for leaf in tree.leaves():
        if leaf not in criteria and leaf in reduced.tree().all_ids():
            reduced = ps.remove_criterion(reduced, leaf)
    sub_cohort = None
    cap = MAX_WORK // (SAMPLES * len(criteria))
    if len(reduced.alternatives) > cap:
        counts = Counter(p.alternative_id for p in project.performances)
        keep = sorted(reduced.alternative_ids(), key=lambda a: (-counts[a], a))[:cap]
        for alt in reduced.alternative_ids():
            if alt not in keep:
                reduced = ps.remove_alternative(reduced, alt)
        sub_cohort = dict(
            rule="Most publicly rated cells in the 16-leaf cohort project, ties by venture_id",
            size=len(keep),
            cap=cap,
        )
    try:
        configured = configure_screen(reduced)
    except McdaError as exc:
        return dict(
            status="blocked",
            reason="The existing ranking prior cannot be built for the reduced view: " + str(exc),
            kept_criteria=criteria,
            sub_cohort=sub_cohort,
            screen=None,
            project=reduced,
        )
    return dict(
        status=None,
        reason=None,
        kept_criteria=criteria,
        sub_cohort=sub_cohort,
        screen=screen_project(configured),
        project=configured,
    )


def bounds(project, advanced):
    result = screening_bounds(project, AnalysisConfiguration(weight_profile_id=PROFILE))
    output = result.model_dump(mode="json")
    if result.status == "available":
        rows = {r.alternative_id: r for r in result.rows}
        output["certified_relations"] = dict(
            advanced_above_not_advanced=sum(
                1 for a in advanced for b in rows[a].above if b not in advanced
            ),
            not_advanced_above_advanced=sum(
                1 for a in rows if a not in advanced for b in rows[a].above if b in advanced
            ),
        )
    return output


def strip_result(screen):
    """Keep the summary readable: drop the full engine payload, keep what comparisons use."""
    return {k: v for k, v in screen.items() if k != "result"}


def screen_cohort(project, records, outcomes, gate):
    cutoff = cutoff_for(gate)
    advanced = {r["venture_id"] for r in records if r["action"] == "advance"}
    native = screen_project(configure_screen(project))
    reduced = reduced_view(project)
    output = {
        NATIVE: dict(
            status=native["status"],
            screen=strip_result(native),
            comparison=decider_comparison(records, outcomes, cutoff, native),
        ),
        BOUNDS: bounds(project, advanced),
    }
    if reduced["screen"] is None:
        output[REDUCED] = {k: v for k, v in reduced.items() if k != "project"}
    else:
        screened = set(reduced["project"].alternative_ids())
        output[REDUCED] = dict(
            status=reduced["screen"]["status"],
            kept_criteria=reduced["kept_criteria"],
            sub_cohort=reduced["sub_cohort"],
            screened_ventures=len(screened),
            screen=strip_result(reduced["screen"]),
            comparison=decider_comparison(
                [r for r in records if r["venture_id"] in screened],
                outcomes,
                cutoff,
                reduced["screen"],
            ),
        )
    return output, reduced["project"]


LIMITATIONS = [
    "This checks the pipeline, not whether a screen helps; usefulness is not defined or tested.",
    "Ratings come only from public snippets reported on or before the gate. Simulated judgements, "
    "decisions, outcomes, observations and truth files never enter a rating. Missing stays "
    "missing: never zero, never a lowest rung, never filled.",
    "A blocked mechanism produces no top picks, agreement or rank correlation. Unavailable is "
    "not zero agreement, an empty pick set, or no change.",
    "Selection is planted: after a venture's first non-advance, later non-closure reporting is "
    "multiplied by .45; closures use the registered hiding rule. Observed outcomes are selected "
    "and decider/outcome associations do not isolate that effect.",
    "Outcomes keep the original first-tracked 36-month windows and are partly resolved. Unknown "
    "and censored are not negative. Follow-up ends 2025-12-31, so 2025 has very few resolved "
    "cases; intervals are wide and some correlations are undefined or degenerate.",
    "Intervals: Clopper-Pearson 95% for shares; 2,000 paired venture bootstrap resamples for "
    "correlations and agreement, conditional on the recorded cohort and ignoring shared-source "
    "and decider dependence.",
    "No empirical NZ accuracy, success probability, causal effect, fund return or benefit from "
    "replacing a decider is established.",
]


def render(summary):
    lines = [
        LABEL,
        "",
        "# Synthetic considered-cohort replay (v2.1b)",
        "",
        "Design: experiments/synthetic_nz/REPLAY_V2_1B_DESIGN.md, committed before this code. "
        "Each screen is one decider's considered cohort at one gate. This checks the pipeline, "
        "not usefulness.",
        "",
        "## All 36 cohorts: size and public evidence",
        "",
        "| Cohort | Gate | Ventures | Rated cells | Open cells | Complete rows | Criteria rated "
        "by every venture | Best / worst criterion coverage | Open numeric cells | Work at 16 "
        "leaves vs 10^8 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for cid, s in summary["cohorts"].items():
        lines.append(
            f"| {cid} | {s['gate']} | {s['ventures']} | {s['rated_cells']} | {s['open_cells']} | "
            f"{s['complete_rows']} | {s['criteria_rated_by_every_venture']} | "
            f"{s['best_criterion_coverage']} / {s['worst_criterion_coverage']} | "
            f"{s['open_numeric_cells']} | {s['work_if_complete_16_leaves']:.2e} "
            f"({'within' if s['within_work_limit_16_leaves'] else 'over'}) |"
        )
    lines += [
        "",
        "## Demo cohorts: what each mechanism returned",
        "",
        "| Cohort | Ventures | Mechanism | Status | Reason or detail |",
        "| --- | --- | --- | --- | --- |",
    ]
    for cid, demo in summary["demo"].items():
        n = summary["cohorts"][cid]["ventures"]
        for name in (REDUCED, BOUNDS, NATIVE):
            entry = demo[name]
            status = entry.get("status")
            if name == BOUNDS:
                detail = entry.get("reason") or "ranges returned"
            elif entry.get("screen") is None:
                detail = entry.get("reason")
            else:
                screen = entry["screen"]
                detail = screen.get("reason") or "ranking available"
                if screen.get("error_codes"):
                    detail += " " + json.dumps(screen["error_codes"], sort_keys=True)
                if entry.get("sub_cohort"):
                    detail += f" (sub-cohort {entry['sub_cohort']['size']})"
            lines.append(f"| {cid} | {n} | {name} | {status} | {detail} |")
    lines += [
        "",
        "## (a) engine picks against (b) actual advances",
        "",
        "Only mechanisms that produced a ranking can give these numbers. Top-k is the decider's "
        "number of advances.",
        "",
        "| Cohort | Mechanism | Screened n | Advances | Overlap/k (95% CI) | Jaccard (95% CI) | "
        "Screen/action Spearman (95% CI) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for cid, demo in summary["demo"].items():
        for name in (REDUCED, NATIVE):
            comparison = demo[name].get("comparison")
            if comparison is None:
                lines.append(
                    f"| {cid} | {name} | none | n/a | unavailable | unavailable | unavailable |"
                )
                continue
            lines.append(
                f"| {cid} | {name} | {comparison['considered']} | "
                f"{len(comparison['actual_advance'])} | "
                f"{estimate_text(comparison['agreement']['overlap_at_k'])} | "
                f"{estimate_text(comparison['agreement']['jaccard'])} | "
                f"{estimate_text(comparison['screen_vs_action_spearman'])} |"
            )
    lines += [
        "",
        "## (b) actual decisions against (c) later public outcomes, full cohort",
        "",
        "Recorded actions against resolved outcomes in the original 36-month windows. Not engine "
        "agreement; selected follow-up. These rows use the same considered sets, outcomes and "
        "bootstrap settings as the v2.1 replay, so they repeat its decider/outcome figures; the "
        "cohort restriction changes only what the screens are given.",
        "",
        "| Cohort | n | Endpoint | Advance: resolved, events/resolved (95% CI) | Not advance: "
        "resolved, events/resolved (95% CI) | Resolved n | Action/event Spearman (95% CI) | "
        "Undefined bootstraps | (a)/(c) screen/event Spearman |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for cid, demo in summary["demo"].items():
        comparison = demo[NATIVE]["comparison"]
        for endpoint in ENDPOINTS:
            r = comparison["later_outcomes"][endpoint]
            rho = r["action_vs_future_event_spearman"]
            lines.append(
                f"| {cid} | {comparison['considered']} | {endpoint} | "
                f"{r['advance']['resolved']}, "
                f"{estimate_text(r['advance']['event_share_among_resolved'])} | "
                f"{r['not_advance']['resolved']}, "
                f"{estimate_text(r['not_advance']['event_share_among_resolved'])} | "
                f"{r['resolved_correlation_n']} | {estimate_text(rho)} | "
                f"{rho.get('undefined_bootstraps', 'n/a')} | "
                f"{estimate_text(r['screen_vs_future_event_spearman'])} |"
            )
    lines += [
        "",
        "## What it would take",
        "",
        *["- " + item for item in summary["what_it_would_take"]],
        "",
        "## Limits",
        "",
        *["- " + item for item in summary["limitations"]],
        "",
        "Settings: " + json.dumps(summary["settings"], sort_keys=True),
        "",
    ]
    return "\n".join(lines)


WHAT_IT_WOULD_TAKE = [
    "Reduced view: at least one criterion publicly rated for every venture in the cohort. No demo "
    "cohort has one. A smaller, better-evidenced selection would make complete_case keep "
    "criteria, but that is a new selection policy (not the registered work-cap rule) and needs "
    "Kevin's decision before it is designed and run.",
    "Unknown bounds: explicit measurement bounds for the two numeric leaves (market_size, "
    "market_growth), or an owner-approved scope without them. The existing service refuses "
    "numeric unknowns by design and no numeric anchor is inferred here.",
    "Native SMAA-2: every one of the 16 cells rated for every cohort venture (it refuses missing "
    "measurements), and for cohorts over 625 ventures also fewer samples or ventures (10^8 work "
    "cap). Neither is substituted. The three 2020-06-30 demo cohorts (887, 885, 910) are over the "
    "cap; validation refuses them first, so the cap is a stated limit, not the observed cause.",
]


def run(out, gates=DEMO_GATES):
    out = v21b_output(out)
    folder = V2_ROOT / PANELS[0]
    inputs = {
        name: folder / f"{name}.csv" for name in ("ventures", "evidence", "decisions", "outcomes")
    }
    before = {name: hashlib.sha256(p.read_bytes()).hexdigest() for name, p in inputs.items()}
    data = {name: read_csv(p) for name, p in inputs.items()}
    if not all(r["label"] == LABEL for rows in data.values() for r in rows):
        raise CheckFailedError("An input row lacks the fixed synthetic label")
    ventures_by_id = {v["venture_id"]: v for v in data["ventures"]}
    grouped = cohorts(data["decisions"])
    summary = dict(
        label=LABEL,
        design="experiments/synthetic_nz/REPLAY_V2_1B_DESIGN.md",
        settings=dict(
            demo_gates=list(gates),
            profile=PROFILE,
            seed=SEED,
            smaa_parameters=SmaaParameters(seed=SEED).model_dump(),
            bootstrap_replicates=BOOTSTRAPS,
            confidence=CONFIDENCE,
            evidence="Public snippets with reported_date on or before the gate; no judgements",
            top_k="Actual advances per decider within the screened cohort",
        ),
        input_panel=PANELS[0],
        input_sha256=before,
        reads_truth=False,
        cohorts={},
        demo={},
        what_it_would_take=WHAT_IT_WOULD_TAKE,
        limitations=LIMITATIONS,
    )
    (out / "projects").mkdir(parents=True, exist_ok=True)
    for cid, rows in grouped.items():
        project, provenance = cohort_project(rows, ventures_by_id, data["evidence"])
        gate = rows[0]["gate_date"]
        summary["cohorts"][cid] = dict(
            gate=gate, decider=rows[0]["decider_id"], **structure(project)
        )
        if gate not in gates:
            continue
        demo, reduced = screen_cohort(project, rows, data["outcomes"], gate)
        demo["checks"] = dict(
            cohort_matches_decisions=True, dated_on_or_before_gate=True, no_cell_filled=True
        )
        summary["demo"][cid] = demo
        (out / "projects" / f"{cid}.json").write_text(to_json_text(configure_screen(project)))
        write_json(out / "projects" / f"{cid}-provenance.json", provenance)
        if reduced is not None:
            (out / "projects" / f"{cid}-reduced.json").write_text(to_json_text(reduced))
        print(
            f"synthetic cohort replay {cid}: "
            + ", ".join(f"{k} {demo[k].get('status')}" for k in (REDUCED, BOUNDS, NATIVE)),
            flush=True,
        )
    after = {name: hashlib.sha256(p.read_bytes()).hexdigest() for name, p in inputs.items()}
    if before != after:
        raise CheckFailedError("An input file changed during the run")
    write_json(out / "summary.json", summary)
    (out / "REPORT.md").write_text(render(summary))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=V21B_ROOT / "cohort-replay")
    run(parser.parse_args().out)


if __name__ == "__main__":
    main()
