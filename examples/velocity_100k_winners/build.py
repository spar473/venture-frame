"""Build the Velocity venture rubric, dated evidence and engine report offline."""

import argparse
import json
import runpy
from datetime import date
from pathlib import Path
from typing import Any

from mcda_studio.domain.criteria import QualitativeValueFunction
from mcda_studio.domain.evidence import Claim, EvidenceDossier, Origin, Source
from mcda_studio.domain.preferences import WeightProfile
from mcda_studio.domain.project import Project
from mcda_studio.domain.scales import Scale, ScaleType
from mcda_studio.services import project_service as ps
from mcda_studio.services.analysis_service import evaluate_project
from mcda_studio.services.number_text import fixed
from mcda_studio.services.screening_report_service import screening_report
from mcda_studio.storage.json_repository import to_json_text

HERE = Path(__file__).resolve().parent
CASE = HERE.parents[1] / "cases" / "5-velocity-100k-winners"
PROJECT_ID = "velocity_100k_winners"
ORIGIN = Origin(kind="tool", proposed_by="Case 5 draft rubric assessment", tool_id="codex")


def build_inputs(data: dict[str, Any], rubric: dict[str, Any]) -> tuple[Project, EvidenceDossier]:
    case = runpy.run_path(str(CASE / "build.py"))
    cohorts, sources = case["validate"](data)
    ventures = {venture["id"]: venture for venture in data["ventures"]}
    windows = ", ".join(
        f"{year}: {cohort['snapshot_on']}" for year, cohort in sorted(cohorts.items())
    )
    project = Project(
        id=PROJECT_ID,
        title="Velocity winners: early venture diligence",
        description=(
            f"Six Velocity podium teams at the award-publication snapshots ({windows}). "
            "The draft rubric covers Team, Problem and solution, Market and Traction. "
            "The dataset captures supported judgements and leaves open cells unrated. "
            "The assessment companion shows how those gaps affect the score bounds."
        ),
        decision_maker="Illustrative diligence team",
        weight_profiles=[
            WeightProfile(id=key, **profile) for key, profile in rubric["profiles"].items()
        ],
    )
    for venture in ventures.values():
        project = ps.add_alternative(project, venture["name"], alt_id=venture["id"])
    criteria = {}
    for group in rubric["groups"]:
        project = ps.add_criterion(project, group["name"], crit_id=group["id"])
        for criterion in group["criteria"]:
            levels = criterion["levels"]
            criterion_id = criterion["id"]
            criteria[criterion_id] = levels
            project = ps.add_criterion(
                project,
                criterion["name"],
                parent_id=group["id"],
                crit_id=criterion_id,
                scale=Scale(type=ScaleType.ORDINAL, labels=levels),
                value_function=QualitativeValueFunction(
                    mapping={label: i / (len(levels) - 1) for i, label in enumerate(levels)}
                ),
            )

    claims = []
    assessed_cells = set()
    for rating in rubric["ratings"]:
        alt, criterion = rating["venture"], rating["criterion"]
        cutoff = date.fromisoformat(cohorts[ventures[alt]["year"]]["snapshot_on"])
        cell = (alt, criterion)
        value = rating["rating"]
        if cell in assessed_cells or value not in criteria[criterion]:
            raise ValueError(f"Duplicate or invalid assessment for {alt}/{criterion}.")
        assessed_cells.add(cell)
        project = ps.set_performance(project, alt, criterion, value)
        # One claim per source: the rating's own source, then any further sources backing the
        # same cell with the same value, each under the same date checks.
        backing = [(rating["source"], rating["observed_by"], rating["rationale"], "")]
        for number, support in enumerate(rating.get("also_supported_by", []), start=2):
            published = sources[support["source"]]["published_on"]
            backing.append((support["source"], published, support["rationale"], f"-{number}"))
        for source_id, observed_by, rationale, suffix in backing:
            source = sources[source_id]
            if not case["dated_at_cutoff"](source["published_on"], observed_by, cutoff):
                raise ValueError(f"Assessment for {alt}/{criterion} needs evidence by {cutoff}.")
            claims.append(
                Claim(
                    id=f"{alt}-{criterion}{suffix}",
                    alternative_id=alt,
                    criterion_id=criterion,
                    value=value,
                    unit=None,
                    source=Source(
                        name=source["title"],
                        reference=source["url"],
                        date=date.fromisoformat(source["published_on"]),
                        description=rationale,
                        location=source["scope"],
                    ),
                    origin=ORIGIN,
                )
            )
    return project, EvidenceDossier(project_fingerprint=project.fingerprint(), claims=claims)


