"""Zero-shot NLI scoring for rung 4 (PROTOCOL 7.4).

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

The model (``MoritzLaurer/deberta-v3-large-zeroshot-v2.0``, a binary entailment / not_entailment
classifier) is used as its card documents for zero-shot classification: premise = the text,
hypothesis = a statement, score = the softmax probability of ``entailment``. Nothing is fitted, so
the scores for all public rows are computed once and cached; the harness then fits only the F0.5
threshold and the temperature inside each training fold. Inference is local.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable, Sequence
from pathlib import Path

import numpy as np

NLI_MODEL = "MoritzLaurer/deberta-v3-large-zeroshot-v2.0"
NLI_REVISION = "cf44676c28ba7312e5c5f8f8d2c22b3e0c9cdae2"
NLI_FILES = ["*.json", "*.model", "*.safetensors", "README.md"]  # PyTorch files only, no ONNX copy

# Copied verbatim from PROTOCOL.md section 7.4 (fixed before any result).
HYPOTHESES = {
    "H1": "This founder has a strong record of building successful companies.",
    "H2": "This person is likely to build a company that reaches a major acquisition or IPO.",
    "H3": "This person's background shows exceptional professional achievement.",
    "H4": (
        "This person has senior, directly relevant experience for starting a high-growth company."
    ),
}


def load_model(device: str) -> tuple[object, object, int]:
    from huggingface_hub import snapshot_download
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    path = snapshot_download(
        NLI_MODEL,
        revision=NLI_REVISION,
        allow_patterns=NLI_FILES,
        ignore_patterns=["onnx/*"],
        local_files_only=True,
    )
    tokenizer = AutoTokenizer.from_pretrained(path)
    model = AutoModelForSequenceClassification.from_pretrained(path).to(device).eval()
    label2id = {v.lower(): int(k) for k, v in model.config.id2label.items()}
    return tokenizer, model, label2id["entailment"]


def entailment_scores(
    premises: Sequence[str],
    hypotheses: Sequence[str],
    device: str,
    *,
    batch_size: int = 16,
    partial_path: Path | None = None,
    log: Callable[[str], None] = print,
) -> np.ndarray:
    """P(entailment) for every (premise, hypothesis) pair, shape (n_premises, n_hypotheses).

    Pairs are processed in order of premise length (to pad less) and written back by index, so
    the result does not depend on that order. With ``partial_path`` the work resumes after a stop.
    """
    import torch

    tokenizer, model, ent = load_model(device)
    n, h = len(premises), len(hypotheses)
    pairs = [
        (i, j) for i in np.argsort([len(p) for p in premises], kind="stable") for j in range(h)
    ]
    out = np.full((n, h), np.nan, dtype=np.float64)
    done = 0
    if partial_path is not None and partial_path.exists():
        saved = np.load(partial_path)
        if saved.shape == out.shape:
            out = saved
            done = int(np.sum(~np.isnan(out)))
            log(f"resuming: {done} of {n * h} pairs already scored")
    todo = [(i, j) for i, j in pairs if np.isnan(out[i, j])]
    t0 = time.perf_counter()
    for b in range(0, len(todo), batch_size):
        chunk = todo[b : b + batch_size]
        enc = tokenizer(
            [premises[i] for i, _ in chunk],
            [hypotheses[j] for _, j in chunk],
            truncation="only_first",
            max_length=512,
            padding=True,
            return_tensors="pt",
        ).to(device)
        with torch.no_grad():
            probs = torch.softmax(model(**enc).logits.float(), dim=-1)[:, ent].cpu().numpy()
        for (i, j), p in zip(chunk, probs, strict=True):
            out[i, j] = float(p)
        k = b // batch_size
        if partial_path is not None and (k % 50 == 49 or b + batch_size >= len(todo)):
            np.save(partial_path, out)
            rate = (b + len(chunk)) / (time.perf_counter() - t0)
            log(f"{done + b + len(chunk)} of {n * h} pairs, {rate:.1f} pairs/s")
    return out


def write_meta(path: Path, meta: dict[str, object]) -> None:
    path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
