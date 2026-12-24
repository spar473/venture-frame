"""Build the current analyst screen. Frozen award-day/December examples are never edited."""

import argparse
import json
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from mcda_studio.domain.criteria import QualitativeValueFunction
from mcda_studio.domain.evidence import Claim, EvidenceDossier, Origin, Review, Source
from mcda_studio.domain.preferences import Elicitation, GroupElicitation, WeightProfile
from mcda_studio.domain.project import Project
from mcda_studio.domain.scales import Scale, ScaleType
from mcda_studio.methods.mavt.weighting import compute_weights
from mcda_studio.services import project_service as ps
from mcda_studio.services.number_text import fixed, percent
from mcda_studio.services.screening_report_service import screening_report
from mcda_studio.services.screening_summary_service import screening_summary
from mcda_studio.storage.json_repository import to_json_text

HERE = Path(__file__).resolve().parent
#: Owner-reviewed weight reasons and conviction (12 December 2026).
REASONS = HERE / "weight_reasons.json"
#: The owner's claim-by-claim review (15 December 2026) and the rubric v3 change log.
REVIEWS = HERE / "reviews.json"
OUT = HERE.parents[1] / "cases/5-velocity-100k-winners/analyst-2026"
TITLE = "Venture screening: Velocity winners (analyst assessment)"
SCOPE = (
    "Six 2025-2026 Velocity podium ventures, public information observed by 11 December 2026. "
    "Generalist New Zealand pre-seed/seed diligence mandate. Ratings are public-source judgements "
    "with the owner's review (not verified company facts); weights are illustrative weights, "
    "owner's reasons (not a partner's elicited preferences). "
    "Unknowns retain their original weight. Broad sector forecasts are context, not company TAM "
    "or a forecast of success. Proposed diligence actions are judgements, not numerical ranks. "
    "The author led Velocity's 2026 student committee; only public information is used. "
    "No ventures were contacted. The two cohorts have unequal time since award."
)


def build():
    inputs = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    reasons = json.loads(REASONS.read_text(encoding="utf-8"))["profiles"]
    cutoff = date.fromisoformat(inputs["snapshot_on"])
    project = Project(
        id=HERE.name,
        title=TITLE,
        description=SCOPE,
        decision_maker="Hypothetical generalist pre-seed / seed diligence team",
    )
    for venture in inputs["ventures"]:
        project = ps.add_alternative(
            project,
            venture["name"],
            alt_id=venture["id"],
            metadata={"screening": venture["screening"]},
        )
    criteria = {}
    for group in inputs["groups"]:
        project = ps.add_criterion(project, group["name"], crit_id=group["id"])
        for leaf in group["criteria"]:
            labels = leaf["levels"]
            criteria[leaf["id"]] = leaf
            project = ps.add_criterion(
                project,
                leaf["name"],
                parent_id=group["id"],
                crit_id=leaf["id"],
                scale=Scale(type=ScaleType.ORDINAL, labels=labels),
                value_function=QualitativeValueFunction(
                    mapping={label: i / 4 for i, label in enumerate(labels)}
                ),
            )
    project = project.model_copy(
        update={
            "weight_profiles": [
                WeightProfile(
                    id=key,
                    **profile,
                    elicitation=Elicitation(
                        elicited_by="Illustrative weights, owner's reasons",
                        elicited_on=cutoff,
                        conviction=reasons[key]["conviction"],
                        note=(
                            "Owner selected the generalist mandate. Illustrative weights, owner's "
                            "reasons: exact swing numbers are disclosed scenarios, not a partner "
                            "elicitation. Owner reviewed the reasons and set the conviction on "
                            "12 December 2026."
                        ),
                        groups=[
                            GroupElicitation(
                                parent_id=None if parent == "top" else parent, reasons=texts
                            )
                            for parent, texts in reasons[key]["reasons"].items()
                        ],
                    ),
                )
                for key, profile in inputs["profiles"].items()
            ]
        }
    )
    sources = {s["id"]: s for s in inputs["sources"]}
    if len(sources) != len(inputs["sources"]):
        raise ValueError("Duplicate source ID")
    for source in sources.values():
        for when in (source["published_on"], source["observed_on"]):
            if when and date.fromisoformat(when) > cutoff:
                raise ValueError(f"Source after cutoff: {source['id']}")
    reviewed = json.loads(REVIEWS.read_text(encoding="utf-8"))
    decisions = {d["id"]: d for d in reviewed["decisions"]}
    if len(decisions) != len(reviewed["decisions"]):
        raise ValueError("Duplicate review decision")
    reviewed_at = datetime.combine(
        date.fromisoformat(reviewed["reviewed_on"]), time(12), tzinfo=timezone(timedelta(hours=13))
    )
    rated = set()
    claims = []
    for rating in inputs["ratings"]:
        alt, criterion = rating["venture"], rating["criterion"]
        cell = (alt, criterion)
        if cell in rated or not 1 <= rating["rung"] <= 5 or not rating["sources"]:
            raise ValueError(f"Invalid rating: {cell}")
        rated.add(cell)
        levels = criteria[criterion]["levels"]
        label = levels[rating["rung"] - 1]
        decision = decisions.pop(f"{alt}:{criterion}", None)
        review = None
        if decision is not None:
            corrected = levels[decision["level"] - 1] if decision["status"] == "corrected" else None
            review = Review(
                status=decision["status"],
                reviewer=reviewed["reviewer"],
                reviewed_at=reviewed_at,
                corrected_value=corrected,
                note=decision.get("note", ""),
            )
            if decision["status"] == "rejected":
                raise ValueError(f"Rejected rating: move {cell} to the explicit unknowns")
            project = ps.set_performance(project, alt, criterion, corrected or label)
        else:
            project = ps.set_performance(project, alt, criterion, label)
        for number, source_id in enumerate(rating["sources"]):
            source = sources[source_id]
            when = source["published_on"] or source["observed_on"]
            claims.append(
                Claim(
                    id=f"{alt}-{criterion}-{number}",
                    alternative_id=alt,
                    criterion_id=criterion,
                    value=label,
                    unit=None,
                    source=Source(
                        name=source["title"],
                        reference=source["url"],
                        date=date.fromisoformat(when),
                        classification=source["classification"],
                        location=(
                            f"Published: {source['published_on'] or 'undated'}; "
                            f"observed: {source['observed_on']}"
                        ),
                        description="Judgement. " + rating["rationale"],
                    ),
                    origin=Origin(
                        kind="tool",
                        proposed_by="Public-information analyst screen",
                        tool_id="codex",
                    ),
                    # The engine accepts one claim per cell: the review sits on the rating's
                    # first source; further sources stay recorded as supporting drafts.
                    review=review if number == 0 else None,
                )
            )
    if decisions:
        raise ValueError(f"Review decisions for unrated cells: {sorted(decisions)}")
    opened = {(o["venture"], o["criterion"]) for o in inputs["open"]}
    every = {(a.id, leaf) for a in project.alternatives for leaf in project.tree().leaves()}
    if rated & opened or rated | opened != every or len(opened) != len(inputs["open"]):
        raise ValueError("Every cell needs exactly one rating or explicit unknown reason")
    if not all(o["reason"] for o in inputs["open"]):
        raise ValueError("Unknown without a reason")
    if not all(1 <= o.get("judgement_rung", 0) <= 5 for o in inputs["open"]):
        raise ValueError("Unknown without a judgement rung")
    dossier = EvidenceDossier(project_fingerprint=project.fingerprint(), claims=claims)
    return project, dossier, inputs


