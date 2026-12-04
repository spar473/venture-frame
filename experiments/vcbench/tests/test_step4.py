"""Step 4 runner logic on invented data (never VCBench rows)."""

from pathlib import Path

import numpy as np
import pytest
from test_harness import invented

import evaluate as ev
import step4
from text import TfidfLR


@pytest.fixture()
def main_run(tmp_path: Path) -> tuple[ev.Data, dict, Path]:
    data = invented(300)
    spec = {"grid": [ev.Candidate("C=2", TfidfLR)]}
    results = ev.run_model(data, spec["grid"], repeats=range(5))
    (tmp_path / "m").mkdir()
    ev.write_scores(tmp_path / "m" / "scores.csv", data, results, "invented")
    return data, spec, tmp_path


def test_refit_reproduces_the_main_run_exactly(main_run) -> None:  # type: ignore[no-untyped-def]
    data, spec, out = main_run
    res = step4.refit_and_score(data, {}, spec, step4.main_fold_settings(out, "m"))
    assert step4.check_reproduces_main(out, "m", res) < 1e-12
    assert sorted(res["te"].tolist()) == list(range(len(data)))


def test_a_variant_moves_only_the_founders_it_changes(main_run) -> None:  # type: ignore[no-untyped-def]
    data, spec, out = main_run
    variant = data.subset(np.arange(len(data)))
    variant.text = data.text.copy()
    changed = np.arange(0, 300, 7)
    variant.text[changed] = "alpha beta alpha beta invented"
    res = step4.refit_and_score(data, {"v": variant}, spec, step4.main_fold_settings(out, "m"))
    moved = np.abs(res["scores"]["v"] - res["scores"]["original"]) > 1e-12
    assert set(res["te"][moved].tolist()) <= set(changed.tolist())


def test_time_framing_ignores_row_position(main_run) -> None:  # type: ignore[no-untyped-def]
    data, spec, out = main_run
    a = step4.time_framing("m", out)["rows"]
    assert [r["read_top_share"] for r in a] == list(step4.REVIEW_SHARES)
    assert all(0 <= r["successes_read"] <= 1 for r in a)
    assert a[-1]["successes_read"] >= a[0]["successes_read"]
