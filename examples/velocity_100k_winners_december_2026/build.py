"""Build the Velocity December 2026 snapshot and its all-winners view.

The award-day project is the starting point and is never changed. This builder copies it, adds the
Sector conditions group from inputs.json (dated sources only, every open cell given a reason),
applies the venture changes later evidence supports, and sets the weight profiles. The
all-winners view then uses the same rule as the award-day evidence view: keep the criteria rated
for every venture.

Sector conditions describe the market each venture faces at the snapshot date. They are not a
forecast of the venture's performance, its chance of success or returns.
"""

import argparse
import json
import runpy
from datetime import date
from pathlib import Path
from typing import Any

from mcda_studio.domain.criteria import QualitativeValueFunction
from mcda_studio.domain.evidence import Claim, EvidenceDossier, Origin, Source
from mcda_studio.domain.preferences import Elicitation, WeightProfile
from mcda_studio.domain.project import Project
from mcda_studio.domain.scales import Scale, ScaleType
from mcda_studio.services import project_service as ps
from mcda_studio.services.screening_report_service import screening_report
from mcda_studio.storage.json_repository import JsonProjectRepository, to_json_text

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent
SOURCE = EXAMPLES / "velocity_100k_winners"
VIEW_RULES = EXAMPLES / "velocity_100k_winners_evidence_only" / "build.py"
CASE = HERE.parents[1] / "cases" / "5-velocity-100k-winners"
OUT = CASE / "december-2026"
PROJECT_ID = "velocity_100k_winners_december_2026"
TITLE = "Velocity winners: December 2026 snapshot"
VIEW_ID = "velocity_100k_winners_december_2026_all_winners"
VIEW_DIR = EXAMPLES / VIEW_ID
VIEW_TITLE = "Velocity winners: December 2026 all-winners view"
ORIGIN = Origin(kind="tool", proposed_by="Case 5 December 2026 research", tool_id="claude-code")
DISCLOSURE = "Segment size is recorded as context in the research notes and is not scored."


def load_inputs() -> dict[str, Any]:
    return json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))


def source_date(source: dict[str, Any], cutoff: date) -> tuple[date, str]:
    """A source's date and how it is known. Undated pages use the observed date, and say so."""
    published = source.get("published_on")
    if published:
        when, how = date.fromisoformat(published), "published"
    else:
        when, how = date.fromisoformat(source["observed_on"]), "undated page; observed"
    if when > cutoff:
        raise ValueError(f"{source['id']} is dated after the snapshot ({when} > {cutoff}).")
    return when, how


def _claim(
    claim_id: str, alt: str, criterion: str, value: str, source: Source, origin: Origin
) -> Claim:
    return Claim(
        id=claim_id,
        alternative_id=alt,
        criterion_id=criterion,
        value=value,
        unit=None,
        source=source,
        origin=origin,
    )


def sector_cells(inputs: dict[str, Any], ventures: list[str]) -> None:
    """Every sector cell is either rated or open with a stated reason; never both, never silent."""
    criteria = [c["id"] for c in inputs["group"]["criteria"]]
    rated = {(r["venture"], r["criterion"]) for r in inputs["ratings"]}
    opened = {(o["venture"], o["criterion"]) for o in inputs["open"]}
    every = {(v, c) for v in ventures for c in criteria}
    if rated & opened or rated | opened != every or len(rated) != len(inputs["ratings"]):
        raise ValueError("Each sector cell must be rated once or left open with a reason.")


def profiles(source: Project, inputs: dict[str, Any]) -> list[WeightProfile]:
    by_id = {p.id: p for p in source.weight_profiles}
    out = []
    for key in ("technical", "commercial"):
        base = by_id[key]
        judgements = {**base.judgements, **inputs["profiles"][key]["judgements"]}
        out.append(WeightProfile(id=key, name=base.name, judgements=judgements))
    thin = inputs["profiles"]["thin_evidence"]
    leaf_source = {p.id: p for p in out}[thin["leaf_judgements_from"]]
    groups = set(thin["judgements"])
    leaves = {k: v for k, v in leaf_source.judgements.items() if k not in groups}
    out.append(
        WeightProfile(
            id="thin_evidence", name=thin["name"], judgements={**leaves, **thin["judgements"]}
        )
    )
    return out


