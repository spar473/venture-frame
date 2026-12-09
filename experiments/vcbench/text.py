"""Text models: TF-IDF (rung 2, reference baseline), embeddings and SetFit (rung 3).

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

Vectorisers and heads are fitted on the indices passed to ``fit`` (the training part of the
fold). The sentence encoder in ``embed`` is frozen and fitted on nothing, so encoding every public
row once and caching the vectors leaks nothing between folds. SetFit fine-tunes the encoder and
therefore runs entirely inside the fold. Inference is local; nothing leaves the machine.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any

import numpy as np
import scipy.sparse as sp
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from evaluate import Data
from models import StructEncoder

BGE_MODEL = "BAAI/bge-small-en-v1.5"


def tfidf(**overrides: Any) -> TfidfVectorizer:
    """PROTOCOL 6 / rung 2 vectoriser: word 1-2 grams, sublinear tf, other settings default."""
    return TfidfVectorizer(**{"ngram_range": (1, 2), "sublinear_tf": True, **overrides})


class TfidfLR:
    """The reference baseline when C = 2 (PROTOCOL 6)."""

    kind = "proba"

    def __init__(self, C: float = 2.0, keep: bool = False) -> None:
        self.C = C
        self.keep = keep  # keep the fitted model in the results (for the coefficient report)

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> TfidfLR:
        self.vec = tfidf()
        self.clf = LogisticRegression(C=self.C, max_iter=5000)
        self.clf.fit(self.vec.fit_transform(data.text[idx]), data.y[idx])
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        return self.clf.predict_proba(self.vec.transform(data.text[idx]))[:, 1]

    def coefficients(self) -> dict[str, float]:
        return dict(zip(self.vec.get_feature_names_out(), self.clf.coef_[0], strict=True))


class TfidfSVM:
    """Linear SVM; scores are raw margins (temperature scaling turns them into probabilities)."""

    kind = "margin"

    def __init__(self, C: float = 0.1) -> None:
        self.C = C

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> TfidfSVM:
        self.vec = tfidf()
        self.clf = LinearSVC(C=self.C, random_state=seed)
        self.clf.fit(self.vec.fit_transform(data.text[idx]), data.y[idx])
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        return self.clf.decision_function(self.vec.transform(data.text[idx]))


class TfidfSVMCalibrated:
    """Linear SVM with sigmoid calibration fitted by 3-fold CV inside the training data."""

    kind = "proba"

    def __init__(self, C: float = 0.1) -> None:
        self.C = C

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> TfidfSVMCalibrated:
        self.vec = tfidf()
        self.clf = CalibratedClassifierCV(
            LinearSVC(C=self.C, random_state=seed), method="sigmoid", cv=3
        )
        self.clf.fit(self.vec.fit_transform(data.text[idx]), data.y[idx])
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        return self.clf.predict_proba(self.vec.transform(data.text[idx]))[:, 1]


class Combined:
    """TF-IDF features stacked with the structured encoding, one logistic regression."""

    kind = "proba"

    def __init__(self, C: float = 2.0) -> None:
        self.C = C

    def _matrix(self, data: Data, idx: np.ndarray, fit: bool) -> sp.csr_matrix:
        text = self.vec.fit_transform(data.text[idx]) if fit else self.vec.transform(data.text[idx])
        return sp.hstack([text, self.enc.transform(data, idx)], format="csr")

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> Combined:
        self.vec = tfidf()
        self.enc = StructEncoder().fit(data, idx)
        self.clf = LogisticRegression(C=self.C, max_iter=5000)
        self.clf.fit(self._matrix(data, idx, fit=True), data.y[idx])
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        return self.clf.predict_proba(self._matrix(data, idx, fit=False))[:, 1]


# ---- embeddings (rung 3) --------------------------------------------------------------------


def device() -> str:
    import torch

    return "mps" if torch.backends.mps.is_available() else "cpu"


def model_snapshot(name: str = BGE_MODEL) -> dict[str, Any]:
    """Local snapshot path, revision and SHA-256 of every file (downloads once if absent)."""
    from huggingface_hub import snapshot_download

    path = Path(snapshot_download(name))
    files = {}
    for f in sorted(path.rglob("*")):
        if f.is_file():
            files[str(f.relative_to(path))] = hashlib.sha256(f.read_bytes()).hexdigest()
    return {"model": name, "path": str(path), "revision": path.name, "sha256": files}


def embed(texts: list[str], name: str = BGE_MODEL, batch_size: int = 64) -> np.ndarray:
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_snapshot(name)["path"], device=device())
    vectors = model.encode(
        texts, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=False
    )
    return np.asarray(vectors, dtype=np.float32)


class EmbLR:
    """Logistic regression on frozen, L2-normalised bge-small embeddings (data.emb)."""

    kind = "proba"

    def __init__(self, C: float = 1.0) -> None:
        self.C = C

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> EmbLR:
        assert data.emb is not None, "EmbLR needs data.emb"
        self.clf = LogisticRegression(C=self.C, max_iter=5000)
        self.clf.fit(data.emb[idx], data.y[idx])
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        assert data.emb is not None
        return self.clf.predict_proba(data.emb[idx])[:, 1]


def setfit_args(seed: int, batch_size: int, num_iterations: int) -> dict[str, Any]:
    """SetFit training arguments. The trainer's default ``output_dir`` ("checkpoints" under the
    working directory) once wrote a fine-tuned checkpoint inside the repository; it now points
    to a guarded folder under $MCDA_DATA and saving is switched off."""
    import load

    return {
        "output_dir": str(load.outside_repo(load.data_dir() / "cache" / "setfit-tmp")),
        "save_strategy": "no",
        "batch_size": batch_size,
        "num_epochs": 1,
        "num_iterations": num_iterations,
        "seed": seed,
        "report_to": "none",
        "show_progress_bar": False,
    }


class SetFitClf:
    """SetFit on bge-small: ``n_per_class`` positives and as many negatives drawn (seeded) from
    the training indices, contrastive fine-tuning, logistic-regression head. If the training part
    holds fewer than ``n_per_class`` of a class, all of that class is used (recorded)."""

    kind = "proba"

    def __init__(self, n_per_class: int, num_iterations: int = 20, batch_size: int = 16) -> None:
        self.n = n_per_class
        self.num_iterations = num_iterations
        self.batch_size = batch_size

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> SetFitClf:
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
        from datasets import Dataset
        from setfit import SetFitModel, Trainer, TrainingArguments

        rng = np.random.default_rng(seed)
        y = data.y[idx]
        pos, neg = idx[y == 1], idx[y == 0]
        take = [rng.choice(pos, min(self.n, len(pos)), replace=False),
                rng.choice(neg, min(self.n, len(neg)), replace=False)]  # fmt: skip
        chosen = np.concatenate(take)
        self.used_per_class = [len(t) for t in take]
        train = Dataset.from_dict(
            {"text": [str(t) for t in data.text[chosen]], "label": [int(v) for v in data.y[chosen]]}
        )
        self.model = SetFitModel.from_pretrained(
            model_snapshot()["path"], head_params={"max_iter": 5000}, device=device()
        )
        args = TrainingArguments(**setfit_args(seed, self.batch_size, self.num_iterations))
        Trainer(model=self.model, args=args, train_dataset=train).train()
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        proba = self.model.predict_proba([str(t) for t in data.text[idx]], batch_size=64)
        return np.asarray(proba.cpu() if hasattr(proba, "cpu") else proba)[:, 1]