def judgement_reading(project, inputs):
    """The same model with each unknown filled by its disclosed analyst judgement rung.

    It is a second reading beside the evidence-only ranges, never a replacement for them.
    """
    levels = {leaf["id"]: leaf["levels"] for g in inputs["groups"] for leaf in g["criteria"]}
    for o in inputs["open"]:
        project = ps.set_performance(
            project,
            o["venture"],
            o["criterion"],
            levels[o["criterion"]][o["judgement_rung"] - 1],
        )
    return project


def artifacts():
    project, dossier, inputs = build()
    lines = [
        f"# {TITLE}",
        "",
        SCOPE,
        "",
        "[Current screening report](../../cases/5-velocity-100k-winners/analyst-2026/"
        "screening-report.html) · "
        "[Full commercial research](../../cases/5-velocity-100k-winners/december-2026/"
        "ANALYST-REVIEW.md) · "
        "[Design decisions](../../docs/design/velocity-analyst-screen.md)",
        "",
        "## Weights and results",
        "",
        "The fixed anchors map to 0, 0.25, 0.5, 0.75 and 1. Equal value spacing and the three "
        "profiles use illustrative weights, owner's reasons. Rubric v2 (11 December 2026) sets its rungs for "
        "pre-seed evidence, so a strong student or university venture can reach rung 5; "
        "rubric v3 (15 December 2026) rewrites the solution-advantage and buyer ladders, "
        "which bunched five of six ventures on one rung (change log in "
        "[reviews.json](reviews.json)). "
        "Unknown economics and opportunity are never a lowest-rung assumption: they keep "
        "their full weight as ranges, and a disclosed judgement rung gives a second reading. "
        "All nine criteria stay in every profile; no sector receives a bonus "
        "for its forecast growth.",
        "",
        "| Criterion | Generalist | Technical | Commercial |",
        "| --- | ---: | ---: | ---: |",
    ]
    weights = [
        compute_weights(project.tree(), p.judgements).global_ for p in project.weight_profiles
    ]
    for leaf in project.tree().leaves():
        lines.append(
            f"| {project.tree().node(leaf).name} | "
            + " | ".join(percent(w[leaf], 1) for w in weights)
            + " |"
        )
    for profile in project.weight_profiles:
        summary = screening_summary(
            project, project.analysis.model_copy(update={"weight_profile_id": profile.id})
        )
        assert summary.bounds is not None and summary.bounds.status == "available"
        lines.extend(
            [
                "",
                f"### {profile.name}",
                "",
                "| Venture | Entered ratings | Covered weight | Attainable score range | "
                "Guaranteed above |",
                "| --- | ---: | ---: | ---: | --- |",
            ]
        )
        names = {a.id: a.name for a in project.alternatives}
        for row in summary.bounds.rows:
            above = ", ".join(names[a] for a in row.above) or "None certified"
            lines.append(
                f"| {row.name} | {row.rated_cells}/{row.total_cells} | "
                f"{percent(row.covered_weight, 1)} | "
                f"{fixed(row.lower, 4)} to {fixed(row.upper, 4)} | {above} |"
            )
        lines.extend(["", summary.bounds.basis])
    judged = judgement_reading(project, inputs)
    lines.extend(
        [
            "",
            "## Judgement reading",
            "",
            "The same model with each unknown cell set to the analyst's disclosed judgement "
            "rung (listed under Explicit unknowns). It sits beside the evidence-only ranges "
            "above and does not replace them.",
            "",
            "| Venture | " + " | ".join(p.name for p in project.weight_profiles) + " |",
            "| --- | " + " | ".join("---:" for _ in project.weight_profiles) + " |",
        ]
    )
    values = {}
    for profile in project.weight_profiles:
        summary = screening_summary(
            judged, judged.analysis.model_copy(update={"weight_profile_id": profile.id})
        )
        assert summary.status == "available"
        values[profile.id] = {row.alternative_id: row.value for row in summary.rows}
    order = sorted(project.alternatives, key=lambda a: -values["generalist"][a.id])
    for alt in order:
        lines.append(
            f"| {alt.name} | "
            + " | ".join(fixed(values[p.id][alt.id], 4) for p in project.weight_profiles)
            + " |"
        )
    lines.extend(
        ["", "## Rubric", "", "Rungs run from 1 to 5; the same anchors apply to every venture.", ""]
    )
    for group in inputs["groups"]:
        for leaf in group["criteria"]:
            lines.extend(
                [
                    f"### {leaf['name']}",
                    "",
                    *[f"{i}. {level}" for i, level in enumerate(leaf["levels"], 1)],
                    "",
                ]
            )
    lines.extend(
        [
            "## Rating rationales",
            "",
            "Every entry is an analyst proposal that the owner reviewed claim by claim against "
            "its sources on 15 December 2026 ([reviews.json](reviews.json)): 40 accepted and "
            "2 corrected, not an independent review. The Rung column is the drafted rung; the "
            "dossier records each correction. A review sits on the rating's first source, "
            "because the engine accepts one claim per cell; a second source stays recorded as "
            "a supporting draft. Published self-reports are labelled in the dossier.",
            "",
            "| Venture | Criterion | Rung | Rationale | Sources |",
            "| --- | --- | ---: | --- | --- |",
        ]
    )
    names = {a.id: a.name for a in project.alternatives}
    sources = {s["id"]: s for s in inputs["sources"]}
    for r in inputs["ratings"]:
        refs = ", ".join(f"[{s}]({sources[s]['url']})" for s in r["sources"])
        lines.append(
            f"| {names[r['venture']]} | {project.tree().node(r['criterion']).name} | "
            f"{r['rung']} | {r['rationale']} | {refs} |"
        )
    lines.extend(["", "## Explicit unknowns", ""])
    for o in inputs["open"]:
        lines.append(
            f"- **{names[o['venture']]} / {project.tree().node(o['criterion']).name}:** "
            f"{o['reason']} Judgement rung: {o['judgement_rung']}."
        )
    lines.extend(
        [
            "",
            "## Open and reproduce",
            "",
            "In Projects, choose Examples… and add this analyst assessment. In Evidence, load "
            "[evidence.json](evidence.json). Results shows bounds at the selected profile and "
            "the commercial thesis, falsifier and next diligence request for all six. It does "
            "not invent a complete ranking. The report download retains those bounds and briefs.",
            "",
            "```sh",
            "python examples/velocity_100k_winners_analyst_2026/build.py",
            "python examples/velocity_100k_winners_analyst_2026/build.py --check",
            "```",
            "",
        ]
    )
    return {
        HERE / "project.json": to_json_text(project),
        HERE / "evidence.json": to_json_text(dossier),
        HERE / "README.md": "\n".join(lines),
        OUT / "screening-report.html": screening_report(
            project,
            dossier=dossier,
            generated_on=date.fromisoformat(inputs["snapshot_on"]),
            include_incomplete_bounds=True,
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, content in artifacts().items():
        if args.check:
            if not path.exists() or path.read_bytes() != content.encode("utf-8"):
                parser.exit(1, f"Stale analyst assessment: {path}\n")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    print(
        "Velocity analyst assessment verified."
        if args.check
        else "Wrote Velocity analyst assessment."
    )


if __name__ == "__main__":
    main()
