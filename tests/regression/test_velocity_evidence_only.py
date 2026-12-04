"""The Velocity evidence-only view is derived from the main Velocity project and invents nothing."""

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


def test_kept_ventures_and_criteria_follow_the_complete_case_rule() -> None:
    source, view = _load()
    index = source.performance_index()
    alternatives = source.alternative_ids()
    rated = {
        leaf: sum((alt, leaf) in index for alt in alternatives) for leaf in source.tree().leaves()
    }
    criteria = [leaf for leaf, count in rated.items() if 2 * count > len(alternatives)]
    ventures = [a for a in alternatives if all((a, c) in index for c in criteria)]
    assert view.tree().leaves() == criteria
    assert view.alternative_ids() == ventures
    # The expected outcome on today's ratings, stated so a rating change is noticed.
    assert criteria == [
        "founder_problem_fit",
        "team_coverage",
        "problem_severity",
        "readiness",
        "defensibility",
        "buyer_clarity",
    ]
    assert ventures == [
        "ivf-decision-support-tool",
        "deployable-space-optics",
        "scentsation",
        "tango",
        "automated-breast-mri-reporting",
    ]
    assert view.tree().child_ids(None) == ["team", "problem_solution", "market"]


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


def test_identical_ratings_tie_exactly() -> None:
    _, view = _load()
    for profile in view.weight_profiles:
        configuration = view.analysis.model_copy(update={"weight_profile_id": profile.id})
        rows = {r.alternative_id: r for r in evaluate_project(view, configuration).ranking}
        for a, b in [
            ("ivf-decision-support-tool", "deployable-space-optics"),
            ("scentsation", "automated-breast-mri-reporting"),
        ]:
            assert rows[a].value == rows[b].value
            assert rows[a].rank == rows[b].rank
        assert rows["ivf-decision-support-tool"].rank == 1


def test_ranking_only_shares_cover_the_technical_profile_only() -> None:
    _, view = _load()
    shares = runpy.run_path(str(VIEW / "build.py"))["ranking_only_shares"](view)
    assert shares["commercial"] is None
    assert shares["technical"] == {
        "ivf-decision-support-tool": 1.0,
        "deployable-space-optics": 1.0,
        "scentsation": 0.0,
        "automated-breast-mri-reporting": 0.0,
        "tango": 0.0,
    }


def test_tango_is_ranked_last_on_entered_lowest_rungs() -> None:
    _, view = _load()
    index = view.performance_index()
    levels = {n.id: n.scale.labels[0] for n in view.criteria if n.scale is not None}
    assert all(index[("tango", leaf)] == levels[leaf] for leaf in view.tree().leaves())
    for profile in view.weight_profiles:
        configuration = view.analysis.model_copy(update={"weight_profile_id": profile.id})
        rows = {r.alternative_id: r for r in evaluate_project(view, configuration).ranking}
        assert rows["tango"].value == 0.0
        assert rows["tango"].rank == len(rows)


def test_not_ranked_yet_is_the_six_winners_minus_the_kept_ventures() -> None:
    source, view = _load()
    case = json.loads(
        (ROOT / "cases/5-velocity-100k-winners/evidence.json").read_text(encoding="utf-8")
    )
    module = runpy.run_path(str(VIEW / "build.py"))
    waiting = module["not_ranked"](source, case)
    six = [alt.name for alt in source.alternatives]
    kept = [alt.name for alt in view.alternatives]
    assert [item["name"] for item in waiting] == [name for name in six if name not in kept]
    assert [item["name"] for item in waiting] == ["Pollsport"]
    (item,) = waiting
    assert item["display"] == "Pollsport (later NextPlay; the rename is a follow-up lead)"
    assert item["missing"] == "Founder–problem expertise; Differentiation and defensibility"
    assert item["snapshot"] == "2025-10-17"
    notes = module["notes"](view, waiting)
    assert any(note.startswith("Not ranked yet: Pollsport (later NextPlay") for note in notes)
    assert "Not ranked yet: Pollsport" in view.description
    assert all(len(note) <= 300 for note in notes)
