"""The evaluation harness, implementing PROTOCOL.md sections 3 to 6.

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

A *model* is any object with ``fit(data, idx, seed) -> self`` and ``score(data, idx) -> scores``
plus a ``kind`` attribute: ``"proba"`` (scores are probabilities), ``"margin"`` (raw decision
values) or ``"never"`` (the majority-class reference: never flags). A *candidate* is a named
factory of models; a model run is a list of candidates (a declared grid, in order).
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

import numpy as np
from scipy.optimize import minimize_scalar
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold

BASE_SEED = 2026120501
N_OUTER = 5
N_REPEATS = 5
N_INNER = 5
BETA = 0.5
ECE_BINS = 15
BUDGETS = (0.05, 0.10, 0.20)
COVERAGES = (0.5, 0.7, 0.9)
N_BOOTSTRAP = 2000
CAPTION = (
    "Cross-validated on the public VCBench file under this protocol. These are not leaderboard "
    "numbers: the VCBench leaderboard scores private labels we do not have, with its own split "
    "and threshold."
)


# ---- seeds (PROTOCOL 3) ---------------------------------------------------------------------


def child(i: int) -> np.random.SeedSequence:
    """Child ``i`` of SeedSequence(BASE_SEED).spawn(8), rebuilt fresh each call (deterministic)."""
    return np.random.SeedSequence(BASE_SEED).spawn(8)[i]


def seed_int(seq: np.random.SeedSequence) -> int:
    return int(seq.generate_state(1, dtype=np.uint32)[0])


def outer_seed(repeat: int) -> int:
    return seed_int(child(repeat))


def inner_seed(repeat: int, fold: int) -> int:
    return seed_int(child(repeat).spawn(N_OUTER)[fold])


# ---- data and models ------------------------------------------------------------------------


@dataclass
class Data:
    ids: np.ndarray
    y: np.ndarray
    text: np.ndarray
    X: np.ndarray
    industry: np.ndarray
    emb: np.ndarray | None = None
    groups: np.ndarray | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.y)

    def subset(self, idx: np.ndarray) -> Data:
        return Data(
            ids=self.ids[idx],
            y=self.y[idx],
            text=self.text[idx],
            X=self.X[idx],
            industry=self.industry[idx],
            emb=None if self.emb is None else self.emb[idx],
            groups=None if self.groups is None else self.groups[idx],
            extra=self.extra,
        )


class Model(Protocol):
    kind: str

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> Model: ...

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray: ...


@dataclass(frozen=True)
class Candidate:
    name: str
    factory: Callable[[], Model]


# ---- metrics --------------------------------------------------------------------------------


def weighted_ap(y: np.ndarray, s: np.ndarray, w: np.ndarray | None = None) -> float:
    """Average precision equal to scikit-learn's (ties grouped), with optional case weights."""
    w = np.ones(len(y)) if w is None else np.asarray(w, dtype=float)
    order = np.argsort(-s, kind="mergesort")
    ys, ss, ws = y[order], s[order], w[order]
    ends = np.r_[np.flatnonzero(np.diff(ss)), len(ss) - 1]
    tps = np.cumsum(ws * ys)[ends]
    fps = np.cumsum(ws * (1 - ys))[ends]
    if tps[-1] <= 0:
        return math.nan
    denom = tps + fps
    precision = np.divide(tps, denom, out=np.zeros_like(tps), where=denom > 0)
    recall = tps / tps[-1]
    return float(np.sum(np.diff(np.r_[0.0, recall]) * precision))


def f_beta(y: np.ndarray, flags: np.ndarray, beta: float = BETA) -> float:
    tp = float(np.sum(flags & (y == 1)))
    fp = float(np.sum(flags & (y == 0)))
    fn = float(np.sum(~flags & (y == 1)))
    b2 = beta * beta
    denom = (1 + b2) * tp + b2 * fn + fp
    return 0.0 if tp == 0 else (1 + b2) * tp / denom


