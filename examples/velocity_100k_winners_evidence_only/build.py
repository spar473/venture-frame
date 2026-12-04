"""Build the Velocity evidence-only view: the complete-case part of the Velocity project.

Everything comes from the main Velocity example. Nothing is typed in here: the kept criteria and
ventures follow the complete-case rule below, ratings and swing judgements are the main project's,
and the stated order of a sibling group is recorded only where that profile's swing ratings put its
children in a strict order (the engine allows no ties in a ranking).
"""

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.domain.preferences import AnalysisConfiguration, Elicitation, GroupElicitation
from mcda_studio.domain.project import Project
from mcda_studio.services import project_service as ps
from mcda_studio.services.elicitation_service import elicitation_preview
from mcda_studio.services.screening_report_service import screening_report
from mcda_studio.storage.json_repository import JsonProjectRepository, to_json_text

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "velocity_100k_winners"
CASE = HERE.parents[1] / "cases" / "5-velocity-100k-winners"
PROJECT_ID = "velocity_100k_winners_evidence_only"
TITLE = "Velocity winners: evidence-only view"


def complete_case(project: Project) -> tuple[list[str], list[str]]:
    """Criteria first, then ventures.

    A criterion is kept when more than half the ventures have a rating for it. A venture is kept
    when it has a rating for every kept criterion. Every cell left is an entered rating.
    """
    index = project.performance_index()
    leaves = project.tree().leaves()
    alternatives = project.alternative_ids()
    criteria = [
        leaf
        for leaf in leaves
        if 2 * sum((alt, leaf) in index for alt in alternatives) > len(alternatives)
    ]
    ventures = [alt for alt in alternatives if all((alt, leaf) in index for leaf in criteria)]
    return criteria, ventures


def not_ranked(source: Project, ledger: dict[str, Any]) -> list[dict[str, str]]:
    """The winners left out of the view, each with what it lacks and what the case would ask next.

    Names, missing cells, the diligence question and the evidence request all come from the main
    project and the case ledger.
    """
    criteria, ventures = complete_case(source)
    index = source.performance_index()
    names = {node.id: node.name for node in source.criteria}
    snapshots = {c["year"]: c["snapshot_on"] for c in ledger["cohorts"]}
    entries = {v["id"]: v for v in ledger["ventures"]}
    out = []
    for alt in source.alternatives:
        if alt.id in ventures:
            continue
        entry = entries[alt.id]
        later = next((c["later_name"] for c in entry["claims"] if "later_name" in c), None)
        display = (
            alt.name
            if later is None
            else f"{alt.name} (later {later}; the rename is a follow-up lead)"
        )
        out.append(
            {
                "name": alt.name,
                "display": display,
                "missing": "; ".join(names[c] for c in criteria if (alt.id, c) not in index),
                "question": entry["question"],
                "request": entry["request"],
                "snapshot": snapshots[entry["year"]],
            }
        )
    return out


def strict_orders(project: Project) -> dict[str, list[GroupElicitation]]:
    """Per profile, the groups whose swing ratings are all different, best first."""
    tree = project.tree()
    parents: list[str | None] = [None, *(i for i in tree.all_ids() if not tree.is_leaf(i))]
    orders: dict[str, list[GroupElicitation]] = {}
    for profile in project.weight_profiles:
        groups = []
        for parent in parents:
            children = tree.child_ids(parent)
            ratings = [profile.judgements[c] for c in children]
            if len(children) >= 2 and len(set(ratings)) == len(ratings):
                order = sorted(children, key=lambda c: -profile.judgements[c])
                groups.append(GroupElicitation(parent_id=parent, order=order))
        orders[profile.id] = groups
    return orders


def description(waiting: list[dict[str, str]]) -> str:
    text = (
        "A demonstration of the workflow on the Velocity ratings that public award-day sources "
        "support: only the criteria and ventures for which every cell has an entered rating. "
    )
    text += (
        "It is not a ranking of the six winners, it leaves out traction and market size, and "
        "award placement is not investment merit. "
        if waiting
        else "It is a ranking on award-day evidence only, not of the teams, it leaves out "
        "traction and market size, and award placement is not investment merit. "
    )
    text += (
        "Removing groups moves their weight share to the groups that remain, so this is not the "
        "case's full weighting."
    )
    for item in waiting:
        text += f" Not ranked yet: {item['display']}, with no rating yet for {item['missing']}."
    return text


