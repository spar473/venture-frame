"""Structured features from the VCBench fields, documented one by one.

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

Every feature is a hand-written, per-founder transform: nothing is fitted here, so computing the
matrix once for all rows leaks nothing between folds. Fitted steps (imputation, scaling, one-hot
vocabulary of ``industry``) live in the model pipelines and are fitted inside each training fold.

**Missing is not zero.** A blank field gives ``NaN`` for every feature derived from it, plus a
0/1 "field present" flag, never a silent 0. Counts are 0 only when the field is present and the
list is genuinely empty. JSON lists are parsed with ``json.loads``, falling back to
``ast.literal_eval``; never by string truthiness (``"[]"`` is a non-empty string).
"""

from __future__ import annotations

import ast
import json
import math
import re
from collections.abc import Sequence
from typing import Any

import numpy as np

# ---- parsing --------------------------------------------------------------------------------


def parse_list(text: str) -> list[Any] | None:
    """``None`` for a blank field (missing); a list otherwise. Unparseable raises."""
    stripped = text.strip()
    if not stripped:
        return None
    try:
        value = json.loads(stripped)
    except json.JSONDecodeError:
        value = ast.literal_eval(stripped)
    if not isinstance(value, list):
        raise ValueError(f"expected a list, got {type(value).__name__}")
    return value


# ---- vocabularies (hand-written from the field values, not fitted) -------------------------

# Prices and valuations come as bands; ordinal 1..5, "Undisclosed" -> NaN.
BAND = {"<15M": 1, "15M - 50M": 2, "50M - 150M": 3, "150M - 500M": 4, ">500M": 5}

# Company size: strip brackets and the word "employees"; ordinal 0..8; blank/unknown -> NaN.
SIZE = {
    "myself only": 0, "1 employee": 0, "1": 0, "1-10": 1, "2-10": 1, "11-50": 2, "51-200": 3,
    "201-500": 4, "501-1000": 5, "1001-5000": 6, "5001-10000": 7, "10001+": 8,
}  # fmt: skip

# Job duration bands (years) -> band midpoints; ">9" -> 11; missing key -> not counted.
DURATION = {"<2": 1.0, "2-3": 2.5, "4-5": 4.5, "6-9": 7.5, ">9": 11.0}

# Degree families by regex on the free-text degree (case-insensitive). A degree can hit several.
DEGREE_PATTERNS = {
    "phd": r"\bph\.?\s?d\b|\bdphil\b|doctor of philosophy|\bdoctorate\b",
    "mba": r"\bmba\b|master of business",
    "md": r"\bm\.?d\b|\bmbbs\b|doctor of medicine|\bdds\b|\bdmd\b",
    "jd": r"\bj\.?d\b|\bllb\b|\bllm\b|juris",
    "master": (
        r"\bm\.?s\.?c?\b|\bmaster|\bm\.?a\b|\bmeng\b|\bmphil\b|\bmpa\b|\bmph\b|\bmpp\b"
        r"|\bms[a-z]{1,3}\b"
    ),
    "bachelor": r"\bb\.?[a-z]{0,4}\b|bachelor|\bbsc\b|\bbtech\b|\bbba\b|\bbcom\b",
    "postdoc_or_fellowship": r"postdoc|post-doc|fellowship|residency",
}  # fmt: skip
_DEGREE_RE = {name: re.compile(p, re.IGNORECASE) for name, p in DEGREE_PATTERNS.items()}

# Role families by regex on the free-text role (case-insensitive).
ROLE_PATTERNS = {
    "founder": r"founder",
    "ceo": r"\bceo\b|chief executive",
    "c_suite": r"\bc[a-z]o\b|\bchief\b",
    "president": r"\bpresident\b",
    "vp": r"\bvp\b|\bsvp\b|\bevp\b|vice president",
    "director": r"\bdirector\b|\bhead of\b",
    "board": r"\bboard\b|\bchairman\b|\bchair\b",
    "investor": r"\bpartner\b|\binvestor\b|venture|\bangel\b",
    "engineer": r"engineer|developer|scientist|\bresearch",
    "manager": r"\bmanager\b",
    "sales_marketing": r"\bsales\b|marketing|business development",
}  # fmt: skip
_ROLE_RE = {name: re.compile(p, re.IGNORECASE) for name, p in ROLE_PATTERNS.items()}


