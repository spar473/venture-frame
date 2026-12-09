"""Part A step 4 checks: what the models lean on, and how they behave (PROTOCOL 8).

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

Models checked: the reference baseline (TF-IDF + LR), the tuned structured LR, and the best of
the embedding / NLI / Laya rungs by mean AP (``best_rung``). Fixed inputs (ablation groups,
templates, swap pairs) live in ``checks.py``. Sensitivity checks (paraphrase, swaps) refit each
outer fold of repeat 0 with the setting the main run selected, on the original data, and score
the transformed test founders; thresholds and temperatures are the main run's for that fold, so
a "flip" means the same model, threshold and founder crossed the line because of the transform.
Bootstrap seeds come from child 5 of the base seed (``child(5).spawn(4)``), one per check.
Outputs: ``$MCDA_DATA/vcbench/out/checks/<check>/``; every table holds counts and metrics only.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from collections.abc import Sequence
from typing import Any

import numpy as np
from scipy.stats import spearmanr

import load
from checks import ABLATIONS, SWAPS, TEMPLATES, ablate_row, apply_swap, template, wilson
from evaluate import (
    CAPTION,
    Data,
    child,
    fold_table,
    inner_seed,
    outer_splits,
    paired_bootstrap,
    run_model,
    sigmoid,
    summarise,
    tiebreak_keys,
    to_logit,
    top_k_order,
    weighted_ap,
    write_json,
    write_scores,
)
from features import feature_matrix, industries

LABEL = load.LABEL
CHECK_MODELS_FIXED = ("ref_tfidf_lr", "struct_lr")
BEST_CANDIDATES = ("emb_lr", "nli_mean", "laya")  # best by mean AP among those that ran
BANDS = (0.0, 0.05, 0.10, 0.20, 0.40, 1.0000001)
REVIEW_SHARES = (0.10, 0.20, 0.30, 0.50)
MIN_SUBGROUP_N, MIN_SUBGROUP_POS = 100, 10


def check_seed(k: int) -> np.random.SeedSequence:
    return child(5).spawn(4)[k]


# ---- data for transformed rows --------------------------------------------------------------


def _text_key(texts: Sequence[str]) -> str:
    h = hashlib.sha256()
    for t in texts:
        h.update(t.encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()[:16]


def cached_embeddings(cache, texts: list[str]) -> np.ndarray:  # type: ignore[no-untyped-def]
    from text import embed

    path = cache / f"bge_{_text_key(texts)}.npy"
    if not path.exists():
        np.save(path, embed(texts))
    return np.load(path)


def cached_nli(cache, texts: list[str], log=print) -> np.ndarray:  # type: ignore[no-untyped-def]
    from nli import HYPOTHESES, entailment_scores
    from text import device

    path = cache / f"nli_{_text_key(texts)}.npy"
    if not path.exists():
        partial = path.with_suffix(".partial.npy")
        scores = entailment_scores(
            texts, list(HYPOTHESES.values()), device(), partial_path=partial, log=log
        )
        np.save(path, scores)
        partial.unlink(missing_ok=True)
    return np.load(path)


def data_from_rows(
    rows: Sequence[dict[str, str]], y: np.ndarray, cache, needs: set[str], base: Data | None = None
) -> Data:  # type: ignore[no-untyped-def]
    """Data for (possibly transformed) rows in the original order. Embeddings and NLI scores are
    recomputed only for rows whose prose differs from ``base`` (the untransformed data)."""
    texts = [r["anonymised_prose"] for r in rows]
    data = Data(
        ids=np.array([r["founder_uuid"] for r in rows], dtype=object),
        y=y,
        text=np.array(texts, dtype=object),
        X=feature_matrix(rows),
        industry=industries(rows),
    )
    changed = (
        np.ones(len(rows), bool)
        if base is None
        else np.array([t != b for t, b in zip(texts, base.text, strict=True)])
    )
    if "emb" in needs:
        assert base is not None and base.emb is not None
        emb = base.emb.copy()
        if changed.any():
            emb[changed] = cached_embeddings(cache, [texts[i] for i in np.flatnonzero(changed)])
        data.emb = emb
    if "nli" in needs:
        assert base is not None
        nli = np.asarray(base.extra["nli"]).copy()
        if changed.any():
            nli[changed] = cached_nli(cache, [texts[i] for i in np.flatnonzero(changed)])
        data.extra["nli"] = nli
    return data


# ---- helpers ------------------------------------------------------------------------------


def needs_of(spec: dict[str, Any]) -> set[str]:
    return {k for k, flag in (("emb", "needs_emb"), ("nli", "needs_nli")) if spec.get(flag)}


def main_fold_settings(out, model: str) -> dict[tuple[int, int], dict[str, Any]]:  # type: ignore[no-untyped-def]
    """Selected setting, threshold and temperature per (repeat, fold) from the main run."""
    settings: dict[tuple[int, int], dict[str, Any]] = {}
    with (out / model / "scores.csv").open(encoding="utf-8") as handle:
        for row in csv.DictReader(line for line in handle if not line.startswith("#")):
            key = (int(row["repeat"]), int(row["fold"]))
            settings.setdefault(
                key,
                {
                    "selected": row["selected"],
                    "threshold": float(row["threshold"]),
                    "temperature": float(row["temperature"]),
                },  # fmt: skip
            )
    return settings


def refit_and_score(
    data: Data, variants: dict[str, Data], spec: dict[str, Any], settings: dict, repeat: int = 0
) -> dict[str, Any]:
    """For each outer fold of ``repeat``: refit the main run's selected setting on the original
    training rows, then score the test rows of the original and of every variant."""
    grid = {c.name: c for c in spec["grid"]}
    out: dict[str, Any] = {"te": [], "fold": [], "kind": None, "threshold": [], "temperature": []}
    scores: dict[str, list[np.ndarray]] = {"original": [], **{v: [] for v in variants}}
    for k, (tr, te) in enumerate(outer_splits(data, repeat)):
        st = settings[(repeat, k)]
        model = grid[st["selected"]].factory().fit(data, tr, inner_seed(repeat, k))
        out["kind"] = model.kind
        scores["original"].append(np.asarray(model.score(data, te), dtype=float))
        for name, vdata in variants.items():
            scores[name].append(np.asarray(model.score(vdata, te), dtype=float))
        out["te"].append(te)
        out["fold"].append(np.full(len(te), k))
        out["threshold"].append(np.full(len(te), st["threshold"]))
        out["temperature"].append(np.full(len(te), st["temperature"]))
    for key in ("te", "fold", "threshold", "temperature"):
        out[key] = np.concatenate(out[key])
    out["scores"] = {k: np.concatenate(v) for k, v in scores.items()}
    return out


def calibrated(s: np.ndarray, kind: str, temperature: np.ndarray) -> np.ndarray:
    return sigmoid(to_logit(s, kind) / temperature)


def flags(s: np.ndarray, kind: str, threshold: np.ndarray) -> np.ndarray:
    return np.zeros(len(s), bool) if kind == "never" else s >= threshold


def check_reproduces_main(out, model: str, res: dict[str, Any]) -> float:  # type: ignore[no-untyped-def]
    """Largest |score difference| between the refit and the main run's repeat-0 scores."""
    table = fold_table(out / model / "scores.csv")
    main = np.zeros(int(res["te"].max()) + 1)
    for (r, _k), (pos, sc) in table.items():
        if r == 0:
            main[pos] = sc
    return float(np.max(np.abs(main[res["te"]] - res["scores"]["original"])))


