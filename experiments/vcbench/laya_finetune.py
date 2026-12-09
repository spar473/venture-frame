"""Rung 6 support: fold export for the Kaggle fine-tune and local scoring of returned checkpoints.

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

Nothing here uploads anything. ``export_folds`` writes a CSV to ``$MCDA_DATA`` that Kevin may put
in a private Kaggle dataset himself, if the VCBench terms allow it (his decision). The notebook
fine-tunes one checkpoint per outer fold of repeat 0. ``score_checkpoints`` scores each returned
checkpoint locally (network denied) on its own fold's calibration and test founders, and
``evaluate_returned`` applies the harness: threshold and temperature from the calibration part,
metrics on the test part, and the paired bootstrap against ``ref_tfidf_lr`` on the same folds.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedShuffleSplit

import evaluate as ev
import laya_rung

TRAIN_QUESTION = "q2"  # the fixed wording closest to the label (major acquisition or IPO)
CALIB_FRACTION = 0.10


def fold_plan(data: ev.Data) -> list[dict[str, object]]:
    """Repeat 0's outer folds (PROTOCOL 3), each training part split train / calib (stratified)."""
    plan = []
    for k, (tr, te) in enumerate(ev.outer_splits(data, 0)):
        split = StratifiedShuffleSplit(
            1, test_size=CALIB_FRACTION, random_state=ev.inner_seed(0, k)
        )
        fit, cal = next(split.split(np.zeros(len(tr)), data.y[tr]))
        plan.append({"fold": k, "train": tr[fit], "calib": tr[cal], "test": te})
    return plan


def export_folds(data: ev.Data, path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(f"# {ev.CAPTION}\n")
        w = csv.writer(handle)
        w.writerow(["founder_uuid", "fold", "part"])
        for f in fold_plan(data):
            for part in ("train", "calib", "test"):
                for i in f[part]:  # type: ignore[union-attr]
                    w.writerow([data.ids[i], f["fold"], part])


def score_checkpoints(data: ev.Data, ckpt_root: Path, out_csv: Path, device: str) -> None:
    """Score fold k's calib and test founders with the returned ``ckpt_root/fold_k``."""
    import laya

    q = {TRAIN_QUESTION: laya_rung.QUESTIONS[TRAIN_QUESTION]}
    with out_csv.open("w", encoding="utf-8", newline="") as handle:
        handle.write(f"# {ev.CAPTION}\n")
        w = csv.writer(handle)
        w.writerow(["founder_uuid", "fold", "part", "p_yes"])
        for f in fold_plan(data):
            agent = laya.load(str(ckpt_root / f"fold_{f['fold']}"), device=device, vegaml=False)
            for part in ("calib", "test"):
                idx = list(f[part])  # type: ignore[call-overload]
                for b in range(0, len(idx), 16):
                    chunk = idx[b : b + 16]
                    res = agent.predict_batch([str(data.text[i]) for i in chunk], q)
                    for i, r in zip(chunk, res, strict=True):
                        w.writerow(
                            [data.ids[i], f["fold"], part, r["answers"][TRAIN_QUESTION]["noul"]]
                        )


def evaluate_returned(data: ev.Data, scores_csv: Path, base_scores_csv: Path) -> dict[str, object]:
    pos = {fid: i for i, fid in enumerate(data.ids)}
    parts: dict[tuple[int, str], tuple[list[int], list[float]]] = {}
    with scores_csv.open(encoding="utf-8") as handle:
        for row in csv.DictReader(line for line in handle if not line.startswith("#")):
            idx, s = parts.setdefault((int(row["fold"]), row["part"]), ([], []))
            idx.append(pos[row["founder_uuid"]])
            s.append(float(row["p_yes"]))
    keys = ev.tiebreak_keys(list(data.ids))
    folds, model, results = sorted({k for k, _ in parts}), {}, []
    for k in folds:
        ci, cs = (np.array(v) for v in parts[(k, "calib")])
        ti, ts = (np.array(v) for v in parts[(k, "test")])
        t = ev.best_threshold(data.y[ci], cs)
        temp = ev.fit_temperature(ev.to_logit(cs, "proba"), data.y[ci])
        m = ev.fold_metrics(data.y[ti], ts, keys[ti], "proba", t, temp)
        results.append({"repeat": 0, "fold": k, **m})
        model[(0, k)] = (ti, ts)
    base: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]] = {}
    with base_scores_csv.open(encoding="utf-8") as handle:
        for row in csv.DictReader(line for line in handle if not line.startswith("#")):
            if int(row["repeat"]) == 0:
                b = base.setdefault((0, int(row["fold"])), ([], []))  # type: ignore[arg-type]
                b[0].append(pos[row["founder_uuid"]])  # type: ignore[union-attr]
                b[1].append(float(row["score"]))  # type: ignore[union-attr]
    base = {k: (np.array(i), np.array(s)) for k, (i, s) in base.items()}
    return {
        "label": ev.CAPTION,
        "folds": results,
        "ap_mean_repeat0": float(np.mean([r["ap"] for r in results])),
        "paired_bootstrap_vs_ref_tfidf_lr_repeat0": ev.paired_bootstrap(data.y, model, base),
        "note": "repeat 0 only; threshold and temperature from each fold's calibration part "
        "(not inner CV): a stated difference from PROTOCOL 4, to be approved before reading",
    }
