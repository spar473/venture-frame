"""The alternative brief: one self-contained HTML page about one alternative.

It gathers what the project already records about a single alternative into the order a review
committee reads it: the reading under each weight profile, the recorded decision (only if a person
recorded one), the largest contributions, the rating and evidence for every scored criterion with
the reason for its weight, what could change the reading, the open questions and the evidence
quality. Every number comes from an existing Python service; nothing is computed or inferred here,
and nothing recommends an option. A product supplies its own wording (title, framing, and the
topics it does not assess) through :class:`BriefWording`; the engine's defaults are generic.

Like the screening report it has inline CSS only, prints to A4 and carries no wall-clock time.
"""

import json
import re
from datetime import date
from typing import Annotated

from pydantic import Field, field_validator

from mcda_studio import __version__
from mcda_studio.domain.common import DomainModel
from mcda_studio.domain.decision import DecisionRecord
from mcda_studio.domain.errors import McdaError, ModelStructureError
from mcda_studio.domain.evidence import Claim, EvidenceDossier
from mcda_studio.domain.measurements import Measurement
from mcda_studio.domain.preferences import AnalysisConfiguration, WeightProfile
from mcda_studio.domain.project import Project
from mcda_studio.domain.scales import ScaleType
from mcda_studio.methods.mavt.weighting import compute_weights
from mcda_studio.services import decision_record_service, evidence_service, feasibility_service
from mcda_studio.services.decision_record_service import DecisionRecordV2
from mcda_studio.services.number_text import nonzero, percent
from mcda_studio.services.questions_service import open_questions
from mcda_studio.services.screening_report_service import (
    CSS,
    _as_of,
    _closest_change,
    _digest,
    _e,
    _mandate,
    _mandate_text,
    _n,
    _share_text,
    _table,
    _usable,
    scenario_line,
)
from mcda_studio.services.screening_robustness_service import screening_robustness
from mcda_studio.services.screening_summary_service import (
    RequirementStatus,
    ScreeningSummary,
    screening_summary,
)

BRIEF_VERSION = 1
#: Open questions listed for the alternative; the total is always stated.
QUESTIONS_SHOWN = 10
#: Largest contributions listed as the main reasons for its reading.
TOP_CONTRIBUTIONS = 3
#: Neutral words for the evidence tags; a product may supply its own (``BriefWording``).
TAG_TEXT = {
    "independent": "Independent source",
    "self_reported": "Self-reported",
    "judgement": "Judgement",
    "unreviewed": "Unreviewed draft",
    "differs": "Differs from review",
    "unknown": "Unknown",
}
#: What each tag means, in the order the legend prints them. The legend names a tag with
#: ``BriefWording.tag_text``, the same words the tag itself carries.
TAG_MEANING = {
    "independent": "a person accepted an independent source",
    "self_reported": "a person accepted the company's own statement",
    "judgement": "the rater's reading where public evidence is thin",
    # A rating takes its weakest claim's tag, so other claims for it may well be reviewed.
    "unreviewed": "at least one claim for this rating has not been reviewed by a person yet, "
    "or it has none",
    "unknown": "no rating",
    "differs": "a person's review settled on another value",
}
#: The analyst assessment fields a project may keep in ``alternative.metadata["screening"]``.
ASSESSMENT = {
    "thesis": "Thesis",
    "evidence": "Published evidence",
    "risk": "Main falsifier",
    "action": "Proposed diligence action",
    "request": "Evidence to request",
}
BRIEF_CSS = (
    CSS
    + """
.tag { display: inline-block; border: 0.75pt solid #555; border-radius: 3pt; padding: 0 3pt;
  font-size: 8pt; white-space: nowrap; }
.tag.unknown, .tag.unreviewed { border-style: dashed; }
td .muted { display: block; }
"""
)


