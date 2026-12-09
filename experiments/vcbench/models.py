"""Reference rows and structured-feature models (PROTOCOL 5 reference rows, rung 1).

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

Every fitted step (imputer, scaler, one-hot and ordinal vocabularies, model) is fitted on the
indices passed to ``fit``, which the harness restricts to the training part of the fold.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import scipy.sparse as sp
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from evaluate import Data


class Majority:
    """Every founder gets the training prevalence; never flags (AP = fold prevalence)."""

    kind = "never"

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> Majority:
        self.rate = float(data.y[idx].mean())
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        return np.full(len(idx), self.rate)


class PriorIndustry:
    """Training-fold success rate of the founder's industry, m-estimate shrunk toward the overall
    training rate (m = 20); an industry unseen in training gets the overall rate."""

    kind = "proba"

    def __init__(self, m: float = 20.0) -> None:
        self.m = m

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> PriorIndustry:
        y, ind = data.y[idx], data.industry[idx]
        self.overall = float(y.mean())
        self.rates: dict[str, float] = {}
        for name in np.unique(ind):
            mask = ind == name
            self.rates[str(name)] = float(
                (y[mask].sum() + self.m * self.overall) / (mask.sum() + self.m)
            )
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        return np.array([self.rates.get(str(i), self.overall) for i in data.industry[idx]])


class StructEncoder:
    """Numeric features: median imputation with missing-indicator columns, then standard scaling;
    industry: one-hot (unknown -> all zeros). Fitted on training indices only."""

    def fit(self, data: Data, idx: np.ndarray) -> StructEncoder:
        self.imputer = SimpleImputer(
            strategy="median", add_indicator=True, keep_empty_features=True
        )
        self.scaler = StandardScaler()
        self.onehot = OneHotEncoder(handle_unknown="ignore")
        self.scaler.fit(self.imputer.fit_transform(data.X[idx]))
        self.onehot.fit(data.industry[idx].reshape(-1, 1))
        return self

    def transform(self, data: Data, idx: np.ndarray) -> sp.csr_matrix:
        num = self.scaler.transform(self.imputer.transform(data.X[idx]))
        cat = self.onehot.transform(data.industry[idx].reshape(-1, 1))
        return sp.hstack([sp.csr_matrix(num), cat], format="csr")


class StructLR:
    kind = "proba"

    def __init__(self, C: float = 1.0) -> None:
        self.C = C

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> StructLR:
        self.enc = StructEncoder().fit(data, idx)
        self.clf = LogisticRegression(C=self.C, max_iter=5000)
        self.clf.fit(self.enc.transform(data, idx), data.y[idx])
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        return self.clf.predict_proba(self.enc.transform(data, idx))[:, 1]


class StructGB:
    """Histogram gradient boosting on the raw numeric features (NaN handled natively) plus
    industry as a native categorical (ordinal codes fitted in the fold; unseen -> missing)."""

    kind = "proba"

    def __init__(self, **params: Any) -> None:
        self.params = params

    def _matrix(self, data: Data, idx: np.ndarray) -> np.ndarray:
        codes = self.ordinal.transform(data.industry[idx].reshape(-1, 1))
        return np.hstack([data.X[idx][:, self.keep_cols], codes])

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> StructGB:
        self.ordinal = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=np.nan)
        self.ordinal.fit(data.industry[idx].reshape(-1, 1))
        # A column with no observed value in the training rows carries nothing and breaks the
        # histogram binning; it is dropped for this fit only (decided on training rows).
        self.keep_cols = ~np.isnan(data.X[idx]).all(axis=0)
        mask = np.r_[np.zeros(int(self.keep_cols.sum()), bool), True]
        self.clf = HistGradientBoostingClassifier(
            categorical_features=mask, early_stopping=False, random_state=seed, **self.params
        )
        self.clf.fit(self._matrix(data, idx), data.y[idx])
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        return self.clf.predict_proba(self._matrix(data, idx))[:, 1]


class Precomputed:
    """Scores computed once by a model that is fitted on nothing (zero-shot), read from
    ``data.extra[key]`` (shape n x k). ``column`` picks one column; ``None`` averages them.
    ``fit`` does nothing: only the threshold and temperature are fitted, inside the fold."""

    kind = "proba"

    def __init__(self, key: str, column: int | None = None) -> None:
        self.key, self.column = key, column

    def fit(self, data: Data, idx: np.ndarray, seed: int) -> Precomputed:
        return self

    def score(self, data: Data, idx: np.ndarray) -> np.ndarray:
        table = np.asarray(data.extra[self.key])[idx]
        return table.mean(axis=1) if self.column is None else table[:, self.column]
