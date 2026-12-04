"""The Velocity December 2026 snapshot adds dated sector conditions and leaves award day alone."""

import json
import runpy
import subprocess
import sys
from datetime import date
from pathlib import Path

from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.services.analysis_service import evaluate_project
from mcda_studio.storage.json_repository import JsonProjectRepository

ROOT = Path(__file__).resolve().parents[2]
AWARD = ROOT / "examples/velocity_100k_winners"
HERE = ROOT / "examples/velocity_100k_winners_december_2026"
SECTOR = ["segment_growth", "funding_climate", "path_to_market"]
NOT_A_FORECAST = "They are not a forecast of the venture's performance"


def _load():
    repository = JsonProjectRepository()
    return (
        repository.load(AWARD / "project.json"),
        repository.load(HERE / "project.json"),
        repository.load(HERE / "all_winners/project.json"),
    )


def _inputs():
    return json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))


def _rows(project, profile_id):
    configuration = project.analysis.model_copy(update={"weight_profile_id": profile_id})
    return {r.alternative_id: r for r in evaluate_project(project, configuration).ranking}


def test_the_build_is_deterministic() -> None:
    subprocess.run([sys.executable, str(HERE / "build.py"), "--check"], check=True)


def test_award_day_ratings_carry_forward_except_the_stated_change() -> None:
    award, december, _ = _load()
    changed = {(c["venture"], c["criterion"]) for c in _inputs()["venture_changes"]}
    assert changed == {("pollsport", "readiness")}
    award_index, december_index = award.performance_index(), december.performance_index()
    for cell, value in award_index.items():
        if cell not in changed:
            assert december_index[cell] == value
    assert award_index[("pollsport", "readiness")] == "Concept described"
    assert december_index[("pollsport", "readiness")] == "Prototype or component demonstrated"
    assert ("pollsport", "customer_validation") not in december_index
    assert december_index[("tango", "readiness")] == "Concept described"
    assert award.title == "Velocity winners: early venture diligence"


def test_the_sector_group_scores_growth_funding_and_path_but_not_size() -> None:
    _, december, _ = _load()
    tree = december.tree()
    assert tree.child_ids("sector") == SECTOR
    assert not any("size" in node for node in tree.all_ids())
    moderate = december.criteria[[n.id for n in december.criteria].index("path_to_market")]
    assert moderate.scale is not None
    assert "prize-promotion or gambling rules" in moderate.scale.labels[1]


def test_every_sector_cell_is_rated_or_open_with_a_reason() -> None:
    _, december, _ = _load()
    inputs = _inputs()
    index = december.performance_index()
    reasons = {(o["venture"], o["criterion"]): o["reason"] for o in inputs["open"]}
    for alt in december.alternative_ids():
        for criterion in SECTOR:
            assert ((alt, criterion) in index) != ((alt, criterion) in reasons)
    assert all(reasons.values())
    assert sorted(reasons) == sorted(
        [
            ("scentsation", "funding_climate"),
            ("tango", "funding_climate"),
            ("ivf-decision-support-tool", "path_to_market"),
            ("deployable-space-optics", "path_to_market"),
            ("automated-breast-mri-reporting", "path_to_market"),
        ]
    )


def test_every_sector_claim_is_dated_by_the_snapshot() -> None:
    _, december, _ = _load()
    dossier = EvidenceDossier.model_validate_json((HERE / "evidence.json").read_bytes())
    snapshot = date.fromisoformat(_inputs()["snapshot_on"])
    sector_claims = [c for c in dossier.claims if c.criterion_id in SECTOR]
    assert {(c.alternative_id, c.criterion_id) for c in sector_claims} == {
        cell for cell in december.performance_index() if cell[1] in SECTOR
    }
    assert all(c.source.date <= snapshot and c.review is None for c in dossier.claims)
    assert dossier.project_fingerprint == december.fingerprint()