def best_threshold(y: np.ndarray, s: np.ndarray, beta: float = BETA) -> float:
    """PROTOCOL 4.3: candidates are the distinct scores, flag if score >= t, highest F-beta wins,
    ties go to the higher threshold."""
    order = np.argsort(-s, kind="mergesort")
    ys, ss = y[order], s[order]
    ends = np.r_[np.flatnonzero(np.diff(ss)), len(ss) - 1]
    tp = np.cumsum(ys)[ends].astype(float)
    fp = (ends + 1) - tp
    fn = ys.sum() - tp
    b2 = beta * beta
    f = np.where(tp > 0, (1 + b2) * tp / ((1 + b2) * tp + b2 * fn + fp), 0.0)
    return float(ss[ends][int(np.argmax(f))])  # descending order: first max = highest threshold


def to_logit(s: np.ndarray, kind: str) -> np.ndarray:
    if kind == "proba" or kind == "never":
        p = np.clip(s, 1e-6, 1 - 1e-6)
        return np.log(p / (1 - p))
    return np.asarray(s, dtype=float)


def sigmoid(z: np.ndarray | float) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.asarray(z, dtype=float)))


def fit_temperature(z: np.ndarray, y: np.ndarray) -> float:
    """PROTOCOL 4.4: one T > 0, no bias, minimising log loss of sigmoid(z / T)."""
    if np.ptp(z) == 0:
        return 1.0

    def loss(log_t: float) -> float:
        p = np.clip(sigmoid(z / math.exp(log_t)), 1e-12, 1 - 1e-12)
        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))

    return float(math.exp(minimize_scalar(loss, bounds=(-6, 6), method="bounded").x))


def ece(y: np.ndarray, p: np.ndarray, bins: int = ECE_BINS) -> float:
    b = np.minimum((p * bins).astype(int), bins - 1)
    total = 0.0
    for i in range(bins):
        m = b == i
        if m.any():
            total += m.mean() * abs(p[m].mean() - y[m].mean())
    return float(total)


def reliability(y: np.ndarray, p: np.ndarray, bins: int = ECE_BINS) -> list[dict[str, float]]:
    b = np.minimum((p * bins).astype(int), bins - 1)
    out = []
    for i in range(bins):
        m = b == i
        out.append(
            {
                "bin_low": i / bins,
                "bin_high": (i + 1) / bins,
                "n": int(m.sum()),
                "mean_predicted": float(p[m].mean()) if m.any() else math.nan,
                "observed_rate": float(y[m].mean()) if m.any() else math.nan,
            }
        )
    return out


def tiebreak_keys(ids: Sequence[str]) -> np.ndarray:
    """Label-free tie-break key: the first 8 bytes of SHA-256(founder_uuid).

    Deviation 1 (PROTOCOL.md): the public file is ordered by label in blocks, so the protocol's
    original tie-break (founder order in the file) leaked labels into tied scores."""
    return np.array(
        [int.from_bytes(hashlib.sha256(str(i).encode("utf-8")).digest()[:8], "big") for i in ids],
        dtype=np.uint64,
    )


def top_k_order(s: np.ndarray, tiebreak: np.ndarray) -> np.ndarray:
    """Descending score, ties broken by the label-free key (see ``tiebreak_keys``)."""
    return np.lexsort((tiebreak, -s))