def score_bounds(project: Project) -> dict[str, dict[str, tuple[float, float]]]:
    """Reuse additive evaluation on two temporary endpoint completions."""
    index = project.performance_index()
    tree = project.tree()
    leaves = [tree.node(leaf_id) for leaf_id in tree.leaves()]
    ends = []
    for endpoint in (0, -1):
        completed = project
        for alternative in project.alternatives:
            for leaf in leaves:
                if (alternative.id, leaf.id) not in index:
                    assert leaf.scale is not None
                    completed = ps.set_performance(
                        completed, alternative.id, leaf.id, leaf.scale.labels[endpoint]
                    )
        ends.append(completed)

    bounds = {}
    for profile in project.weight_profiles:
        config = project.analysis.model_copy(update={"weight_profile_id": profile.id})
        lower, upper = (
            {row.alternative_id: row.value for row in evaluate_project(end, config).ranking}
            for end in ends
        )
        bounds[profile.id] = {
            alt.id: (lower[alt.id], upper[alt.id]) for alt in project.alternatives
        }
    return bounds


def assessment(project: Project, rubric: dict[str, Any]) -> str:
    """Keep conditional score bounds and the missing measurements visible alongside the brief."""
    bounds = score_bounds(project)
    index = project.performance_index()
    tree = project.tree()
    leaves = [tree.node(leaf_id) for leaf_id in tree.leaves()]
    profiles = project.weight_profiles
    lines = [
        "# Velocity draft assessment",
        "",
        f"The public sources support {len(index)} of {len(leaves) * len(project.alternatives)} "
        "draft ratings across the six ventures.",
        "",
        (
            "Each score interval holds the draft ratings and the chosen profile fixed. "
            "The builder runs Venture Frame's additive model twice, placing each open "
            "rating at the lowest rung for the lower bound and highest rung for the upper "
            "bound. These are conditional scenario bounds. The project retains the open cells "
            "and the main screening summary waits for enough ratings."
        ),
        "",
        "| Venture | Draft ratings | " + " | ".join(p.name for p in profiles) + " |",
        "| --- | ---: | " + " | ".join("---:" for _ in profiles) + " |",
    ]
    for venture in project.alternatives:
        count = sum((venture.id, leaf.id) in index for leaf in leaves)
        ranges = (bounds[p.id][venture.id] for p in profiles)
        values = [f"{fixed(lo, 2)}–{fixed(hi, 2)}" for lo, hi in ranges]
        lines.append(f"| {venture.name} | {count}/{len(leaves)} | " + " | ".join(values) + " |")
    entered: dict[str, set[tuple[str, str]]] = {}
    for rating in rubric["ratings"]:
        entered.setdefault(rating["venture"], set()).add((rating["criterion"], rating["rating"]))
    seen: list[str] = []
    for venture in project.alternatives:
        twins = [
            other.name
            for other in project.alternatives
            if other.id != venture.id
            and other.name not in seen
            and entered.get(other.id) == entered.get(venture.id)
        ]
        if venture.name in seen or not twins:
            continue
        seen.extend([venture.name, *twins])
        names = " and ".join([venture.name, *twins])
        rated = len(entered.get(venture.id, ()))
        lines.extend(
            [
                "",
                (
                    f"{names} have the same draft rung on all {rated} rated criteria, so their "
                    "score bounds are identical. Award-date public evidence is too coarse for "
                    "this rubric to separate the teams. This is a finding about the evidence, "
                    "not an error."
                ),
            ]
        )
    lines.extend(
        [
            "",
            "## Rubric",
            "",
            "| Group | Criterion | Rungs from lowest to highest |",
            "| --- | --- | --- |",
        ]
    )
    for group in rubric["groups"]:
        for criterion in group["criteria"]:
            levels = " → ".join(criterion["levels"])
            lines.append(f"| {group['name']} | {criterion['name']} | {levels} |")
    lines.extend(["", "## Open ratings", ""])
    for venture in project.alternatives:
        missing = [leaf.name for leaf in leaves if (venture.id, leaf.id) not in index]
        lines.append(f"- **{venture.name}.** {', '.join(missing)}.")
    lines.append("")
    return "\n".join(lines)


def artifacts() -> dict[Path, str]:
    ledger = json.loads((CASE / "evidence.json").read_text(encoding="utf-8"))
    rubric = json.loads((HERE / "rubric.json").read_text(encoding="utf-8"))
    project, dossier = build_inputs(ledger, rubric)
    report = screening_report(
        project, dossier=dossier, generated_on=date.fromisoformat(ledger["reviewed_on"])
    )
    return {
        HERE / "project.json": to_json_text(project),
        HERE / "evidence.json": to_json_text(dossier),
        HERE / "assessment.md": assessment(project, rubric),
        CASE / "screening-report.html": report,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Check the files without writing them."
    )
    args = parser.parse_args()
    for path, content in artifacts().items():
        if args.check:
            if not path.is_file() or path.read_bytes() != content.encode("utf-8"):
                parser.exit(1, f"{path} is missing or stale. Run build.py to regenerate it.\n")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    print(
        "Velocity worked example and report verified." if args.check else "Wrote the Velocity case."
    )


if __name__ == "__main__":
    main()
