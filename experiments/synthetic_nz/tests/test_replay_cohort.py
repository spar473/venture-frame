# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Block 4b contracts: cohort identity, gate dating, no filled cell, determinism."""

import pytest
from experiments.synthetic_nz import common, replay_cohort
from experiments.synthetic_nz.build import rubric
from experiments.synthetic_nz.build_v21 import PANELS, V2_ROOT
from experiments.synthetic_nz.common import read_csv
from experiments.synthetic_nz.replay_cohort import (
    BOUNDS,
    NATIVE,
    REDUCED,
    CheckFailedError,
    check_cohort,
    check_dates,
    check_no_fill,
    cohort_project,
    cohorts,
    reduced_view,
    run,
    screen_cohort,
)

from mcda_studio.domain.measurements import Performance

GATE = "2022-06-30"


def ventures(ids=("a", "b")):
    return {
        v: dict(venture_id=v, name="Synthetic test " + v, first_tracked_date="2020-01-01")
        for v in ids
    }


def rows(ids, cohort="g20220630d0", gate=GATE):
    return [
        dict(cohort_id=cohort, gate_date=gate, venture_id=v, decider_id="d0", action="pass")
        for v in ids
    ]


def snippet(vid, spec, value, day, sid):
    return dict(
        venture_id=vid,
        criterion_id=spec["id"],
        reported_date=day,
        snippet_id=sid,
        text=f"The invented update records {spec['name']}: {value}.",
    )


def sparse_evidence():
    spec = rubric()[0]
    return [snippet(v, spec, spec["labels"][0], "2022-06-29", "s" + v) for v in ("a", "b")]


def test_cohort_project_passes_all_checks_on_a_valid_cohort():
    project, provenance = cohort_project(rows("ab"), ventures(), sparse_evidence())
    assert sorted(project.alternative_ids()) == ["a", "b"]
    assert len(project.performances) == len(provenance) == 2


def test_planted_cohort_mismatch_fails():
    project, _ = cohort_project(rows("ab"), ventures(), sparse_evidence())
    with pytest.raises(CheckFailedError):
        check_cohort(project, rows("abc"))
    with pytest.raises(CheckFailedError):
        check_cohort(project, rows("a"))
    with pytest.raises(CheckFailedError):
        check_cohort(project, rows("a") + rows("b", cohort="g20220630d1"))


def test_planted_late_rating_fails_the_gate_date_check():
    _, provenance = cohort_project(rows("ab"), ventures(), sparse_evidence())
    check_dates(provenance, GATE)
    planted = [*provenance, dict(provenance[0], reported_date="2022-07-01")]
    with pytest.raises(CheckFailedError):
        check_dates(planted, GATE)


def test_snippet_reported_after_the_gate_never_enters_a_rating():
    spec = rubric()[0]
    data = [*sparse_evidence(), snippet("a", spec, spec["labels"][-1], "2022-07-01", "late")]
    project, provenance = cohort_project(rows("ab"), ventures(), data)
    assert all(p["reported_date"] <= GATE for p in provenance)
    assert "late" not in {p["snippet_id"] for p in provenance}


def test_planted_filled_cell_fails_the_no_fill_check():
    project, provenance = cohort_project(rows("ab"), ventures(), sparse_evidence())
    spec = rubric()[1]
    value = 1.0 if spec["numeric"] else spec["labels"][0]
    filled = project.model_copy(
        update={
            "performances": [
                *project.performances,
                Performance(alternative_id="a", criterion_id=spec["id"], value=value),
            ]
        }
    )
    with pytest.raises(CheckFailedError):
        check_no_fill(filled, provenance)


def test_reduced_view_blocks_without_full_coverage_and_changes_nothing():
    spec = rubric()[0]
    data = [snippet("a", spec, spec["labels"][0], "2022-06-29", "sa")]
    project, _ = cohort_project(rows("ab"), ventures(), data)
    before = project.fingerprint()
    result = reduced_view(project)
    assert result["status"] == "blocked" and result["screen"] is None
    assert result["kept_criteria"] == []
    assert project.fingerprint() == before


def test_reduced_view_screens_the_fully_rated_criteria_only():
    ordinal = [s for s in rubric() if not s["numeric"]][:3]
    data = [
        snippet(v, s, s["labels"][-1 if v == "a" else 0], "2022-06-29", v + s["id"])
        for s in ordinal
        for v in ("a", "b")
    ]
    project, _ = cohort_project(rows("ab"), ventures(), data)
    result = reduced_view(project)
    assert sorted(result["kept_criteria"]) == sorted(s["id"] for s in ordinal)
    assert set(result["project"].tree().leaves()) == set(result["kept_criteria"])
    assert len(result["project"].performances) == len(project.performances)
    assert result["screen"]["status"] in {"available", "blocked"}
    if result["screen"]["status"] == "available":
        assert result["screen"]["leader"] == "a"


def test_unknown_bounds_refuse_numeric_unknowns_without_filling():
    project, _ = cohort_project(rows("ab"), ventures(), sparse_evidence())
    before = project.fingerprint()
    records = rows("ab")
    records[0]["action"] = "advance"
    output, _ = screen_cohort(project, records, [], GATE)
    assert output[BOUNDS]["status"] == "unavailable"
    assert "numeric" in output[BOUNDS]["reason"]
    assert output[NATIVE]["status"] == "blocked"
    assert output[REDUCED]["status"] == "blocked"
    assert project.fingerprint() == before


def test_every_panel_cohort_matches_decisions_dates_and_provenance():
    folder = V2_ROOT / PANELS[0]
    data = {n: read_csv(folder / f"{n}.csv") for n in ("ventures", "evidence", "decisions")}
    by_id = {v["venture_id"]: v for v in data["ventures"]}
    grouped = cohorts(data["decisions"])
    assert len(grouped) == 36
    assert sum(len(r) for r in grouped.values()) == len(data["decisions"])
    for cohort_rows in grouped.values():
        cohort_project(cohort_rows, by_id, data["evidence"])


def fresh(base, name):
    path = base / name
    path.mkdir(parents=True)
    return path


def test_two_runs_are_byte_identical(tmp_path, monkeypatch):
    # The runner refuses paths outside its authorized roots, so point both at the temporary
    # folder; the frozen v2.1 inputs it reads keep their real paths.
    monkeypatch.setattr(common, "OUTPUT_ROOT", tmp_path)
    monkeypatch.setattr(replay_cohort, "V21B_ROOT", tmp_path)
    a, b = fresh(tmp_path, "run-a"), fresh(tmp_path, "run-b")
    run(a, gates=("2025-06-30",))
    run(b, gates=("2025-06-30",))
    files = sorted(p.relative_to(a) for p in a.rglob("*") if p.is_file())
    assert files == sorted(p.relative_to(b) for p in b.rglob("*") if p.is_file())
    assert files
    for name in files:
        assert (a / name).read_bytes() == (b / name).read_bytes(), name
