"""The published brief must reproduce without letting later claims into a snapshot."""

import json
import runpy
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.services.screening_summary_service import screening_summary
from mcda_studio.storage.json_repository import JsonProjectRepository

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "cases/5-velocity-100k-winners/build.py"
EXAMPLE = ROOT / "examples/velocity_100k_winners"


@pytest.mark.parametrize(
    ("published_on", "observed_by", "field", "eligible"),
    [
        ("2025-10-17", "2025-10-17", "offering", True),
        ("2025-10-18", "2025-10-15", "offering", False),
        ("2025-10-17", "2025-10-18", "offering", False),
        (None, "2025-10-15", "offering", False),
        ("2025-10-15", "2025-10-15", None, False),
    ],
)
def test_snapshot_requires_both_dates_and_a_direct_claim(
    published_on: str | None, observed_by: str, field: str | None, eligible: bool
) -> None:
    claim = {"observed_by": observed_by}
    if field is not None:
        claim["field"] = field
    snapshot_claim = runpy.run_path(str(BUILD))["snapshot_claim"]
    assert snapshot_claim(claim, {"published_on": published_on}, date(2025, 10, 17)) is eligible


def test_published_velocity_brief_matches_its_source_notes() -> None:
    subprocess.run([sys.executable, str(BUILD), "--check"], check=True)


def test_velocity_engine_files_match_the_case_build() -> None:
    subprocess.run([sys.executable, str(EXAMPLE / "build.py"), "--check"], check=True)


def test_draft_ratings_leave_missing_data_open_and_keep_the_snapshot_dates() -> None:
    project = JsonProjectRepository().load(EXAMPLE / "project.json")
    dossier = EvidenceDossier.model_validate_json((EXAMPLE / "evidence.json").read_bytes())
    ledger = json.loads(BUILD.with_name("evidence.json").read_text(encoding="utf-8"))
    cutoffs = {
        cohort["year"]: date.fromisoformat(cohort["snapshot_on"]) for cohort in ledger["cohorts"]
    }
    years = {item["id"]: item["year"] for item in ledger["ventures"]}
    assert dossier.project_fingerprint == project.fingerprint()
    assert project.tree().child_ids(None) == ["team", "problem_solution", "market", "traction"]
    assert len(project.tree().leaves()) == 10
    assert len(project.performances) == 36
    # One cell is backed by two sources: the award article and the 2023 arXiv study.
    assert len(dossier.claims) == 37
    assert len({claim.source.reference for claim in dossier.claims}) == 5
    mri = [
        claim
        for claim in dossier.claims
        if (claim.alternative_id, claim.criterion_id)
        == ("automated-breast-mri-reporting", "founder_problem_fit")
    ]
    assert [claim.source.reference for claim in mri] == [
        "https://www.auckland.ac.nz/en/news/2026/10/22/entrepreneurship-velocity-100k-winners-auckland.html",
        "https://arxiv.org/abs/2309.13777v1",
    ]
    assert {claim.value for claim in mri} == {"Direct domain experience"}
    assert project.performance_index() == {
        (claim.alternative_id, claim.criterion_id): claim.value for claim in dossier.claims
    }
    assert all(
        claim.source.date <= cutoffs[years[claim.alternative_id]] for claim in dossier.claims
    )
    assert all(claim.review is None for claim in dossier.claims)
    assert ("pollsport", "customer_validation") not in project.performance_index()
    assert ("pollsport", "founder_problem_fit") not in project.performance_index()
    assert ("pollsport", "defensibility") not in project.performance_index()
    for profile in project.weight_profiles:
        configuration = project.analysis.model_copy(update={"weight_profile_id": profile.id})
        summary = screening_summary(project, configuration, dossier)
        assert summary.status == "unavailable"
        assert "MISSING_MEASUREMENT" in summary.issue_codes
        assert summary.rows == []


def test_score_bounds_use_existing_weights_and_leave_saved_measurements_alone() -> None:
    project = JsonProjectRepository().load(EXAMPLE / "project.json")
    original = project.fingerprint()
    bounds = runpy.run_path(str(EXAMPLE / "build.py"))["score_bounds"](project)
    # IVF: Team contributes 0.15 and readiness contributes 0.4 * 0.5 / 3.
    # Missing Market size and two Traction leaves can add 0.05 + 0.16.
    assert bounds["technical"]["ivf-decision-support-tool"] == pytest.approx(
        (0.15 + 0.4 * 0.5 / 3, 0.15 + 0.4 * 0.5 / 3 + 0.05 + 0.16)
    )
    assert all(0 <= lo <= hi <= 1 for rows in bounds.values() for lo, hi in rows.values())
    assert project.fingerprint() == original


def test_a_rating_cannot_promote_a_source_published_after_its_cutoff() -> None:
    ledger = json.loads(BUILD.with_name("evidence.json").read_text(encoding="utf-8"))
    rubric = json.loads((EXAMPLE / "rubric.json").read_text(encoding="utf-8"))
    rubric["ratings"][0]["source"] = "ivf-hatchery"
    build_inputs = runpy.run_path(str(EXAMPLE / "build.py"))["build_inputs"]
    with pytest.raises(ValueError, match="needs evidence by 2025-10-17"):
        build_inputs(ledger, rubric)


def test_a_supporting_source_must_also_clear_the_cutoff() -> None:
    ledger = json.loads(BUILD.with_name("evidence.json").read_text(encoding="utf-8"))
    rubric = json.loads((EXAMPLE / "rubric.json").read_text(encoding="utf-8"))
    supported = next(r for r in rubric["ratings"] if r.get("also_supported_by"))
    supported["also_supported_by"][0]["source"] = "abi-follow-up"  # published 2026-10-28
    build_inputs = runpy.run_path(str(EXAMPLE / "build.py"))["build_inputs"]
    with pytest.raises(ValueError, match="needs evidence by 2026-10-22"):
        build_inputs(ledger, rubric)


def test_tango_team_coverage_rests_on_a_source_dated_by_its_cutoff() -> None:
    project = JsonProjectRepository().load(EXAMPLE / "project.json")
    dossier = EvidenceDossier.model_validate_json((EXAMPLE / "evidence.json").read_bytes())
    ledger = json.loads(BUILD.with_name("evidence.json").read_text(encoding="utf-8"))
    cutoff = date.fromisoformat(
        next(c["snapshot_on"] for c in ledger["cohorts"] if c["year"] == 2026)
    )
    assert project.performance_index()[("tango", "team_coverage")] == "One key function evidenced"
    (claim,) = [
        c
        for c in dossier.claims
        if (c.alternative_id, c.criterion_id) == ("tango", "team_coverage")
    ]
    assert claim.source.date <= cutoff
    assert claim.review is None  # AI-proposed and awaiting a person's review