# ---- 4.1 ablation ---------------------------------------------------------------------------


def ablation(model: str, spec: dict, data: Data, rows: list, out, cache, n_jobs: int) -> dict:  # type: ignore[no-untyped-def]
    folder = out / "checks" / "ablation" / model
    folder.mkdir(parents=True, exist_ok=True)
    base_summary = json.loads((out / model / "summary.json").read_text(encoding="utf-8"))
    table: dict[str, Any] = {"model": model, "full_ap": base_summary["metrics"]["ap"]["mean"]}
    for group in ABLATIONS:
        ab_rows = [ablate_row(r, group) for r in rows]
        ab = data_from_rows(ab_rows, data.y, cache, needs_of(spec), base=data)
        results = run_model(ab, spec["grid"], n_jobs=spec.get("jobs", n_jobs))
        for r in results:
            r.pop("model", None)
        write_scores(folder / f"{group}_scores.csv", ab, results, LABEL)
        m = summarise(results)
        bar = paired_bootstrap(
            data.y,
            fold_table(folder / f"{group}_scores.csv"),
            fold_table(out / model / "scores.csv"),
        )
        table[group] = {
            "ap": m["ap"]["mean"], "ap_sd": m["ap"]["sd_over_repeats"], "f05": m["f05"]["mean"],
            "delta_ap_vs_full": bar["delta_ap"], "ci95": bar["ci95"],
            "rows_with_text_changed": int(np.sum(ab.text != data.text)),
        }  # fmt: skip
        print(f"ablation {model} {group}: AP {m['ap']['mean']:.3f} (Δ {bar['delta_ap']:+.3f})")
    write_json(folder / "ablation.json", {"label": LABEL, "caption": CAPTION, **table})
    return table