def size_ordinal(raw: Any) -> float:
    text = str(raw or "").strip().strip("()").replace(" employees", "").strip()
    return float(SIZE[text]) if text in SIZE else math.nan


def qs_value(raw: Any) -> float:
    """QS rank as a number; '200+' -> 201; blank/unknown -> NaN."""
    text = str(raw or "").strip()
    if text == "200+":
        return 201.0
    return float(text) if text.isdigit() else math.nan


# ---- the feature list -----------------------------------------------------------------------

NUMERIC_FEATURES: tuple[tuple[str, str], ...] = (
    # prior exits (``ipos`` and ``acquisitions``: blank for most founders = missing)
    ("exits_present", "1 if the ipos/acquisitions fields are present (non-blank), else 0"),
    ("n_ipos", "entries in ipos; NaN if the field is blank"),
    ("n_acquisitions", "entries in acquisitions; NaN if blank"),
    ("n_exits", "n_ipos + n_acquisitions; NaN if blank"),
    ("max_acq_price_band", "highest disclosed acquisition price band 1-5; NaN if none disclosed"),
    ("n_acq_undisclosed", "acquisitions with price 'Undisclosed'; NaN if blank"),
    ("max_ipo_valuation_band", "highest disclosed IPO valuation band 1-5; NaN if none"),
    ("max_ipo_raised_band", "highest disclosed IPO amount-raised band 1-5; NaN if none"),
    # education (``educations_json``: blank for about 11%)
    ("edu_present", "1 if educations_json is present, else 0"),
    ("n_educations", "number of education entries; NaN if blank"),
    *(
        (f"deg_{name}", f"1 if any degree matches the {name} pattern; NaN if education blank")
        for name in DEGREE_PATTERNS
    ),
    ("n_degree_blank", "education entries with an empty degree string; NaN if blank"),
    ("best_qs", "best (lowest) QS rank, '200+' = 201; NaN if no ranked entry"),
    ("any_qs_top10", "1 if any QS rank <= 10; NaN if no ranked entry"),
    ("any_qs_top50", "1 if any QS rank <= 50; NaN if no ranked entry"),
    ("n_qs_200plus", "entries ranked '200+'; NaN if education blank"),
    # jobs (``jobs_json``: present for nearly all; lists hold up to 24 jobs)
    ("jobs_present", "1 if jobs_json is present, else 0"),
    ("n_jobs", "number of job entries; NaN if blank"),
    *(
        (f"role_{name}", f"jobs whose role matches the {name} pattern; NaN if jobs blank")
        for name in ROLE_PATTERNS
    ),
    ("n_size_known", "jobs with a recognised company size; NaN if jobs blank"),
    ("n_bigco", "jobs at 5,001+ employee companies; NaN if jobs blank"),
    ("n_smallco", "jobs at companies of 50 or fewer (incl. 'myself only'); NaN if jobs blank"),
    ("max_size", "largest company-size ordinal 0-8; NaN if no size known"),
    ("mean_size", "mean company-size ordinal over jobs with a size; NaN if none"),
    ("years_total", "sum of duration-band midpoints over jobs with a duration; NaN if none"),
    ("years_max", "longest single job (band midpoint); NaN if none"),
    ("n_duration_missing", "jobs without a duration; NaN if jobs blank"),
    ("n_job_industries", "distinct non-blank job industries; NaN if jobs blank"),
    ("n_jobs_same_industry", "jobs whose industry equals the founder's industry; NaN if blank"),
)
FEATURE_NAMES = tuple(name for name, _ in NUMERIC_FEATURES)
CATEGORICAL = ("industry",)  # one-hot inside the model pipeline; blank -> "(blank)"


def _nan_if(missing: bool, value: float) -> float:
    return math.nan if missing else float(value)


