"""Rung 5: Laya as shipped (PROTOCOL 7.5 and the addendum to deviation 4).

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

``convaiinnovations/laya-typed-decisions`` is loaded from its local snapshot with
``laya.load(path, vegaml=False)``. The state is the prose as one string and the questions are the
four fixed wordings of PROTOCOL 7.4 as ``noul`` (yes/no) questions. Nothing is fitted, so all
public rows are scored once and cached; the harness then fits only the threshold and temperature.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from pathlib import Path

import numpy as np

from nli import HYPOTHESES

LAYA_MODEL = "convaiinnovations/laya-typed-decisions"
LAYA_REVISION = "4d97aac55f30519d9a992818523e81cd33eedc94"
LAYA_FILES = ["rl_agent_config.json", "model.safetensors", "tokenizer/*", "encoder/*", "*.json",
              "README.md"]  # fmt: skip
PREFIX = "Is this statement true of the founder described? "  # fixed in the addendum
QUESTIONS = {
    f"q{j + 1}": {"type": "noul", "instructions": PREFIX + h}
    for j, h in enumerate(HYPOTHESES.values())
}


def snapshot_path() -> str:
    from huggingface_hub import snapshot_download

    return snapshot_download(LAYA_MODEL, revision=LAYA_REVISION, allow_patterns=LAYA_FILES,
                             local_files_only=True)  # fmt: skip


def load_agent(device: str):  # type: ignore[no-untyped-def]
    import laya

    return laya.load(snapshot_path(), device=device, vegaml=False)


def score_states(
    states: Sequence[str],
    device: str,
    *,
    batch_size: int = 16,
    partial_path: Path | None = None,
    log: Callable[[str], None] = print,
) -> tuple[np.ndarray, dict[str, object]]:
    """P(yes) per (state, question), shape (n, 4), plus counts of what the package reported.

    States are processed in length order and written back by index. With ``partial_path`` the
    work resumes after a stop (NaN marks rows not yet scored).
    """
    agent = load_agent(device)
    ids = list(QUESTIONS)
    n = len(states)
    out = np.full((n, len(ids)), np.nan)
    if partial_path is not None and partial_path.exists():
        saved = np.load(partial_path)
        if saved.shape == out.shape:
            out = saved
            log(f"resuming: {int((~np.isnan(out[:, 0])).sum())} of {n} founders already scored")
    order = [i for i in np.argsort([len(s) for s in states], kind="stable") if np.isnan(out[i, 0])]
    fields: set[str] = set()
    truncated = 0
    t0 = time.perf_counter()
    for b in range(0, len(order), batch_size):
        chunk = order[b : b + batch_size]
        results = agent.predict_batch([states[i] for i in chunk], QUESTIONS)
        for i, res in zip(chunk, results, strict=True):
            for j, qid in enumerate(ids):
                ans = res["answers"][qid]
                out[i, j] = float(ans["noul"])
                fields.update(ans)
            truncated += bool(res.get("usage", {}).get("truncated"))
        k = b // batch_size
        if partial_path is not None and (k % 25 == 24 or b + batch_size >= len(order)):
            np.save(partial_path, out)
            rate = (b + len(chunk)) / (time.perf_counter() - t0)
            log(f"{n - len(order) + b + len(chunk)} of {n} founders, {rate:.2f} founders/s")
    report = {
        "answer_fields_returned": sorted(fields),
        "prediction_set": "not produced by this checkpoint"
        if "prediction_set" not in fields
        else "present",
        "abstain": "not produced by this checkpoint" if "abstain" not in fields else "present",
        "route": "not produced by this checkpoint" if "route" not in fields else "present",
        "founders_truncated_this_session": truncated,
    }
    return out, report