def build(
    source: Project, dossier: EvidenceDossier, ledger: dict[str, Any]
) -> tuple[Project, EvidenceDossier]:
    criteria, ventures = complete_case(source)
    tree = source.tree()
    project = source.model_copy(
        update={
            "id": PROJECT_ID,
            "title": TITLE,
            "description": description(not_ranked(source, ledger)),
        },
        deep=True,
    )
    for alt in source.alternative_ids():
        if alt not in ventures:
            project = ps.remove_alternative(project, alt)
    # A group left with no kept criterion goes as a whole; then the remaining dropped leaves.
    for node in tree.all_ids():
        if (
            node in project.tree().all_ids()
            and not tree.is_leaf(node)
            and not any(leaf in criteria for leaf in tree.subtree_ids(node))
        ):
            project = ps.remove_criterion(project, node)
    for leaf in tree.leaves():
        if leaf not in criteria and leaf in project.tree().all_ids():
            project = ps.remove_criterion(project, leaf)
    for profile_id, groups in strict_orders(project).items():
        if groups:
            project = ps.set_elicitation(project, profile_id, Elicitation(groups=groups))
    claims = [
        claim
        for claim in dossier.claims
        if claim.alternative_id in ventures and claim.criterion_id in criteria
    ]
    derived = EvidenceDossier(project_fingerprint=project.fingerprint(), claims=claims)
    return project, derived


def ranking_only_shares(project: Project) -> dict[str, dict[str, float] | None]:
    """First-place shares under each profile's ranking-only proposal (None: no proposal)."""
    shares: dict[str, dict[str, float] | None] = {}
    for profile in project.weight_profiles:
        configuration = AnalysisConfiguration(weight_profile_id=profile.id)
        preview = elicitation_preview(project, configuration)
        ranking = next((p for p in preview.previews if p.mode == "ranking"), None)
        shares[profile.id] = (
            None
            if ranking is None
            else {row.alternative_id: row.first.share for row in ranking.robustness.rows}
        )
    return shares


def notes(project: Project, waiting: list[dict[str, str]]) -> list[str]:
    names = {alt.id: alt.name for alt in project.alternatives}
    shares = ranking_only_shares(project)
    lines = [
        "Evidence-only view: a workflow demonstration on the ratings that public award-day "
        "sources support. "
        + (
            "It is not a ranking of the six winners and leaves out traction and market size. "
            if waiting
            else "It is a ranking on award-day evidence only, not of the teams, and leaves out "
            "traction and market size. "
        )
        + "Award placement is not investment merit; nothing here judges the teams.",
        "Kept: criteria rated for more than half the ventures, then ventures rated on every kept "
        "criterion. Removed groups pass their weight share to the groups that remain, so this is "
        "not the case's full weighting.",
    ]
    for item in waiting:
        lines.append(
            f"Not ranked yet: {item['display']}. No rating yet for: {item['missing']}. The engine "
            "ranks only complete rows, and a missing rating is never zero."
        )
        lines.append(f"The case's diligence question for {item['name']}: {item['question']}")
        lines.append(
            f"Evidence to request: {item['request']} A new rating needs a public source dated "
            f"by {item['snapshot']}."
        )
    for profile in project.weight_profiles:
        first = shares[profile.id]
        if first is None:
            lines.append(
                f"{profile.name}: every group of two or more criteria has tied swing ratings, so "
                "there is no strict order to vary; only the stated weights apply."
            )
        else:
            listed = "; ".join(f"{names[alt]} {share:.0%}" for alt, share in first.items())
            lines.append(
                f"{profile.name}, Ranking only proposal: first-place share of draws, ties counted "
                f"for each: {listed}. Not probabilities of success."
            )
            lines.append(
                "These shares use the Judgement tab's Ranking only weight proposal (every split "
                "that keeps the stated order). The project stores no weight uncertainty, so the "
                "decision-confidence sections below show none."
            )
    return lines


def artifacts() -> dict[Path, str]:
    repository = JsonProjectRepository()
    source = repository.load(SOURCE / "project.json")
    dossier = EvidenceDossier.model_validate_json((SOURCE / "evidence.json").read_bytes())
    ledger = json.loads((CASE / "evidence.json").read_text(encoding="utf-8"))
    project, derived = build(source, dossier, ledger)
    report = screening_report(
        project,
        dossier=derived,
        generated_on=date.fromisoformat(ledger["reviewed_on"]),
        notes=notes(project, not_ranked(source, ledger)),
    )
    return {
        HERE / "project.json": to_json_text(project),
        CASE / "evidence-only-report.html": report,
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
        "Velocity evidence-only view verified." if args.check else "Wrote the evidence-only view."
    )


if __name__ == "__main__":
    main()
