# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Panel v2.3 Gate 2 contracts: interval rule, determinism, oracle separation, statistics."""

import ast
import inspect
import json

import numpy as np
import pytest
from experiments.synthetic_nz import intervals_v23, oracle_v23, replay_v23
from experiments.synthetic_nz.intervals_v23 import (
    cell_distributions,
    numeric_bounds,
    ordinal_probabilities,
    spec_digest,
    with_intervals,
)
from experiments.synthetic_nz.replay_demo import configure_screen, screen_project
from experiments.synthetic_nz.replay_v22 import grid_project
from experiments.synthetic_nz.replay_v23 import (
    dominance,
    multiplicities,
    random_permutations,
    shuffle_permutations,
    streams,
    weighted_spearman,
)
from experiments.synthetic_nz.screener_v22 import CHILD as V22_CHILD
from experiments.synthetic_nz.screener_v22 import NOISE
from scipy.stats import spearmanr


def toy_grid(n=6):
    from experiments.synthetic_nz.build import rubric

    rng = np.random.default_rng(5)
    ids = [f"v{i:06x}" for i in range(n)]
    ratings = {}
    for vid in ids:
        row = []
        for c in rubric():
            x = float(rng.random())
            if c["numeric"]:
                row.append(
                    f"{0.01 + x * 199.99:.4f}" if c["id"] == "market_size" else f"{x * 40:.4f}"
                )
            else:
                row.append(str(min(len(c["labels"]), int(x * len(c["labels"])) + 1)))
        ratings[vid] = row
    names = {vid: dict(name=f"Synthetic {vid}") for vid in ids}
    return ids, grid_project(ids, ratings, names, "2022-06-30", "toy")


def test_ordinal_probabilities_follow_the_stated_rule():
    p = ordinal_probabilities(3, 5, 0.1645)
    assert sum(p) == pytest.approx(1.0, abs=1e-12)
    assert p[2] == pytest.approx(0.2 / 0.329, abs=1e-9)
    assert p[1] == pytest.approx(0.0645 / 0.329, abs=1e-9) == pytest.approx(p[3], abs=1e-12)
    assert p[0] == p[4] == 0.0
    top = ordinal_probabilities(5, 5, 0.1645)  # centre 0.9: clip mass stays on rung 5
    assert top[4] == pytest.approx((0.1 + 0.1645) / 0.329, abs=1e-9)
    assert top[3] == pytest.approx((0.1645 - 0.1) / 0.329, abs=1e-9)
    wide = ordinal_probabilities(1, 4, 0.4935)
    assert all(q >= 0 for q in wide) and sum(wide) == pytest.approx(1.0, abs=1e-12)
    with pytest.raises(ValueError):
        ordinal_probabilities(6, 5, 0.1)


def test_numeric_intervals_are_truncated_to_the_domain():
    assert numeric_bounds(20.0, 0.0, 40.0, 0.1645) == (13.42, 26.58)
    assert numeric_bounds(40.0, 0.0, 40.0, 0.1645) == (33.42, 40.0)
    assert numeric_bounds(0.01, 0.01, 200.0, 0.1645)[0] == 0.01


def test_every_cell_gets_one_distribution_and_the_engine_runs_it():
    ids, project = toy_grid()
    cells = cell_distributions(project, NOISE["low"])
    assert len(cells) == 16 * len(ids) == len(project.performances)
    kinds = {c.criterion_id: c.distribution.kind for c in cells}
    assert kinds["market_size"] == kinds["market_growth"] == "uniform"
    assert {k for c, k in kinds.items() if c not in ("market_size", "market_growth")} == {
        "categorical"
    }
    configured = configure_screen(project)
    screened = screen_project(with_intervals(configured, NOISE["low"]))
    assert screened["status"] == "available"
    point = screen_project(configured)
    assert point["status"] == "available"


def test_interval_specification_is_deterministic():
    _, project = toy_grid()
    first = spec_digest(cell_distributions(project, 0.3))
    again = spec_digest(cell_distributions(project, 0.3))
    assert first == again
    assert first != spec_digest(cell_distributions(project, 0.1))


def test_interval_module_never_touches_truth_or_the_oracle():
    source = inspect.getsource(intervals_v23)
    tree = ast.parse(source)
    imported = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)] + [
        a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names
    ]
    assert all(m.startswith(("mcda_studio", "hashlib", "json", "math")) for m in imported)
    code = "\n".join(line for line in source.splitlines() if not line.lstrip().startswith("#"))
    body = code.split('"""', 2)[2]  # skip the module docstring
    for word in ("truth", "oracle", "outcome", "decision", "frailty", "traits", "V2_ROOT", "open("):
        assert word not in body, word


