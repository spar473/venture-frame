"""Current analyst screen retains all ventures, unknowns and disclosed judgements."""

import json
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.services.screening_summary_service import screening_summary
from mcda_studio.storage.json_repository import JsonProjectRepository

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "examples/velocity_100k_winners_analyst_2026"


def test_build_and_source_coverage():
    subprocess.run([sys.executable, str(HERE / "build.py"), "--check"], check=True)
    project = JsonProjectRepository().load(HERE / "project.json")
    dossier = EvidenceDossier.model_validate_json((HERE / "evidence.json").read_bytes())
    data = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    assert len(project.alternatives) == 6 and len(project.tree().leaves()) == 9
    assert len(project.performances) == 42 and len(data["open"]) == 12
    assert {(c.alternative_id, c.criterion_id) for c in dossier.claims} == set(
        project.performance_index()
    )
    assert all(
        c.origin.kind == "tool" and c.source.description.startswith("Judgement.")
        for c in dossier.claims
    )
    # The owner's review (15 December 2026) sits on each rating's first claim.
    reviews = json.loads((HERE / "reviews.json").read_text(encoding="utf-8"))
    assert len(reviews["decisions"]) == 42
    first = {(c.alternative_id, c.criterion_id): c for c in dossier.claims if c.id.endswith("-0")}
    for d in reviews["decisions"]:
        claim = first[tuple(d["id"].split(":"))]
        assert claim.review is not None and claim.review.status == d["status"]
        assert claim.review.reviewer == reviews["reviewer"]
    assert all(c.review is None for c in dossier.claims if not c.id.endswith("-0"))
    assert dossier.project_fingerprint == project.fingerprint()
    assert all(c.source.date.isoformat() <= data["snapshot_on"] for c in dossier.claims)
    assert all(a.metadata["screening"]["request"] for a in project.alternatives)
    # The new example never calls the complete-case reduction or discards a branch.
    assert set(n.id for n in project.criteria if n.parent_id is None) == {
        "team",
        "problem_solution",
        "market",
        "traction",
    }
    assert {o["criterion"] for o in data["open"]} == {"economics", "opportunity"}
    # Every unknown carries a disclosed judgement rung for the second reading.
    assert all(1 <= o["judgement_rung"] <= 5 for o in data["open"])


def test_generalist_bounds_against_independent_direct_sum():
    project = JsonProjectRepository().load(HERE / "project.json")
    result = screening_summary(project)
    assert result.bounds and result.bounds.status == "available" and result.rows == []
    # Independent global weights and rung arithmetic; no shared normaliser/evaluator.
    weights = {
        "expertise": 0.15,
        "coverage": 0.10,
        "need": 0.15,
        "advantage": 0.15,
        "buyer": 0.10,
        "economics": 0.10,
        "opportunity": 0.05,
        "maturity": 0.08,
        "validation": 0.12,
    }
    data = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    expected = {}
    corrected = {
        tuple(d["id"].split(":")): d["level"]
        for d in json.loads((HERE / "reviews.json").read_text(encoding="utf-8"))["decisions"]
        if d["status"] == "corrected"
    }
    for row in result.bounds.rows:
        known = [r for r in data["ratings"] if r["venture"] == row.alternative_id]
        rung = {
            r["criterion"]: corrected.get((r["venture"], r["criterion"]), r["rung"]) for r in known
        }
        lower = sum(weights[c] * (level - 1) / 4 for c, level in rung.items())
        covered = sum(weights[r["criterion"]] for r in known)
        assert abs(row.lower - lower) < 1e-12
        assert abs(row.upper - (lower + 1 - covered)) < 1e-12
        expected[row.alternative_id] = (lower, lower + 1 - covered)
    # A venture is certified above another only when its lowest completion beats the other's
    # highest; unknowns are independent per venture, so no completion can reverse that pair.
    for row in result.bounds.rows:
        certified = {
            other
            for other, (_, upper) in expected.items()
            if other != row.alternative_id and expected[row.alternative_id][0] > upper + 1e-12
        }
        assert set(row.above) == certified
    assert {r.alternative_id for r in result.bounds.rows if r.above} == {
        "ivf-decision-support-tool",
        "deployable-space-optics",
        "pollsport",
        "automated-breast-mri-reporting",
    }


@pytest.mark.parametrize("corruption", ["date", "silent_cell"])
def test_sources_after_cutoff_and_silent_cells_are_rejected(tmp_path, monkeypatch, corruption):
    module = runpy.run_path(str(HERE / "build.py"))
    data = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    if corruption == "date":
        data["sources"][0]["published_on"] = "2027-01-01"
    else:
        data["open"].pop()
    (tmp_path / "inputs.json").write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setitem(module["build"].__globals__, "HERE", tmp_path)
    with pytest.raises(ValueError, match="Source after cutoff|Every cell"):
        module["build"]()
