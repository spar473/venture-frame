# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This
# checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Deterministic synthetic watcher. No network or model calls."""

import argparse
import calendar
import copy
import json
import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from .closure_hiding import probability as hiding_probability
from .common import (
    OUTPUT_ROOT,
    PROCESSES,
    REFERENCE,
    REPO,
    digest_manifest,
    streams,
    validate_output,
    write_csv,
    write_json,
)
from .config import CONFIG, PRESETS
from .names import NameGuard

GROUPS = ("team", "problem_solution", "market", "traction")


def rubric():
    return json.loads(
        (REPO / "examples/nz_venture_screening/rubrics.json").read_text(encoding="utf-8")
    )["scored_leaves"]


def add_months(day: date, months: int) -> date:
    month = day.month - 1 + months
    year = day.year + month // 12
    month = month % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def iso(day):
    return day.isoformat() if day is not None else ""


def pick(rng, values, probabilities=None):
    p = None if probabilities is None else np.asarray(probabilities) / np.sum(probabilities)
    return rng.choice(values, p=p).item()


def rung(value, criterion):
    if criterion["id"] == "market_size":
        return f"{0.01 + value * 199.99:.4f}"
    if criterion["id"] == "market_growth":
        return f"{value * 40:.4f}"
    return str(min(len(criterion["labels"]), int(value * len(criterion["labels"])) + 1))