class BriefWording(DomainModel):
    """A product's words for the brief. The defaults are domain-neutral."""

    title: str = Field(default="Alternative brief", min_length=1, max_length=80)
    #: One plain statement printed first in "Read this first" (what the page is and is not).
    framing: str = Field(default="", max_length=300)
    #: Topics the project records nothing about, each printed as "Not assessed".
    not_assessed: list[str] = Field(default_factory=list, max_length=12)
    #: The product's words for some evidence tags, by tag id; the rest keep the neutral words.
    tag_labels: dict[str, Annotated[str, Field(min_length=1, max_length=40)]] = Field(
        default_factory=dict
    )

    @field_validator("tag_labels")
    @classmethod
    def _known_tags(cls, labels: dict[str, str]) -> dict[str, str]:
        unknown = sorted(set(labels) - set(TAG_TEXT))
        if unknown:
            raise ValueError(f"unknown evidence tags: {', '.join(unknown)}")
        return labels

    def tag_text(self, tag: str) -> str:
        return self.tag_labels.get(tag, TAG_TEXT[tag])


def _measurement(project: Project, criterion_id: str, value: Measurement | None) -> str:
    if value is None:
        return "Unknown"
    node = project.tree().node(criterion_id)
    scale = node.scale
    if isinstance(value, str):
        if scale is not None and scale.type == ScaleType.ORDINAL and value in scale.labels:
            return f"{value} (level {scale.labels.index(value) + 1} of {len(scale.labels)})"
        return value
    unit = f" {scale.unit}" if scale is not None and scale.unit else ""
    return f"{_n(value)}{unit}"


def _sources(claims: list[Claim]) -> str:
    if not claims:
        return '<span class="muted">No claim recorded</span>'
    seen: dict[tuple[str, str], str] = {}
    for claim in claims:
        source = claim.source
        key = (source.name, source.date.isoformat())
        stale = " (outdated)" if claim.outdated else ""
        seen.setdefault(key, f"{_e(source.name)}, {_e(source.date.isoformat())}{stale}")
    return "<br>".join(seen.values())


def _reason(profile: WeightProfile, parent_id: str | None, child_id: str) -> str:
    if profile.elicitation is None:
        return ""
    for group in profile.elicitation.groups:
        if group.parent_id == parent_id and child_id in group.reasons:
            return group.reasons[child_id]
    return ""


def _decision_html(
    project: Project,
    alternative_id: str,
    record: DecisionRecordV2 | DecisionRecord | None,
    names: dict[str, str],
) -> list[str]:
    if record is None:
        return [
            "<p><strong>No decision recorded.</strong> This page states no recommendation; a "
            "recommendation appears here only when a person records a decision.</p>"
        ]
    inspection = decision_record_service.inspect(project, record)
    recorded = record.project
    another = recorded.id != project.id
    if another:  # the same IDs can stand for other alternatives there, so use the record's names
        names = {a.id: a.name for a in recorded.alternatives}
    out: list[str] = []
    if another:
        out.append(
            f"<p><strong>This record belongs to another project:</strong> {_e(recorded.title)} "
            f"(ID {_e(recorded.id)}). It is not a decision about the project on this page.</p>"
        )
    if isinstance(record, DecisionRecordV2):
        details = record.decision
        owner, when, rationale = details.owner, details.date, details.rationale
        considered = alternative_id in details.alternatives_considered
        if details.outcome == "deferred":
            outcome = "Deferred: no alternative was selected."
        elif details.selected_alternative_id == alternative_id:
            outcome = f"Selected: {names.get(alternative_id, alternative_id)}."
        else:
            chosen = details.selected_alternative_id or ""
            outcome = f"Another alternative was selected: {names.get(chosen, chosen)}."
        if not considered:
            outcome += " This alternative was not among those considered."
        assumptions, triggers = details.unresolved_assumptions, details.review_triggers
    else:
        draft = record.decision
        owner, when, rationale = draft.owner, draft.date, draft.rationale
        chosen = draft.chosen_alternative_id
        outcome = (
            f"Selected: {names.get(alternative_id, alternative_id)}."
            if chosen == alternative_id
            else f"Another alternative was selected: {names.get(chosen, chosen)}."
        )
        assumptions, triggers = draft.unresolved_assumptions, draft.review_triggers
    out.append(
        f"<p><strong>Recorded decision:</strong> {_e(outcome)} "
        f'<span class="muted">Recorded by {_e(owner)} on {_e(when.isoformat())}.</span></p>'
    )
    out.append(f"<p><strong>Rationale:</strong> {_e(rationale)}</p>")
    if assumptions:
        out.append(
            "<p><strong>Unresolved assumptions:</strong></p><ul>"
            + "".join(f"<li>{_e(a)}</li>" for a in assumptions)
            + "</ul>"
        )
    if triggers:
        out.append(
            "<p><strong>Review triggers:</strong></p><ul>"
            + "".join(f"<li>{_e(t)}</li>" for t in triggers)
            + "</ul>"
        )
    if not inspection.current_project_matches and not another:
        out.append(
            '<p class="muted">The decision was recorded against another revision of the project; '
            "the readings above are from the current revision.</p>"
        )
    return out