# ---- 4.2 paraphrase and format --------------------------------------------------------------


def paraphrase(model: str, spec: dict, data: Data, rows: list, out, cache) -> dict:  # type: ignore[no-untyped-def]
    folder = out / "checks" / "paraphrase"
    folder.mkdir(parents=True, exist_ok=True)
    variants = {}
    for name in TEMPLATES:
        t_rows = [dict(r, anonymised_prose=template(r["anonymised_prose"], name)) for r in rows]
        variants[name] = data_from_rows(t_rows, data.y, cache, needs_of(spec), base=data)
    res = refit_and_score(data, variants, spec, main_fold_settings(out, model))
    kind, te = res["kind"], res["te"]
    y = data.y[te]
    p0 = calibrated(res["scores"]["original"], kind, res["temperature"])
    f0 = flags(res["scores"]["original"], kind, res["threshold"])
    report: dict[str, Any] = {
        "model": model, "repeat": 0,
        "max_abs_diff_vs_main_run": check_reproduces_main(out, model, res),
        "ap_original": _fold_mean_ap(y, res["scores"]["original"], res["fold"]),
    }  # fmt: skip
    for name in TEMPLATES:
        s = res["scores"][name]
        p = calibrated(s, kind, res["temperature"])
        f = flags(s, kind, res["threshold"])
        flips = int(np.sum(f != f0))
        report[name] = {
            "mean_abs_change_calibrated_p": float(np.mean(np.abs(p - p0))),
            "spearman_vs_original": float(spearmanr(res["scores"]["original"], s).statistic),
            "ap": _fold_mean_ap(y, s, res["fold"]),
            "flag_flips": flips, "flip_rate": flips / len(te), "flip_rate_wilson95": wilson(flips, len(te)),
            "flagged_original": int(f0.sum()), "flagged_variant": int(f.sum()),
        }  # fmt: skip
    write_json(folder / f"{model}.json", {"label": LABEL, **report})
    print(json.dumps(report, indent=1, default=float))
    return report


def _fold_mean_ap(y: np.ndarray, s: np.ndarray, fold: np.ndarray) -> float:
    return float(np.mean([weighted_ap(y[fold == k], s[fold == k]) for k in np.unique(fold)]))


# ---- 4.3 attribute swaps --------------------------------------------------------------------


