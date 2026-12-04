# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This
# checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Import one gate through existing project/dossier models, retaining missing values."""

import argparse
import json
from pathlib import Path

from .build import rubric
from .common import LABEL, OUTPUT_ROOT, REPO, read_csv, read_json, validate_output, write_json


def definitions():
    raw = json.loads(
        (REPO / "examples/nz_venture_screening/project.json").read_text(encoding="utf-8")
    )
    groups = {r["parent_id"] for r in rubric()}
    criteria = [c for c in raw["criteria"] if c["id"] in groups or c["parent_id"] in groups]
    ids = {c["id"] for c in criteria}
    profiles = []
    for profile in raw["weight_profiles"]:
        profiles.append(
            {**profile, "judgements": {k: v for k, v in profile["judgements"].items() if k in ids}}
        )
    return criteria, profiles


def build_project(root, gate="2025-12-31", panel="panel-v1-info25"):
    from mcda_studio.domain.evidence import Claim, EvidenceDossier, Origin, Source
    from mcda_studio.domain.project import Project
    from mcda_studio.domain.validation import validate_project, validate_structure
    from mcda_studio.services.evidence_service import preview
    from mcda_studio.storage.json_repository import JsonProjectRepository, to_json_text

    root = validate_output(root)
    folder = root / panel
    ventures = read_csv(folder / "ventures.csv")
    eligible = {v["venture_id"]: v for v in ventures if v["first_tracked_date"] <= gate}
    rows = [
        r
        for r in read_csv(folder / "observations.csv")
        if r["as_of_date"] == gate and r["venture_id"] in eligible
    ]
    if not rows:
        raise ValueError("Gate absent or no eligible ventures")
    criteria, profiles = definitions()
    specs = {r["id"]: r for r in rubric()}
    values = {}
    for row in rows:
        value = row["rung_or_missing"]
        if value == "missing":
            continue
        spec = specs[row["criterion_id"]]
        values[row["venture_id"], row["criterion_id"]] = (
            float(value) if spec["numeric"] else spec["labels"][int(value) - 1]
        )
    project = Project.model_validate(
        dict(
            schema_version=1,
            id="synthetic_nz_gate",
            title="Synthetic NZ gate",
            description=LABEL,
            decision_maker="Simulated screener",
            alternatives=[dict(id=k, name=v["name"]) for k, v in eligible.items()],
            criteria=criteria,
            weight_profiles=profiles,
            performances=[
                dict(alternative_id=vid, criterion_id=cid, value=value)
                for (vid, cid), value in values.items()
            ],
        )
    )
    evidence = {s["snippet_id"]: s for s in read_csv(folder / "evidence.csv")}
    links = read_json(root / "truth" / f"links-{panel}.json")
    claims = []
    for link in links:
        key = link["venture_id"], link["criterion_id"]
        if link["as_of_date"] != gate or key not in values:
            continue
        for sid in link["snippet_ids"]:
            s = evidence[sid]
            assert s["reported_date"] <= gate
            spec = next(c for c in criteria if c["id"] == key[1])
            claims.append(
                Claim(
                    id=sid,
                    alternative_id=key[0],
                    criterion_id=key[1],
                    value=values[key],
                    unit=spec["scale"]["unit"],
                    source=Source(
                        name="Invented public snippet",
                        reference=f"synthetic:{sid}",
                        date=s["reported_date"],
                        description=LABEL + " " + s["text"],
                        classification="unknown",
                    ),
                    origin=Origin(
                        kind="tool",
                        proposed_by="Synthetic generator",
                        tool_id="synthetic-nz",
                        tool_version="1",
                    ),
                )
            )
    dossier = EvidenceDossier(project_fingerprint=project.fingerprint(), claims=claims)
    target = validate_output(root / "project" / f"{panel}-{gate}.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(to_json_text(project), encoding="utf-8")
    dossier_path = validate_output(target.with_name(target.stem + "-dossier.json"))
    dossier_path.write_text(to_json_text(dossier), encoding="utf-8")
    loaded = JsonProjectRepository().load(target)
    structural = validate_structure(loaded)
    full = validate_project(loaded)
    report = preview(loaded, dossier)
    result = dict(
        project_path=str(target),
        schema_version=loaded.schema_version,
        load="pass",
        structure_errors=len(structural.errors),
        semantic_errors=len(full.errors),
        missing_performances=16 * len(eligible) - len(values),
        alternatives=len(eligible),
        claims=len(claims),
        dossier_issues=len(report.issues),
        unreviewed_claims=len(report.unreviewed_claims),
        note=(
            "Missing measurements remain absent; dossier claims proposed, not human reviewed. "
            "Mandate excluded because no general sector-to-mandate mapping is invented."
        ),
    )
    write_json(root / "analysis" / "import.json", result)
    return project, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUTPUT_ROOT)
    parser.add_argument("--gate", default="2025-12-31")
    parser.add_argument("--panel", default="panel-v1-info25")
    args = parser.parse_args()
    _, result = build_project(args.out, args.gate, args.panel)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