def test_oracle_module_carries_the_label():
    assert oracle_v23.ORACLE_LABEL == (
        "synthetic-only oracle, never a product feature, never evidence about NZ"
    )
    assert oracle_v23.ORACLE_LABEL.upper() in inspect.getsource(oracle_v23).upper()
    assert replay_v23.ORACLE_LABEL in replay_v23.STATEMENT


def test_oracle_follows_the_generator_formula(tmp_path):
    label = "x"
    (tmp_path / "coefficients.json").write_text(
        json.dumps(dict(label=label, data=dict(funding_coef=[0.8, 0.8, 0.8, 0.8])))
    )
    ventures = {
        "v1": dict(traits=[0.5, 0.5, 0.5, 0.5], sector_shift=0.0, frailty=0.0),
        "v2": dict(traits=[1.0, 0.5, 0.5, 0.0], sector_shift=0.12, frailty=-0.3),
        "v3": dict(traits=[0.9, 0.9, 0.9, 0.9], sector_shift=-0.12, frailty=0.2),
    }
    (tmp_path / "ventures.json").write_text(json.dumps(dict(label=label, data=ventures)))
    eta = oracle_v23.funding_propensity(tmp_path)
    assert eta == pytest.approx({"v1": 0.0, "v2": -0.18, "v3": 0.8 * 1.6 - 0.12 + 0.2})
    assert eta == oracle_v23.funding_propensity(tmp_path)
    rows = {
        "v1": dict(anchor_date="2018-01-01", status="event", event_date="2019-01-01"),
        "v2": dict(anchor_date="2021-01-01", status="event", event_date="2022-01-01"),
        "v3": dict(anchor_date="2021-01-01", status="censored", event_date=""),
        "v4": dict(anchor_date="2021-01-01", status="event", event_date="2023-01-01"),
    }
    cases, censored = oracle_v23.true_events(rows, ["v1", "v2", "v3", "v4"], "2022-07-01")
    assert cases == {"v3": 0, "v4": 1} and censored == 1  # v1 window ended, v2 settled


def test_weighted_spearman_matches_scipy_on_the_expanded_sample():
    rng = np.random.default_rng(3)
    x = rng.integers(0, 6, 40).astype(float)  # ties
    y = rng.normal(size=40)
    z = (rng.random(40) < 0.2).astype(float)
    w = multiplicities(rng, 40, b=25)
    assert np.all(w.sum(axis=1) == 40)
    got = weighted_spearman(x, y, w)
    got_binary = weighted_spearman(x, z, w)
    for row in range(25):
        rep = np.repeat(np.arange(40), w[row].astype(int))
        assert got[row] == pytest.approx(spearmanr(x[rep], y[rep])[0], abs=1e-12)
        expected = spearmanr(x[rep], z[rep])[0]
        if np.isnan(expected):
            assert np.isnan(got_binary[row])
        else:
            assert got_binary[row] == pytest.approx(expected, abs=1e-12)
    assert np.isnan(weighted_spearman(x, np.ones(40), np.ones((1, 40)))[0])


def test_v23_streams_are_new_and_deterministic():
    assert replay_v23.CHILD == V22_CHILD + 1
    a = shuffle_permutations({"c1": 7, "c0": 5})
    b = shuffle_permutations({"c0": 5, "c1": 7})
    assert all(
        np.array_equal(x, y)
        for c in a
        for s in NOISE
        for x, y in zip(a[c][s], b[c][s], strict=True)
    )
    assert len(a["c0"]["low"]) == replay_v23.NULL_SEEDS
    r = random_permutations({"c0": 5})
    assert sorted(r["c0"][0].tolist()) == list(range(5))
    first = streams()["bootstrap"].integers(0, 10**9, 4)
    assert np.array_equal(first, streams()["bootstrap"].integers(0, 10**9, 4))


def test_dominance_finds_scale_maxima_and_weak_pareto_leaders():
    maxima = np.array([5.0, 4.0, 40.0])
    values = np.array([[5, 4, 40.0], [3, 2, 10.0], [5, 1, 20.0]])
    d = dominance(values, maxima, ["a", "b", "c"])
    assert d == dict(scale_max=["a"], weak_pareto_dominant=["a"], case=True)
    values = np.array([[4, 4, 30.0], [3, 2, 10.0], [5, 1, 20.0]])
    d = dominance(values, maxima, ["a", "b", "c"])
    assert d["case"] is False