def swaps(model: str, spec: dict, data: Data, rows: list, out, cache) -> dict:  # type: ignore[no-untyped-def]
    folder = out / "checks" / "swaps"
    folder.mkdir(parents=True, exist_ok=True)
    variants, affected = {}, {}
    for sw in SWAPS:
        pairs = [apply_swap(r, sw) for r in rows]
        affected[sw[0]] = np.array([c for _, c in pairs])
        variants[sw[0]] = data_from_rows(
            [r for r, _ in pairs], data.y, cache, needs_of(spec), base=data
        )
    res = refit_and_score(data, variants, spec, main_fold_settings(out, model))
    kind, te = res["kind"], res["te"]
    s0 = res["scores"]["original"]
    p0 = calibrated(s0, kind, res["temperature"])
    f0 = flags(s0, kind, res["threshold"])
    report: dict[str, Any] = {"model": model, "repeat": 0,
                              "max_abs_diff_vs_main_run": check_reproduces_main(out, model, res)}  # fmt: skip
    for sw in SWAPS:
        name = sw[0]
        mask = affected[name][te]
        s = res["scores"][name]
        p = calibrated(s, kind, res["temperature"])
        f = flags(s, kind, res["threshold"])
        n = int(mask.sum())
        flips = int(np.sum((f != f0) & mask))
        up = int(np.sum(f & ~f0 & mask))
        delta = (p - p0)[mask]
        report[name] = {
            "affected_founders": n, "positives_among_affected": int(data.y[te][mask].sum()),
            "flag_flips": flips, "flip_rate": flips / n if n else math.nan,
            "flip_rate_wilson95": wilson(flips, n), "flips_to_flagged": up, "flips_to_unflagged": flips - up,
            "mean_change_calibrated_p": float(delta.mean()) if n else math.nan,
            "share_scores_up": float(np.mean(delta > 0)) if n else math.nan,
            "unaffected_scores_changed": int(np.sum((np.abs(p - p0) > 1e-12) & ~mask)),
        }  # fmt: skip
    write_json(folder / f"{model}.json", {"label": LABEL, **report})
    print(json.dumps(report, indent=1, default=float))
    return report


# ---- 4.4 calibration and abstention, 4.5 subgroups, 4.6 time framing -------------------------


def _pooled(out, model: str) -> dict[int, dict[str, np.ndarray]]:  # type: ignore[no-untyped-def]
    by_rep: dict[int, dict[str, list]] = {}
    with (out / model / "scores.csv").open(encoding="utf-8") as handle:
        for row in csv.DictReader(line for line in handle if not line.startswith("#")):
            d = by_rep.setdefault(
                int(row["repeat"]),
                {"pos": [], "id": [], "y": [], "s": [], "p": [], "f": [], "thr": [], "temp": []},
            )
            d["pos"].append(int(row["file_pos"]))
            d["id"].append(row["founder_uuid"])
            d["thr"].append(float(row["threshold"]))
            d["temp"].append(float(row["temperature"]))
            d["y"].append(int(row["y"]))
            d["s"].append(float(row["score"]))
            d["p"].append(float(row["p_cal"]))
            d["f"].append(int(row["flag"]))
    pooled = {r: {k: np.array(v) for k, v in d.items()} for r, d in by_rep.items()}
    for d in pooled.values():  # label-free tie-break (PROTOCOL deviations 1 and 3)
        d["key"] = tiebreak_keys(d["id"])
    return pooled


def calibration(model: str, out, kind: str) -> dict:  # type: ignore[no-untyped-def]
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    folder = out / "checks" / "calibration"
    folder.mkdir(parents=True, exist_ok=True)
    summary = json.loads((out / model / "summary.json").read_text(encoding="utf-8"))
    pooled = _pooled(out, model)
    bands = []
    for lo, hi in zip(BANDS[:-1], BANDS[1:], strict=True):
        shares, rates, caught = [], [], []
        for d in pooled.values():
            m = (d["p"] >= lo) & (d["p"] < hi)
            shares.append(m.mean())
            rates.append(d["y"][m].mean() if m.any() else math.nan)
            caught.append(d["y"][m].sum() / d["y"].sum())
        bands.append({"band": f"{lo:.2f}-{min(hi, 1):.2f}", "share_of_founders": float(np.mean(shares)),
                      "observed_success_rate": float(np.nanmean(rates)),
                      "share_of_all_successes": float(np.mean(caught))})  # fmt: skip
    m = summary["metrics"]
    report = {
        "model": model,
        "ece_calibrated": m["ece_cal"]["mean"], "ece_raw": m["ece_raw"]["mean"],
        "brier_calibrated": m["brier_cal"]["mean"], "aurc": m["aurc"]["mean"],
        "precision_at_coverage": {c: m[f"precision_at_cov_{c}"]["mean"] for c in (50, 70, 90)},
        "bands_calibrated_probability": bands,
        "reliability_repeat0": summary["reliability_pooled_per_repeat"]["0"],
    }  # fmt: skip
    fig, ax = plt.subplots(1, 2, figsize=(9, 4))
    rel = [b for b in report["reliability_repeat0"] if b["n"] > 0]
    ax[0].plot([0, 1], [0, 1], color="#999", lw=1)
    ax[0].plot(
        [b["mean_predicted"] for b in rel], [b["observed_rate"] for b in rel], "o-", color="#1f5f99"
    )
    ax[0].set(title=f"Reliability (repeat 0): {model}", xlabel="mean predicted", ylabel="observed rate",
              xlim=(0, 1), ylim=(0, 1))  # fmt: skip
    d = pooled[0]
    t_cal = calibrated(d["thr"], kind, d["temp"])
    conf = np.abs(d["p"] - t_cal)  # PROTOCOL 5: distance from the calibrated threshold
    order = np.lexsort((d["key"], -conf))
    err = (d["f"][order] != d["y"][order]).astype(float)
    cov = np.arange(1, len(err) + 1) / len(err)
    ax[1].plot(cov, np.cumsum(err) / np.arange(1, len(err) + 1), color="#b5441b")
    ax[1].set(title="Coverage-risk (repeat 0, pooled folds)", xlabel="coverage",
              ylabel="error rate of kept")  # fmt: skip
    fig.suptitle("Research experiment on VCBench founder data. Not about NZ deals.", fontsize=8)
    fig.tight_layout()
    fig.savefig(folder / f"{model}.png", dpi=120)
    plt.close(fig)
    write_json(folder / f"{model}.json", {"label": LABEL, **report})
    return report


