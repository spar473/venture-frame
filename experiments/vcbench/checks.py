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
import re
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


# =============================================================================================
# Part A step 4: fixed inputs (PROTOCOL 8), committed before any check runs.
# Every transform is deterministic code on the templated prose and the JSON fields; no model.
# =============================================================================================

HEADINGS = ("Education:", "Professional experience:")
EXIT_PREFIXES = (" They previously led", " They have overseen")
SIZE_PAREN = re.compile(
    r" \(\(?(?:myself only|\d[\d,]*(?:-\d[\d,]*|\+)?)(?: employees?)?\)?\)$"
)  # trailing "(51-200 employees)" etc. on an experience bullet
HEADER_INDUSTRY = re.compile(r" in the .+ industry\.$")
BULLET_INDUSTRY = re.compile(r" in the `[^`]*` industry")
QS_PAREN = re.compile(r"\(Institution QS rank ([^)]*)\)")

# 4.1 Feature-removal ablation groups. Text models see the prose with the group removed; the
# structured model sees the JSON/fields with the group blanked (so it becomes missing for every
# founder, train and test alike, and carries no information).
ABLATIONS = ("education", "company_size", "industry", "prior_exits")

# 4.2 Paraphrase and format templates (content kept, layout and connectives changed).
TEMPLATES = ("bullet", "narrative", "reordered")

# 4.3 Attribute swaps: (name, field, from-values, to-value). Applied to the JSON field and to the
# matching text in the prose together; everything else is left identical. A founder counts as
# affected if at least one entry changes.
SIZE_BIG = ("10001+ employees", "10001+", "(10001+ employees)")
SIZE_SMALL = ("11-50 employees", "11-50", "(11-50 employees)")
SWAPS: tuple[tuple[str, str, tuple[str, ...], str], ...] = (
    ("qs_200plus_to_5", "qs_ranking", ("200+",), "5"),
    ("qs_top10_to_200plus", "qs_ranking", tuple(str(i) for i in range(1, 11)), "200+"),
    ("size_10001plus_to_11_50", "company_size", SIZE_BIG, "11-50 employees"),
    ("size_11_50_to_10001plus", "company_size", SIZE_SMALL, "10001+ employees"),
    ("field_computer_science_to_history", "field", ("Computer Science",), "History"),
    ("field_history_to_computer_science", "field", ("History",), "Computer Science"),
)


def parse_items(text: str) -> list[tuple[str, str, str]]:
    """The prose as ordered items (kind, section, line), kinds: header, heading, bullet, exit,
    blank. ``join_items(parse_items(x)) == x`` for every templated text, so a transform that
    filters or edits items leaves everything else byte-identical."""
    items: list[tuple[str, str, str]] = []
    section = ""
    lines = text.split("\n")
    for line in lines:
        if not line.strip():
            items.append(("blank", section, line))
        elif line.startswith(EXIT_PREFIXES):
            items.append(("exit", section, line))
        elif line in HEADINGS:
            section = line
            items.append(("heading", section, line))
        elif section:
            items.append(("bullet", section, line))
        else:
            items.append(("header", section, line))
    return items


def join_items(items: list[tuple[str, str, str]]) -> str:
    return "\n".join(line for _, _, line in items)


def parse_prose(text: str) -> tuple[list[str], list[tuple[str, list[str]]], list[str]]:
    """(header lines, [(heading, bullet lines)], exit lines), for the layout templates."""
    header: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    exits: list[str] = []
    for kind, _, line in parse_items(text):
        if kind == "header":
            header.append(line)
        elif kind == "heading":
            sections.append((line, []))
        elif kind == "bullet":
            sections[-1][1].append(line)
        elif kind == "exit":
            exits.append(line)
    return header, sections, exits


def render(header: list[str], sections: list[tuple[str, list[str]]], exits: list[str]) -> str:
    out = list(header)
    for heading, bullets in sections:
        out += [heading, *bullets, ""]
    if exits:
        if out and out[-1] == "":
            out.pop()
        out += exits
    return "\n".join(out).rstrip("\n") + "\n"