def founder_features(row: dict[str, str]) -> dict[str, float]:
    f: dict[str, float] = {}
    ipos, acqs = parse_list(row["ipos"]), parse_list(row["acquisitions"])
    exits_missing = ipos is None and acqs is None
    ipos_l, acqs_l = ipos or [], acqs or []
    f["exits_present"] = 0.0 if exits_missing else 1.0
    f["n_ipos"] = _nan_if(ipos is None, len(ipos_l))
    f["n_acquisitions"] = _nan_if(acqs is None, len(acqs_l))
    f["n_exits"] = _nan_if(exits_missing, len(ipos_l) + len(acqs_l))
    prices = [BAND[a.get("price_usd")] for a in acqs_l if a.get("price_usd") in BAND]
    f["max_acq_price_band"] = float(max(prices)) if prices else math.nan
    f["n_acq_undisclosed"] = _nan_if(
        acqs is None, sum(a.get("price_usd") == "Undisclosed" for a in acqs_l)
    )
    vals = [BAND[i.get("valuation_usd")] for i in ipos_l if i.get("valuation_usd") in BAND]
    raised = [
        BAND[i.get("amount_raised_usd")] for i in ipos_l if i.get("amount_raised_usd") in BAND
    ]
    f["max_ipo_valuation_band"] = float(max(vals)) if vals else math.nan
    f["max_ipo_raised_band"] = float(max(raised)) if raised else math.nan

    edus = parse_list(row["educations_json"])
    edu_missing = edus is None
    edus_l = edus or []
    f["edu_present"] = 0.0 if edu_missing else 1.0
    f["n_educations"] = _nan_if(edu_missing, len(edus_l))
    degrees = [str(e.get("degree") or "") for e in edus_l]
    for name, rx in _DEGREE_RE.items():
        f[f"deg_{name}"] = _nan_if(edu_missing, any(rx.search(d) for d in degrees))
    f["n_degree_blank"] = _nan_if(edu_missing, sum(not d.strip() for d in degrees))
    ranks = [q for q in (qs_value(e.get("qs_ranking")) for e in edus_l) if not math.isnan(q)]
    f["best_qs"] = min(ranks) if ranks else math.nan
    f["any_qs_top10"] = float(min(ranks) <= 10) if ranks else math.nan
    f["any_qs_top50"] = float(min(ranks) <= 50) if ranks else math.nan
    f["n_qs_200plus"] = _nan_if(
        edu_missing, sum(str(e.get("qs_ranking")) == "200+" for e in edus_l)
    )

    jobs = parse_list(row["jobs_json"])
    jobs_missing = jobs is None
    jobs_l = jobs or []
    f["jobs_present"] = 0.0 if jobs_missing else 1.0
    f["n_jobs"] = _nan_if(jobs_missing, len(jobs_l))
    roles = [str(j.get("role") or "") for j in jobs_l]
    for name, rx in _ROLE_RE.items():
        f[f"role_{name}"] = _nan_if(jobs_missing, sum(bool(rx.search(r)) for r in roles))
    sizes = [s for s in (size_ordinal(j.get("company_size")) for j in jobs_l) if not math.isnan(s)]
    f["n_size_known"] = _nan_if(jobs_missing, len(sizes))
    f["n_bigco"] = _nan_if(jobs_missing, sum(s >= 7 for s in sizes))
    f["n_smallco"] = _nan_if(jobs_missing, sum(s <= 2 for s in sizes))
    f["max_size"] = max(sizes) if sizes else math.nan
    f["mean_size"] = float(np.mean(sizes)) if sizes else math.nan
    durs = [DURATION[j["duration"]] for j in jobs_l if j.get("duration") in DURATION]
    f["years_total"] = float(sum(durs)) if durs else math.nan
    f["years_max"] = max(durs) if durs else math.nan
    f["n_duration_missing"] = _nan_if(
        jobs_missing, sum(j.get("duration") not in DURATION for j in jobs_l)
    )
    industries = {str(j.get("industry") or "").strip() for j in jobs_l} - {""}
    f["n_job_industries"] = _nan_if(jobs_missing, len(industries))
    own = row["industry"].strip()
    f["n_jobs_same_industry"] = _nan_if(
        jobs_missing, sum(bool(own) and str(j.get("industry") or "").strip() == own for j in jobs_l)
    )
    assert tuple(f) == FEATURE_NAMES, "feature order drifted from NUMERIC_FEATURES"
    return f


def feature_matrix(rows: Sequence[dict[str, str]]) -> np.ndarray:
    """Numeric features, shape (n, len(FEATURE_NAMES)), NaN where missing."""
    return np.array([list(founder_features(r).values()) for r in rows], dtype=float)


def industries(rows: Sequence[dict[str, str]]) -> np.ndarray:
    return np.array([r["industry"].strip() or "(blank)" for r in rows], dtype=object)