class BriefThesis(DomainModel):
    """A person's thesis for one alternative, written outside the project and signed."""

    text: str = Field(min_length=1, max_length=2000)
    author: str = Field(min_length=1, max_length=120)
    recorded_on: date


def _requirement_status(project: Project, alternative_id: str) -> RequirementStatus | None:
    """The alternative's own mandate check, which needs no ranking, so a rating missing anywhere
    in the project never hides a failed requirement. ``None`` when the requirements have errors."""
    if not project.requirements or not feasibility_service.validate_requirements(project).ok:
        return None
    checked = next(
        a
        for a in feasibility_service.check_feasibility(project).alternatives
        if a.alternative_id == alternative_id
    )
    return RequirementStatus(status=checked.status, failed=checked.failed, unknown=checked.unknown)


def _contributions_not_shown(
    readings: list[tuple[WeightProfile, ScreeningSummary]],
) -> list[str]:
    """Why the largest contributions are absent, once per reason; profiles are named only when
    the reason does not hold for all of them."""
    by_reason: dict[str, list[str]] = {}
    for profile, summary in readings:
        if summary.status == "available":
            continue
        # Any other reason is already stated, per profile, in the Snapshot above.
        reason = (
            "they need a full ranking, and some ratings in this project are unknown."
            if set(summary.issue_codes) == {"MISSING_MEASUREMENT"}
            else "they need a full ranking, and it is unavailable (see Snapshot)."
        )
        by_reason.setdefault(reason, []).append(profile.name)
    return [
        "Largest contributions are not shown"
        + ("" if len(profiles) == len(readings) else f" under {', '.join(profiles)}")
        + f": {reason}"
        for reason, profiles in by_reason.items()
    ]