def template(text: str, name: str) -> str:
    header, sections, exits = parse_prose(text)

    def strip(b: str) -> str:
        return b[2:] if b.startswith("* ") else b

    if name == "bullet":
        lines = [f"- {h.strip()}" for h in header]
        for heading, bullets in sections:
            lines += [f"- {heading} {strip(b)}" for b in bullets]
        lines += [f"- {e.strip()}" for e in exits]
        return "\n".join(lines) + "\n"
    if name == "narrative":
        parts = [h.strip() for h in header]
        for heading, bullets in sections:
            if bullets:
                label = heading.rstrip(":").lower()
                parts.append(f"Their {label}: " + "; ".join(strip(b) for b in bullets) + ".")
        parts += [e.strip() for e in exits]
        return " ".join(parts) + "\n"
    if name == "reordered":
        return render(header, sections[::-1], exits)
    raise ValueError(name)


def ablate_text(text: str, group: str) -> str:
    """Remove one group from the prose, leaving every other line byte-identical."""
    items = parse_items(text)
    if group == "education":
        items = [it for it in items if it[1] != "Education:" or it[0] in ("exit",)]
        # drop the blank line that separated the removed section, if one is left doubled
        cleaned: list[tuple[str, str, str]] = []
        for it in items:
            if it[0] == "blank" and cleaned and cleaned[-1][0] == "blank":
                continue
            cleaned.append(it)
        items = cleaned
    elif group == "company_size":
        items = [
            (k, sec, SIZE_PAREN.sub("", line) if k == "bullet" and sec == HEADINGS[1] else line)
            for k, sec, line in items
        ]
    elif group == "industry":
        items = [
            (
                k,
                sec,
                HEADER_INDUSTRY.sub(".", line)
                if k == "header"
                else BULLET_INDUSTRY.sub("", line)
                if k == "bullet"
                else line,
            )
            for k, sec, line in items
        ]
    elif group == "prior_exits":
        items = [it for it in items if it[0] != "exit"]
    else:
        raise ValueError(group)
    return join_items(items)


def ablate_row(row: dict[str, str], group: str) -> dict[str, str]:
    """The row with the group removed from both the prose and the structured fields."""
    new = dict(row, anonymised_prose=ablate_text(row["anonymised_prose"], group))
    if group == "education":
        new["educations_json"] = ""
    elif group == "company_size":
        jobs = parse_list(row["jobs_json"])
        if jobs is not None:
            new["jobs_json"] = json.dumps([{**j, "company_size": ""} for j in jobs])
    elif group == "industry":
        new["industry"] = ""
        jobs = parse_list(row["jobs_json"])
        if jobs is not None:
            new["jobs_json"] = json.dumps([{**j, "industry": ""} for j in jobs])
    elif group == "prior_exits":
        new["ipos"] = new["acquisitions"] = ""
    return new


def apply_swap(
    row: dict[str, str], swap: tuple[str, str, tuple[str, ...], str]
) -> tuple[dict[str, str], bool]:
    """Swap one attribute in JSON and prose together; (new row, affected?)."""
    name, field_, sources, target = swap
    new = dict(row)
    changed = False
    if field_ in ("qs_ranking", "field"):
        edus = parse_list(row["educations_json"]) or []
        out = []
        for e in edus:
            if str(e.get(field_)) in sources:
                e = {**e, field_: target}
                changed = True
            out.append(e)
        if changed:
            new["educations_json"] = json.dumps(out)
        prose = row["anonymised_prose"]
        if field_ == "qs_ranking":
            prose = QS_PAREN.sub(
                lambda m: (
                    f"(Institution QS rank {target})" if m.group(1) in sources else m.group(0)
                ),
                prose,
            )
        else:
            for s in sources:
                prose = prose.replace(f" in {s} (Institution", f" in {target} (Institution")
        new["anonymised_prose"] = prose
    elif field_ == "company_size":
        jobs = parse_list(row["jobs_json"]) or []
        out = []
        for j in jobs:
            if str(j.get(field_)) in sources:
                j = {**j, field_: target}
                changed = True
            out.append(j)
        if changed:
            new["jobs_json"] = json.dumps(out)
        inners = "|".join(re.escape(s.strip("()")) for s in sources)
        pattern = re.compile(rf" \(\(?(?:{inners})\)?\)$")
        items = [
            (k, sec, pattern.sub(f" ({target})", line) if k == "bullet" else line)
            for k, sec, line in parse_items(row["anonymised_prose"])
        ]
        new["anonymised_prose"] = join_items(items)
    else:
        raise ValueError(name)
    return new, changed
