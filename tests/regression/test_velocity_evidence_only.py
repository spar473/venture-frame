"""The Velocity all-winners evidence view is derived from the main project and invents nothing."""

import json
import runpy
import subprocess
import sys
from pathlib import Path

from mcda_studio.services.analysis_service import evaluate_project
from mcda_studio.storage.json_repository import JsonProjectRepository

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "examples/velocity_100k_winners/project.json"
VIEW = ROOT / "examples/velocity_100k_winners_evidence_only"


def _load():
    repository = JsonProjectRepository()
    return repository.load(SOURCE), repository.load(VIEW / "project.json")


def test_the_build_is_deterministic() -> None:
    subprocess.run([sys.executable, str(VIEW / "build.py"), "--check"], check=True)


def test_every_rating_is_the_source_rating_and_no_cell_is_added() -> None:
    source, view = _load()
    source_index, view_index = source.performance_index(), view.performance_index()
    assert view_index
    for cell, value in view_index.items():
        assert source_index[cell] == value
    leaves, alternatives = view.tree().leaves(), view.alternative_ids()
    assert set(view_index) == {(a, c) for a in alternatives for c in leaves}


def test_kept_criteria_are_those_rated_for_every_venture_and_all_six_ventures_stay() -> None:
    source, view = _load()
    index = source.performance_index()
    alternatives = source.alternative_ids()
    criteria = [
        leaf for leaf in source.tree().leaves() if all((alt, leaf) in index for alt in alternatives)
    ]
    assert view.tree().leaves() == criteria
    assert view.alternative_ids() == alternatives
    assert len(alternatives) == 6
    # The expected outcome on today's ratings, stated so a rating change is noticed.
    assert criteria == ["team_coverage", "problem_severity", "readiness", "buyer_clarity"]
    dropped = set(source.tree().leaves()) - set(criteria)
    assert dropped == {
        "founder_problem_fit",
        "defensibility",
        "market_opportunity",
        "customer_validation",
        "milestone_delivery",
        "partnerships",
    }
    assert view.tree().child_ids(None) == ["team", "problem_solution", "market"]
    assert len(view.performance_index()) == len(alternatives) * len(criteria)


def test_kept_swing_judgements_equal_the_source() -> None:
    source, view = _load()
    kept = set(view.tree().all_ids())
    assert [p.id for p in view.weight_profiles] == [p.id for p in source.weight_profiles]
    for theirs, ours in zip(source.weight_profiles, view.weight_profiles, strict=True):
        assert ours.judgements == {k: v for k, v in theirs.judgements.items() if k in kept}


def test_recorded_orders_follow_strict_swing_ratings_only() -> None:
    _, view = _load()
    tree = view.tree()
    for profile in view.weight_profiles:
        groups = profile.elicitation.groups if profile.elicitation else []
        for group in groups:
            ratings = [profile.judgements[c] for c in group.order]
            assert sorted(group.order) == sorted(tree.child_ids(group.parent_id))
            assert all(a > b for a, b in zip(ratings, ratings[1:], strict=False))
    assert view.smaa is None


def _rows(view, profile_id):
    configuration = view.analysis.model_copy(update={"weight_profile_id": profile_id})
    return {r.alternative_id: r for r in evaluate_project(view, configuration).ranking}


def test_the_leading_pair_and_the_three_at_zero_tie_exactly() -> None:
    _, view = _load()
    lead = ("ivf-decision-support-tool", "deployable-space-optics")
    floor = ("scentsation", "tango", "automated-breast-mri-reporting")
    for profile in view.weight_profiles:
        rows = _rows(view, profile.id)
        assert rows[lead[0]].value == rows[lead[1]].value
        assert rows[lead[0]].rank == rows[lead[1]].rank == 1
        assert rows["pollsport"].rank == 3
        assert {rows[a].value for a in floor} == {0.0}
        assert {rows[a].rank for a in floor} == {4}


def test_values_match_the_hand_arithmetic() -> None:
    _, view = _load()
    expected = {
        "technical": (0.3125, 0.1875),
        "commercial": (0.1746, 0.1429),
    }
    for profile_id, (lead, pollsport) in expected.items():
        rows = _rows(view, profile_id)
        assert abs(rows["ivf-decision-support-tool"].value - lead) < 1e-4
        assert abs(rows["pollsport"].value - pollsport) < 1e-4


def test_the_three_at_zero_sit_on_the_lowest_rung_of_every_kept_criterion() -> None:
    _, view = _load()
    index = view.performance_index()
    lowest = {n.id: n.scale.labels[0] for n in view.criteria if n.scale is not None}
    for alt in ("scentsation", "tango", "automated-breast-mri-reporting"):
        assert all(index[(alt, leaf)] == lowest[leaf] for leaf in view.tree().leaves())


def test_ranking_only_shares_follow_the_strictly_ordered_groups() -> None:
    _, view = _load()
    shares = runpy.run_path(str(VIEW / "build.py"))["ranking_only_shares"](view)
    leading = {
        "ivf-decision-support-tool": 1.0,
        "deployable-space-optics": 1.0,
        "pollsport": 0.0,
        "scentsation": 0.0,
        "tango": 0.0,
        "automated-breast-mri-reporting": 0.0,
    }
    assert shares == {"technical": leading, "commercial": leading}
    groups = {
        profile.id: [g.parent_id for g in profile.elicitation.groups] if profile.elicitation else []
        for profile in view.weight_profiles
    }
    # The top-level swings of the Commercial profile are tied, so its top level has no order.
    assert groups == {"technical": [None, "problem_solution"], "commercial": ["problem_solution"]}


def test_the_not_ranked_yet_list_is_empty_and_leaves_no_heading_or_note() -> None:
    source, view = _load()
    case = json.loads(
        (ROOT / "cases/5-velocity-100k-winners/evidence.json").read_text(encoding="utf-8")
    )
    module = runpy.run_path(str(VIEW / "build.py"))
    waiting = module["not_ranked"](source, case)
    six = [alt.name for alt in source.alternatives]
    kept = [alt.name for alt in view.alternatives]
    assert waiting == [name for name in six if name not in kept] == []
    notes = module["notes"](view, waiting)
    assert not any("Not ranked yet" in note for note in notes)
    assert "Not ranked yet" not in view.description
    assert all(len(note) <= 300 for note in notes)


def test_the_text_says_what_was_kept_and_what_it_costs() -> None:
    _, view = _load()
    assert view.title == "Velocity winners: all-winners evidence view"
    assert (
        "It ranks all six winners on the four criteria every winner has award-day evidence for; "
        "it is not a judgement of the teams." in view.description
    )
    assert "so all six winners appear" in view.description
    assert "traction and market size, founder expertise and differentiation" in view.description
    assert "award placement is not investment merit" in view.description.lower()
    assert "not a ranking of the six winners" not in view.description
