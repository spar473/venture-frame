"""Build the Velocity all-winners evidence view: the criteria every winner has a rating for.

Everything comes from the main Velocity example. Nothing is typed in here: the kept criteria and
ventures follow the rule below, ratings and swing judgements are the main project's, and the
stated order of a sibling group is recorded only where that profile's swing ratings put its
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
from mcda_studio.services.number_text import percent
from mcda_studio.services.screening_report_service import screening_report
from mcda_studio.storage.json_repository import JsonProjectRepository, to_json_text

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "velocity_100k_winners"
CASE = HERE.parents[1] / "cases" / "5-velocity-100k-winners"
PROJECT_ID = "velocity_100k_winners_evidence_only"
TITLE = "Velocity winners: all-winners evidence view"
LEFT_OUT = "traction and market size, founder expertise and differentiation"
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def complete_case(project: Project) -> tuple[list[str], list[str]]:
    """Criteria first, then ventures.

    A criterion is kept when every venture has a rating for it. A venture is kept when it has a
    rating for every kept criterion, which every venture does by construction. Every cell left is
    an entered rating, and no winner is dropped.
    """
    index = project.performance_index()
    leaves = project.tree().leaves()
    alternatives = project.alternative_ids()
    criteria = [leaf for leaf in leaves if all((alt, leaf) in index for alt in alternatives)]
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


def framing(kept: int, total: int, criteria: int) -> str:
    """What the view is, in words that follow the counts."""
    if kept == total:
        return (
            f"It ranks all {WORDS[total]} winners on the {WORDS[criteria]} criteria every winner "
            "has award-day evidence for; it is not a judgement of the teams."
        )
    return (
        f"It ranks {WORDS[kept]} of the {WORDS[total]} winners, so it is not a ranking of all "
        "of them, and it is not a judgement of the teams."
    )


def description(source: Project, waiting: list[dict[str, str]]) -> str:
    criteria, ventures = complete_case(source)
    text = (
        "A demonstration of the workflow on the Velocity ratings that public award-day sources "
        "support. "
        + framing(len(ventures), len(source.alternatives), len(criteria))
        + f" The rule keeps the criteria rated for every venture, so every winner with a rating "
        f"on each of them appears, at the cost of leaving out {LEFT_OUT}. "
    )
    if len(ventures) == len(source.alternatives):
        text = text.replace(
            "so every winner with a rating on each of them appears",
            f"so all {WORDS[len(ventures)]} winners appear",
        )
    text += (
        "Award placement is not investment merit. Removing groups and criteria moves their "
        "weight share to those that remain, so this is not the case's full weighting."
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
            "description": description(source, not_ranked(source, ledger)),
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


def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def notes(project: Project, waiting: list[dict[str, str]]) -> list[str]:
    names = {alt.id: alt.name for alt in project.alternatives}
    shares = ranking_only_shares(project)
    lowest = {n.id: n.scale.labels[0] for n in project.criteria if n.scale is not None}
    index = project.performance_index()
    floor = [
        alt.name
        for alt in project.alternatives
        if all(index[(alt.id, leaf)] == lowest[leaf] for leaf in project.tree().leaves())
    ]
    lines = [
        "All-winners evidence view: a workflow demonstration on the ratings that public "
        "award-day sources support. "
        + framing(len(project.alternatives), len(project.alternatives) + len(waiting), len(lowest)),
        "Kept: the criteria rated for every venture, so "
        + (
            f"all {WORDS[len(project.alternatives)]} winners appear"
            if not waiting
            else "every winner with those ratings appears"
        )
        + f", at the cost of leaving out {LEFT_OUT}.",
        "Award placement is not investment merit. Removed groups and criteria pass their weight "
        "share to those that remain, so this is not the case's full weighting.",
    ]
    if floor:
        lines.append(
            f"{_join(floor)} score 0 because every kept rating is the lowest rung: a low score "
            "on existing ratings, not a missing value."
        )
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
    section = {n.id: n.name for n in project.criteria}
    any_shares = False
    for profile in project.weight_profiles:
        first = shares[profile.id]
        if first is None:
            lines.append(
                f"{profile.name}: every group of two or more criteria has tied swing ratings, so "
                "there is no strict order to vary; only the stated weights apply."
            )
            continue
        any_shares = True
        listed = "; ".join(f"{names[alt]} {percent(share, 0)}" for alt, share in first.items())
        lines.append(
            f"{profile.name}, Ranking only proposal: first-place share of draws, ties counted "
            f"for each: {listed}. Not probabilities of success."
        )
        groups = profile.elicitation.groups if profile.elicitation else []
        varied = _join(
            [
                "the top-level split"
                if g.parent_id is None
                else f"the {section[g.parent_id]} split"
                for g in groups
            ]
        )
        lines.append(
            f"{profile.name}: only {varied} "
            + (
                "have strictly ordered swing ratings, so only they vary"
                if len(groups) > 1
                else "has strictly ordered swing ratings, so only it varies"
            )
            + "; every other weight stays as stated."
        )
    if any_shares:
        lines.append(
            "These shares use the Judgement tab's Ranking only weight proposal (every split that "
            "keeps the stated order). The project stores no weight uncertainty, so the "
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
