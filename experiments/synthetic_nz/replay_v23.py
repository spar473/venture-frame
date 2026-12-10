# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Panel v2.3 replay: synthetic-only oracle check and rating intervals; see DESIGN_V2_3.md.

Stage `engine` runs every SMAA-2 computation and stores compact per-venture ranks. Stage `analyse`
computes the pre-registered statistics from those ranks. A mechanics diagnostic: the oracle is the
generator's own truth (synthetic-only oracle, never a product feature, never evidence about NZ), and
nothing here is evidence about NZ ventures or Venture Frame's validity.
"""

import argparse
import gzip
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from .build import rubric
from .common import LABEL, OUTPUT_ROOT, read_json, validate_output, write_json
from .intervals_v23 import cell_distributions, half_width, spec_digest, with_intervals
from .oracle_v23 import ORACLE_LABEL, funding_propensity, true_events, truth_rows
from .replay_demo import configure_screen, future_exclusion, screen_project
from .replay_v22 import (
    PRIMARY,
    cutoff_for,
    grid_project,
    load_inputs,
    ratings_files,
    resolved_rows,
    subcohort,
)
from .screener_v22 import NOISE, V22_ROOT, read_ratings

VERSION = "synthetic-nz.v2.3"
SEED = 2026120502
CHILD = 17
STREAMS = ("bootstrap", "shuffle", "random")
B = 2000
NULL_SEEDS = 20
MIN_CASES = 30
MIN_EVENTS = 10
ONE = 0.99995
MDE_FACTOR = 2.8
V23_ROOT = OUTPUT_ROOT / "v2.3"
CASES = {
    ("low", "matched"): NOISE["low"],
    ("low", "misspecified"): NOISE["high"],
    ("high", "matched"): NOISE["high"],
    ("high", "misspecified"): NOISE["low"],
}
EQUIVALENCE_COHORT = "g20220630d1"
STATEMENT = (
    "Mechanics diagnostic on a synthetic panel. The oracle outcomes are the generator's own truth "
    f"({ORACLE_LABEL}). The same latents drive ratings and outcomes, so association is planted. "
    "Nothing here is evidence about NZ ventures or about Venture Frame's validity."
)


def v23_output(path):
    resolved = validate_output(path)
    base = V23_ROOT.resolve()
    if resolved != base and base not in resolved.parents:
        raise ValueError("Panel v2.3 writes only under ~/synthetic-nz-out/v2.3")
    return resolved


def streams():
    children = np.random.SeedSequence(SEED, spawn_key=(CHILD,)).spawn(len(STREAMS))
    return {n: np.random.default_rng(c) for n, c in zip(STREAMS, children, strict=True)}


def shuffle_permutations(cohort_sizes):
    """Stream 1, order: cohort (sorted), level low then high, seed 0..19."""
    rng = streams()["shuffle"]
    return {
        cid: {s: [rng.permutation(n) for _ in range(NULL_SEEDS)] for s in NOISE}
        for cid, n in sorted(cohort_sizes.items())
    }


def random_permutations(cohort_sizes):
    """Stream 2, order: cohort (sorted), seed 0..19; shared by both noise levels."""
    rng = streams()["random"]
    return {
        cid: [rng.permutation(n) for _ in range(NULL_SEEDS)]
        for cid, n in sorted(cohort_sizes.items())
    }


def check_v22_ratings(root=V22_ROOT):
    recorded = read_json(root / "ratings" / "manifest.json")["files"]
    actual = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in ratings_files(root).values()
    }
    if actual != recorded:
        raise ValueError("v2.2 ratings differ from their recorded manifest")
    return actual


def compact(screen, ids):
    if screen["status"] != "available":
        return dict(status=screen["status"], refusal=screen.get("error_codes") or screen["reason"])
    rows = {r["alternative_id"]: r["ranks"] for r in screen["result"]["acceptability"]}
    return dict(
        status="available",
        leader=screen["leader"],
        er=[round(screen["expected_rank"][v], 10) for v in ids],
        r1=[round(rows[v][0]["frequency"], 10) for v in ids],
        top3=[round(sum(x["frequency"] for x in rows[v][:3]), 10) for v in ids],
    )


def engine(out=V23_ROOT / "replay"):
    """Every SMAA-2 run of DESIGN_V2_3: main and control (b) at both levels, 4 interval cases."""
    out = v23_output(out)
    digests = check_v22_ratings()
    data, by_id, cohorts = load_inputs()
    ratings = {k: read_ratings(p) for k, p in ratings_files(V22_ROOT).items()}
    chosen = {
        cid: subcohort([r["venture_id"] for r in rows], by_id) for cid, rows in cohorts.items()
    }
    perms = shuffle_permutations({cid: len(ids) for cid, (ids, _) in chosen.items()})
    store = dict(version=VERSION, ratings_sha256=digests, cohorts={}, interval_specs={})
    for cid, rows in cohorts.items():
        gate = rows[0]["gate_date"]
        ids, sub = chosen[cid]
        entry = dict(gate=gate, ids=ids, sub_cohort=sub, runs={})
        for setting in NOISE:
            main = configure_screen(
                grid_project(ids, ratings["screener", setting][gate], by_id, gate, cid)
            )
            entry["runs"][f"{setting}/main"] = compact(screen_project(main), ids)
            control_b = configure_screen(
                grid_project(ids, ratings["control-b", setting][gate], by_id, gate, cid)
            )
            entry["runs"][f"{setting}/control_b"] = compact(screen_project(control_b), ids)
            for case in ("matched", "misspecified"):
                sigma = CASES[setting, case]
                spec = cell_distributions(main, sigma)
                store["interval_specs"][f"{cid}/{setting}/{case}"] = dict(
                    sigma=sigma,
                    half_width=half_width(sigma),
                    cells=len(spec),
                    sha256=spec_digest(spec),
                )
                screened = screen_project(with_intervals(main, sigma))
                entry["runs"][f"{setting}/{case}"] = compact(screened, ids)
            if cid == EQUIVALENCE_COHORT and setting == "low":
                perm = perms[cid][setting][0]
                grid = ratings["screener", setting][gate]
                shuffled = {ids[i]: grid[ids[j]] for i, j in enumerate(perm)}
                run = compact(
                    screen_project(configure_screen(grid_project(ids, shuffled, by_id, gate, cid))),
                    ids,
                )
                main_er = entry["runs"]["low/main"]["er"]
                relabelled = [main_er[j] for j in perm]
                store["control_a_equivalence"] = dict(
                    cohort=cid,
                    setting=setting,
                    seed=0,
                    max_abs_difference=max(
                        abs(a - b) for a, b in zip(run["er"], relabelled, strict=True)
                    ),
                    tolerance=1e-9,
                )
            print(f"synthetic v2.3 engine {cid} {setting}: done", flush=True)
        store["cohorts"][cid] = entry
    path = out / "ranks.json.gz"
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(dict(label=LABEL, data=store), sort_keys=True, separators=(",", ":"))
    with path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
        gz.write(text.encode("utf-8"))
    return store


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frozen_checks():
    """v2.1 manifests (57, 100, 8 files) and every v2.2 file against the Gate 1 snapshot."""
    v21 = V22_ROOT.parent / "v2.1"
    checks = {}
    for name, manifest, base in (
        ("v2.1 truth/data-manifest", v21 / "truth/data-manifest.json", v21),
        ("v2.1 truth/manifest", v21 / "truth/manifest.json", v21),
        ("v2.1 replay-demo", v21 / "analysis/replay-demo-manifest.json", v21 / "replay-demo"),
    ):
        files = read_json(manifest)
        bad = [k for k, v in files.items() if sha(base / k) != v]
        checks[name] = dict(files=len(files), mismatches=bad)
    snapshot = json.loads((V23_ROOT / "analysis" / "v22-snapshot.json").read_text())["files"]
    current = {
        str(p.relative_to(V22_ROOT)): sha(p) for p in sorted(V22_ROOT.rglob("*")) if p.is_file()
    }
    checks["v2.2 outputs vs Gate 1 snapshot"] = dict(
        files=len(snapshot),
        mismatches=sorted(
            k for k in set(snapshot) | set(current) if snapshot.get(k) != current.get(k)
        ),
    )
    checks["v2.2 ratings vs manifest"] = dict(files=4, mismatches=[], sha256=check_v22_ratings())
    return checks


def gate2(out=V23_ROOT / "analysis" / "gate2.json"):
    """Determinism of the interval specification and the oracle; frozen inputs unchanged."""
    out = v23_output(out)
    _, by_id, cohorts = load_inputs()
    ratings = {k: read_ratings(p) for k, p in ratings_files(V22_ROOT).items()}

    def specs():
        digests = {}
        for cid, rows in cohorts.items():
            gate = rows[0]["gate_date"]
            ids, _ = subcohort([r["venture_id"] for r in rows], by_id)
            for setting in NOISE:
                project = grid_project(ids, ratings["screener", setting][gate], by_id, gate, cid)
                for case in ("matched", "misspecified"):
                    cells = cell_distributions(project, CASES[setting, case])
                    digests[f"{cid}/{setting}/{case}"] = spec_digest(cells)
        return digests

    def oracle_digest():
        eta = funding_propensity()
        text = json.dumps(eta, sort_keys=True) + json.dumps(truth_rows(), sort_keys=True)
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    first, again = specs(), specs()
    o1, o2 = oracle_digest(), oracle_digest()
    frozen = frozen_checks()
    result = dict(
        interval_specs=dict(count=len(first), identical=first == again, sha256=first),
        oracle=dict(identical=o1 == o2, sha256=o1),
        frozen=frozen,
        pass_check=first == again
        and o1 == o2
        and len(first) == 36
        and all(not v["mismatches"] for v in frozen.values()),
    )
    write_json(out, result)
    return result


# ---- statistics ------------------------------------------------------------------------------


def weighted_spearman(x, y, w):
    """Spearman of x and y under multiplicity weights w (rows of w are resamples).

    Equals scipy's average-rank Spearman on the sample with each row repeated w times; rows with a
    constant x or y (among positive weights) give NaN.
    """
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    w = np.atleast_2d(np.asarray(w, dtype=float))

    def ranks(v):
        _, group = np.unique(v, return_inverse=True)
        order = np.argsort(group, kind="stable")
        starts = np.flatnonzero(np.r_[True, np.diff(group[order]) != 0])
        mass = np.add.reduceat(w[:, order], starts, axis=1)
        before = np.cumsum(mass, axis=1) - mass
        return (before + (mass + 1) / 2)[:, group]

    rx, ry = ranks(x), ranks(y)
    total = w.sum(axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        mx = (w * rx).sum(axis=1, keepdims=True) / total
        my = (w * ry).sum(axis=1, keepdims=True) / total
        dx, dy = rx - mx, ry - my
        sxy = (w * dx * dy).sum(axis=1)
        denominator = np.sqrt((w * dx * dx).sum(axis=1) * (w * dy * dy).sum(axis=1))
        rho = np.where(denominator > 1e-12, sxy / denominator, np.nan)
    return np.clip(rho, -1, 1)


def multiplicities(rng, n, b=B):
    draws = rng.integers(0, n, size=(b, n))
    offsets = (np.arange(b)[:, None] * n + draws).ravel()
    return np.bincount(offsets, minlength=b * n).reshape(b, n).astype(float)


def interval(samples):
    samples = np.asarray(samples, dtype=float)
    kept = samples[~np.isnan(samples)]
    return dict(
        interval_95=np.quantile(kept, [0.025, 0.975]).tolist() if len(kept) else None,
        undefined_bootstraps=int(len(samples) - len(kept)),
        bootstrap_sd=float(np.std(kept)) if len(kept) else None,
    )


def statistic(score, outcome, mask, weights):
    s, o = np.asarray(score)[mask], np.asarray(outcome)[mask]
    point = weighted_spearman(s, o, np.ones((1, len(s))))[0]
    boot = weighted_spearman(s, o, weights[:, mask])
    return float(point), boot


def summarise(point, boot):
    return dict(estimate=None if np.isnan(point) else point, **interval(boot))


def least(values):
    kept = [v for v in values if v is not None]
    return min(kept) if kept else None


def above_zero(i):
    return bool(i["interval_95"] and i["interval_95"][0] > 0)


def below_zero(i):
    return bool(i["interval_95"] and i["interval_95"][1] < 0)


def readable(n, events=None):
    if n < MIN_CASES:
        return False, f"too few to read ({n} cases < {MIN_CASES})"
    if events is not None and events < MIN_EVENTS:
        return False, f"too few to read ({events} events < {MIN_EVENTS})"
    return True, None


def order_values(project, ids):
    """Per venture, the 16 cells as increasing order values (rung index or number), rubric order."""
    specs = rubric()
    criteria = {c.id: c for c in project.criteria}
    cells = {(p.alternative_id, p.criterion_id): p.value for p in project.performances}
    values, maxima = [], []
    for spec in specs:
        scale = criteria[spec["id"]].scale
        maxima.append(float(scale.upper) if spec["numeric"] else float(len(scale.labels)))
    for vid in ids:
        row = []
        for spec in specs:
            v = cells[vid, spec["id"]]
            label_list = criteria[spec["id"]].scale.labels
            row.append(float(v) if spec["numeric"] else float(label_list.index(v) + 1))
        values.append(row)
    return np.asarray(values), np.asarray(maxima)


def dominance(values, maxima, ids):
    at_max = [ids[i] for i in range(len(ids)) if np.all(values[i] >= maxima)]
    pareto = [ids[i] for i in range(len(ids)) if np.all(values[i][None, :] >= values)]
    return dict(scale_max=at_max, weak_pareto_dominant=pareto, case=bool(at_max or pareto))


def spread(run):
    r1 = np.asarray(run["r1"])
    positive = r1[r1 > 0]
    p = positive / positive.sum()
    entropy = float(-(p * np.log(p)).sum() / math.log(len(r1))) if len(positive) > 1 else 0.0
    leader = run["ids_index"]
    return dict(
        leader=run["leader"],
        first_place_share=float(r1[leader]),
        at_one=bool(r1[leader] >= ONE),
        leader_top3=float(run["top3"][leader]),
        max_top3=float(max(run["top3"])),
        ventures_rank1_above_0=int((r1 > 0).sum()),
        rank1_entropy_normalised=entropy,
    )


def analyse(out=V23_ROOT / "replay"):
    out = v23_output(out)
    with gzip.open(out / "ranks.json.gz", "rt", encoding="utf-8") as file:
        store = json.load(file)["data"]
    data, by_id, cohorts = load_inputs()
    ratings = {k: read_ratings(p) for k, p in ratings_files(V22_ROOT).items()}
    eta = funding_propensity()
    truth = truth_rows()
    public = {r["venture_id"]: r for r in data["outcomes"] if r["endpoint"] == PRIMARY}
    sizes = {cid: len(c["ids"]) for cid, c in store["cohorts"].items()}
    rng = streams()["bootstrap"]
    weights = {cid: multiplicities(rng, sizes[cid]) for cid in sorted(sizes)}
    union = sorted({v for c in store["cohorts"].values() for v in c["ids"]})
    pooled_draw = multiplicities(rng, len(union))
    position = {v: i for i, v in enumerate(union)}
    shuffles = shuffle_permutations(sizes)
    randoms = random_permutations(sizes)
    v22 = read_json(V22_ROOT / "replay" / "summary.json")["cohorts"]

    summary = dict(
        label=LABEL,
        oracle_label=ORACLE_LABEL,
        statement=STATEMENT,
        design="experiments/synthetic_nz/DESIGN_V2_3.md",
        settings=dict(
            bootstrap_resamples=B,
            seed=SEED,
            spawn_key=[CHILD],
            streams=list(STREAMS),
            null_seeds=NULL_SEEDS,
            min_cases=MIN_CASES,
            min_events=MIN_EVENTS,
            mde_factor=MDE_FACTOR,
            interval_cases={f"{s}/{c}": v for (s, c), v in CASES.items()},
        ),
        ratings_sha256=store["ratings_sha256"],
        interval_specs=store["interval_specs"],
        control_a_equivalence=store.get("control_a_equivalence"),
        cohorts={},
    )
    boots = {}
    for cid, c in sorted(store["cohorts"].items()):
        ids, gate = c["ids"], c["gate"]
        cutoff = cutoff_for(gate)
        n = len(ids)
        w = weights[cid]
        runs = c["runs"]
        refusals = {k: r["refusal"] for k, r in runs.items() if r["status"] != "available"}
        o1 = np.asarray([eta[v] for v in ids])
        o2_cases, censored = true_events(truth, ids, cutoff)
        o2 = np.asarray([o2_cases.get(v, 0) for v in ids], dtype=float)
        o2_mask = np.asarray([v in o2_cases for v in ids])
        resolved = resolved_rows(data["outcomes"], ids, cutoff)
        r_out = np.asarray([float(resolved.get(v, False)) for v in ids])
        r_mask = np.asarray([v in resolved for v in ids])
        outcomes = dict(
            O1=(o1, np.ones(n, dtype=bool), (True, None)),
            O2=(o2, o2_mask, readable(int(o2_mask.sum()), int(o2[o2_mask].sum()))),
            R=(r_out, r_mask, readable(int(r_mask.sum()), int(r_out[r_mask].sum()))),
        )
        scores = {}
        for key, run in runs.items():
            if run["status"] == "available":
                scores[key] = -np.asarray(run["er"])
        for setting in NOISE:
            main = scores[f"{setting}/main"]
            for s, perm in enumerate(shuffles[cid][setting]):
                scores[f"{setting}/control_a/{s}"] = main[perm]
        for s, perm in enumerate(randoms[cid]):
            scores[f"control_c1/{s}"] = -(np.argsort(perm).astype(float) + 1)
        stats = {}
        for name, (outcome, mask, _) in outcomes.items():
            for key, score in scores.items():
                stats[name, key] = statistic(score, outcome, mask, w)
        boots[cid] = stats

        def diff(name, a, b, stats=stats):
            pa, ba = stats[name, a]
            pb, bb = stats[name, b]
            d = dict(estimate=None if np.isnan(pa - pb) else pa - pb, **interval(ba - bb))
            d["above_zero"], d["below_zero"] = above_zero(d), below_zero(d)
            return d

        oracle = {}
        for name, (_, mask, (ok, why)) in outcomes.items():
            block = dict(
                n=int(mask.sum()),
                readable=ok,
                reason=why,
                spearman={
                    k: summarise(*stats[name, k])
                    for k in scores
                    if "/control_a/" not in k and not k.startswith("control_c1/")
                },
            )
            block["noise_contrast"] = diff(name, "low/main", "high/main")
            nc = block["noise_contrast"]
            nc["empirical_mde"] = MDE_FACTOR * nc["bootstrap_sd"] if nc["bootstrap_sd"] else None
            block["controls"] = {}
            for setting in NOISE:
                block["controls"][f"{setting}/control_b"] = diff(
                    name, f"{setting}/main", f"{setting}/control_b"
                )
                for family, keys in (
                    ("control_a", [f"{setting}/control_a/{s}" for s in range(NULL_SEEDS)]),
                    ("control_c1", [f"control_c1/{s}" for s in range(NULL_SEEDS)]),
                ):
                    per_seed = [diff(name, f"{setting}/main", k) for k in keys]
                    block["controls"][f"{setting}/{family}"] = dict(
                        seeds=NULL_SEEDS,
                        seeds_passing=sum(
                            d["above_zero"] and (d["estimate"] or 0) > 0 for d in per_seed
                        ),
                        min_difference=least(d["estimate"] for d in per_seed),
                        min_lower_bound=least(
                            d["interval_95"][0] if d["interval_95"] else None for d in per_seed
                        ),
                        per_seed=[
                            dict(estimate=d["estimate"], interval_95=d["interval_95"])
                            for d in per_seed
                        ]
                        if name == "O1"
                        else None,
                    )
            block["interval_effect"] = {
                f"{s}/{case}": diff(name, f"{s}/{case}", f"{s}/main")
                for s in NOISE
                for case in ("matched", "misspecified")
                if f"{s}/{case}" in scores
            }
            oracle[name] = block

        # selection table (DESIGN_V2_3 section 2.4)
        statuses = Counter(public[v]["status"] for v in ids if v in public)
        hidden = Counter()
        for v, event in o2_cases.items():
            if not event:
                continue
            p = public.get(v)
            if p is None:
                hidden["no_public_row"] += 1
            elif future_exclusion(p, cutoff) is not None:
                hidden["publicly_excluded"] += 1
            elif p["status"] == "event":
                hidden["visible_event"] += 1
            else:
                hidden[p["status"]] += 1
        top = math.ceil(n / 5)
        unresolved_share = 1 - r_mask.mean()
        selection = dict(
            truth_events=int(o2[o2_mask].sum()),
            truth_cases=int(o2_mask.sum()),
            truth_censored_counted_as_0=int(censored),
            resolved_events=int(r_out[r_mask].sum()),
            resolved_n=int(r_mask.sum()),
            truth_events_by_public_status=dict(sorted(hidden.items())),
            public_status_counts=dict(sorted(statuses.items())),
            top_fifth=top,
            top_fifth_unresolved_share={
                s: float(1 - r_mask[np.argsort(-scores[f"{s}/main"], kind="stable")[:top]].mean())
                for s in NOISE
            },
            random_expectation_unresolved_share=float(unresolved_share),
            c1_mean_unresolved_share=float(
                np.mean(
                    [
                        1
                        - r_mask[np.argsort(-scores[f"control_c1/{s}"], kind="stable")[:top]].mean()
                        for s in range(NULL_SEEDS)
                    ]
                )
            ),
        )

        # Part 1: dominance and ranking confidence
        part1 = {}
        for setting in NOISE:
            project = grid_project(ids, ratings["screener", setting][gate], by_id, gate, cid)
            values, maxima = order_values(project, ids)
            dom = dominance(values, maxima, ids)
            rows = {}
            for case in ("main", "matched", "misspecified"):
                run = runs[f"{setting}/{case}"]
                if run["status"] != "available":
                    rows[case] = dict(status=run["status"])
                    continue
                rows[case] = spread({**run, "ids_index": ids.index(run["leader"])})
            v22_leader = v22[cid]["conditions"][f"{setting}/main"]
            part1[setting] = dict(
                dominance=dom,
                runs=rows,
                v22_leader=v22_leader["leader"],
                v22_leader_rank1=v22_leader["leader_rank1"],
                reproduces_v22=bool(
                    runs[f"{setting}/main"].get("leader") == v22_leader["leader"]
                    and abs(rows["main"]["first_place_share"] - v22_leader["leader_rank1"]) < 1e-9
                ),
                v22_m1=v22_leader["m1_primary_spearman"]["estimate"],
            )
        summary["cohorts"][cid] = dict(
            gate=gate,
            screened=n,
            sub_cohort=c["sub_cohort"],
            refusals=refusals,
            oracle=oracle,
            selection=selection,
            part1=part1,
        )

    # pooled noise contrast, venture-cluster bootstrap over the union (O1)
    pooled_point, pooled_boot = [], []
    for cid in sorted(store["cohorts"]):
        ids = store["cohorts"][cid]["ids"]
        idx = np.asarray([position[v] for v in ids])
        stats = boots[cid]
        low, high = stats["O1", "low/main"][0], stats["O1", "high/main"][0]
        pooled_point.append(low - high)
        o1 = np.asarray([eta[v] for v in ids])
        wl = pooled_draw[:, idx]
        runs = store["cohorts"][cid]["runs"]
        bl = weighted_spearman(-np.asarray(runs["low/main"]["er"]), o1, wl)
        bh = weighted_spearman(-np.asarray(runs["high/main"]["er"]), o1, wl)
        pooled_boot.append(bl - bh)
    pooled = dict(
        cohorts=len(pooled_point),
        union_ventures=len(union),
        estimate=float(np.mean(pooled_point)),
        **interval(np.mean(np.vstack(pooled_boot), axis=0)),
    )
    pooled["detected"] = above_zero(pooled)
    pooled["empirical_mde"] = MDE_FACTOR * pooled["bootstrap_sd"]
    summary["pooled_noise_contrast_O1"] = pooled
    summary["criteria"] = criteria(summary)
    summary = rounded(summary)
    write_json(out / "summary.json", summary)
    (out / "REPORT.md").write_text(render(summary), encoding="utf-8")
    return summary


def rounded(value, digits=6):
    """Floats to 6 decimals for a small, stable summary file (statistics are computed unrounded)."""
    if isinstance(value, float):
        return round(value, digits)
    if isinstance(value, dict):
        return {k: rounded(v, digits) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [rounded(v, digits) for v in value]
    return value


def criteria(summary):
    cohorts = summary["cohorts"]
    rows = []
    refusals = {f"{cid}/{k}": v for cid, c in cohorts.items() for k, v in c["refusals"].items()}
    rows.append(
        dict(
            criterion="Gate 3 mechanics: all 72 SMAA-2 runs (36 main/control-b, 36 interval) "
            "return",
            result=f"{72 - len(refusals)} of 72; refusals {refusals or 'none'}",
            met=not refusals,
        )
    )
    reproduced = all(p["reproduces_v22"] for c in cohorts.values() for p in c["part1"].values())
    rows.append(
        dict(
            criterion="Gate 3: no-interval runs reproduce v2.2 leader and leader rank-1 exactly",
            result="18 of 18" if reproduced else "mismatch",
            met=reproduced,
        )
    )
    eq = summary["control_a_equivalence"]
    rows.append(
        dict(
            criterion="Control (a) relabelling equals SMAA-2 on the shuffled grid (2022 d1 low, "
            "seed 0, within 1e-9)",
            result=f"max |difference| {eq['max_abs_difference']:.2e}",
            met=eq["max_abs_difference"] <= eq["tolerance"],
        )
    )
    detected = [
        cid for cid, c in cohorts.items() if c["oracle"]["O1"]["noise_contrast"]["above_zero"]
    ]
    reversed_ = [
        cid for cid, c in cohorts.items() if c["oracle"]["O1"]["noise_contrast"]["below_zero"]
    ]
    rows.append(
        dict(
            criterion="Per cohort: O1 noise contrast (low minus high) interval above 0",
            result=f"detected in {len(detected)} of 9 ({', '.join(detected) or 'none'}); "
            f"reversed in {len(reversed_)}",
            met=f"{len(detected)} of 9",
        )
    )
    p = summary["pooled_noise_contrast_O1"]
    rows.append(
        dict(
            criterion="Pooled O1 noise contrast (venture-cluster bootstrap) interval above 0",
            result=f"{p['estimate']:.3f} [{p['interval_95'][0]:.3f}, {p['interval_95'][1]:.3f}]",
            met=p["detected"],
        )
    )
    for setting in NOISE:
        for control in ("control_a", "control_b", "control_c1"):
            key = f"{setting}/{control}"
            passing = []
            for c in cohorts.values():
                d = c["oracle"]["O1"]["controls"][key]
                ok = (
                    d["seeds_passing"] == NULL_SEEDS
                    if "seeds" in d
                    else d["above_zero"] and d["estimate"] > 0
                )
                passing.append(ok)
            rows.append(
                dict(
                    criterion=f"Control {key}: main minus control on O1 above 0 in all 9 cohorts"
                    + (" (all 20 seeds)" if control != "control_b" else ""),
                    result=f"passes in {sum(passing)} of 9",
                    met=all(passing),
                )
            )
    return rows


# ---- rendering -------------------------------------------------------------------------------


def f3(x):
    return "n/a" if x is None else f"{x:.3f}"


def ci(d):
    if d.get("estimate") is None:
        return "undefined"
    i = d.get("interval_95")
    return f"{d['estimate']:.3f}" + (f" [{i[0]:.3f}, {i[1]:.3f}]" if i else "")


def render(summary):
    lines = [
        LABEL,
        "",
        "# Panel v2.3 replay: synthetic-only oracle check and rating intervals",
        "",
        summary["statement"],
        "",
        f"Every outcome marked O1 or O2 is a **{ORACLE_LABEL}**.",
        "",
        "## Pre-registered criteria",
        "",
        "| Criterion | Result | Met |",
        "| --- | --- | --- |",
    ]
    for r in summary["criteria"]:
        met = r["met"] if isinstance(r["met"], str) else ("yes" if r["met"] else "no")
        lines.append(f"| {r['criterion']} | {r['result']} | {met} |")
    p = summary["pooled_noise_contrast_O1"]
    lines += [
        "",
        f"Pooled O1 noise contrast: {ci(p)} over {p['cohorts']} cohorts, {p['union_ventures']} "
        f"unique ventures; empirical smallest detectable contrast {p['empirical_mde']:.3f}.",
        "",
        "## Part 2: oracle and resolved-only Spearman, main condition",
        "",
        "| Cohort | n | O1 low | O1 high | O1 low minus high (MDE) | O2 low (cases, events) | "
        "R low (resolved, events) | R low v2.2 M1 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for cid, c in summary["cohorts"].items():
        o1, o2, r = (c["oracle"][k] for k in ("O1", "O2", "R"))
        s = c["selection"]
        nc = o1["noise_contrast"]

        def cell(block, key):
            return ci(block["spearman"][key]) if block["readable"] else block["reason"]

        lines.append(
            f"| {cid} | {c['screened']} | {ci(o1['spearman']['low/main'])} | "
            f"{ci(o1['spearman']['high/main'])} | {ci(nc)} ({f3(nc['empirical_mde'])}) | "
            f"{cell(o2, 'low/main')} ({s['truth_cases']}, {s['truth_events']}) | "
            f"{cell(r, 'low/main')} ({s['resolved_n']}, {s['resolved_events']}) | "
            f"{f3(c['part1']['low']['v22_m1'])} |"
        )
    lines += [
        "",
        "## Noise contrast on O2 and R (descriptive)",
        "",
        "| Cohort | O2 low minus high | R low minus high |",
        "| --- | --- | --- |",
    ]
    for cid, c in summary["cohorts"].items():
        o2, r = c["oracle"]["O2"], c["oracle"]["R"]
        lines.append(
            f"| {cid} | {ci(o2['noise_contrast']) if o2['readable'] else o2['reason']} | "
            f"{ci(r['noise_contrast']) if r['readable'] else r['reason']} |"
        )
    lines += [
        "",
        "## Controls: main minus control on O1 (paired 95% interval)",
        "",
        "| Cohort | Level | (b) | (a) seeds passing, min difference | (c1) seeds passing, min "
        "difference |",
        "| --- | --- | --- | --- | --- |",
    ]
    for cid, c in summary["cohorts"].items():
        k = c["oracle"]["O1"]["controls"]
        for s in NOISE:
            a, c1 = k[f"{s}/control_a"], k[f"{s}/control_c1"]
            lines.append(
                f"| {cid} | {s} | {ci(k[f'{s}/control_b'])} | {a['seeds_passing']}/20, "
                f"{a['min_difference']:.3f} | {c1['seeds_passing']}/20, "
                f"{c1['min_difference']:.3f} |"
            )
    lines += [
        "",
        "Controls on O2 and R where readable (main minus control (b); a control beating main "
        "is flagged):",
        "",
    ]
    for cid, c in summary["cohorts"].items():
        for name in ("O2", "R"):
            block = c["oracle"][name]
            if not block["readable"]:
                continue
            parts = []
            for s in NOISE:
                d = block["controls"][f"{s}/control_b"]
                flag = " (control beats main)" if d["below_zero"] else ""
                parts.append(f"{s} {ci(d)}{flag}")
            lines.append(f"- {cid} {name}: " + "; ".join(parts))
    lines += [
        "",
        "## Selection table (next priced round, 36-month window)",
        "",
        "| Cohort | Truth events / cases | Visible resolved events / resolved n | Truth events by "
        "public status | Top fifth unresolved: low, high | Random expectation | (c1) mean |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for cid, c in summary["cohorts"].items():
        s = c["selection"]
        t = s["top_fifth_unresolved_share"]
        by = ", ".join(f"{k} {v}" for k, v in s["truth_events_by_public_status"].items())
        lines.append(
            f"| {cid} | {s['truth_events']} / {s['truth_cases']} | {s['resolved_events']} / "
            f"{s['resolved_n']} | {by} | {t['low']:.3f}, {t['high']:.3f} (k={s['top_fifth']}) | "
            f"{s['random_expectation_unresolved_share']:.3f} | "
            f"{s['c1_mean_unresolved_share']:.3f} |"
        )
    lines += [
        "",
        "## Part 1: rating intervals in SMAA-2",
        "",
        "| Cohort | Level | Dominance case | Case | Leader | First-place share | Leader top-3 | "
        "Max top-3 | Ventures rank-1 > 0 | Rank-1 entropy | O1 Spearman | O1 change vs none |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    counts = Counter()
    for cid, c in summary["cohorts"].items():
        for s in NOISE:
            p1 = c["part1"][s]
            dom = p1["dominance"]
            label = (
                "yes ("
                + ", ".join(sorted(set(dom["scale_max"] + dom["weak_pareto_dominant"])))
                + ")"
                if dom["case"]
                else "no"
            )
            for case in ("main", "matched", "misspecified"):
                r = p1["runs"][case]
                if "leader" not in r:
                    lines.append(f"| {cid} | {s} | {label} | {case} | refused | | | | | | | |")
                    continue
                key = s + "/" + case if case != "main" else s + "/main"
                sp = c["oracle"]["O1"]["spearman"].get(key)
                change = ci(c["oracle"]["O1"]["interval_effect"][key]) if case != "main" else "-"
                counts[case, dom["case"], r["at_one"]] += 1
                lines.append(
                    f"| {cid} | {s} | {label} | {'none' if case == 'main' else case} | "
                    f"{r['leader']} | {r['first_place_share']:.4f} | {r['leader_top3']:.4f} | "
                    f"{r['max_top3']:.4f} | {r['ventures_rank1_above_0']} | "
                    f"{r['rank1_entropy_normalised']:.3f} | {ci(sp) if sp else 'n/a'} | {change} |"
                )
    lines += [
        "",
        "Runs with first-place share at 1.0 (at least 0.99995), by dominance class:",
        "",
        "| Case | Dominance: at 1.0 / runs | Non-dominance: at 1.0 / runs |",
        "| --- | --- | --- |",
    ]
    for case in ("main", "matched", "misspecified"):
        d1, d0 = counts[case, True, True], counts[case, True, True] + counts[case, True, False]
        n1, n0 = counts[case, False, True], counts[case, False, True] + counts[case, False, False]
        lines.append(f"| {'none' if case == 'main' else case} | {d1} / {d0} | {n1} / {n0} |")
    lines += [
        "",
        "Rank-1 entropy is normalised by log n over rank-1 acceptabilities rescaled to sum to 1.",
        "",
        "Settings: " + json.dumps(summary["settings"], sort_keys=True),
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("gate2", "engine", "analyse", "all"))
    parser.add_argument("--out", type=Path, default=V23_ROOT / "replay")
    args = parser.parse_args()
    if args.command == "gate2":
        result = gate2()
        print(json.dumps(dict(pass_check=result["pass_check"], frozen=result["frozen"]), indent=1))
        return
    if args.command in ("engine", "all"):
        engine(args.out)
    if args.command in ("analyse", "all"):
        analyse(args.out)


if __name__ == "__main__":
    main()