def fold_metrics(
    y: np.ndarray,
    s: np.ndarray,
    tiebreak: np.ndarray,
    kind: str,
    threshold: float,
    temperature: float,
) -> dict[str, float]:
    n, pos = len(y), int(y.sum())
    flags = np.zeros(n, bool) if kind == "never" else s >= threshold
    m: dict[str, float] = {"n": n, "positives": pos, "n_flagged": int(flags.sum())}
    m["f05"] = f_beta(y, flags)
    m["ap"] = weighted_ap(y, s)
    m["auc"] = float(roc_auc_score(y, s)) if np.ptp(s) > 0 else 0.5
    order = top_k_order(s, tiebreak)
    for b in BUDGETS:
        k = math.ceil(b * n)
        hit = y[order[:k]].sum()
        m[f"recall_at_{int(b * 100)}"] = float(hit / pos) if pos else math.nan
        m[f"precision_at_{int(b * 100)}"] = float(hit / k)
    z = to_logit(s, kind)
    p_cal = sigmoid(z / temperature)
    m["brier_cal"] = float(np.mean((p_cal - y) ** 2))
    m["ece_cal"] = ece(y, p_cal)
    if kind in ("proba", "never"):
        m["brier_raw"] = float(np.mean((s - y) ** 2))
        m["ece_raw"] = ece(y, np.asarray(s, dtype=float))
    else:
        m["brier_raw"] = m["ece_raw"] = math.nan
    if kind == "never":
        m["aurc"] = math.nan
        for c in COVERAGES:
            m[f"precision_at_cov_{int(c * 100)}"] = math.nan
    else:
        t_cal = float(sigmoid(to_logit(np.array([threshold]), kind)[0] / temperature))
        conf = np.abs(p_cal - t_cal)
        o = np.lexsort((tiebreak, -conf))
        err = (flags != (y == 1))[o]
        risk = np.cumsum(err) / np.arange(1, n + 1)
        m["aurc"] = float(risk.mean())
        for c in COVERAGES:
            k = math.ceil(c * n)
            kept_flags, kept_y = flags[o[:k]], y[o[:k]]
            nf = kept_flags.sum()
            m[f"precision_at_cov_{int(c * 100)}"] = (
                float((kept_y[kept_flags] == 1).sum() / nf) if nf else math.nan
            )
    return m


# ---- the nested procedure (PROTOCOL 4) ------------------------------------------------------


def outer_splits(
    data: Data, repeat: int, grouped: bool = False
) -> list[tuple[np.ndarray, np.ndarray]]:
    seed = outer_seed(repeat)
    if grouped:
        assert data.groups is not None, "grouped folds need data.groups"
        splitter = StratifiedGroupKFold(N_OUTER, shuffle=True, random_state=seed)
        return list(splitter.split(np.zeros(len(data)), data.y, data.groups))
    splitter = StratifiedKFold(N_OUTER, shuffle=True, random_state=seed)
    return list(splitter.split(np.zeros(len(data)), data.y))


def inner_splits(
    data: Data, tr: np.ndarray, seed: int, grouped: bool
) -> list[tuple[np.ndarray, np.ndarray]]:
    if grouped:
        assert data.groups is not None
        splitter = StratifiedGroupKFold(N_INNER, shuffle=True, random_state=seed)
        return list(splitter.split(np.zeros(len(tr)), data.y[tr], data.groups[tr]))
    splitter = StratifiedKFold(N_INNER, shuffle=True, random_state=seed)
    return list(splitter.split(np.zeros(len(tr)), data.y[tr]))


def run_fold(
    data: Data,
    candidates: Sequence[Candidate],
    repeat: int,
    fold: int,
    tr: np.ndarray,
    te: np.ndarray,
    grouped: bool = False,
) -> dict[str, Any]:
    seed = inner_seed(repeat, fold)
    y = data.y
    best: tuple[float, int, np.ndarray, str] | None = None
    inner_ap: dict[str, float] = {}
    for ci, cand in enumerate(candidates):
        oof = np.full(len(tr), np.nan)
        aps = []
        kind = "proba"
        for itr, ite in inner_splits(data, tr, seed, grouped):
            model = cand.factory().fit(data, tr[itr], seed)
            kind = model.kind
            oof[ite] = model.score(data, tr[ite])
            aps.append(weighted_ap(y[tr[ite]], oof[ite]))
        mean_ap = float(np.nanmean(aps))
        inner_ap[cand.name] = mean_ap
        if best is None or mean_ap > best[0]:  # ties keep the earlier candidate
            best = (mean_ap, ci, oof, kind)
    assert best is not None
    _, ci, oof, kind = best
    chosen = candidates[ci]
    threshold = best_threshold(y[tr], oof)
    temperature = fit_temperature(to_logit(oof, kind), y[tr])
    t0 = time.perf_counter()
    model = chosen.factory().fit(data, tr, seed)
    fit_s = time.perf_counter() - t0
    t0 = time.perf_counter()
    s = np.asarray(model.score(data, te), dtype=float)
    score_s = time.perf_counter() - t0
    metrics = fold_metrics(
        y[te], s, tiebreak_keys(data.ids[te]), model.kind, threshold, temperature
    )
    metrics.update(
        repeat=repeat,
        fold=fold,
        threshold=threshold,
        temperature=temperature,
        fit_s_per_item=fit_s / len(tr),
        score_s_per_item=score_s / len(te),
    )
    p_cal = sigmoid(to_logit(s, model.kind) / temperature)
    flags = np.zeros(len(te), bool) if model.kind == "never" else s >= threshold
    return {
        "metrics": metrics,
        "selected": chosen.name,
        "inner_ap": inner_ap,
        "te": te,
        "scores": s,
        "p_cal": p_cal,
        "flags": flags,
        "model": model if getattr(model, "keep", False) else None,
    }


