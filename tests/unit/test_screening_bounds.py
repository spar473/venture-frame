"""Independent enumeration of all completions, never midpoint imputation or reweighting."""

import itertools
from pathlib import Path

import pytest

from mcda_studio.domain.criteria import QualitativeValueFunction
from mcda_studio.domain.measurements import Performance
from mcda_studio.domain.preferences import AnalysisConfiguration, Scenario, WeightProfile
from mcda_studio.domain.scales import Scale, ScaleType
from mcda_studio.services import project_service as ps
from mcda_studio.services.screening_bounds_service import screening_bounds
from mcda_studio.services.screening_report_service import screening_report
from mcda_studio.services.screening_summary_service import screening_summary


def fixture():
    project = ps.new_project("Partial supplier assessment")
    for alt in ("a", "b"):
        project = ps.add_alternative(project, alt, alt_id=alt)
    for criterion in ("x", "y"):
        project = ps.add_criterion(
            project,
            criterion,
            crit_id=criterion,
            scale=Scale(type=ScaleType.ORDINAL, labels=["low", "mid", "high"]),
            value_function=QualitativeValueFunction(mapping={"low": 0, "mid": 0.25, "high": 1}),
        )
    project = ps.set_performance(project, "a", "x", "high")
    project = ps.set_performance(project, "b", "y", "mid")
    return project.model_copy(
        update={
            "weight_profiles": [
                WeightProfile(id="base", name="Base", judgements={"x": 3, "y": 2}),
                WeightProfile(id="zero", name="Zero x", judgements={"x": 0, "y": 1}),
            ]
        }
    )


@pytest.mark.parametrize("profile,wx,wy", [("base", 0.6, 0.4), ("zero", 0, 1)])
def test_bounds_equal_independent_exhaustive_completions_and_preserve_source(profile, wx, wy):
    project = fixture()
    before = project.model_dump_json()
    result = screening_bounds(project, AnalysisConfiguration(weight_profile_id=profile))
    assert result.status == "available" and result.weight_profile_id == profile
    # Independent oracle: enumerate all nine combinations using explicit arithmetic,
    # without the production evaluator, weight normaliser or endpoint helper.
    a = [wx + wy * unknown for unknown in (0, 0.25, 1)]
    b = [wx * unknown + wy * 0.25 for unknown in (0, 0.25, 1)]
    for row, values, coverage in zip(result.rows, (a, b), (wx, wy), strict=True):
        assert row.lower == pytest.approx(min(values))
        assert row.upper == pytest.approx(max(values))
        assert row.covered_weight == pytest.approx(coverage)
        assert row.rated_cells == 1 and row.total_cells == 2
        assert len(row.missing_criteria) == 1
    assert bool(result.rows[0].above) == all(av > bv + 1e-12 for av, bv in itertools.product(a, b))
    assert project.model_dump_json() == before
    summary = screening_summary(project, AnalysisConfiguration(weight_profile_id=profile))
    assert summary.status == "unavailable" and summary.rows == []
    assert summary.bounds == result


def test_scenario_override_and_automatic_profile_are_resolved():
    project = fixture().model_copy(
        update={
            "scenarios": [
                Scenario(
                    id="alt",
                    name="Different values",
                    weight_profile_id="zero",
                    value_function_overrides={
                        "y": QualitativeValueFunction(mapping={"low": 0, "mid": 0.8, "high": 1})
                    },
                )
            ]
        }
    )
    result = screening_bounds(project, AnalysisConfiguration(scenario_id="alt"))
    assert result.weight_profile_id == "zero" and result.scenario_id == "alt"
    assert result.rows[1].lower == result.rows[1].upper == 0.8
    assert result.rows[0].lower == 0 and result.rows[0].upper == 1


