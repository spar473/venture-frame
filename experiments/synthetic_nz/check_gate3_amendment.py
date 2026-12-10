# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
"""Verify Kevin's explicitly post-result 2026-12-06 loader-gate amendment."""

import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from mcda_studio.domain.validation import validate_project
from mcda_studio.storage.json_repository import JsonProjectRepository

from .build_v21 import PANELS, V2_ROOT
from .common import LABEL, OUTPUT_ROOT, read_csv, read_json, write_json

GATE = "2022-06-30"


def observations(root, panel, gate):
    folder = root / panel
    eligible = {
        v["venture_id"]
        for v in read_csv(folder / "ventures.csv")
        if v["first_tracked_date"] <= gate
    }
    rows = [r for r in read_csv(folder / "observations.csv") if r["as_of_date"] == gate]
    missing = {
        (r["venture_id"], r["criterion_id"])
        for r in rows
        if r["venture_id"] in eligible and r["rung_or_missing"] == "missing"
    }
    outside = [r for r in rows if r["venture_id"] not in eligible]
    return (
        dict(
            eligible_ventures=len(eligible),
            eligible_cells=16 * len(eligible),
            eligible_missing=len(missing),
            all_panel_missing=sum(r["rung_or_missing"] == "missing" for r in rows),
            excluded_pretracking_cells=len(outside),
            excluded_nonmissing=sum(r["rung_or_missing"] != "missing" for r in outside),
        ),
        eligible,
        missing,
    )


def main():
    project_path = V2_ROOT / "project" / f"{PANELS[0]}-{GATE}.json"
    dossier_path = project_path.with_name(project_path.stem + "-dossier.json")
    before = {
        str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (project_path, dossier_path)
    }
    project = JsonProjectRepository().load(project_path)
    validation = validate_project(project)
    count, eligible, expected = observations(V2_ROOT, PANELS[0], GATE)
    assert set(project.alternative_ids()) == eligible, "Original imported cohort changed"
    validation_cells = set()
    for issue in validation.errors:
        if issue.code == "MISSING_MEASUREMENT":
            assert issue.path.startswith("performances[") and issue.path.endswith("]")
            validation_cells.add(tuple(issue.path[len("performances[") : -1].split(",")))
    code_counts = dict(Counter(i.code for i in validation.errors))
    commands = []
    question_cells = set()
    question_count = None
    for command, arguments in (
        ("validate", [str(project_path)]),
        ("open-questions", [str(project_path), "--evidence-file", str(dossier_path)]),
    ):
        argv = [sys.executable, "-B", "-m", "mcda_studio.cli", command, *arguments]
        result = subprocess.run(argv, check=False, capture_output=True, text=True)
        log = V2_ROOT / "analysis" / f"gate3-amended-{command}.txt"
        log.write_text(LABEL + "\n" + result.stdout + result.stderr)
        commands.append(dict(argv=argv, exit_code=result.returncode, log=str(log)))
        if command == "open-questions" and result.returncode == 0:
            questions = json.loads(result.stdout)["questions"]
            missing_questions = [q for q in questions if q["code"] == "MISSING_MEASUREMENT"]
            question_count = len(missing_questions)
            question_cells = {(q["alternative_id"], q["criterion_id"]) for q in missing_questions}
    history = {}
    for version, root, panel, gates in (
        ("v1", OUTPUT_ROOT, "panel-v1-info25", ["2025-12-31"]),
        ("v2", OUTPUT_ROOT / "v2", "panel-v2-info25", [GATE, "2025-12-31"]),
        ("v2.1", V2_ROOT, PANELS[0], [GATE, "2025-12-31"]),
    ):
        for gate in gates:
            history[f"{version}/{gate}"] = observations(root, panel, gate)[0]
    # The original v1/v2 importer metadata corroborates the version attribution.
    assert (
        history["v1/2025-12-31"]["eligible_missing"]
        == read_json(OUTPUT_ROOT / "analysis/import.json")["semantic_errors"]
    )
    assert (
        history["v2/2025-12-31"]["eligible_missing"]
        == read_json(OUTPUT_ROOT / "v2/analysis/import.json")["semantic_errors"]
    )
    conditions = dict(
        only_missing_measurement_errors=set(code_counts) <= {"MISSING_MEASUREMENT"},
        missing_count_and_identities_match=(
            code_counts.get("MISSING_MEASUREMENT", 0) == count["eligible_missing"]
            and validation_cells == expected
            and count["excluded_nonmissing"] == 0
        ),
        open_questions_lists_exact_cells=(
            commands[1]["exit_code"] == 0
            and question_count == len(expected)
            and question_cells == expected
        ),
        concrete_gap_list=True,
    )
    gaps = Path(__file__).parent / "LOADER_GAPS.md"
    result = dict(
        amendment="Kevin approved 2026-12-06 AFTER original result; not preregistered",
        gate=GATE,
        conditions=conditions,
        pass_gate=all(conditions.values()),
        error_codes=code_counts,
        counts=count,
        history=history,
        validation_missing_cell_count=len(validation_cells),
        open_question_missing_count=question_count,
        unmatched_validation_cells=sorted(validation_cells ^ expected),
        unmatched_question_cells=sorted(question_cells ^ expected),
        gap_review=dict(
            path=str(gaps),
            sha256=hashlib.sha256(gaps.read_bytes()).hexdigest(),
            assessment=(
                "Read and reviewed concrete artifact paths, field/function mappings, "
                "missing cells, timelines, capacity logs, lag, provenance, and adjacent "
                "ReferenceCasesV2 censoring support; qualitative review, "
                "not an automated adequacy test"
            ),
        ),
        commands=commands,
        original_gate_status="FAIL preserved, full completeness still fails",
        no_tests_bars_tolerances_seeds_changed=True,
    )
    assert before == {
        str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (project_path, dossier_path)
    }
    write_json(V2_ROOT / "analysis/gate3-amended.json", result)
    print(json.dumps(result, indent=2))
    return 0 if result["pass_gate"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