def run_model(
    data: Data,
    candidates: Sequence[Candidate],
    *,
    grouped: bool = False,
    n_jobs: int = 1,
    repeats: Sequence[int] = range(N_REPEATS),
) -> list[dict[str, Any]]:
    tasks = [
        (r, k, tr, te) for r in repeats for k, (tr, te) in enumerate(outer_splits(data, r, grouped))
    ]
    if n_jobs == 1:
        return [run_fold(data, candidates, r, k, tr, te, grouped) for r, k, tr, te in tasks]
    from joblib import Parallel, delayed

    return list(
        Parallel(n_jobs=n_jobs)(
            delayed(run_fold)(data, candidates, r, k, tr, te, grouped) for r, k, tr, te in tasks
        )
    )


METRIC_KEYS = (
    "f05", "ap", "recall_at_5", "recall_at_10", "precision_at_5", "precision_at_10",
    "precision_at_20", "auc", "brier_cal", "brier_raw", "ece_cal", "ece_raw", "aurc",
    "precision_at_cov_50", "precision_at_cov_70", "precision_at_cov_90", "n_flagged",
    "threshold", "temperature", "fit_s_per_item", "score_s_per_item",
)  # fmt: skip


def summarise(results: Sequence[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """Mean over folds within a repeat, then mean and SD over repeats (PROTOCOL 5)."""
    out: dict[str, dict[str, float]] = {}
    repeats = sorted({r["metrics"]["repeat"] for r in results})
    for key in METRIC_KEYS:
        per_repeat = []
        for rep in repeats:
            vals = [r["metrics"][key] for r in results if r["metrics"]["repeat"] == rep]
            vals = [v for v in vals if not (isinstance(v, float) and math.isnan(v))]
            per_repeat.append(float(np.mean(vals)) if vals else math.nan)
        arr = np.array(per_repeat)
        ok = arr[~np.isnan(arr)]
        out[key] = {
            "mean": float(ok.mean()) if len(ok) else math.nan,
            "sd_over_repeats": float(ok.std(ddof=1)) if len(ok) > 1 else math.nan,
        }
    return out


def pooled_reliability(data: Data, results: Sequence[dict[str, Any]]) -> dict[str, Any]:
    out = {}
    for rep in sorted({r["metrics"]["repeat"] for r in results}):
        rs = [r for r in results if r["metrics"]["repeat"] == rep]
        te = np.concatenate([r["te"] for r in rs])
        p = np.concatenate([r["p_cal"] for r in rs])
        out[str(rep)] = reliability(data.y[te], p)
    return out


# ---- the bar (PROTOCOL 6) -------------------------------------------------------------------


def fold_table(scores_csv: Path) -> dict[tuple[int, int], tuple[np.ndarray, np.ndarray]]:
    """(repeat, fold) -> (file positions, scores) from a scores.csv."""
    table: dict[tuple[int, int], tuple[list[int], list[float]]] = {}
    with scores_csv.open(encoding="utf-8") as handle:
        rows = csv.DictReader(line for line in handle if not line.startswith("#"))
        for row in rows:
            key = (int(row["repeat"]), int(row["fold"]))
            pos, sc = table.setdefault(key, ([], []))
            pos.append(int(row["file_pos"]))
            sc.append(float(row["score"]))
    return {k: (np.array(p), np.array(s)) for k, (p, s) in table.items()}


def paired_bootstrap(
    y: np.ndarray,
    model: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]],
    base: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]],
    n_boot: int = N_BOOTSTRAP,
) -> dict[str, Any]:
    """Delta = mean fold AP (model) - mean fold AP (baseline); founders resampled with
    replacement, same draw for both, no refitting; folds without a positive are skipped for both."""
    if set(model) != set(base):
        raise ValueError("model and baseline must cover the same (repeat, fold) pairs")
    keys = sorted(model)
    for k in keys:
        if not np.array_equal(np.sort(model[k][0]), np.sort(base[k][0])):
            raise ValueError(f"fold {k} holds different founders in model and baseline")
    n = len(y)
    point = float(
        np.mean([weighted_ap(y[model[k][0]], model[k][1]) for k in keys])
        - np.mean([weighted_ap(y[base[k][0]], base[k][1]) for k in keys])
    )
    rng = np.random.default_rng(child(5))
    weights = np.empty((n_boot, n))
    for b in range(n_boot):
        weights[b] = np.bincount(rng.integers(0, n, n), minlength=n)

    def ap_matrix(pos: np.ndarray, s: np.ndarray) -> np.ndarray:
        order = np.argsort(-s, kind="mergesort")
        p, ss = pos[order], s[order]
        ys = y[p].astype(float)
        ends = np.r_[np.flatnonzero(np.diff(ss)), len(ss) - 1]
        w = weights[:, p]
        tps = np.cumsum(w * ys, axis=1)[:, ends]
        fps = np.cumsum(w * (1 - ys), axis=1)[:, ends]
        total = tps[:, -1:]
        denom = tps + fps
        prec = np.divide(tps, denom, out=np.zeros_like(tps), where=denom > 0)
        rec = np.divide(tps, total, out=np.zeros_like(tps), where=total > 0)
        ap = np.sum(np.diff(np.c_[np.zeros(len(rec)), rec], axis=1) * prec, axis=1)
        return np.where(total[:, 0] > 0, ap, np.nan)

    am = np.column_stack([ap_matrix(*model[k]) for k in keys])
    ab = np.column_stack([ap_matrix(*base[k]) for k in keys])
    valid = ~np.isnan(am) & ~np.isnan(ab)
    deltas = np.array(
        [am[b, valid[b]].mean() - ab[b, valid[b]].mean() for b in range(n_boot)], dtype=float
    )
    low, high = np.percentile(deltas, [2.5, 97.5])
    return {
        "delta_ap": point,
        "ci95": [float(low), float(high)],
        "beats_baseline": bool(low > 0),
        "n_boot": n_boot,
        "n_folds": len(keys),
        "skipped_fold_draws": int((~valid).sum()),
    }


