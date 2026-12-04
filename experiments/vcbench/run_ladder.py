"""CLI: one command per rung. Reports go to $MCDA_DATA/vcbench/out/ (never inside the repo).

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

    python run_ladder.py leakage
    python run_ladder.py embed
    python run_ladder.py run MODEL [--smoke] [--grouped] [--jobs N] [--repeats 0,1,...]
    python run_ladder.py compare MODEL [--base ref_tfidf_lr] [--grouped]
    python run_ladder.py table

Grids below are the declared grids of PROTOCOL 4.1, in tie-break order. They are committed before
each model's first full run.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import platform
import subprocess
import sys
import time
from collections import defaultdict
from functools import partial
from importlib import metadata
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import load  # noqa: E402
from evaluate import (  # noqa: E402
    CAPTION,
    N_REPEATS,
    Candidate,
    Data,
    child,
    fold_table,
    paired_bootstrap,
    pooled_reliability,
    run_model,
    summarise,
    write_folds,
    write_json,
    write_scores,
)
from features import FEATURE_NAMES, feature_matrix, industries  # noqa: E402
from models import Majority, Precomputed, PriorIndustry, StructGB, StructLR  # noqa: E402
from text import (  # noqa: E402
    BGE_MODEL,
    Combined,
    EmbLR,
    SetFitClf,
    TfidfLR,
    TfidfSVM,
    TfidfSVMCalibrated,
)

LABEL = load.LABEL
BASELINE = "ref_tfidf_lr"


def C(name: str, cls: Any, **kw: Any) -> Candidate:
    return Candidate(name, partial(cls, **kw))


REGISTRY: dict[str, dict[str, Any]] = {
    # Step 2: references and the four baseline models with fixed settings (no tuning).
    "majority": {"step": "step2", "grid": [C("majority", Majority)]},
    "prior_industry": {"step": "step2+rung1", "grid": [C("m=20", PriorIndustry, m=20.0)]},
    "ref_struct_lr": {"step": "step2", "grid": [C("C=1", StructLR, C=1.0)]},
    "ref_struct_gb": {"step": "step2", "grid": [C("defaults", StructGB)]},
    "ref_tfidf_lr": {"step": "step2 (the bar's baseline)", "grid": [C("C=2", TfidfLR, C=2.0)]},
    "ref_combined": {"step": "step2", "grid": [C("C=2", Combined, C=2.0)]},
    # Rung 1: structured features, tuned inside training folds.
    "struct_lr": {
        "step": "rung1",
        "grid": [C(f"C={c}", StructLR, C=c) for c in (0.01, 0.1, 1.0, 10.0)],
    },
    "struct_gb": {
        "step": "rung1",
        "grid": [
            C(f"lr={lr},leaves={lv}", StructGB, learning_rate=lr, max_leaf_nodes=lv, max_iter=200)
            for lr in (0.05, 0.1)
            for lv in (15, 31)
        ],
    },
    # Rung 2: TF-IDF models, tuned inside training folds.
    "tfidf_lr": {
        "step": "rung2",
        "grid": [C(f"C={c}", TfidfLR, C=c, keep=True) for c in (0.5, 1.0, 2.0, 4.0, 8.0)],
    },
    "tfidf_svm": {
        "step": "rung2",
        "grid": [C(f"C={c}", TfidfSVM, C=c) for c in (0.03, 0.1, 0.3, 1.0)],
    },
    "tfidf_svm_cal": {
        "step": "rung2",
        "grid": [C(f"C={c}", TfidfSVMCalibrated, C=c) for c in (0.03, 0.1, 0.3, 1.0)],
    },
    # Rung 3: bge-small embeddings + LR, and SetFit on the same encoder.
    "emb_lr": {
        "step": "rung3",
        "grid": [C(f"C={c}", EmbLR, C=c) for c in (0.01, 0.1, 1.0, 10.0)],
        "needs_emb": True,
    },
    "setfit": {
        "step": "rung3 (not run: cost, PROTOCOL deviation 2)",
        "grid": [C(f"n={n}", SetFitClf, n_per_class=n) for n in (16, 64, 256)],
        "jobs": 1,
    },
    # Rung 4: zero-shot NLI. The rung's score is the mean over H1-H4 (PROTOCOL 7.4); each
    # hypothesis is also run on its own for the paraphrase-sensitivity report.
    "nli_mean": {
        "step": "rung4",
        "grid": [C("mean H1-H4", Precomputed, key="nli", column=None)],
        "needs_nli": True,
    },
    **{
        f"nli_h{j + 1}": {
            "step": "rung4 (single hypothesis)",
            "grid": [C(f"H{j + 1}", Precomputed, key="nli", column=j)],
            "needs_nli": True,
        }
        for j in range(4)
    },
    # Rung 5: Laya as shipped (PROTOCOL 7.5, addendum to deviation 4). Same fixed wordings as
    # rung 4, asked as yes/no questions; the rung's score is the mean P(yes).
    "laya": {
        "step": "rung5",
        "grid": [C("mean Q1-Q4", Precomputed, key="laya", column=None)],
        "needs_laya": True,
    },
    **{
        f"laya_q{j + 1}": {
            "step": "rung5 (single question)",
            "grid": [C(f"Q{j + 1}", Precomputed, key="laya", column=j)],
            "needs_laya": True,
        }
        for j in range(4)
    },
}

PACKAGES = ("numpy", "scipy", "scikit-learn", "pandas", "joblib", "torch", "transformers",
            "sentence-transformers", "setfit", "datasets", "huggingface-hub")  # fmt: skip


def out_root() -> Path:
    path = load.output_dir()
    path.mkdir(parents=True, exist_ok=True)
    return path


def cache_dir() -> Path:
    path = load.outside_repo(load.data_dir() / "cache")
    path.mkdir(parents=True, exist_ok=True)
    return path


def environment() -> dict[str, Any]:
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(load.REPO_ROOT), *args], capture_output=True, text=True
        ).stdout.strip()

    versions = {}
    for p in PACKAGES:
        try:
            versions[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            versions[p] = None
    return {
        "label": LABEL,
        "commit": git("rev-parse", "HEAD"),
        "tree_dirty": bool(git("status", "--porcelain", "--", "experiments")),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "packages": versions,
        "data_sha256": load.EXPECTED_SHA256,
    }


def build_data(
    needs_emb: bool = False,
    grouped: bool = False,
    needs_nli: bool = False,
    needs_laya: bool = False,
) -> Data:
    rows = load.load_public()
    data = Data(
        ids=np.array([r["founder_uuid"] for r in rows], dtype=object),
        y=np.array([int(r["success"]) for r in rows]),
        text=np.array([r["anonymised_prose"] for r in rows], dtype=object),
        X=feature_matrix(rows),
        industry=industries(rows),
    )
    if needs_emb:
        meta = json.loads((cache_dir() / "bge_public.json").read_text(encoding="utf-8"))
        assert meta["data_sha256"] == load.EXPECTED_SHA256[load.PUBLIC_NAME]
        data.emb = np.load(cache_dir() / "bge_public.npy")
        assert data.emb.shape[0] == len(rows)
    if needs_nli:
        meta = json.loads((cache_dir() / "nli_public.json").read_text(encoding="utf-8"))
        assert meta["data_sha256"] == load.EXPECTED_SHA256[load.PUBLIC_NAME]
        nli = np.load(cache_dir() / "nli_public.npy")
        assert nli.shape == (len(rows), 4) and not np.isnan(nli).any()
        data.extra["nli"] = nli
    if needs_laya:
        meta = json.loads((cache_dir() / "laya_public.json").read_text(encoding="utf-8"))
        assert meta["data_sha256"] == load.EXPECTED_SHA256[load.PUBLIC_NAME]
        lay = np.load(cache_dir() / "laya_public.npy")
        assert lay.shape == (len(rows), 4) and not np.isnan(lay).any()
        data.extra["laya"] = lay
    if grouped:
        groups_path = out_root() / "leakage" / "groups.csv"
        with groups_path.open(encoding="utf-8") as handle:
            reader = csv.DictReader(line for line in handle if not line.startswith("#"))
            by_id = {r["founder_uuid"]: int(r["group"]) for r in reader}
        data.groups = np.array([by_id[i] for i in data.ids])
    return data


def smoke_subset(data: Data, n: int = 300) -> Data:
    rng = np.random.default_rng(child(6))
    n_pos = round(n * data.y.mean())
    pos = rng.choice(np.flatnonzero(data.y == 1), n_pos, replace=False)
    neg = rng.choice(np.flatnonzero(data.y == 0), n - n_pos, replace=False)
    return data.subset(np.sort(np.concatenate([pos, neg])))


# ---- commands -------------------------------------------------------------------------------


def cmd_leakage(_: argparse.Namespace) -> None:
    from checks import leakage_report, to_json

    public, private = load.load_public(), load.load_private()
    y = np.array([int(r["success"]) for r in public])
    report = leakage_report(public, private, y)
    folder = out_root() / "leakage"
    folder.mkdir(exist_ok=True)
    payload = json.loads(to_json(report))
    payload = {"label": LABEL, **payload}
    (folder / "leakage.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    with (folder / "groups.csv").open("w", newline="", encoding="utf-8") as handle:
        handle.write(f"# {LABEL}\n")
        w = csv.writer(handle)
        w.writerow(["founder_uuid", "group"])
        for r, g in zip(public, report["_groups"], strict=True):
            w.writerow([r["founder_uuid"], int(g)])
    print(json.dumps({k: v for k, v in payload.items() if k != "industry"}, indent=2))


def cmd_embed(_: argparse.Namespace) -> None:
    from text import device, embed, model_snapshot

    rows = load.load_public()
    snap = model_snapshot(BGE_MODEL)
    t0 = time.perf_counter()
    vectors = embed([r["anonymised_prose"] for r in rows])
    seconds = time.perf_counter() - t0
    np.save(cache_dir() / "bge_public.npy", vectors)
    meta = {
        "label": LABEL,
        "model": snap["model"],
        "revision": snap["revision"],
        "file_sha256": snap["sha256"],
        "device": device(),
        "normalize_embeddings": True,
        "shape": list(vectors.shape),
        "seconds": seconds,
        "data_sha256": load.EXPECTED_SHA256[load.PUBLIC_NAME],
    }
    write_json(cache_dir() / "bge_public.json", meta)
    print(json.dumps({k: v for k, v in meta.items() if k != "file_sha256"}, indent=2))


def cmd_nli(args: argparse.Namespace) -> None:
    from nli import HYPOTHESES, NLI_MODEL, NLI_REVISION, entailment_scores, write_meta
    from text import device

    rows = load.load_public()
    texts = [r["anonymised_prose"] for r in rows]
    dev = args.device or device()
    if args.smoke:  # timings only (PROTOCOL 7): nothing is written but seconds
        sub = smoke_subset(build_data())
        pos = {fid: i for i, fid in enumerate(r["founder_uuid"] for r in rows)}
        texts = [texts[pos[f]] for f in sub.ids]
        t0 = time.perf_counter()
        entailment_scores(texts, list(HYPOTHESES.values()), dev, batch_size=args.batch_size)
        seconds = time.perf_counter() - t0
        folder = out_root() / "smoke"
        folder.mkdir(exist_ok=True)
        write_json(folder / "nli_scoring.json",
                   {"label": LABEL, "rows": len(texts), "pairs": 4 * len(texts),
                    "device": dev, "seconds": seconds})  # fmt: skip
        print(f"smoke nli scoring: {4 * len(texts)} pairs in {seconds:.0f}s on {dev}")
        return
    partial = cache_dir() / "nli_public.partial.npy"
    t0 = time.perf_counter()
    scores = entailment_scores(
        texts,
        list(HYPOTHESES.values()),
        dev,
        batch_size=args.batch_size,
        partial_path=partial,
        log=lambda m: print(m, flush=True),
    )
    seconds = time.perf_counter() - t0
    np.save(cache_dir() / "nli_public.npy", scores)
    partial.unlink(missing_ok=True)
    write_meta(
        cache_dir() / "nli_public.json",
        {
            "label": LABEL,
            "model": NLI_MODEL,
            "revision": NLI_REVISION,
            "hypotheses": HYPOTHESES,
            "score": "softmax P(entailment), premise = anonymised_prose, hypothesis = H",
            "truncation": "only_first, max_length 512",
            "device": dev,
            "seconds_this_session": seconds,
            "shape": list(scores.shape),
            "data_sha256": load.EXPECTED_SHA256[load.PUBLIC_NAME],
        },  # fmt: skip
    )
    print(f"nli scoring done: {scores.shape} in {seconds:.0f}s on {dev}")


def cmd_laya(args: argparse.Namespace) -> None:
    import laya_rung
    from text import device

    rows = load.load_public()
    texts = [r["anonymised_prose"] for r in rows]
    dev = args.device or device()
    if args.smoke:  # timings only (PROTOCOL 7): nothing is written but seconds
        sub = smoke_subset(build_data())
        pos = {fid: i for i, fid in enumerate(r["founder_uuid"] for r in rows)}
        texts = [texts[pos[f]] for f in sub.ids]
        t0 = time.perf_counter()
        _, report = laya_rung.score_states(texts, dev, batch_size=args.batch_size)
        seconds = time.perf_counter() - t0
        folder = out_root() / "smoke"
        folder.mkdir(exist_ok=True)
        write_json(folder / "laya_scoring.json",
                   {"label": LABEL, "rows": len(texts), "device": dev, "seconds": seconds,
                    "answer_fields_returned": report["answer_fields_returned"]})  # fmt: skip
        print(f"smoke laya scoring: {len(texts)} founders x 4 questions in {seconds:.0f}s on {dev}")
        print(f"fields returned: {report['answer_fields_returned']}")
        return
    partial = cache_dir() / "laya_public.partial.npy"
    t0 = time.perf_counter()
    scores, report = laya_rung.score_states(
        texts, dev, batch_size=args.batch_size, partial_path=partial,
        log=lambda m: print(m, flush=True),
    )  # fmt: skip
    seconds = time.perf_counter() - t0
    np.save(cache_dir() / "laya_public.npy", scores)
    partial.unlink(missing_ok=True)
    write_json(
        cache_dir() / "laya_public.json",
        {
            "label": LABEL,
            "model": laya_rung.LAYA_MODEL,
            "revision": laya_rung.LAYA_REVISION,
            "questions": laya_rung.QUESTIONS,
            "score": "noul = P(yes) per question; state = anonymised_prose",
            "loading": "laya.load(local snapshot, vegaml=False), max_len from the checkpoint",
            "device": dev,
            "seconds_this_session": seconds,
            "shape": list(scores.shape),
            "data_sha256": load.EXPECTED_SHA256[load.PUBLIC_NAME],
            **report,
        },
    )
    print(f"laya scoring done: {scores.shape} in {seconds:.0f}s on {dev}; {report}")


def cmd_laya_sensitivity(_: argparse.Namespace) -> None:
    from scipy.stats import spearmanr

    data = build_data(needs_laya=True)
    lay = data.extra["laya"]
    rho = spearmanr(lay).statistic
    aps = {}
    for j in range(4):
        path = out_root() / f"laya_q{j + 1}" / "summary.json"
        if path.exists():
            aps[f"Q{j + 1}"] = json.loads(path.read_text(encoding="utf-8"))["metrics"]["ap"]["mean"]
    out = {
        "label": LABEL,
        "mean_per_founder_sd_across_questions": float(lay.std(axis=1, ddof=1).mean()),
        "mean_score_per_question": {f"Q{j + 1}": float(lay[:, j].mean()) for j in range(4)},
        "spearman": {
            f"Q{a + 1}-Q{b + 1}": float(rho[a, b]) for a in range(4) for b in range(a + 1, 4)
        },
        "ap_per_question": aps,
        "ap_range": (max(aps.values()) - min(aps.values())) if aps else None,
    }
    write_json(out_root() / "laya" / "paraphrase_sensitivity.json", out)
    print(json.dumps(out, indent=2))


def cmd_kaggle_folds(_: argparse.Namespace) -> None:
    import laya_finetune

    folder = out_root() / "laya_ft"
    folder.mkdir(exist_ok=True)
    path = folder / "folds_repeat0.csv"
    laya_finetune.export_folds(build_data(), path)
    print(f"wrote {path} (stays in $MCDA_DATA; uploading is Kevin's decision)")


def cmd_laya_ft(args: argparse.Namespace) -> None:
    import laya_finetune
    from text import device

    data = build_data()
    folder = out_root() / "laya_ft"
    folder.mkdir(exist_ok=True)
    scores = folder / "scores_repeat0.csv"
    if args.checkpoints:
        laya_finetune.score_checkpoints(data, Path(args.checkpoints), scores, device())
    out = laya_finetune.evaluate_returned(data, scores, out_root() / "ref_tfidf_lr" / "scores.csv")
    write_json(folder / "summary.json", out)
    print(json.dumps({k: v for k, v in out.items() if k != "folds"}, indent=2, default=str))


def cmd_nli_sensitivity(_: argparse.Namespace) -> None:
    """Paraphrase sensitivity across H1-H4 (PROTOCOL 7.4)."""
    from scipy.stats import spearmanr

    data = build_data(needs_nli=True)
    nli = data.extra["nli"]
    rho = spearmanr(nli).statistic
    aps = {}
    for j in range(4):
        path = out_root() / f"nli_h{j + 1}" / "summary.json"
        if path.exists():
            aps[f"H{j + 1}"] = json.loads(path.read_text(encoding="utf-8"))["metrics"]["ap"]["mean"]
    out = {
        "label": LABEL,
        "mean_per_founder_sd_across_hypotheses": float(nli.std(axis=1, ddof=1).mean()),
        "mean_score_per_hypothesis": {f"H{j + 1}": float(nli[:, j].mean()) for j in range(4)},
        "spearman": {
            f"H{a + 1}-H{b + 1}": float(rho[a, b]) for a in range(4) for b in range(a + 1, 4)
        },
        "ap_per_hypothesis": aps,
        "ap_range": (max(aps.values()) - min(aps.values())) if aps else None,
    }
    write_json(out_root() / "nli_mean" / "paraphrase_sensitivity.json", out)
    print(json.dumps(out, indent=2))


def _coefficient_stability(results: list[dict[str, Any]], folder: Path) -> dict[str, Any]:
    """A term is stable if its sign holds in >= 4 of 5 folds in >= 4 of 5 repeats (rung 2)."""
    signs: dict[str, dict[int, list[int]]] = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    sums: dict[str, float] = defaultdict(float)
    for r in results:
        rep = r["metrics"]["repeat"]
        for term, coef in r.pop("coefficients").items():
            signs[term][rep][0 if coef > 0 else 1] += 1
            sums[term] += coef
    n_folds = len(results)
    rows = []
    for term, per_rep in signs.items():
        for direction, col in (("positive", 0), ("negative", 1)):
            reps_ok = sum(1 for counts in per_rep.values() if counts[col] >= 4)
            if reps_ok >= 4:
                rows.append((term, direction, reps_ok, sums[term] / n_folds))
    rows.sort(key=lambda t: -abs(t[3]))
    with (folder / "coef_stability.csv").open("w", newline="", encoding="utf-8") as handle:
        handle.write(f"# {LABEL}\n")
        w = csv.writer(handle)
        w.writerow(["term", "direction", "repeats_with_4of5_folds", "mean_coef_over_folds"])
        w.writerows(rows)
    return {
        "terms_seen": len(signs),
        "stable_positive": sum(1 for r in rows if r[1] == "positive"),
        "stable_negative": sum(1 for r in rows if r[1] == "negative"),
    }


def cmd_run(args: argparse.Namespace) -> None:
    spec = REGISTRY[args.model]
    data = build_data(
        spec.get("needs_emb", False),
        args.grouped,
        spec.get("needs_nli", False),
        spec.get("needs_laya", False),
    )
    repeats = [int(r) for r in args.repeats.split(",")] if args.repeats else list(range(N_REPEATS))
    jobs = spec.get("jobs", args.jobs)
    if args.smoke:
        data = smoke_subset(data)
        repeats = [0]
    t0 = time.perf_counter()
    status, error = "ok", None
    try:
        results = run_model(data, spec["grid"], grouped=args.grouped, n_jobs=jobs, repeats=repeats)
    except Exception as exc:  # smoke runs record the failure instead of crashing the queue
        if not args.smoke:
            raise
        status, error, results = "error", repr(exc), []
    seconds = time.perf_counter() - t0
    if args.smoke:  # PROTOCOL 7: smoke runs record errors and seconds only, never metrics
        folder = out_root() / "smoke"
        folder.mkdir(exist_ok=True)
        write_json(
            folder / f"{args.model}.json",
            {
                "label": LABEL,
                "model": args.model,
                "rows": len(data),
                "outer_folds": len(results),
                "status": status,
                "error": error,
                "seconds": seconds,
                "grid": [c.name for c in spec["grid"]],
            },  # fmt: skip
        )
        print(f"smoke {args.model}: {status} in {seconds:.1f}s" + (f" ({error})" if error else ""))
        return
    name = args.model + ("-grouped" if args.grouped else "")
    folder = out_root() / name
    folder.mkdir(exist_ok=True)
    extra: dict[str, Any] = {}
    if any(r["model"] is not None and hasattr(r["model"], "coefficients") for r in results):
        for r in results:
            r["coefficients"] = r.pop("model").coefficients()
        extra["coefficient_stability"] = _coefficient_stability(results, folder)
    else:
        for r in results:
            r.pop("model", None)
    used = {}
    for r in results:
        used[f"{r['metrics']['repeat']}-{r['metrics']['fold']}"] = r["selected"]
    write_scores(folder / "scores.csv", data, results, LABEL)
    write_folds(folder / "folds.csv", results, LABEL)
    write_json(
        folder / "summary.json",
        {
            **environment(),
            "caption": CAPTION,
            "model": args.model,
            "step": spec["step"],
            "grouped": args.grouped,
            "grid": [c.name for c in spec["grid"]],
            "selected_per_fold": used,
            "repeats": repeats,
            "rows": len(data),
            "features": list(FEATURE_NAMES),
            "seconds_total": seconds,
            "metrics": summarise(results),
            "reliability_pooled_per_repeat": pooled_reliability(data, results),
            **extra,
        },
    )
    (folder / "DONE").write_text(time.strftime("%Y-%m-%dT%H:%M:%S") + "\n", encoding="utf-8")
    m = summarise(results)
    print(f"{name}: done in {seconds:.0f}s, AP {m['ap']['mean']:.3f}, F0.5 {m['f05']['mean']:.3f}")


def cmd_compare(args: argparse.Namespace) -> None:
    suffix = "-grouped" if args.grouped else ""
    model_dir = out_root() / (args.model + suffix)
    base_dir = out_root() / (args.base + suffix)
    data = build_data()
    model, base = fold_table(model_dir / "scores.csv"), fold_table(base_dir / "scores.csv")
    if set(model) != set(base):  # e.g. a model run on fewer repeats: compare on the shared folds
        shared = set(model) & set(base)
        model = {k: v for k, v in model.items() if k in shared}
        base = {k: v for k, v in base.items() if k in shared}
    result = paired_bootstrap(data.y, model, base)
    result.update(label=LABEL, model=args.model, baseline=args.base, grouped=args.grouped)
    write_json(model_dir / f"bar_vs_{args.base}.json", result)
    print(json.dumps(result, indent=2))


def cmd_table(_: argparse.Namespace) -> None:
    root = out_root()
    cols = ("ap", "f05", "auc", "recall_at_5", "recall_at_10", "precision_at_10", "brier_cal",
            "ece_cal", "aurc")  # fmt: skip
    lines = [f"> {LABEL}", "", f"*{CAPTION}*", "",
             "| model | step | " + " | ".join(cols) + " | Δ AP vs baseline [95% CI] | beats? |",
             "|---" * (len(cols) + 4) + "|"]  # fmt: skip
    rows = []
    for name in list(REGISTRY) + [f"{k}-grouped" for k in REGISTRY]:
        path = root / name / "summary.json"
        if not path.exists():
            continue
        s = json.loads(path.read_text(encoding="utf-8"))
        bar_path = root / name / f"bar_vs_{BASELINE}.json"
        bar = json.loads(bar_path.read_text(encoding="utf-8")) if bar_path.exists() else None
        cells = []
        for c in cols:
            v = s["metrics"][c]
            mean, sd = v["mean"], v["sd_over_repeats"]
            cells.append("n/a" if math.isnan(mean) else f"{mean:.3f} ± {sd:.3f}")
        bar_cell = (
            f"{bar['delta_ap']:+.3f} [{bar['ci95'][0]:+.3f}, {bar['ci95'][1]:+.3f}]" if bar else "—"
        )
        beats = ("yes" if bar["beats_baseline"] else "no") if bar else "—"
        lines.append(
            f"| {name} | {s['step']} | " + " | ".join(cells) + f" | {bar_cell} | {beats} |"
        )
        rows.append({"model": name, "metrics": s["metrics"], "bar": bar})
    (root / "table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_json(root / "table.json", {"label": LABEL, "caption": CAPTION, "rows": rows})
    print("\n".join(lines))


def best_rung() -> str:
    """The best of the embedding / NLI / Laya rungs by mean AP, among those that ran (step 4)."""
    import step4

    best, best_ap = "", -1.0
    for name in step4.BEST_CANDIDATES:
        path = out_root() / name / "summary.json"
        if path.exists():
            ap = json.loads(path.read_text(encoding="utf-8"))["metrics"]["ap"]["mean"]
            if ap > best_ap:
                best, best_ap = name, ap
    if not best:
        raise SystemExit("no embedding / NLI / Laya rung has run")
    return best


def cmd_check(args: argparse.Namespace) -> None:
    import step4

    models = [args.model] if args.model else [*step4.CHECK_MODELS_FIXED, best_rung()]
    out = out_root()
    rows = load.load_public()
    for model in models:
        spec = REGISTRY[model]
        data = build_data(
            spec.get("needs_emb", False),
            False,
            spec.get("needs_nli", False),
            spec.get("needs_laya", False),
        )
        kind = spec["grid"][0].factory().kind
        print(f"== check {args.check} on {model}", flush=True)
        if args.check == "ablation":
            step4.ablation(model, spec, data, rows, out, cache_dir(), args.jobs)
        elif args.check == "paraphrase":
            if not (
                spec.get("needs_emb")
                or spec.get("needs_nli")
                or spec.get("needs_laya")
                or "tfidf" in model
            ):
                print(f"{model} does not read the prose: paraphrase not applicable")
                continue
            step4.paraphrase(model, spec, data, rows, out, cache_dir())
        elif args.check == "swaps":
            step4.swaps(model, spec, data, rows, out, cache_dir())
        elif args.check == "calibration":
            step4.calibration(model, out, kind)
        elif args.check == "subgroups":
            step4.subgroups(model, out, data)
        elif args.check == "time":
            step4.time_framing(model, out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=LABEL)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("leakage").set_defaults(func=cmd_leakage)
    sub.add_parser("embed").set_defaults(func=cmd_embed)
    run = sub.add_parser("run")
    run.add_argument("model", choices=sorted(REGISTRY))
    run.add_argument("--smoke", action="store_true")
    run.add_argument("--grouped", action="store_true")
    run.add_argument("--jobs", type=int, default=4)
    run.add_argument("--repeats", default="")
    run.set_defaults(func=cmd_run)
    cmp_ = sub.add_parser("compare")
    cmp_.add_argument("model", choices=sorted(REGISTRY))
    cmp_.add_argument("--base", default=BASELINE)
    cmp_.add_argument("--grouped", action="store_true")
    cmp_.set_defaults(func=cmd_compare)
    sub.add_parser("table").set_defaults(func=cmd_table)
    nli_p = sub.add_parser("nli")
    nli_p.add_argument("--smoke", action="store_true")
    nli_p.add_argument("--device", default="")
    nli_p.add_argument("--batch-size", type=int, default=16)
    nli_p.set_defaults(func=cmd_nli)
    sub.add_parser("nli-sensitivity").set_defaults(func=cmd_nli_sensitivity)
    laya_p = sub.add_parser("laya")
    laya_p.add_argument("--smoke", action="store_true")
    laya_p.add_argument("--device", default="")
    laya_p.add_argument("--batch-size", type=int, default=16)
    laya_p.set_defaults(func=cmd_laya)
    sub.add_parser("laya-sensitivity").set_defaults(func=cmd_laya_sensitivity)
    sub.add_parser("kaggle-folds").set_defaults(func=cmd_kaggle_folds)
    ft = sub.add_parser("laya-ft")
    ft.add_argument("--checkpoints", default="", help="folder holding fold_0 .. fold_4")
    ft.set_defaults(func=cmd_laya_ft)
    chk = sub.add_parser("check")
    chk.add_argument(
        "check", choices=["ablation", "paraphrase", "swaps", "calibration", "subgroups", "time"]
    )
    chk.add_argument("--model", default="")
    chk.add_argument("--jobs", type=int, default=6)
    chk.set_defaults(func=cmd_check)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