def alternative_brief(
    project: Project,
    alternative_id: str,
    configuration: AnalysisConfiguration | None = None,
    dossier: EvidenceDossier | None = None,
    decision: DecisionRecordV2 | DecisionRecord | None = None,
    profile_ids: list[str] | None = None,
    generated_on: date | None = None,
    wording: BriefWording | None = None,
    *,
    thesis: BriefThesis | None = None,
) -> str:
    """The brief for one alternative of one project revision. Read-only; the same inputs give
    the same bytes. A decision record is verified before it is shown, and refused if it fails.
    A ``thesis`` given here is shown with its author and date, in place of any thesis stored in
    the alternative's metadata; it never changes the project or its fingerprint."""
    words = wording or BriefWording()
    names = {a.id: a.name for a in project.alternatives}
    if alternative_id not in names:
        raise ModelStructureError(f"Unknown alternative: {alternative_id}")
    requested = (configuration or project.analysis).model_copy(deep=True)
    scenario = project.resolve_scenario(requested)
    known = {p.id: p for p in project.weight_profiles}
    chosen = list(dict.fromkeys(profile_ids)) if profile_ids else list(known)
    if any(p not in known for p in chosen):
        raise ModelStructureError("A requested weight profile does not exist.")
    if not chosen:
        raise ModelStructureError("A brief needs at least one weight profile.")
    profiles = [known[p] for p in chosen]
    usable = _usable(project, dossier)
    tree = project.tree()
    alternative = next(a for a in project.alternatives if a.id == alternative_id)
    name = alternative.name
    classes = {c.id: c.name for c in (project.sorting.classes if project.sorting else [])}
    requirement_names = {r.id: r.name for r in project.requirements or []}
    readings: list[tuple[WeightProfile, ScreeningSummary]] = [
        (
            p,
            screening_summary(
                project, requested.model_copy(update={"weight_profile_id": p.id}), usable
            ),
        )
        for p in profiles
    ]
    weights = {p.id: compute_weights(tree, p.judgements).global_ for p in profiles}
    assessment = alternative.metadata.get("screening")
    analyst = assessment if isinstance(assessment, dict) else {}

    body: list[str] = [
        f"<h1>{_e(words.title)}: {_e(name)}</h1>",
        f'<p class="muted">{_e(project.title)}</p>',
    ]
    meta = [f"<strong>Latest source date:</strong> {_e(_as_of(usable))}"]
    if project.decision_maker:
        meta.insert(0, f"<strong>Decision maker:</strong> {_e(project.decision_maker)}")
    if generated_on is not None:
        meta.append(f"<strong>Generated on:</strong> {_e(generated_on.isoformat())}")
    body.append("<p>" + " · ".join(meta) + "</p>")
    if scenario is not None:
        body.append(scenario_line(scenario))
    lines = [words.framing] if words.framing else []
    lines += [
        "Every number on this page comes from the project's own analyses; nothing is estimated "
        "for the page.",
        "A recommendation appears only when a person has recorded a decision.",
        "A value is a preference value under the stated weights, never a probability or a "
        "forecast.",
    ]
    statement = f'<p class="statement">{_e(project.description)}</p>' if project.description else ""
    body.append(
        f'<div class="disclaimer">{statement}<strong>Read this first</strong><ul>'
        + "".join(f"<li>{_e(line)}</li>" for line in lines)
        + "</ul></div>"
    )

    # Used only where the ranking, and so the summary row that carries this, is unavailable.
    mandate = _requirement_status(project, alternative_id)

    # 1. Snapshot: the reading under each profile, then the recorded decision
    body.append("<h2>Snapshot</h2>")
    rows: list[list[str]] = []
    unavailable: list[str] = []
    for profile, summary in readings:
        if summary.status == "available":
            row = next(r for r in summary.rows if r.alternative_id == alternative_id)
            bands = screening_robustness(
                project, requested.model_copy(update={"weight_profile_id": profile.id})
            )
            band = next(
                (b for b in bands.rows if b.alternative_id == alternative_id and bands.available),
                None,
            )
            rows.append(
                [
                    _e(profile.name),
                    f"{_e(row.rank)} of {len(summary.rows)}",
                    _e(nonzero(row.value, 3)),
                    _e(row.class_name or "no classes"),
                    _e(f"{band.rank_low}–{band.rank_high}") if band else "not available",
                    _share_text(band.first) if band else "not available",
                    _e(_mandate(row, requirement_names)) if project.requirements else "none stated",
                ]
            )
            continue
        bounds = summary.bounds
        bound = (
            next((b for b in bounds.rows if b.alternative_id == alternative_id), None)
            if bounds is not None and bounds.status == "available"
            else None
        )
        if bound is None:
            unavailable.append(f"{profile.name}: {summary.reason}")
            continue
        missing = len(bound.missing_criteria)
        gaps = f"{missing} rating{'s' if missing != 1 else ''} unknown"
        if not missing and bounds is not None and any(b.missing_criteria for b in bounds.rows):
            gaps = "all rated; others have unknown ratings"
        rows.append(
            [
                _e(profile.name),
                "no single order",
                _e(f"{nonzero(bound.lower, 3)}–{nonzero(bound.upper, 3)}"),
                _e(gaps),
                "not available",
                "not available",
                _e(_mandate_text(mandate, requirement_names))
                if project.requirements
                else "none stated",
            ]
        )
    if rows:
        body.append(
            _table(
                [
                    ("Profile", False),
                    ("Rank", False),
                    ("Value", True),
                    ("Class", False),
                    ("80% rank band", False),
                    ("First place", False),
                    ("Mandate", False),
                ],
                rows,
            )
        )
        body.append(
            '<p class="muted">Each profile is a separate reading; none is combined. A value range '
            "is the attainable range while ratings are unknown. The 80% rank band is the shortest "
            "run of ranks that holds 80% of draws; it and first place come from the same SMAA-2 "
            "draws as the screening report.</p>"
        )
    body.extend(f"<p>{_e(line)}</p>" for line in unavailable)
    if not rows and project.requirements:  # no table, so no Mandate column to carry it
        text = _mandate_text(mandate, requirement_names)
        body.append(f"<p><strong>Mandate:</strong> {_e(text)}</p>")
    body.extend(_decision_html(project, alternative_id, decision, names))

    # 2. Thesis (only when one is recorded) and main contributions
    stored = analyst.get("thesis")
    if thesis is not None:
        body.append("<h2>Thesis and main contributions</h2>")
        by = f"{thesis.author}, {thesis.recorded_on.day} {thesis.recorded_on:%B %Y}"
        body.append(f"<p><strong>Thesis</strong> by {_e(by)}: {_e(thesis.text)}</p>")
    elif isinstance(stored, str):
        body.append("<h2>Thesis and main contributions</h2>")
        body.append(f"<p><strong>Thesis:</strong> {_e(stored)}</p>")
    else:
        body.append("<h2>Main contributions</h2>")
    body.extend(f"<p>{_e(line)}</p>" for line in _contributions_not_shown(readings))
    for profile, summary in readings:
        if summary.status != "available":
            continue
        row = next(r for r in summary.rows if r.alternative_id == alternative_id)
        top = sorted(row.drivers, key=lambda d: -d.contribution)[:TOP_CONTRIBUTIONS]
        if top:
            body.append(
                f"<p>Largest contributions under {_e(profile.name)}:</p><ol>"
                + "".join(
                    f"<li>{_e(d.name)}: {_e(nonzero(d.contribution, 3))} of the "
                    f"{_e(nonzero(row.value, 3))} total</li>"
                    for d in top
                )
                + "</ol>"
            )
        else:  # only positive contributions are listed, so none means a total of 0
            body.append(
                f"<p>No criterion adds to the value under {_e(profile.name)}: the total is 0.</p>"
            )
    if isinstance(analyst.get("evidence"), str):
        body.append(f"<p><strong>Published evidence:</strong> {_e(analyst['evidence'])}</p>")

    # 3. Assessment by area: every scored criterion, its rating, evidence and weight reason
    body.append("<h2>Assessment by area</h2>")
    performance = project.performance_index()
    claims = [
        c
        for c in (usable.claims if usable else [])
        if c.alternative_id == alternative_id
        and (c.review is None or c.review.status != "rejected")
    ]
    tags: dict[str, int] = {}
    for area in tree.child_ids(None):
        leaves = [n for n in tree.leaves() if area in tree.path(n)]
        scored = [n for n in leaves if any(weights[p.id].get(n, 0) > 0 for p in profiles)]
        if not scored:
            continue
        area_name = tree.node(area).name
        body.append(f"<h3>{_e(area_name)}</h3>")
        why = [
            f"{_e(p.name)} ({_e(percent(sum(weights[p.id].get(n, 0) for n in leaves), 0))}): "
            f"{_e(reason)}"
            for p in profiles
            if (reason := _reason(p, None, area))
        ]
        if why:
            body.append('<p class="muted">Why this weight: ' + " · ".join(why) + "</p>")
        table_rows: list[list[str]] = []
        for leaf in scored:
            value = performance.get((alternative_id, leaf))
            cell = [c for c in claims if c.criterion_id == leaf]
            tag = evidence_service.cell_tag(value, cell) if usable is not None else None
            if tag is not None:
                tags[tag] = tags.get(tag, 0) + 1
            parent = tree.node(leaf).parent_id
            weight_cells = [_e(percent(weights[p.id].get(leaf, 0), 1)) for p in profiles]
            reasons = [(p.name, _reason(p, parent, leaf)) for p in profiles]
            distinct = {r for _, r in reasons if r}
            if len(distinct) == 1 and all(r for _, r in reasons):
                why_cell = _e(next(iter(distinct)))
            else:
                why_cell = "<br>".join(f"{_e(n)}: {_e(r)}" for n, r in reasons if r) or "—"
            table_rows.append(
                [
                    _e(tree.node(leaf).name),
                    _e(_measurement(project, leaf, value)),
                    (
                        f'<span class="tag {tag}">{_e(words.tag_text(tag))}</span>'
                        if tag
                        else "no dossier"
                    ),
                    _sources(cell),
                    *weight_cells,
                    why_cell,
                ]
            )
        body.append(
            _table(
                [
                    ("Criterion", False),
                    ("Rating", False),
                    ("Evidence", False),
                    ("Sources", False),
                    *[(f"Weight: {p.name}", True) for p in profiles],
                    ("Why this weight", False),
                ],
                table_rows,
            )
        )
    legend = ", ".join(
        f"{_e(words.tag_text(tag))} ({meaning})"
        for tag, meaning in TAG_MEANING.items()
        if tag != "differs" or tag in tags  # rare, so explained only where it appears
    )
    body.append(
        '<p class="muted">Weights are shares of the total under each profile. Evidence: '
        f"{legend}.</p>"
    )

    # 4. Risks and what would change the reading
    body.append("<h2>Risks and what would change the reading</h2>")
    risks: list[str] = []
    if isinstance(analyst.get("risk"), str):
        risks.append(f"<strong>Main falsifier:</strong> {_e(analyst['risk'])}")
    for profile, summary in readings:
        if summary.status != "available":
            continue
        row = next(r for r in summary.rows if r.alternative_id == alternative_id)
        risks.append(
            f"<strong>Closest change under {_e(profile.name)}:</strong> "
            f"{_e(_closest_change(row, names, classes, bool(summary.excluded_criteria)))}"
        )
        if row.requirements is not None and row.requirements.status != "pass":
            risks.append(f"<strong>Mandate:</strong> {_e(_mandate(row, requirement_names))}")
    if (
        mandate is not None
        and mandate.status != "pass"
        and all(summary.status != "available" for _, summary in readings)
    ):
        risks.append(f"<strong>Mandate:</strong> {_e(_mandate_text(mandate, requirement_names))}")
    unknown = [
        tree.node(n).name
        for n in tree.leaves()
        if (alternative_id, n) not in performance
        and any(weights[p.id].get(n, 0) > 0 for p in profiles)
    ]
    if unknown:
        risks.append(f"<strong>Unknown ratings:</strong> {_e(', '.join(unknown))}")

    def rated_with(tag: str) -> list[str]:
        return [
            tree.node(n).name
            for n in tree.leaves()
            if (alternative_id, n) in performance
            and usable is not None
            and any(weights[p.id].get(n, 0) > 0 for p in profiles)
            and evidence_service.cell_tag(
                performance[(alternative_id, n)], [c for c in claims if c.criterion_id == n]
            )
            == tag
        ]

    if differing := rated_with("differs"):
        risks.append(
            "<strong>Rated differently from the reviewed evidence:</strong> "
            f"{_e(', '.join(differing))}"
        )
    if judged := rated_with("judgement"):
        risks.append(f"<strong>Resting on judgement:</strong> {_e(', '.join(judged))}")
    if drafts := rated_with("unreviewed"):
        risks.append(f"<strong>Not yet reviewed by a person:</strong> {_e(', '.join(drafts))}")
    body.append(
        "<ul>" + "".join(f"<li>{r}</li>" for r in risks) + "</ul>"
        if risks
        else "<p>Nothing recorded.</p>"
    )

    # 5. Open diligence questions
    body.append("<h2>Open diligence questions</h2>")
    primary = requested.model_copy(update={"weight_profile_id": profiles[0].id})
    try:
        questions = [
            q
            for q in open_questions(project, primary, usable).questions
            if q.alternative_id == alternative_id
        ]
    except McdaError as exc:
        body.append(f"<p>Open questions are unavailable: {_e(exc)}</p>")
        questions = []
    else:
        if questions:
            shown = questions[:QUESTIONS_SHOWN]
            body.append(
                f'<p class="muted">{len(shown)} of {len(questions)} under {_e(profiles[0].name)}, '
                "in the order Open Questions gives them.</p><ol>"
                + "".join(
                    f'<li>{_e(q.question)}<br><span class="muted">{_e(q.why)}</span></li>'
                    for q in shown
                )
                + "</ol>"
            )
        else:
            body.append("<p>No open questions were found for this alternative.</p>")
    for field in ("action", "request"):
        if isinstance(analyst.get(field), str):
            body.append(f"<p><strong>{ASSESSMENT[field]}:</strong> {_e(analyst[field])}</p>")

    # 6. Evidence quality
    body.append("<h2>Evidence quality</h2>")
    if dossier is None:
        body.append("<p>No evidence dossier was supplied.</p>")
    elif usable is None:
        body.append("<p>The evidence dossier does not match this project revision.</p>")
    else:
        counts = ", ".join(f"{words.tag_text(t)} {tags[t]}" for t in TAG_TEXT if tags.get(t))
        outdated = sum(c.outdated for c in claims)
        unreviewed = sum(c.review is None for c in claims)
        dates = sorted(c.source.date for c in claims)
        items = [f"Scored ratings by evidence: {counts or 'none'}"]
        items.append(f"Claims about this alternative: {len(claims)}")
        if dates:
            items.append(f"Source dates: {dates[0].isoformat()} to {dates[-1].isoformat()}")
        items.append(f"Marked outdated: {outdated}")
        items.append(f"Not yet reviewed by a person: {unreviewed}")
        body.append("<ul>" + "".join(f"<li>{_e(i)}</li>" for i in items) + "</ul>")

    # 7. Not assessed
    if words.not_assessed:
        body.append("<h2>Not assessed</h2>")
        body.append(
            "<p>The project records nothing on these topics, so this page says nothing about "
            "them:</p><ul>" + "".join(f"<li>{_e(t)}</li>" for t in words.not_assessed) + "</ul>"
        )

    options = {
        "alternative": alternative_id,
        "profiles": chosen,
        "scenario": readings[0][1].scenario_id,
        "evidence_supplied": dossier is not None,
        "evidence_used": usable is not None,
        "decision_supplied": decision is not None,
        "generated_on": generated_on.isoformat() if generated_on else None,
        "brief_version": BRIEF_VERSION,
    }
    facts = [
        ("Project fingerprint", project.fingerprint()),
        ("Application version", __version__),
        ("Decision record digest", decision.digest if decision is not None else "none supplied"),
        (
            "Evidence dossier digest",
            _digest(usable.model_dump(mode="json")) if usable else "none loaded",
        ),
        ("Generation options", json.dumps(options, sort_keys=True)),
    ]
    body.append(
        "<footer><strong>Provenance</strong><dl>"
        + "".join(f"<dt>{_e(k)}</dt><dd>{_e(v)}</dd>" for k, v in facts)
        + "</dl></footer>"
    )
    title = re.sub(r"\s+", " ", f"{words.title}: {name}")
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{_e(title)}</title><style>{BRIEF_CSS}</style></head><body>\n"
        + "\n".join(body)
        + "\n</body></html>\n"
    )