def simulate(config, seed, reference, *, name_guard=None, core_only=False):
    c = config
    rng = streams(seed)
    rub = rubric()
    guard = None if core_only else (name_guard or NameGuard(reference))
    sectors = [
        s
        for family in json.loads((reference / "schema/vocabulary/general-b1.json").read_text())[
            "fields"
        ]["sector_normalised"]["families"].values()
        for s in family
    ]
    start, end = date.fromisoformat(c["start"]), date.fromisoformat(c["end"])
    founded_start = date.fromisoformat(c["founded_start"])
    gates = [
        date(y, m, 30 if m == 6 else 31) for y in range(start.year, end.year + 1) for m in (6, 12)
    ]
    ventures, founders, investors = [], [], []
    traits, all_events, assessments = {}, [], {}
    risk_intervals = []
    n_investors = max(
        c["investor_min"], int(c["ventures"] ** c["investor_exponent"] * c["investor_scale"])
    )
    for i in range(0 if core_only else n_investors):
        investors.append(
            dict(
                investor_id=f"i{i:06x}",
                name=guard.invent(rng["names"], c["name_syllables"], "Capital"),
                type=pick(rng["investors"], ["VC", "angel group", "corporate", "government"]),
                region=pick(rng["investors"], c["regions"], c["region_p"]),
            )
        )
    for i in range(c["ventures"]):
        vid = f"v{i:06x}"
        hazard_rng = (
            np.random.default_rng(
                np.random.SeedSequence(seed, spawn_key=(PROCESSES.index("hazards"), i))
            )
            if c.get("independent_venture_hazards")
            else rng["hazards"]
        )
        if c.get("config_version") in {"synthetic-nz.v2.0", "synthetic-nz.v2.1"}:
            if rng["population"].random() < c["pre2020_population_share"]:
                born = founded_start + timedelta(
                    days=int(rng["population"].integers((start - founded_start).days))
                )
                entry = start + timedelta(days=c["initial_tracking_delay_days"])
            else:
                born = start + timedelta(
                    days=int(rng["population"].integers((end - start).days - 2))
                )
                entry = born + timedelta(
                    days=int(
                        rng["population"].integers(
                            max(1, min(c["tracking_delay_cap_days"], (end - born).days - 1))
                        )
                    )
                )
        else:
            born = founded_start + timedelta(
                days=int(rng["population"].integers((end - founded_start).days - 2))
            )
            entry = max(start, born)
            entry += timedelta(
                days=int(
                    rng["population"].integers(
                        max(1, min(c["tracking_delay_cap_days"], (end - entry).days - 1))
                    )
                )
            )
        sector = pick(rng["population"], sectors, c["sector_p"])
        stage = int(pick(rng["population"], list(range(4)), c["entry_stage_p"]))
        shift = c["sector_shift"] * (sectors.index(sector) % 3 - 1)
        normal = rng["traits"].multivariate_normal(np.zeros(4), c["trait_corr"])
        values = 1 / (1 + np.exp(-(c["trait_sd"] * normal + shift)))
        cr = np.clip(np.repeat(values, 4) + rng["traits"].normal(0, c["criterion_noise"], 16), 0, 1)
        pr = float(rng["traits"].beta(*c["pr_beta"]))
        quiet = bool(rng["traits"].random() < c["quiet_probability"])
        frailty = float(hazard_rng.normal(0, c["frailty_sd"]))
        assessed = np.clip(
            cr
            + rng["assessment"].normal(0, c["judgement_noise"], 16)
            + (pr - 0.5) * c["criterion_noise"],
            0,
            1,
        )
        assessments[vid] = assessed.tolist()
        traits[vid] = dict(
            traits=values.tolist(),
            criteria=cr.tolist(),
            pr=pr,
            quiet=quiet,
            frailty=frailty,
            sector_shift=shift,
        )
        ventures.append(
            dict(
                venture_id=vid,
                name=(
                    "synthetic-calibration-placeholder"
                    if core_only
                    else guard.invent(rng["names"], c["name_syllables"], "Venture")
                ),
                founded_date=iso(born),
                sector=sector,
                region=pick(rng["population"], c["regions"], c["region_p"]),
                entry_stage=c["stages"][stage],
                first_tracked_date=iso(entry + timedelta(days=1)),
            )
        )
        for j in range(
            0 if core_only else pick(rng["founders"], c["founder_counts"], c["founder_count_p"])
        ):
            founders.append(
                dict(
                    founder_id=f"f{len(founders):06x}",
                    venture_id=vid,
                    name=guard.invent(rng["names"], c["name_syllables"], "Person"),
                    role=["commercial", "technical", "domain"][j],
                    education_band=pick(rng["founders"], c["education_bands"]),
                    qs_rank_bucket=pick(rng["founders"], c["qs_buckets"]),
                    prior_exit_count=str(
                        rng["founders"].binomial(
                            c["founder_exit_trials"], float(values[0]) * c["founder_exit_scale"]
                        )
                    ),
                    prior_startup_count=str(
                        rng["founders"].poisson(float(values[0]) * c["founder_startup_scale"])
                    ),
                    experience_band=pick(rng["founders"], c["experience_bands"]),
                )
            )
        events = [
            dict(
                venture_id=vid,
                event_date=iso(entry),
                event_type="product_update",
                amount_nzd="",
                stage_label="",
                stage=stage,
                intake=True,
            )
        ]
        cursor = entry
        terminal = end + timedelta(days=1)
        while cursor < end:
            boundary = min(date(cursor.year + 1, 1, 1), end + timedelta(days=1))
            grid = c.get("funding_base_by_year")
            funding_base = (
                grid[cursor.year - start.year][stage]
                if grid
                else c["funding_base"][stage]
                * c["annual_funding_multiplier"][cursor.year - start.year]
            )
            bases = np.array(
                [
                    funding_base,
                    c["closure_base"][stage] * c["closure_multiplier"],
                    c["exit_base"][stage],
                ]
            )
            coefficients = np.array([c["funding_coef"], c["closure_coef"], c["exit_coef"]])
            rates = bases * np.exp(coefficients @ (values - 0.5) + shift + frailty)
            waits = hazard_rng.exponential(365.25 / rates)
            cause = int(np.argmin(waits))
            when = cursor + timedelta(days=max(1, math.ceil(float(waits[cause]))))
            stop = min(when, boundary)
            segment = dict(venture_id=vid, start=iso(cursor), end=iso(stop), stage=stage)
            if c.get("config_version") in {"synthetic-nz.v2.0", "synthetic-nz.v2.1"}:
                segment.update(
                    funding_base=float(bases[0]),
                    closure_base=float(bases[1]),
                    exit_base=float(bases[2]),
                )
            risk_intervals.append(segment)
            intensity = (
                c["activity_rate"][stage]
                * math.exp(c["activity_traction_effect"] * (values[3] - 0.5))
                * (c["quiet_rate_multiplier"] if quiet else 1)
            )
            count = int(rng["activity"].poisson(intensity * (stop - cursor).days / 365.25))
            for _ in range(count):
                day = cursor + timedelta(
                    days=int(rng["activity"].integers(max(1, (stop - cursor).days)))
                )
                event_type = pick(rng["activity"], c["event_types"], c["event_type_p"])
                amount = (
                    str(
                        int(
                            rng["activity"].lognormal(
                                math.log(c["grant_median"]), c["round_log_sd"]
                            )
                        )
                    )
                    if event_type == "grant"
                    else ""
                )
                events.append(
                    dict(
                        venture_id=vid,
                        event_date=iso(day),
                        event_type=event_type,
                        amount_nzd=amount,
                        stage_label="",
                        stage=stage,
                        intake=False,
                    )
                )
            if when >= boundary:
                cursor = boundary
                continue
            event_type = ["funding_round", "closure", "exit"][cause]
            funded_stage = stage
            amount = (
                str(
                    int(
                        hazard_rng.lognormal(
                            math.log(c["round_medians"][funded_stage])
                            + (
                                math.log(
                                    c["round_scale_by_year"][when.year - start.year][funded_stage]
                                )
                                if c.get("config_version")
                                in {"synthetic-nz.v2.0", "synthetic-nz.v2.1"}
                                else 0
                            ),
                            c["round_log_sd"],
                        )
                    )
                )
                if cause == 0
                else ""
            )
            events.append(
                dict(
                    venture_id=vid,
                    event_date=iso(when),
                    event_type=event_type,
                    amount_nzd=amount,
                    stage_label=c["stages"][funded_stage] if cause == 0 else "",
                    stage=stage,
                    intake=False,
                )
            )
            if cause:
                terminal = when
                break
            stage = min(stage + int(hazard_rng.random() < c["stage_progress_probability"]), 3)
            cursor = when
        traits[vid]["terminal"] = iso(terminal) if terminal <= end else ""
        all_events.extend(events)
    all_events.sort(key=lambda e: (e["event_date"], e["venture_id"], e["event_type"]))
    if core_only:
        return ventures, traits, all_events, risk_intervals
    for i, e in enumerate(all_events):
        e["event_id"] = f"e{i:07x}"
        e["lead_investor_id"] = (
            pick(rng["investors"], [x["investor_id"] for x in investors])
            if e["event_type"] == "funding_round"
            else ""
        )
        e["syndicate_ids"] = json.dumps(
            [e["lead_investor_id"]] if e["lead_investor_id"] else [], separators=(",", ":")
        )
    # Historical decisions use an internal assessment, never future public events.
    decisions, unconstrained, decision_truth = [], [], []
    last_action, first_action = {}, {}
    by_vid = {v["venture_id"]: v for v in ventures}
    for gate in gates:
        for decider, weights in enumerate(c["decider_weights"]):
            remaining = c["capacity"][decider]
            cohort = f"g{gate:%Y%m%d}d{decider}"
            order = rng["decisions"].permutation([v["venture_id"] for v in ventures])
            for vid in order:
                v, truth = by_vid[vid], traits[vid]
                if v["first_tracked_date"] > iso(gate) or (
                    truth["terminal"] and truth["terminal"] <= iso(gate)
                ):
                    continue
                score = float(
                    np.dot(np.asarray(assessments[vid]).reshape(4, 4).mean(axis=1), weights)
                )
                accept_probability = 1 / (
                    1 + math.exp(-(c["decision_alpha"] + c["decision_beta"] * (score - 0.5)))
                )
                intention = bool(rng["decisions"].random() < accept_probability)
                seen_p = c["considered_p"] * (
                    c["reconsider_pass_p"] if last_action.get((decider, vid)) == "pass" else 1
                )
                seen = bool(rng["decisions"].random() < seen_p)
                uid = f"u{len(unconstrained):07x}"
                unconstrained.append(
                    dict(
                        decision_id=uid,
                        decider_id=f"d{decider}",
                        gate_date=iso(gate),
                        cohort_id=cohort,
                        venture_id=vid,
                        action="advance" if intention else "pass",
                        reason_code="unconstrained",
                        thesis_version=c.get("thesis_version", "synthetic-v1"),
                        capacity_remaining=str(c["capacity"][decider]),
                    )
                )
                if not seen:
                    continue
                action = (
                    "advance" if intention and remaining else ("watch" if intention else "pass")
                )
                reason = (
                    "capacity"
                    if intention and not remaining
                    else ("score" if intention else "uncertain_or_thesis")
                )
                if action == "advance":
                    remaining -= 1
                did = f"d{len(decisions):07x}"
                decisions.append(
                    dict(
                        decision_id=did,
                        decider_id=f"d{decider}",
                        gate_date=iso(gate),
                        cohort_id=cohort,
                        venture_id=vid,
                        action=action,
                        reason_code=reason,
                        thesis_version=c.get("thesis_version", "synthetic-v1"),
                        capacity_remaining=str(remaining),
                    )
                )
                decision_truth.append(
                    dict(
                        decision_id=did,
                        intended_advance=intention,
                        accept_probability=accept_probability,
                    )
                )
                last_action[decider, vid] = action
                first_action.setdefault(vid, (gate, action))
    hiding_uniforms = (
        {v["venture_id"]: float(rng["closure_hiding_v2"].random()) for v in ventures}
        if c.get("config_version") in {"synthetic-nz.v2.0", "synthetic-nz.v2.1"}
        else {}
    )
    observed_events = []
    for e in all_events:
        t = traits[e["venture_id"]]
        eta = (
            c["report_intercept"]
            + c["report_stage_effect"] * e["stage"]
            + c["report_pr_effect"] * t["pr"]
            + c["report_sector_effect"] * t["sector_shift"]
        )
        probability = 1 / (1 + math.exp(-eta))
        if e["event_type"] == "closure":
            probability *= c["closure_reporting_multiplier"]
        selection = first_action.get(e["venture_id"])
        if selection and selection[0].isoformat() < e["event_date"] and selection[1] != "advance":
            probability *= c["selection_multiplier"]
        is_v2_closure = bool(hiding_uniforms) and e["event_type"] == "closure"
        if is_v2_closure:
            probability = 1 - hiding_probability(c, t["quiet"])
        if e["intake"]:
            probability, lag, reported = 1.0, 1, True
        else:
            lag = max(
                1,
                math.ceil(
                    float(
                        rng["reporting"].lognormal(math.log(c["lag_median_days"]), c["lag_log_sd"])
                    )
                ),
            )
            reported = bool(rng["reporting"].random() < probability)
            if is_v2_closure:
                reported = hiding_uniforms[e["venture_id"]] >= hiding_probability(c, t["quiet"])
        report_date = date.fromisoformat(e["event_date"]) + timedelta(days=lag)
        e.update(
            report_probability=probability,
            ever_reported=reported,
            reported_date=iso(report_date) if reported else "",
            source_type=pick(rng["reporting"], c["source_types"], c["source_p"]),
            source_quality=pick(rng["reporting"], ["low", "medium", "high"], c["source_quality_p"]),
        )
        if reported and report_date <= end:
            observed_events.append(
                {
                    k: e[k]
                    for k in (
                        "event_id",
                        "venture_id",
                        "event_date",
                        "event_type",
                        "amount_nzd",
                        "stage_label",
                        "lead_investor_id",
                        "syndicate_ids",
                        "reported_date",
                        "source_type",
                        "source_quality",
                    )
                }
            )
    opportunities = []
    for e in observed_events:
        for j, criterion in enumerate(rub):
            if rng["opportunities"].random() < c["evidence_opportunity_p"]:
                opportunities.append(
                    dict(
                        snippet_id=f"s{len(opportunities):07x}",
                        venture_id=e["venture_id"],
                        criterion_id=criterion["id"],
                        event_id=e["event_id"],
                        true_rung=rung(traits[e["venture_id"]]["criteria"][j], criterion),
                        uniform=float(rng["information"].random()),
                        variant=int(rng["opportunities"].integers(3)),
                        reported_date=e["reported_date"],
                        source_type=e["source_type"],
                        source_quality=e["source_quality"],
                    )
                )
    judgments = {}
    for v in ventures:
        vid = v["venture_id"]
        for gate in gates:
            for j, criterion in enumerate(rub):
                if (
                    iso(gate) >= v["first_tracked_date"]
                    and rng["judgement"].random() < c["judgement_probability"]
                ):
                    value = float(
                        np.clip(
                            traits[vid]["criteria"][j]
                            + rng["judgement"].normal(0, c["judgement_noise"])
                            + (traits[vid]["pr"] - 0.5) * c["criterion_noise"],
                            0,
                            1,
                        )
                    )
                    judgments[vid, iso(gate), criterion["id"]] = rung(value, criterion)
    # Explicit true outcomes and one shared loss draw per venture, coupled across endpoints/panels.
    actual, public = [], []
    events_by_v = {v["venture_id"]: [] for v in ventures}
    for e in all_events:
        events_by_v[e["venture_id"]].append(e)
    for v in ventures:
        vid = v["venture_id"]
        anchor = date.fromisoformat(v["first_tracked_date"])
        window = add_months(anchor, 36)
        relevant = [
            e
            for e in events_by_v[vid]
            if anchor < date.fromisoformat(e["event_date"]) <= min(window, end)
        ]
        terminal_closure = any(e["event_type"] == "closure" for e in relevant)
        unknown_p = (c["unknown_closed"] if terminal_closure else c["unknown_live"]) + (
            c["unknown_quiet_extra"] if traits[vid]["quiet"] else 0
        )
        if hiding_uniforms:
            unknown_p = c["unknown_live"] + (
                c["unknown_quiet_extra"] if traits[vid]["quiet"] else 0
            )
        lost = rng["followup"].random() < min(unknown_p, 1)
        for endpoint, causes in (
            ("next_priced_round_36m", ["funding_round", "closure", "exit"]),
            ("closed", ["closure", "exit"]),
            ("exited", ["exit", "closure"]),
        ):
            eligible = [e for e in relevant if e["event_type"] in causes]
            first = eligible[0] if eligible else None
            status = (
                ("event" if first["event_type"] == causes[0] else "competing_event")
                if first
                else ("no_event" if window <= end else "censored")
            )
            event_day = first["event_date"] if first else (iso(end) if status == "censored" else "")
            row = dict(
                venture_id=vid,
                anchor_date=iso(anchor),
                endpoint=endpoint,
                status=status,
                event_date=event_day,
            )
            actual.append(row)
            invisible = first and (not first["ever_reported"] or first["reported_date"] > iso(end))
            row = dict(row)
            row_lost = (
                False if hiding_uniforms and first and first["event_type"] == "closure" else lost
            )
            if row_lost or invisible:
                row.update(status="unknown", event_date="")
            public.append(row)
    shared = dict(
        ventures=ventures,
        founders=founders,
        investors=investors,
        events=observed_events,
        outcomes=public,
        decisions=decisions,
    )
    truth = dict(
        risk_intervals=risk_intervals,
        ventures=traits,
        events=all_events,
        internal_assessments=assessments,
        decision_intentions=decision_truth,
        unconstrained_decisions=unconstrained,
        outcomes=actual,
        decider_weights=c["decider_weights"],
        coefficients={
            k: c[k]
            for k in (
                "funding_coef",
                "closure_coef",
                "exit_coef",
                "funding_base",
                "closure_base",
                "exit_base",
            )
        },
        names=dict(
            blocklist_size=guard.size,
            scanned_text_files=guard.scanned,
            regenerated=guard.regenerated,
            collisions=0,
        ),
        config=c,
        seed=seed,
    )
    if hiding_uniforms:
        truth["closure_hiding_uniforms"] = hiding_uniforms
    return shared, truth, opportunities, judgments, gates