def test_growth_rests_on_two_independent_sources_for_every_venture_but_one() -> None:
    ratings = [r for r in _inputs()["ratings"] if r["criterion"] == "segment_growth"]
    single = [r["venture"] for r in ratings if not r["also_supported_by"]]
    # Pollsport's growth uses the lower of two bands from different segment definitions.
    assert single == ["pollsport"]


def test_weights_are_the_owner_confirmed_profiles() -> None:
    _, december, _ = _load()
    profiles = {p.id: p for p in december.weight_profiles}
    assert list(profiles) == ["technical", "commercial", "thin_evidence"]
    technical, commercial, thin = (profiles[k].judgements for k in profiles)
    assert {k: technical[k] for k in ["sector", *SECTOR]} == {
        "sector": 2,
        "segment_growth": 1,
        "funding_climate": 1,
        "path_to_market": 3,
    }
    assert {k: commercial[k] for k in ["sector", *SECTOR]} == {
        "sector": 3,
        "segment_growth": 2,
        "funding_climate": 2,
        "path_to_market": 1,
    }
    groups = {"team": 3, "sector": 3, "problem_solution": 2, "market": 2, "traction": 1}
    assert {k: thin[k] for k in groups} == groups
    assert {k: v for k, v in thin.items() if k not in groups} == {
        k: v for k, v in technical.items() if k not in groups
    }
    assert "not a partner's" in profiles["thin_evidence"].name


def test_the_all_winners_view_keeps_growth_and_all_six_winners() -> None:
    _, december, view = _load()
    assert view.alternative_ids() == december.alternative_ids()
    assert view.tree().leaves() == [
        "team_coverage",
        "problem_severity",
        "readiness",
        "buyer_clarity",
        "segment_growth",
    ]
    assert "Segment growth" in view.description
    assert "Left out: Funding climate, Path-to-market burden" in view.description


def test_view_values_match_the_hand_arithmetic() -> None:
    _, _, view = _load()
    expected = {
        "technical": {"top": 0.35, "automated-breast-mri-reporting": 0.20, "floor": 0.10},
        "commercial": {"top": 0.2722, "automated-breast-mri-reporting": 0.30, "floor": 0.15},
        "thin_evidence": {"top": 0.35, "automated-breast-mri-reporting": 0.30, "floor": 0.15},
    }
    for profile_id, values in expected.items():
        rows = _rows(view, profile_id)
        for alt in ("ivf-decision-support-tool", "deployable-space-optics", "pollsport"):
            assert abs(rows[alt].value - values["top"]) < 1e-4
        mri = rows["automated-breast-mri-reporting"].value
        assert abs(mri - values["automated-breast-mri-reporting"]) < 1e-4
        for alt in ("scentsation", "tango"):
            assert abs(rows[alt].value - values["floor"]) < 1e-4
    assert _rows(view, "commercial")["automated-breast-mri-reporting"].rank == 1


def test_ranking_only_shares_follow_the_strictly_ordered_groups() -> None:
    _, _, view = _load()
    rules = runpy.run_path(str(ROOT / "examples/velocity_100k_winners_evidence_only/build.py"))
    shares = rules["ranking_only_shares"](view)
    assert shares["commercial"]["automated-breast-mri-reporting"] == 1.0
    leaders = ("ivf-decision-support-tool", "deployable-space-optics", "pollsport")
    for profile in ("technical", "thin_evidence"):
        assert {alt for alt, share in shares[profile].items() if share == 1.0} == set(leaders)


def test_the_scope_line_appears_wherever_the_sector_criteria_do() -> None:
    _, december, view = _load()
    assert NOT_A_FORECAST in december.description
    assert NOT_A_FORECAST in view.description
    for report in ("screening-report.html", "all-winners-report.html"):
        text = (ROOT / "cases/5-velocity-100k-winners/december-2026" / report).read_text(
            encoding="utf-8"
        )
        assert NOT_A_FORECAST.replace("'", "&#x27;") in text or NOT_A_FORECAST in text
        assert "Segment size is recorded as context" in text
