# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""Read-only existing-format loading/validation/Open Questions check for 2022 H1."""

import hashlib
import json
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.domain.validation import validate_project, validate_structure
from mcda_studio.services.questions_service import open_questions
from mcda_studio.storage.json_repository import JsonProjectRepository

from .build_v21 import PANELS, V2_ROOT
from .common import LABEL, write_json
from .to_project import build_project

GATE = "2022-06-30"


def main():
    project, imported = build_project(V2_ROOT, gate=GATE, panel=PANELS[0])
    project_path = Path(imported["project_path"])
    dossier_path = project_path.with_name(project_path.stem + "-dossier.json")
    loaded = JsonProjectRepository().load(project_path)
    dossier = EvidenceDossier.model_validate_json(dossier_path.read_text())
    assert all(c.source.date <= date.fromisoformat(GATE) for c in dossier.claims)
    assert loaded.fingerprint() == project.fingerprint() == dossier.project_fingerprint
    structural = validate_structure(loaded)
    semantic = validate_project(loaded)
    questions = open_questions(loaded, dossier=dossier)
    before = {
        str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (project_path, dossier_path)
    }
    commands = []
    for name, arguments in (
        ("validate", [str(project_path)]),
        ("open-questions", [str(project_path), "--evidence-file", str(dossier_path)]),
    ):
        argv = [sys.executable, "-B", "-m", "mcda_studio.cli", name, *arguments]
        run = subprocess.run(argv, capture_output=True, text=True, check=False)
        log = V2_ROOT / "analysis" / f"loader-{name}.txt"
        log.write_text(LABEL + "\n" + run.stdout + run.stderr)
        commands.append(dict(argv=argv, exit_code=run.returncode, log=str(log)))
    assert before == {
        str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (project_path, dossier_path)
    }, "Read-only commands changed inputs"
    result = dict(
        gate=GATE,
        panel=PANELS[0],
        imported=imported,
        source_rubric=(
            "Case 2: examples/nz_venture_screening/rubrics.json and project.json; "
            "16 scored leaves; mandate excluded"
        ),
        project_load=True,
        structure_errors=len(structural.errors),
        semantic_errors=len(semantic.errors),
        semantic_error_codes=dict(Counter(e.code for e in semantic.errors)),
        open_questions=len(questions.questions),
        question_codes=dict(Counter(q.code for q in questions.questions)),
        question_coverage=questions.coverage,
        question_limitations=questions.limitations,
        source_dates_on_or_before_gate=True,
        input_hashes_unchanged=before,
        commands=commands,
        pass_gate=(structural.ok and semantic.ok and all(c["exit_code"] == 0 for c in commands)),
        gate_interpretation=(
            "Existing full mcda validate must pass; structural loading alone "
            "is insufficient. Missing cells remain open, no imputation or schema change."
        ),
    )
    write_json(V2_ROOT / "analysis/loader-2022-H1.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