def panel(shared, opportunities, judgments, gates, rate):
    rub = rubric()
    criteria = {x["id"]: x for x in rub}
    evidence, flags, links, observations = [], [], [], []
    lookup = {}
    for s in opportunities:
        informative = s["uniform"] < rate
        criterion = criteria[s["criterion_id"]]
        if informative:
            text_value = (
                s["true_rung"]
                if criterion["numeric"]
                else criterion["labels"][int(s["true_rung"]) - 1]
            )
            text = [
                f"The invented update records {criterion['name']}: {text_value}.",
                f"An invented summary describes {criterion['name']} as {text_value}.",
                f"The synthetic note states {criterion['name']}: {text_value}.",
            ][s["variant"]]
            lookup.setdefault((s["venture_id"], s["criterion_id"]), []).append(s)
        else:
            text = [
                f"The invented team discussed plans concerning {criterion['name']}.",
                f"A synthetic update mentions ongoing work on {criterion['name']} without details.",
                f"The invented summary lists {criterion['name']} as an area for future attention.",
            ][s["variant"]]
        evidence.append(
            {
                k: s[k]
                for k in (
                    "snippet_id",
                    "venture_id",
                    "criterion_id",
                    "reported_date",
                    "source_type",
                    "source_quality",
                )
            }
            | {"text": text}
        )
        flags.append(
            dict(
                snippet_id=s["snippet_id"],
                informative=informative,
                true_rung=s["true_rung"],
                event_id=s["event_id"],
            )
        )
    for group in lookup.values():
        group.sort(key=lambda s: (s["reported_date"], s["snippet_id"]))
    for v in shared["ventures"]:
        vid = v["venture_id"]
        for gate in gates:
            for criterion in rub:
                cid = criterion["id"]
                key = (vid, iso(gate), cid)
                available = [
                    s for s in lookup.get((vid, cid), []) if s["reported_date"] <= iso(gate)
                ]
                chosen = available[-1] if available else None
                rating = chosen["true_rung"] if chosen else judgments.get(key, "missing")
                origin = "reported" if chosen else "judgement_only"
                observations.append(
                    dict(
                        venture_id=vid,
                        as_of_date=iso(gate),
                        criterion_id=cid,
                        rung_or_missing=rating,
                        evidence_origin=origin,
                    )
                )
                links.append(
                    dict(
                        venture_id=vid,
                        as_of_date=iso(gate),
                        criterion_id=cid,
                        snippet_ids=[chosen["snippet_id"]] if chosen else [],
                    )
                )
    return {**shared, "evidence": evidence, "observations": observations}, flags, links