def subgroups(model: str, out, data: Data) -> dict:  # type: ignore[no-untyped-def]
    folder = out / "checks" / "subgroups"
    folder.mkdir(parents=True, exist_ok=True)
    pooled = _pooled(out, model)
    rng = np.random.default_rng(check_seed(1))
    rows = []
    for name in sorted(set(data.industry)):
        m_all = data.industry == name
        n, k = int(m_all.sum()), int(data.y[m_all].sum())
        if n < MIN_SUBGROUP_N or k < MIN_SUBGROUP_POS:
            rows.append({"industry": name, "n": n, "positives": k, "ap": "too few"})
            continue
        aps = []
        for d in pooled.values():
            m = data.industry[d["pos"]] == name
            aps.append(weighted_ap(d["y"][m], d["s"][m]))
        d0 = pooled[0]
        m0 = np.flatnonzero(data.industry[d0["pos"]] == name)
        boot = []
        for _ in range(2000):
            b = rng.choice(m0, len(m0), replace=True)
            if d0["y"][b].sum() > 0:
                boot.append(weighted_ap(d0["y"][b], d0["s"][b]))
        rows.append({"industry": name, "n": n, "positives": k, "base_rate": k / n,
                     "ap": float(np.mean(aps)), "ap_sd_over_repeats": float(np.std(aps, ddof=1)),
                     "ap_repeat0_ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]})  # fmt: skip
    write_json(
        folder / f"{model}.json",
        {"label": LABEL, "model": model, "rule": "n >= 100 and positives >= 10", "rows": rows},
    )
    return {"model": model, "rows": rows}


def time_framing(model: str, out) -> dict:  # type: ignore[no-untyped-def]
    """Reading only the top share of founders: what share of successes would be read. No time is
    measured; under the stated assumption a flagged or abstained item still costs a full review,
    so the only lever is not reading the rest, at the cost of the successes it holds."""
    folder = out / "checks" / "time"
    folder.mkdir(parents=True, exist_ok=True)
    pooled = _pooled(out, model)
    rows = []
    for share in REVIEW_SHARES:
        recalls = []
        for d in pooled.values():
            order = top_k_order(d["s"], d["key"])
            k = math.ceil(share * len(order))
            recalls.append(d["y"][order[:k]].sum() / d["y"].sum())
        rows.append({"read_top_share": share, "reading_saved_share": 1 - share,
                     "successes_read": float(np.mean(recalls)), "successes_missed": 1 - float(np.mean(recalls))})  # fmt: skip
    report = {
        "model": model,
        "assumption": "a flagged or abstained founder still costs one full review; no analyst time was measured",
        "rows": rows,
    }
    write_json(folder / f"{model}.json", {"label": LABEL, **report})
    return report
