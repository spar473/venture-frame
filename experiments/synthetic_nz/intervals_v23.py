# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Panel v2.3 rating intervals for SMAA-2; see DESIGN_V2_3.md section 1.2.

Turns a complete point-rating grid into one stated distribution per cell, centred on the rating,
with half-width h = 1.645 x the declared screener sigma. It reads only the project it is given and
the declared sigma: never truth files, outcomes, decisions or the oracle module (a test enforces
this). The distributions are the analyst's stated uncertainty; they never fill a missing cell.
"""

import hashlib
import json
import math

from mcda_studio.domain.uncertainty import (
    CategoricalDistribution,
    CellUncertainty,
    UniformDistribution,
)

Z90 = 1.645
PROBABILITY_DECIMALS = 12
BOUND_DECIMALS = 6


def half_width(sigma):
    return Z90 * sigma


def ordinal_probabilities(rung, k, h):
    """P(rung j), j = 1..k: length of [c - h, c + h] inside bin j over 2h; ends clip to 1 and k."""
    if not 1 <= rung <= k or h <= 0:
        raise ValueError("Rung outside the scale or a non-positive half-width")
    centre = (rung - 0.5) / k
    lo, hi = centre - h, centre + h
    probs = []
    for j in range(1, k + 1):
        left = -math.inf if j == 1 else (j - 1) / k
        right = math.inf if j == k else j / k
        probs.append(max(0.0, min(hi, right) - max(lo, left)) / (2 * h))
    rounded = [round(p, PROBABILITY_DECIMALS) for p in probs]
    total = math.fsum(rounded)
    return [p / total for p in rounded]


def numeric_bounds(value, lower, upper, h):
    """Uniform on [v - h (hi - lo), v + h (hi - lo)] truncated to the domain."""
    span = h * (upper - lower)
    a = round(max(lower, value - span), BOUND_DECIMALS)
    b = round(min(upper, value + span), BOUND_DECIMALS)
    if not a < b:
        raise ValueError("Degenerate numeric interval")
    return a, b


def cell_distributions(project, sigma):
    """One CellUncertainty per performance of a complete grid (16 x n), in performance order."""
    h = half_width(sigma)
    criteria = {c.id: c for c in project.criteria}
    cells = []
    for p in project.performances:
        if p.value is None:
            raise ValueError(f"Missing rating for {p.alternative_id} on {p.criterion_id}")
        scale = criteria[p.criterion_id].scale
        if isinstance(p.value, str):
            labels = list(scale.labels)
            probs = ordinal_probabilities(labels.index(p.value) + 1, len(labels), h)
            kept = [(label, q) for label, q in zip(labels, probs, strict=True) if q > 0]
            dist = CategoricalDistribution(
                labels=[label for label, _ in kept], probabilities=[q for _, q in kept]
            )
        else:
            a, b = numeric_bounds(float(p.value), scale.lower, scale.upper, h)
            dist = UniformDistribution(lower=a, upper=b)
        cells.append(
            CellUncertainty(
                alternative_id=p.alternative_id, criterion_id=p.criterion_id, distribution=dist
            )
        )
    return cells


def with_intervals(project, sigma):
    """A copy of a configured SMAA-2 project whose cells carry the stated intervals."""
    if project.smaa is None:
        raise ValueError("Configure the SMAA-2 screen (weight uncertainty) first")
    model = project.smaa.model_copy(update={"cells": cell_distributions(project, sigma)})
    return project.model_copy(deep=True, update={"smaa": model})


def spec_digest(cells):
    text = json.dumps([c.model_dump(mode="json") for c in cells], sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