def build(out: Path, seed=CONFIG["seed"], n=None, preset="base", reference=REFERENCE):
    out = validate_output(out)
    if preset not in PRESETS:
        raise ValueError("Unknown preset")
    config = copy.deepcopy(CONFIG)
    config.update(PRESETS[preset])
    if n is not None:
        if n < 1:
            raise ValueError("At least one venture required")
        config["ventures"] = n
    shared, truth, opportunities, judgments, gates = simulate(config, seed, reference)
    for rate, directory in (
        (CONFIG["informative_rate"], "panel-v1-info25"),
        (CONFIG["sparse_rate"], "panel-v1-info08"),
    ):
        tables, flags, links = panel(shared, opportunities, judgments, gates, rate)
        for name, rows in tables.items():
            schema = json.loads(
                (Path(__file__).parent / "schemas" / f"{name}.schema.json").read_text()
            )
            fields = [k for k in schema["properties"] if k != "label"]
            write_csv(out / directory / f"{name}.csv", rows, fields)
        write_json(out / "truth" / f"snippets-{directory}.json", flags)
        write_json(out / "truth" / f"links-{directory}.json", links)
    truth["preset"] = {
        "name": preset,
        "focus_panel": "panel-v1-info08" if preset == "sparse-evidence" else "panel-v1-info25",
    }
    truth["runtime"] = {"numpy": np.__version__, "python": __import__("sys").version.split()[0]}
    for name, value in truth.items():
        write_json(out / "truth" / f"{name}.json", value)
    write_json(
        out / "truth" / "export-status.json",
        {
            "csv": "written",
            "parquet": (
                "not_run: neither pyarrow nor fastparquet is authorized or available; "
                "no extra package installed"
            ),
        },
    )
    write_json(out / "truth" / "manifest.json", digest_manifest(out))
    return {"ventures": len(shared["ventures"]), "blocklist": truth["names"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUTPUT_ROOT)
    parser.add_argument("--seed", type=int, default=CONFIG["seed"])
    parser.add_argument("--n", type=int)
    parser.add_argument("--preset", choices=list(PRESETS), default="base")
    args = parser.parse_args()
    print(json.dumps(build(args.out, args.seed, args.n, args.preset)))


if __name__ == "__main__":
    main()