def build_project(
    source: Project, dossier: EvidenceDossier, ledger: dict[str, Any], inputs: dict[str, Any]
) -> tuple[Project, EvidenceDossier]:
    cutoff = date.fromisoformat(inputs["snapshot_on"])
    ventures = source.alternative_ids()
    sector_cells(inputs, ventures)
    project = source.model_copy(
        update={"id": PROJECT_ID, "title": TITLE, "description": description(inputs)}, deep=True
    )
    group = inputs["group"]
    project = ps.add_criterion(project, group["name"], crit_id=group["id"])
    levels = {}
    for criterion in group["criteria"]:
        labels = criterion["levels"]
        levels[criterion["id"]] = labels
        project = ps.add_criterion(
            project,
            criterion["name"],
            parent_id=group["id"],
            crit_id=criterion["id"],
            scale=Scale(type=ScaleType.ORDINAL, labels=labels),
            value_function=QualitativeValueFunction(
                mapping={label: i / (len(labels) - 1) for i, label in enumerate(labels)}
            ),
        )
    project = project.model_copy(update={"weight_profiles": profiles(source, inputs)})

    sources = {s["id"]: s for s in inputs["sources"]}
    claims = list(dossier.claims)
    for rating in inputs["ratings"]:
        alt, criterion, value = rating["venture"], rating["criterion"], rating["rating"]
        if value not in levels[criterion]:
            raise ValueError(f"Unknown rung for {alt}/{criterion}: {value}")
        project = ps.set_performance(project, alt, criterion, value)
        backing = [(rating["source"], rating["rationale"], "")]
        for number, support in enumerate(rating["also_supported_by"], start=2):
            backing.append((support["source"], support["rationale"], f"-{number}"))
        for source_id, rationale, suffix in backing:
            entry = sources[source_id]
            when, how = source_date(entry, cutoff)
            location = f"{entry['publisher']} ({how} {when.isoformat()}). {entry['segment']}"
            claims.append(
                _claim(
                    f"{alt}-{criterion}{suffix}",
                    alt,
                    criterion,
                    value,
                    Source(
                        name=entry["title"],
                        reference=entry["url"],
                        date=when,
                        description=f"{rationale} Quality: {entry['quality']}",
                        location=location,
                    ),
                    ORIGIN,
                )
            )

    case_sources = {s["id"]: s for s in ledger["sources"]}
    for change in inputs["venture_changes"]:
        alt, criterion, value = change["venture"], change["criterion"], change["rating"]
        entry = case_sources[change["source"]]
        when = date.fromisoformat(entry["published_on"] or change["observed_on"])
        if when > cutoff:
            raise ValueError(f"{alt}/{criterion} rests on a source dated after the snapshot.")
        project = ps.set_performance(project, alt, criterion, value)
        claim_id = f"{alt}-{criterion}"
        claims = [c for c in claims if c.id != claim_id]
        claims.append(
            _claim(
                claim_id,
                alt,
                criterion,
                value,
                Source(
                    name=entry["title"],
                    reference=entry["url"],
                    date=when,
                    description=change["rationale"],
                    location=entry["scope"],
                ),
                ORIGIN,
            )
        )
    return project, EvidenceDossier(project_fingerprint=project.fingerprint(), claims=claims)


def evidence_bar(project: Project, inputs: dict[str, Any]) -> list[tuple[str, int, list[str]]]:
    """Per sector criterion: how many ventures have a rating, and why the others are open."""
    index = project.performance_index()
    names = {a.id: a.name for a in project.alternatives}
    out = []
    for criterion in inputs["group"]["criteria"]:
        rated = sum((alt, criterion["id"]) in index for alt in project.alternative_ids())
        reasons = [
            f"{names[o['venture']]}: {o['reason']}"
            for o in inputs["open"]
            if o["criterion"] == criterion["id"]
        ]
        out.append((criterion["name"], rated, reasons))
    return out


def description(inputs: dict[str, Any]) -> str:
    return (
        "The six Velocity winners at 4 December 2026: the award-day ratings, later venture "
        "evidence dated by the snapshot, and a Sector conditions group (segment growth, funding "
        f"climate, path-to-market burden). {inputs['scope']} {DISCLOSURE} The Thin-evidence "
        "screen profile is the owner's judgement, not a partner's. Award placement is not "
        "investment merit, and open cells stay open: a missing rating is never zero."
    )


def project_notes(project: Project, inputs: dict[str, Any]) -> list[str]:
    total = len(project.alternatives)
    lines = [inputs["scope"], DISCLOSURE]
    for name, rated, reasons in evidence_bar(project, inputs):
        if rated == total:
            lines.append(f"{name}: rated for all {total} winners, so it met the evidence bar.")
        else:
            lines.append(f"{name}: rated for {rated} of {total} winners; open for the rest.")
            lines.extend(reasons)
    lines.extend(inputs["not_used"])
    return lines


