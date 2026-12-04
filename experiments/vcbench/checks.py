"""Leakage and structure checks (Part A step 2.3). Step 4 checks are added here later.

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

Outputs are counts and rates only; no prose, school, role or other field text is written.
The near-duplicate vectoriser is fitted on the public file only; private rows are transformed with
it, never fitted on (PROTOCOL 1).
"""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from collections.abc import Sequence
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from features import parse_list

NEAR_DUP_COSINE = 0.95


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (centre - half, centre + half)


class UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, i: int) -> int:
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def near_duplicate_pairs(
    texts: Sequence[str], other: Sequence[str] | None = None, cutoff: float = NEAR_DUP_COSINE
) -> list[tuple[int, int, float]]:
    """Pairs with TF-IDF (unigram, default settings) cosine > cutoff. Within ``texts`` when
    ``other`` is None (i < j), else between ``texts`` and ``other``. Fitted on ``texts`` only."""
    vec = TfidfVectorizer()
    a = vec.fit_transform(texts)
    b = a if other is None else vec.transform(other)
    sims = (a @ b.T).tocoo()
    pairs = []
    for i, j, v in zip(sims.row, sims.col, sims.data, strict=True):
        if v > cutoff and (other is not None or i < j):
            pairs.append((int(i), int(j), float(v)))
    return pairs


def _job_key(row: dict[str, str]) -> tuple[Any, ...] | None:
    jobs = parse_list(row["jobs_json"]) or []
    if len(jobs) < 2:
        return None
    return tuple(
        (j.get("role"), j.get("company_size"), j.get("industry"), j.get("duration")) for j in jobs
    )


def _school_key(row: dict[str, str]) -> tuple[Any, ...] | None:
    edus = parse_list(row["educations_json"]) or []
    if len(edus) < 2:
        return None
    return tuple((e.get("degree"), e.get("field"), e.get("qs_ranking")) for e in edus)


def _group_stats(keys: Sequence[Any], y: np.ndarray) -> dict[str, Any]:
    groups: dict[Any, list[int]] = defaultdict(list)
    for i, k in enumerate(keys):
        if k is not None:
            groups[k].append(i)
    multi = [g for g in groups.values() if len(g) > 1]
    mixed = sum(1 for g in multi if 0 < y[g].sum() < len(g))
    return {
        "eligible_founders": sum(k is not None for k in keys),
        "groups_of_2_plus": len(multi),
        "founders_in_those_groups": sum(len(g) for g in multi),
        "largest_group": max((len(g) for g in multi), default=0),
        "groups_with_a_positive": sum(1 for g in multi if y[g].sum() > 0),
        "groups_with_mixed_labels": mixed,
    }


def exits_profile(rows: Sequence[dict[str, str]], y: np.ndarray) -> dict[str, Any]:
    states = []
    real = Counter()
    for r in rows:
        ipos, acqs = parse_list(r["ipos"]), parse_list(r["acquisitions"])
        if ipos is None and acqs is None:
            states.append("blank")
        elif not (ipos or acqs):
            states.append("empty list")
        else:
            states.append("1+ entries")
        real["ipo_entries"] += len(ipos or [])
        real["acquisition_entries"] += len(acqs or [])
        real["one_field_blank_only"] += (ipos is None) != (acqs is None)
    out: dict[str, Any] = {"entries": dict(real), "by_state": {}}
    arr = np.array(states)
    for s in ("blank", "empty list", "1+ entries"):
        m = arr == s
        k, n = int(y[m].sum()), int(m.sum())
        out["by_state"][s] = {"n": n, "positives": k, "rate": k / n if n else math.nan,
                              "wilson95": wilson(k, n)}  # fmt: skip
    return out


def industry_table(industry: np.ndarray, y: np.ndarray) -> list[dict[str, Any]]:
    table = []
    for name in sorted(set(industry), key=lambda v: (-int((industry == v).sum()), v)):
        m = industry == name
        k, n = int(y[m].sum()), int(m.sum())
        table.append({"industry": name, "n": n, "positives": k, "rate": k / n,
                      "wilson95": wilson(k, n)})  # fmt: skip
    return table


def leakage_report(
    public: Sequence[dict[str, str]], private: Sequence[dict[str, str]], y: np.ndarray
) -> dict[str, Any]:
    pub_text = [r["anonymised_prose"] for r in public]
    prv_text = [r["anonymised_prose"] for r in private]
    exact_pub = Counter(pub_text)
    exact_groups = [t for t, c in exact_pub.items() if c > 1]
    near_pub = near_duplicate_pairs(pub_text)
    near_cross = near_duplicate_pairs(pub_text, prv_text)
    uf = UnionFind(len(public))
    for i, j, _ in near_pub:
        uf.union(i, j)
    job_keys = [_job_key(r) for r in public]
    school_keys = [_school_key(r) for r in public]
    first: dict[Any, int] = {}
    for i, k in enumerate(job_keys):
        if k is not None:
            if k in first:
                uf.union(first[k], i)
            else:
                first[k] = i
    roots = np.array([uf.find(i) for i in range(len(public))])
    sizes = Counter(roots.tolist())
    near_label_pairs = Counter(
        "both positive" if y[i] and y[j] else "mixed" if y[i] != y[j] else "both negative"
        for i, j, _ in near_pub
    )
    return {
        "founder_uuid": {
            "unique_public": len({r["founder_uuid"] for r in public}),
            "unique_private": len({r["founder_uuid"] for r in private}),
            "overlap": len(
                {r["founder_uuid"] for r in public} & {r["founder_uuid"] for r in private}
            ),
            "maps_to_company": "no: ids are opaque and no company field exists",
        },
        "exact_duplicate_prose_public": {
            "distinct_texts_repeated": len(exact_groups),
            "founders_involved": sum(exact_pub[t] for t in exact_groups),
        },
        "exact_duplicate_prose_public_private": len(set(pub_text) & set(prv_text)),
        "near_duplicate_public": {
            "cutoff_cosine": NEAR_DUP_COSINE,
            "pairs": len(near_pub),
            "founders_involved": len({i for p in near_pub for i in p[:2]}),
            "pair_labels": dict(near_label_pairs),
        },
        "near_duplicate_public_private": {
            "pairs": len(near_cross),
            "public_founders_involved": len({p[0] for p in near_cross}),
        },
        "shared_job_sequence_2plus_jobs": _group_stats(job_keys, y),
        "shared_school_sequence_2plus_entries": _group_stats(school_keys, y),
        "candidate_groups": {
            "rule": "union of near-duplicate prose pairs and identical job sequences (2+ jobs)",
            "groups_of_2_plus": sum(1 for c in sizes.values() if c > 1),
            "founders_in_those_groups": sum(c for c in sizes.values() if c > 1),
            "largest": max(sizes.values()),
        },
        "exits": exits_profile(public, y),
        "industry": industry_table(
            np.array([r["industry"].strip() or "(blank)" for r in public]), y
        ),
        "_groups": roots,
    }


def to_json(report: dict[str, Any]) -> str:
    clean = {k: v for k, v in report.items() if not k.startswith("_")}
    return json.dumps(clean, indent=2, default=float)