def test_numeric_unknown_is_refused_without_guessing_local_anchors():
    project = fixture()
    project = ps.add_criterion(
        project, "Cost", crit_id="cost", scale=Scale(type=ScaleType.RATIO, lower=0, upper=100)
    )
    # Set the missing function and new sibling swing through the normal edit service.
    from mcda_studio.domain.criteria import LinearValueFunction

    nodes = [
        n.model_copy(update={"value_function": LinearValueFunction()}) if n.id == "cost" else n
        for n in project.criteria
    ]
    profiles = [
        p.model_copy(update={"judgements": {**p.judgements, "cost": 1}})
        for p in project.weight_profiles
    ]
    project = project.model_copy(update={"criteria": nodes, "weight_profiles": profiles})
    result = screening_bounds(project, AnalysisConfiguration())
    assert result.status == "unavailable" and "numeric" in result.reason and not result.rows


def test_other_errors_never_receive_an_interval_and_complete_models_keep_old_payload():
    project = fixture()
    invalid = project.model_copy(update={"weight_profiles": []})
    assert screening_bounds(invalid, AnalysisConfiguration()).status == "unavailable"
    assert screening_summary(invalid).bounds is None
    complete = project.model_copy(
        update={
            "performances": [
                *project.performances,
                Performance(alternative_id="a", criterion_id="y", value="high"),
                Performance(alternative_id="b", criterion_id="x", value="low"),
            ]
        }
    )
    assert "bounds" not in screening_summary(complete).model_dump(mode="json")


def test_report_bounds_are_opt_in_and_text_is_escaped():
    project = fixture()
    project.alternatives[0].metadata = {"screening": {"thesis": "<script>unsafe</script>"}}
    old = screening_report(project)
    new = screening_report(project, include_incomplete_bounds=True)
    assert "Attainable score range" not in old
    assert "Attainable score range" in new and "0.6000 to 1.0000" in new
    assert "<script>unsafe</script>" not in new and "&lt;script&gt;unsafe&lt;/script&gt;" in new


def test_strict_relation_and_complete_row_do_not_require_imputing_other_rows():
    project = ps.set_performance(fixture(), "a", "y", "high")
    result = screening_bounds(project, AnalysisConfiguration())
    assert result.rows[0].lower == result.rows[0].upper == 1
    assert result.rows[0].above == ["b"]
    assert result.rows[0].covered_weight == 1 and not result.rows[0].missing_criteria


def test_unordered_categories_use_preference_extrema_not_first_and_last_labels():
    project = fixture()
    nodes = [
        n.model_copy(
            update={
                "scale": Scale(type=ScaleType.CATEGORICAL, labels=["low", "mid", "high"]),
                "value_function": QualitativeValueFunction(
                    mapping={"low": 1, "mid": 0, "high": 0.25}
                ),
            }
        )
        if n.id == "x"
        else n
        for n in project.criteria
    ]
    project = project.model_copy(update={"criteria": nodes})
    result = screening_bounds(project, AnalysisConfiguration())
    assert result.status == "available"
    assert result.rows[0].lower == pytest.approx(0.15)
    assert result.rows[0].upper == pytest.approx(0.55)
    assert result.rows[1].lower == pytest.approx(0.10)
    assert result.rows[1].upper == pytest.approx(0.70)


def test_listing_order_reads_highest_lower_bound_first_without_reordering_rows():
    project = fixture()
    result = screening_bounds(project, AnalysisConfiguration())
    assert [r.alternative_id for r in result.rows] == [a.id for a in project.alternatives]
    lows = {r.alternative_id: (r.lower, r.upper) for r in result.rows}
    keys = [(-lows[i][0], -lows[i][1]) for i in result.listing_order]
    assert keys == sorted(keys) and sorted(result.listing_order) == sorted(lows)


def test_velocity_lists_breast_mri_first_and_scentsation_last():
    from mcda_studio.storage.json_repository import JsonProjectRepository

    root = Path(__file__).parents[2] / "examples/velocity_100k_winners_analyst_2026"
    project = JsonProjectRepository().load(root / "project.json")
    order = screening_bounds(project, project.analysis).listing_order
    assert order[0] == "automated-breast-mri-reporting" and order[-1] == "scentsation"
