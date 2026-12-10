# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""Fixed replay contracts: time boundary, genuine engine dispatch and censoring semantics."""

import pytest
from experiments.synthetic_nz.build import rubric
from experiments.synthetic_nz.replay_demo import (
    configure_screen,
    future_exclusion,
    outcome_summary,
    public_project,
    screen_project,
    set_agreement,
    spearman_interval,
)


def ventures():
    return [
        dict(venture_id=v, name="Synthetic test " + v, first_tracked_date="2020-01-01")
        for v in ("a", "b")
    ]


def snippet(vid, spec, value, day, sid):
    return dict(
        venture_id=vid,
        criterion_id=spec["id"],
        reported_date=day,
        snippet_id=sid,
        text=f"The invented update records {spec['name']}: {value}.",
    )


def test_strict_cutoff_cannot_read_a_future_rating():
    spec = rubric()[0]
    data = [
        snippet("a", spec, spec["labels"][0], "2022-06-29", "old"),
        snippet("a", spec, spec["labels"][-1], "2022-07-01", "future"),
    ]
    project, provenance = public_project(ventures(), data, "2022-07-01")
    assert len(project.performances) == 1
    assert project.performances[0].value == spec["labels"][0]
    assert [r["snippet_id"] for r in provenance] == ["old"]
    data[1]["text"] = "Arbitrary future text cannot change the project"
    again, _ = public_project(ventures(), data, "2022-07-01")
    assert again.fingerprint() == project.fingerprint()


def test_sparse_public_project_uses_real_engine_refusal_without_imputation():
    spec = rubric()[0]
    data = [snippet(v, spec, spec["labels"][0], "2022-06-29", v) for v in ("a", "b")]
    project, _ = public_project(ventures(), data, "2022-07-01")
    trial = configure_screen(project)
    before = trial.fingerprint()
    result = screen_project(trial)
    assert result["status"] == "blocked" and result["exception"] == "ValidationFailed"
    assert result["error_codes"] == {"MISSING_MEASUREMENT": 30}
    assert result["rank1"] is None and result["expected_rank"] is None
    assert len(trial.performances) == 2 and before == trial.fingerprint()


def test_complete_dominance_case_dispatches_smaa_not_a_proxy():
    data = []
    for spec in rubric():
        for vid in ("a", "b"):
            value = (
                ("199" if vid == "a" else "1")
                if spec["id"] == "market_size"
                else ("39" if vid == "a" else "1")
                if spec["numeric"]
                else spec["labels"][-1 if vid == "a" else 0]
            )
            data.append(snippet(vid, spec, value, "2022-06-29", vid + spec["id"]))
    project, _ = public_project(ventures(), data, "2022-07-01")
    result = screen_project(configure_screen(project))
    assert result["status"] == "available" and result["leader"] == "a"
    assert result["result"]["method"] == "smaa2" and result["result"]["samples"] == 10000
    assert result["rank1"] == {"a": 1.0, "b": 0.0}


def test_perfect_conditional_agreement_and_rank_intervals():
    metrics = set_agreement(["a", "b", "c", "d"], {"a", "b"}, {"a", "b"})
    assert all(r["estimate"] == 1 and r["interval_95"] == [1, 1] for r in metrics.values())
    result = spearman_interval([1, 1, 0, 0], [2, 2, 0, 0])
    assert result["estimate"] == pytest.approx(1)
    assert result["interval_95"] == pytest.approx([1, 1])
    assert result == spearman_interval([1, 1, 0, 0], [2, 2, 0, 0])
    assert spearman_interval([1, 1], [0, 1])["estimate"] is None


def test_original_windows_and_unknown_cases_are_never_relabelled_negative():
    expired = dict(anchor_date="2020-01-01", status="unknown", event_date="")
    assert future_exclusion(expired, "2025-07-01") == "window_ended_before_cutoff"
    earlier = dict(anchor_date="2022-01-01", status="event", event_date="2022-06-01")
    assert future_exclusion(earlier, "2022-07-01") == "public_endpoint_settled_before_cutoff"
    future = dict(anchor_date="2022-01-01", status="unknown", event_date="")
    assert future_exclusion(future, "2022-07-01") is None
    result = outcome_summary([future, dict(status="event")])
    assert result["n"] == 2 and result["resolved"] == 1
    assert result["event_share_among_resolved"]["estimate"] == 1
    assert result["possible_event_share_bounds"] == [0.5, 1]
