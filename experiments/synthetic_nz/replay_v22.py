# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Panel v2.2 loader check (Gate 2) and considered-cohort replay (Gate 3); see DESIGN_V2_2.md.

A mechanics demo: any lift it shows measures the generator's own assumptions, not evidence about
NZ ventures. Ratings come only from the v2.2 screener layer; the replay never reads truth files.
"""

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from mcda_studio.domain.evidence import Claim, EvidenceDossier, Origin, Source
from mcda_studio.domain.project import Project
from mcda_studio.domain.validation import validate_project, validate_structure
from mcda_studio.methods.smaa.engine import MAX_WORK
from mcda_studio.methods.smaa.intervals import clopper_pearson
from mcda_studio.methods.smaa.validation import SmaaParameters
from mcda_studio.services.evidence_service import preview
from mcda_studio.storage.json_repository import JsonProjectRepository, to_json_text

from .build import rubric
from .build_v21 import PANELS, V2_ROOT
from .common import LABEL, read_csv, write_json
from .replay_demo import (
    BOOTSTRAPS,
    CONFIDENCE,
    PROFILE,
    configure_screen,
    decider_comparison,
    future_exclusion,
    screen_project,
)
from .replay_demo import SEED as RECOVERY_SEED
from .screener_v22 import GATES, NOISE, V22_ROOT, read_ratings, substreams, v22_output
from .to_project import definitions

LEAVES = 16
SAMPLES = SmaaParameters().samples
CAP = MAX_WORK // (SAMPLES * LEAVES)
PRIMARY = "next_priced_round_36m"
CONDITIONS = ("main", "control_a", "control_b", "control_c1_random")
DEMO_SENTENCE = (
    "Mechanics demo: any lift shown measures the generator's own assumptions, not evidence about "
    "NZ ventures, and does not validate Venture Frame or any screening method."
)


class CheckFailedError(Exception):
    """A pipeline invariant failed; the run stops instead of reporting a number."""


def cutoff_for(gate):
    return (date.fromisoformat(gate) + timedelta(days=1)).isoformat()


def subcohort(ids, ventures_by_id, cap=CAP):
    """DESIGN_V2_2 section 5: sector x stage strata, largest remainder, sha256 of the id."""
    ids = sorted(ids)
    if len(ids) <= cap:
        return ids, None
    strata = defaultdict(list)
    for vid in ids:
        v = ventures_by_id[vid]
        strata[(v["sector"], v["entry_stage"])].append(vid)
    quotas = {k: cap * len(m) / len(ids) for k, m in strata.items()}
    places = {k: math.floor(q) for k, q in quotas.items()}
    left = cap - sum(places.values())
    for k in sorted(quotas, key=lambda k: (-(quotas[k] - places[k]), k))[:left]:
        places[k] += 1

    def key(vid):
        return hashlib.sha256(f"synthetic-nz.v2.2|subcohort|{vid}".encode()).hexdigest()

    kept = sorted(vid for k, m in strata.items() for vid in sorted(m, key=key)[: places[k]])
    return kept, dict(
        size=len(kept),
        of=len(ids),
        label=f"sub-sampled ({len(kept)} of {len(ids)})",
        rule="DESIGN_V2_2 section 5: sector x entry_stage strata, largest remainder, sha256 order",
    )


def grid_project(ids, ratings_gate, ventures_by_id, gate, name):
    """A complete grid from screener ratings; any absent rating stops the run (never filled)."""
    criteria, profiles = definitions()
    specs = rubric()
    performances = []
    for vid in ids:
        values = ratings_gate.get(vid)
        if values is None or len(values) != LEAVES or any(v in (None, "") for v in values):
            raise CheckFailedError(f"No complete screener rating row for {vid} at {gate}")
        for spec, value in zip(specs, values, strict=True):
            performances.append(
                dict(
                    alternative_id=vid,
                    criterion_id=spec["id"],
                    value=float(value) if spec["numeric"] else spec["labels"][int(value) - 1],
                )
            )
    return Project.model_validate(
        dict(
            id=name,
            title="Synthetic screener grid " + name,
            description=LABEL
            + " Screener ratings are judgement-only tool proposals. "
            + DEMO_SENTENCE,
            decision_maker="Synthetic screener screener-s0",
            alternatives=[dict(id=v, name=ventures_by_id[v]["name"]) for v in ids],
            criteria=criteria,
            weight_profiles=profiles,
            performances=performances,
        )
    )


def dossier(project, gate):
    """Every cell as an unreviewed tool proposal; never measured or reviewed evidence."""
    units = {c.id: (c.scale.unit if c.scale is not None else None) for c in project.criteria}
    claims = [
        Claim(
            id=f"s22.{p.alternative_id}.{i:02d}",
            alternative_id=p.alternative_id,
            criterion_id=p.criterion_id,
            value=p.value,
            unit=units.get(p.criterion_id),
            source=Source(
                name="Synthetic screener judgement",
                reference=f"synthetic:screener-s0:{p.alternative_id}:{p.criterion_id}",
                date=gate,
                description=LABEL + " Judgement-only screener rating (panel v2.2).",
                classification="unknown",
            ),
            origin=Origin(
                kind="tool",
                proposed_by="Synthetic screener layer",
                tool_id="synthetic-screener-v2.2",
                tool_version="2.2",
            ),
        )
        for i, p in enumerate(project.performances)
    ]
    return EvidenceDossier(project_fingerprint=project.fingerprint(), claims=claims)


def load_inputs():
    folder = V2_ROOT / PANELS[0]
    data = {n: read_csv(folder / f"{n}.csv") for n in ("ventures", "decisions", "outcomes")}
    if not all(r["label"] == LABEL for rows in data.values() for r in rows):
        raise CheckFailedError("An input row lacks the fixed synthetic label")
    grouped = defaultdict(list)
    for r in data["decisions"]:
        if r["gate_date"] in GATES:
            grouped[r["cohort_id"]].append(r)
    cohorts = {
        c: sorted(rows, key=lambda r: r["venture_id"]) for c, rows in sorted(grouped.items())
    }
    return data, {v["venture_id"]: v for v in data["ventures"]}, cohorts


def ratings_files(root):
    return {
        (name, setting): root / "ratings" / f"{name}-{setting}.csv.gz"
        for name in ("screener", "control-b")
        for setting in NOISE
    }


def loader_check(root=V22_ROOT):
    """Gate 2: every demo cohort at both noise levels through the existing loader path."""
    root = v22_output(root)
    data, by_id, cohorts = load_inputs()
    ratings = {k: read_ratings(p) for k, p in ratings_files(root).items()}
    scratch = root / "analysis" / "loader-scratch.json"
    results = []
    for cid, rows in cohorts.items():
        gate = rows[0]["gate_date"]
        ids, sub = subcohort([r["venture_id"] for r in rows], by_id)
        for setting in NOISE:
            project = grid_project(ids, ratings["screener", setting][gate], by_id, gate, cid)
            scratch.parent.mkdir(parents=True, exist_ok=True)
            scratch.write_text(to_json_text(project), encoding="utf-8")
            loaded = JsonProjectRepository().load(scratch)
            evidence = dossier(loaded, gate)
            report = preview(loaded, evidence)
            results.append(
                dict(
                    cohort=cid,
                    setting=setting,
                    ventures=len(ids),
                    sub_cohort=sub,
                    cells=len(loaded.performances),
                    complete=len(loaded.performances) == LEAVES * len(ids),
                    structure_errors=[i.code for i in validate_structure(loaded).errors],
                    semantic_errors=dict(Counter(i.code for i in validate_project(loaded).errors)),
                    dossier_issue_codes=dict(Counter(i.code for i in report.issues)),
                    unreviewed_claims=len(report.unreviewed_claims),
                    claims=len(evidence.claims),
                )
            )
    scratch.unlink(missing_ok=True)
    expected = all(
        r["complete"]
        and not r["structure_errors"]
        and not r["semantic_errors"]
        and not r["dossier_issue_codes"]
        and r["unreviewed_claims"] == r["claims"] == r["cells"]
        for r in results
    )
    write_json(root / "analysis" / "loader-check.json", dict(results=results, pass_check=expected))
    return results, expected


def resolved_rows(outcomes, ids, cutoff, endpoint=PRIMARY):
    ids = set(ids)
    rows = [r for r in outcomes if r["venture_id"] in ids and r["endpoint"] == endpoint]
    rows = [r for r in rows if future_exclusion(r, cutoff) is None]
    return {
        r["venture_id"]: r["status"] == "event"
        for r in rows
        if r["status"] in {"event", "no_event", "competing_event"}
    }


def share(events, n):
    return dict(
        count=events,
        n=n,
        estimate=events / n if n else None,
        interval_95=list(clopper_pearson(events, n, CONFIDENCE)) if n else None,
    )


def summarise(screen, comparison, resolved):
    m1 = comparison["later_outcomes"][PRIMARY]["screen_vs_future_event_spearman"]
    base = share(sum(resolved.values()), len(resolved))
    top = comparison.get("engine_top_k") or []
    top_resolved = [resolved[v] for v in top if v in resolved]
    top_share = share(sum(top_resolved), len(top_resolved))
    rank1 = screen.get("rank1") or {}
    return dict(
        status=screen["status"],
        refusal=None
        if screen["status"] == "available"
        else dict(exception=screen.get("exception"), codes=screen.get("error_codes")),
        m1_primary_spearman=m1,
        m1_defined=m1.get("estimate") is not None,
        m1_interval_excludes_zero=bool(
            m1.get("interval_95") and (m1["interval_95"][0] > 0 or m1["interval_95"][1] < 0)
        ),
        m2_top_k_share=top_share,
        m2_base_rate=base,
        m2_lift=(
            top_share["estimate"] - base["estimate"]
            if top_share["estimate"] is not None and base["estimate"] is not None
            else None
        ),
        m3_overlap_at_k=comparison["agreement"]["overlap_at_k"],
        m3_jaccard=comparison["agreement"]["jaccard"],
        m3_screen_vs_action_spearman=comparison["screen_vs_action_spearman"],
        closed_spearman=comparison["later_outcomes"]["closed"]["screen_vs_future_event_spearman"],
        exited_spearman=comparison["later_outcomes"]["exited"]["screen_vs_future_event_spearman"],
        leader=screen.get("leader"),
        leader_rank1=rank1.get(screen.get("leader")) if rank1 else None,
        ventures_with_rank1_above_0=sum(1 for v in rank1.values() if v > 0) if rank1 else None,
        mean_rank1_top_k=(float(np.mean([rank1[v] for v in top])) if rank1 and top else None),
        top_k=len(comparison["actual_advance"]),
        top_k_resolved=len(top_resolved),
        resolved_n=len(resolved),
    )


def random_screen(ids, rng):
    order = [ids[i] for i in rng.permutation(len(ids))]
    return dict(
        status="available",
        leader=order[0],
        rank1={v: 1.0 if i == 0 else 0.0 for i, v in enumerate(order)},
        expected_rank={v: float(i + 1) for i, v in enumerate(order)},
    )


def control_rule(entries):
    defined = [e for e in entries if e["m1_defined"]]
    excluding = [e for e in defined if e["m1_interval_excludes_zero"]]
    return dict(
        defined=len(defined),
        intervals_excluding_zero=len(excluding),
        passes=len(excluding) <= 1,
        criterion="Among cohorts with M1 defined, at most one 95% interval excludes 0",
    )


def replay(out, root=V22_ROOT):
    out = v22_output(out)
    data, by_id, cohorts = load_inputs()
    files = ratings_files(root)
    ratings = {k: read_ratings(p) for k, p in files.items()}
    rng = substreams()
    summary = dict(
        label=LABEL,
        statement=DEMO_SENTENCE,
        design="experiments/synthetic_nz/DESIGN_V2_2.md",
        ratings_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files.values()},
        settings=dict(
            gates=list(GATES),
            noise=NOISE,
            profile=PROFILE,
            smaa_parameters=SmaaParameters(seed=RECOVERY_SEED).model_dump(),
            bootstrap_replicates=BOOTSTRAPS,
            confidence=CONFIDENCE,
            work_cap_ventures=CAP,
        ),
        reads_truth=False,
        cohorts={},
        controls={},
    )
    for cid, rows in cohorts.items():
        gate = rows[0]["gate_date"]
        cutoff = cutoff_for(gate)
        ids, sub = subcohort([r["venture_id"] for r in rows], by_id)
        records = [r for r in rows if r["venture_id"] in set(ids)]
        resolved = resolved_rows(data["outcomes"], ids, cutoff)
        entry = dict(
            gate=gate,
            decider=rows[0]["decider_id"],
            cohort_size=len(rows),
            screened=len(ids),
            sub_cohort=sub,
            conditions={},
        )
        random_ranking = random_screen(ids, rng["random"])
        for setting in NOISE:
            main = ratings["screener", setting][gate]
            perm = rng["control_a"].permutation(len(ids))
            shuffled = {ids[i]: main[ids[j]] for i, j in enumerate(perm)}
            grids = dict(
                main=main, control_a=shuffled, control_b=ratings["control-b", setting][gate]
            )
            for condition in CONDITIONS:
                if condition == "control_c1_random":
                    screen = random_ranking
                else:
                    project = grid_project(ids, grids[condition], by_id, gate, f"{cid}-{setting}")
                    screen = screen_project(configure_screen(project))
                comparison = decider_comparison(records, data["outcomes"], cutoff, screen)
                entry["conditions"][f"{setting}/{condition}"] = summarise(
                    screen, comparison, resolved
                )
            print(f"synthetic v2.2 replay {cid} {setting}: done", flush=True)
        summary["cohorts"][cid] = entry
    for setting in NOISE:
        for condition in CONDITIONS[1:]:
            summary["controls"][f"{setting}/{condition}"] = control_rule(
                [c["conditions"][f"{setting}/{condition}"] for c in summary["cohorts"].values()]
            )
        summary["controls"][f"{setting}/control_c2_base_rate"] = dict(
            passes=all(
                c["conditions"][f"{setting}/main"]["m2_base_rate"]["estimate"] is not None
                for c in summary["cohorts"].values()
                if c["conditions"][f"{setting}/main"]["resolved_n"] > 0
            ),
            criterion="Computed for every cohort with at least one resolved funding outcome",
        )
    summary["refusals"] = {
        f"{cid}/{k}": v["refusal"]
        for cid, c in summary["cohorts"].items()
        for k, v in c["conditions"].items()
        if v["refusal"] is not None
    }
    write_json(out / "summary.json", summary)
    (out / "REPORT.md").write_text(render(summary), encoding="utf-8")
    return summary


def fmt(value):
    if value is None or value.get("estimate") is None:
        return "undefined"
    text = f"{value['estimate']:.3f}"
    if value.get("interval_95"):
        text += " [" + ", ".join(f"{x:.3f}" for x in value["interval_95"]) + "]"
    return text


def render(summary):
    lines = [
        LABEL,
        "",
        "# Panel v2.2 screener-layer replay",
        "",
        summary["statement"],
        "",
        "Same latent drives ratings, outcomes and decider assessments, so lift is built in by "
        "design. Outcomes are selected (planted .45 reporting rule) and partly resolved.",
        "",
        "## Results per cohort, noise level and condition",
        "",
        "| Cohort | Screened | Setting/condition | SMAA-2 | M1 Spearman (95% CI), resolved n | "
        "M2 top-k share - base rate | M3 overlap/k | Leader rank-1 acceptability |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for cid, c in summary["cohorts"].items():
        screened = (c["sub_cohort"] or {}).get("label") or str(c["screened"])
        for key, r in c["conditions"].items():
            lift = "undefined" if r["m2_lift"] is None else f"{r['m2_lift']:.3f}"
            lines.append(
                f"| {cid} | {screened} | {key} | {r['status']} | "
                f"{fmt(r['m1_primary_spearman'])}, n={r['resolved_n']} | {lift} "
                f"(top-k resolved {r['top_k_resolved']} of {r['top_k']}) | "
                f"{fmt(r['m3_overlap_at_k'])} | "
                f"{'n/a' if r['leader_rank1'] is None else round(r['leader_rank1'], 4)} |"
            )
    lines += ["", "## Controls against the pre-registered criteria", ""]
    lines += ["| Control | Defined | Intervals excluding 0 | Pass |", "| --- | --- | --- | --- |"]
    for key, r in summary["controls"].items():
        lines.append(
            f"| {key} | {r.get('defined', 'n/a')} | {r.get('intervals_excluding_zero', 'n/a')} | "
            f"{'pass' if r['passes'] else 'FAIL'} |"
        )
    lines += [
        "",
        "Refusals: " + (json.dumps(summary["refusals"], sort_keys=True) or "none"),
        "",
        "Settings: " + json.dumps(summary["settings"], sort_keys=True),
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("loader-check", "replay"))
    parser.add_argument("--out", type=Path, default=V22_ROOT / "replay")
    args = parser.parse_args()
    if args.command == "loader-check":
        results, ok = loader_check()
        print(f"loader check: {len(results)} projects, pass={ok}")
    else:
        replay(args.out)


if __name__ == "__main__":
    main()
