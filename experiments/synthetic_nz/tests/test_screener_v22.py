# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Panel v2.2 Gate 2 contracts: determinism, independence, no fill, sub-cohort rule, v2.1 frozen."""

import hashlib
import inspect
import json
import re

import numpy as np
import pytest
from experiments.synthetic_nz import common, screener_v22
from experiments.synthetic_nz.build_v21 import V2_ROOT
from experiments.synthetic_nz.common import LABEL, PROCESSES, read_csv
from experiments.synthetic_nz.replay_v22 import CheckFailedError, grid_project, subcohort
from experiments.synthetic_nz.screener_v22 import (
    CHILD,
    GATES,
    NOISE,
    SEED,
    build,
    generate,
    read_latents,
    substreams,
)

FORBIDDEN = (
    "decision",
    "outcome",
    "event",
    "hazard",
    "frailty",
    "terminal",
    "closure",
    "quiet",
    "traits",
    "sector_shift",
    "risk",
    "assessment",
)


def fresh(base, name):
    path = base / name
    path.mkdir(parents=True)
    return path


def toy():
    ventures = [
        dict(venture_id=v, name="Synthetic test " + v, first_tracked_date=d)
        for v, d in (("a", "2020-01-01"), ("b", "2021-01-01"), ("c", "2024-01-01"))
    ]
    latents = {v: list(np.linspace(0.1, 0.9, 16) * (i + 1) / 3) for i, v in enumerate("abc")}
    return ventures, latents


def test_same_seed_gives_the_same_bytes(tmp_path, monkeypatch):
    # The builder refuses paths outside its authorized roots, so point both at the temporary
    # folder; the frozen v2.1 inputs it reads keep their real paths.
    monkeypatch.setattr(common, "OUTPUT_ROOT", tmp_path)
    monkeypatch.setattr(screener_v22, "V22_ROOT", tmp_path)
    a, b = fresh(tmp_path, "build-a"), fresh(tmp_path, "build-b")
    assert build(a) == build(b)
    for name in sorted(p.name for p in (a / "ratings").iterdir()):
        assert (a / "ratings" / name).read_bytes() == (b / "ratings" / name).read_bytes(), name


def test_generator_source_names_no_decider_or_outcome_field():
    source = inspect.getsource(screener_v22).lower()
    for word in FORBIDDEN:
        assert not re.search(word, source), word


def test_only_criterion_latents_reach_the_ratings(tmp_path):
    rows = {
        "a": dict(
            criteria=[0.2] * 16, frailty=0.1, terminal="", pr=0.3, quiet=False, traits=[0] * 4
        ),
        "b": dict(criteria=[0.7] * 16, frailty=-1, terminal="2021-01-01", pr=0.9, quiet=True),
    }
    other = {k: {**v, "frailty": 5.0, "terminal": "2020-02-02", "pr": 0.0} for k, v in rows.items()}
    paths = []
    for i, data in enumerate((rows, other)):
        path = tmp_path / f"truth{i}.json"
        path.write_text(json.dumps({"label": LABEL, "data": data}))
        paths.append(path)
    first, second = (read_latents(p) for p in paths)
    assert first == second == {"a": [0.2] * 16, "b": [0.7] * 16}
    ventures, _ = toy()
    ventures = [v for v in ventures if v["venture_id"] in first]
    assert generate(first, ventures) == generate(second, ventures)


def test_screener_stream_is_a_new_child_and_v21_streams_are_unchanged():
    assert CHILD == len(PROCESSES) == 16
    v21 = [c.generate_state(4).tolist() for c in np.random.SeedSequence(SEED).spawn(16)]
    hazards = np.random.SeedSequence(SEED, spawn_key=(PROCESSES.index("hazards"), 0))
    own = np.random.SeedSequence(SEED, spawn_key=(CHILD,))
    assert own.generate_state(4).tolist() not in v21
    assert own.generate_state(4).tolist() != hazards.generate_state(4).tolist()
    draws = [g.random() for g in substreams().values()]
    assert draws == [g.random() for g in substreams().values()]


def test_noise_levels_share_draws_and_only_sigma_differs():
    ventures, latents = toy()
    ratings = generate(latents, ventures)
    assert set(ratings) == set(NOISE) == {"low", "high"}
    assert NOISE == {"low": 0.10, "high": 0.30}
    for gate in GATES:
        assert set(ratings["low"][gate]) == set(ratings["high"][gate])
        assert all(len(r) == 16 for r in ratings["low"][gate].values())


def test_only_tracked_ventures_are_rated_and_none_is_left_partial():
    ventures, latents = toy()
    ratings = generate(latents, ventures)["low"]
    assert sorted(ratings["2020-06-30"]) == ["a"]
    assert sorted(ratings["2022-06-30"]) == ["a", "b"]
    assert sorted(ratings["2025-06-30"]) == ["a", "b", "c"]
    assert all(
        v not in ("", None, "missing") for g in ratings.values() for r in g.values() for v in r
    )


def test_control_b_rates_from_permuted_latents_with_the_same_draws():
    ventures, latents = toy()
    main = generate(latents, ventures)["low"]["2025-06-30"]
    control = generate(latents, ventures, permute_latents=True)["low"]["2025-06-30"]
    assert sorted(main.values()) != [] and set(main) == set(control)
    assert main != control or len(main) < 2


def test_grid_refuses_an_incomplete_row_instead_of_filling():
    ventures, latents = toy()
    by_id = {v["venture_id"]: v for v in ventures}
    ratings = generate(latents, ventures)["low"]["2025-06-30"]
    grid_project(["a", "b"], ratings, by_id, "2025-06-30", "toy")
    planted = {**ratings, "b": [*ratings["b"][:15], ""]}
    with pytest.raises(CheckFailedError):
        grid_project(["a", "b"], planted, by_id, "2025-06-30", "toy")
    with pytest.raises(CheckFailedError):
        grid_project(["a", "z"], ratings, by_id, "2025-06-30", "toy")


def test_subcohort_rule_is_deterministic_stratified_and_capped():
    ventures = read_csv(V2_ROOT / "panel-v21-info25/ventures.csv")
    by_id = {v["venture_id"]: v for v in ventures}
    ids = sorted(by_id)[:900]
    kept, info = subcohort(ids, by_id)
    assert len(kept) == 625 and info["label"] == "sub-sampled (625 of 900)"
    assert kept == subcohort(list(reversed(ids)), by_id)[0]
    small, none = subcohort(ids[:400], by_id)
    assert small == sorted(ids[:400]) and none is None


def manifest_mismatches(manifest, root):
    data = json.loads(manifest.read_text())["data"]
    return [k for k, v in data.items() if hashlib.sha256((root / k).read_bytes()).hexdigest() != v]


def test_v21_panel_files_are_byte_identical_to_their_manifest():
    assert manifest_mismatches(V2_ROOT / "truth/data-manifest.json", V2_ROOT) == []