def build_view(
    project: Project, dossier: EvidenceDossier, inputs: dict[str, Any]
) -> tuple[Project, EvidenceDossier, list[str]]:
    rules = runpy.run_path(str(VIEW_RULES))
    criteria, ventures = rules["complete_case"](project)
    if ventures != project.alternative_ids():
        raise ValueError("The all-winners rule must keep every winner.")
    tree = project.tree()
    view = project.model_copy(update={"id": VIEW_ID, "title": VIEW_TITLE}, deep=True)
    for node in tree.all_ids():
        if (
            node in view.tree().all_ids()
            and not tree.is_leaf(node)
            and not any(leaf in criteria for leaf in tree.subtree_ids(node))
        ):
            view = ps.remove_criterion(view, node)
    for leaf in tree.leaves():
        if leaf not in criteria and leaf in view.tree().all_ids():
            view = ps.remove_criterion(view, leaf)
    for profile_id, groups in rules["strict_orders"](view).items():
        if groups:
            view = ps.set_elicitation(view, profile_id, Elicitation(groups=groups))
    names = {n.id: n.name for n in project.criteria}
    sector = [c["id"] for c in inputs["group"]["criteria"]]
    kept = [names[c] for c in sector if c in criteria]
    dropped = [names[c] for c in sector if c not in criteria]
    met = (
        "Sector criteria that met the evidence bar (rated for all six): "
        + (", ".join(kept) if kept else "none")
        + ". Left out: "
        + (", ".join(dropped) if dropped else "none")
        + ", because each lacks a rating for at least one winner (the report gives each reason)."
    )
    view = view.model_copy(
        update={
            "description": (
                "The December 2026 snapshot reduced to the criteria every winner has a rating "
                f"for, so all six winners appear. {met} {inputs['scope']} {DISCLOSURE} It is "
                "not a judgement of the teams, and award placement is not investment merit. "
                "Removed criteria pass their weight share to those that remain, so this is not "
                "the snapshot's full weighting."
            )
        }
    )
    claims = [
        c for c in dossier.claims if c.alternative_id in ventures and c.criterion_id in criteria
    ]
    derived = EvidenceDossier(project_fingerprint=view.fingerprint(), claims=claims)
    lines = [inputs["scope"], met, DISCLOSURE]
    for name, rated, reasons in evidence_bar(project, inputs):
        if rated < len(ventures):
            lines.append(f"{name} is left out: rated for {rated} of {len(ventures)} winners.")
            lines.extend(reasons)
    lowest = {n.id: n.scale.labels[0] for n in view.criteria if n.scale is not None}
    index = view.performance_index()
    floor = [
        alt.name
        for alt in view.alternatives
        if all(index[(alt.id, leaf)] == lowest[leaf] for leaf in view.tree().leaves())
    ]
    if floor:
        lines.append(
            f"{rules['_join'](floor)} score 0 because every kept rating is the lowest rung: a "
            "low score on existing ratings, not a missing value."
        )
    lines.append(
        "It is not a judgement of the teams, and award placement is not investment merit. "
        "Removed criteria pass their weight share to those that remain."
    )
    return view, derived, lines


def artifacts() -> dict[Path, str]:
    repository = JsonProjectRepository()
    source = repository.load(SOURCE / "project.json")
    dossier = EvidenceDossier.model_validate_json((SOURCE / "evidence.json").read_bytes())
    ledger = json.loads((CASE / "evidence.json").read_text(encoding="utf-8"))
    inputs = load_inputs()
    generated = date.fromisoformat(inputs["snapshot_on"])
    project, evidence = build_project(source, dossier, ledger, inputs)
    view, view_evidence, view_notes = build_view(project, evidence, inputs)
    return {
        HERE / "project.json": to_json_text(project),
        HERE / "evidence.json": to_json_text(evidence),
        VIEW_DIR / "project.json": to_json_text(view),
        VIEW_DIR / "evidence.json": to_json_text(view_evidence),
        OUT / "screening-report.html": screening_report(
            project, dossier=evidence, generated_on=generated, notes=project_notes(project, inputs)
        ),
        OUT / "all-winners-report.html": screening_report(
            view, dossier=view_evidence, generated_on=generated, notes=view_notes
        ),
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
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    print(
        "Velocity December 2026 snapshot verified."
        if args.check
        else "Wrote the December 2026 snapshot."
    )


if __name__ == "__main__":
    main()