# ---- writing --------------------------------------------------------------------------------


def write_scores(path: Path, data: Data, results: Sequence[dict[str, Any]], label: str) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        handle.write(f"# {label}\n")
        w = csv.writer(handle)
        w.writerow(
            [
                "repeat",
                "fold",
                "file_pos",
                "founder_uuid",
                "y",
                "score",
                "p_cal",
                "flag",
                "threshold",
                "temperature",
                "selected",
            ]  # fmt: skip
        )
        for r in results:
            m = r["metrics"]
            for te, s, p, f in zip(r["te"], r["scores"], r["p_cal"], r["flags"], strict=True):
                w.writerow(
                    [
                        m["repeat"],
                        m["fold"],
                        int(te),
                        data.ids[te],
                        int(data.y[te]),
                        repr(float(s)),
                        repr(float(p)),
                        int(f),
                        repr(m["threshold"]),
                        repr(m["temperature"]),
                        r["selected"],
                    ]  # fmt: skip
                )


def write_folds(path: Path, results: Sequence[dict[str, Any]], label: str) -> None:
    keys = ["repeat", "fold", "n", "positives", *METRIC_KEYS, "selected"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        handle.write(f"# {label}\n")
        w = csv.DictWriter(handle, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for r in results:
            w.writerow({**r["metrics"], "selected": r["selected"]})


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, default=_json_default) + "\n", encoding="utf-8")


def _json_default(value: Any) -> Any:
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(type(value))
