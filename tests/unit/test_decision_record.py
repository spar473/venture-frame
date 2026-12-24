"""Decision records keep the exact project and completed analysis used for a decision."""

import hashlib
import json
from datetime import date
from pathlib import Path

import pytest
from typer.testing import CliRunner

from mcda_studio.cli import app
from mcda_studio.domain.decision import DecisionDetails, DecisionDraft, DecisionRecord
from mcda_studio.domain.errors import McdaError, ModelEditError, ValidationFailed
from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.domain.preferences import AnalysisConfiguration
from mcda_studio.services import (
    decision_record_service,
    decision_service,
    evidence_service,
    results_service,
)
from mcda_studio.storage.json_repository import JsonProjectRepository

from builders import every_section

ROOT = Path(__file__).parents[2]
repo = JsonProjectRepository()


def project():
    return repo.load(ROOT / "examples/supplier_qualification/project.json")


def draft():
    return DecisionDraft(
        owner="Analyst",
        date=date(2026, 10, 31),
        chosen_alternative_id="apex",
        rationale="Quality and delivery",
        configurations=[AnalysisConfiguration(method="mavt")],
        unresolved_assumptions=["Delivery estimate"],
        review_triggers=["Annual review"],
    )


def test_snapshot_is_reproducible_and_revision_does_not_change_it():
    p = project()
    first = decision_service.create(p, draft())
    body = first.model_dump(mode="json", exclude={"digest"})
    canonical = json.dumps(
        body, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    assert first.digest == hashlib.sha256(canonical.encode()).hexdigest()
    restored = DecisionRecord.model_validate_json(first.model_dump_json())
    assert decision_service.digest(restored) == first.digest
    assert restored.project_fingerprint == p.fingerprint()
    assert restored.analyses[0].record_digest
    original = first.model_dump_json()
    p.title = "Updated"
    second = decision_service.create(p, draft(), first)
    assert second.previous_digest == first.digest and second.digest != first.digest
    assert first.model_dump_json() == original and first.project.title != second.project.title


def test_refuses_unknown_choice_and_tampered_predecessor():
    p = project()
    with pytest.raises(McdaError, match="DECISION_UNKNOWN_ALTERNATIVE"):
        decision_service.create(p, draft().model_copy(update={"chosen_alternative_id": "missing"}))
    first = decision_service.create(p, draft())
    first.decision.rationale = "tampered"
    with pytest.raises(McdaError, match="DECISION_INVALID_PREDECESSOR"):
        decision_service.create(p, draft(), first)


def test_evidence_snapshot_must_reproduce_the_project():
    source = project()
    dossier = EvidenceDossier.model_validate_json(
        (ROOT / "examples/evidence_demo/supplier.json").read_text(encoding="utf-8")
    )
    preview = evidence_service.preview(source, dossier)
    compiled = evidence_service.compile_copy(source, dossier, preview.review_digest)
    record = decision_service.create(compiled, draft(), source_project=source, dossier=dossier)
    assert record.evidence is not None
    assert record.evidence.review_digest == preview.review_digest
    assert record.evidence.dossier == dossier
    with pytest.raises(McdaError, match="DECISION_EVIDENCE_MISMATCH"):
        decision_service.create(source, draft(), source_project=source, dossier=dossier)
    with pytest.raises(McdaError, match="DECISION_INCOMPLETE_EVIDENCE"):
        decision_service.create(source, draft(), dossier=dossier)


def test_cli_creates_new_record_and_never_overwrites(tmp_path):
    p = project()
    project_path, draft_path, record_path = (
        tmp_path / "project.json",
        tmp_path / "draft.json",
        tmp_path / "record.json",
    )
    repo.save(p, project_path)
    draft_path.write_text(draft().model_dump_json(), encoding="utf-8")
    command = ["decision", "record", str(project_path), str(draft_path), "-o", str(record_path)]
    runner = CliRunner()
    run = runner.invoke(app, command)
    assert run.exit_code == 0, run.output
    record = DecisionRecord.model_validate_json(record_path.read_text(encoding="utf-8"))
    assert record.digest == decision_service.digest(record)
    prior = record_path.read_bytes()
    assert runner.invoke(app, command).exit_code != 0
    assert record_path.read_bytes() == prior


def with_evidence() -> DecisionRecord:
    """A genuine version-1 record: two analyses, and the dossier its project was compiled from."""
    source = project()
    dossier = EvidenceDossier.model_validate_json(
        (ROOT / "examples/evidence_demo/supplier.json").read_text(encoding="utf-8")
    )
    review_digest = evidence_service.preview(source, dossier).review_digest
    compiled = evidence_service.compile_copy(source, dossier, review_digest)
    two = draft().model_copy(
        update={
            "configurations": [
                AnalysisConfiguration(method="mavt", weight_profile_id="default"),
                AnalysisConfiguration(method="mavt", weight_profile_id="cost_focus"),
            ]
        }
    )
    return decision_service.create(compiled, two, source_project=source, dossier=dossier)


def rename(p):
    return p.model_copy(update={"title": "Another project"}, deep=True)


def other_project(record):
    record.project = rename(record.project)


def rewritten_project(record):
    record.project = rename(record.project)
    record.project_fingerprint = record.project.fingerprint()


def fewer_analyses(record):
    record.analyses.pop()


def swapped_analyses(record):
    record.analyses.reverse()


def edited_analysis(record):
    record.analyses[0].result.alternatives[0].overall_value += 0.1


def foreign_analysis(record):
    configuration = record.decision.configurations[0]
    record.analyses[0] = results_service.analysis_record(rename(record.project), configuration)


def edited_dossier(record):
    record.evidence.dossier.claims[0].source.name = "Another source"


def edited_review_digest(record):
    record.evidence.review_digest = "0" * 64


def edited_evidence_digest(record):
    record.evidence.evidence_digest = "0" * 64


def other_evidence(record):
    """Evidence that is consistent in itself, but compiles to a different project."""
    source = rename(record.evidence.source_project)
    dossier = record.evidence.dossier
    dossier.project_fingerprint = source.fingerprint()
    preview = evidence_service.preview(source, dossier)
    record.evidence.source_project = source
    record.evidence.review_digest = preview.review_digest
    record.evidence.evidence_digest = preview.evidence_digest


@pytest.mark.parametrize(
    ("alter", "expected"),
    [
        (other_project, "DECISION_RECORD_MISMATCH"),
        (rewritten_project, {"DECISION_ANALYSIS_PROJECT", "DECISION_EVIDENCE_MISMATCH"}),
        (fewer_analyses, {"DECISION_ANALYSIS_COUNT"}),
        (swapped_analyses, {"DECISION_ANALYSIS_SUBSTITUTED"}),
        (edited_analysis, {"DECISION_ANALYSIS_DIGEST"}),
        (foreign_analysis, {"DECISION_ANALYSIS_PROJECT"}),
        (edited_dossier, {"DECISION_EVIDENCE_MISMATCH"}),
        (edited_review_digest, {"DECISION_EVIDENCE_MISMATCH"}),
        (edited_evidence_digest, {"DECISION_EVIDENCE_MISMATCH"}),
        (other_evidence, {"DECISION_EVIDENCE_MISMATCH"}),
    ],
    ids=lambda v: getattr(v, "__name__", ""),
)
def test_a_version_one_record_whose_parts_disagree_is_refused_everywhere(tmp_path, alter, expected):
    genuine = with_evidence()
    record = genuine.model_copy(deep=True)
    alter(record)
    record.digest = decision_service.digest(record)  # its own fingerprint is right again

    def refused(call):
        with pytest.raises((ModelEditError, ValidationFailed)) as exc:
            call()
        if isinstance(expected, str):
            assert expected in str(exc.value)
        else:
            assert {i.code for i in exc.value.report.issues} == expected

    refused(lambda: decision_record_service.inspect(genuine.project, record))
    details = DecisionDetails(
        owner="Analyst",
        date=date(2026, 12, 25),
        outcome="selected",
        selected_alternative_id="apex",
        alternatives_considered=["apex"],
        rationale="Revised",
        configurations=[AnalysisConfiguration(method="mavt")],
    )
    refused(lambda: decision_record_service.create(record.project, details, previous=record))
    # The command line, revising it with another version-1 record.
    paths = {n: tmp_path / f"{n}.json" for n in ("project", "draft", "previous", "out")}
    repo.save(record.project, paths["project"])
    paths["draft"].write_text(draft().model_dump_json(), encoding="utf-8")
    paths["previous"].write_text(record.model_dump_json(), encoding="utf-8")
    command = ["decision", "record", str(paths["project"]), str(paths["draft"])]
    command += ["-o", str(paths["out"]), "--previous", str(paths["previous"])]
    assert CliRunner().invoke(app, command).exit_code != 0
    assert not paths["out"].exists()


@pytest.mark.parametrize("method", ["mavt", "smaa2", "promethee2", "mavt_sorting", "ahp"])
def test_a_genuine_version_one_record_opens_for_each_method(method):
    p = every_section(project())
    configuration = AnalysisConfiguration(method=method)
    chosen = draft().model_copy(
        update={"chosen_alternative_id": p.alternatives[0].id, "configurations": [configuration]}
    )
    record = decision_service.create(p, chosen)
    restored = DecisionRecord.model_validate_json(record.model_dump_json())
    assert decision_record_service.inspect(p, restored).record == record


def test_a_genuine_version_one_record_with_evidence_opens_beside_any_project():
    record = with_evidence()
    restored = DecisionRecord.model_validate_json(record.model_dump_json())
    opened = decision_record_service.inspect(record.project, restored)
    assert opened.record == record and opened.current_project_matches
    later = decision_record_service.inspect(rename(record.project), restored)
    assert not later.current_project_matches
