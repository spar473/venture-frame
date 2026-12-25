"""What each alternative's ratings earn, what they rest on and what to ask first. Read-only.

A plain first page needs facts that already exist but sit in several results: what every scored
rating adds to the overall value and what its weight allows, its evidence tag, how many rest on a
claim marked outdated, how many are unknown, and which few questions come first. This service only
collects, adds up and counts them; nothing here is a new measure.

What to ask first uses two orders that exist already, one after the other. First come ratings that
would change the leader, the alternative's class or a rank if they were wrong, in decision
impact's order (``docs/design/decision-impact.md``). With a usable dossier only ratings with an open
reason count: a current, accepted, independent rating is not worth asking about first. The rest
follow the Open Questions order, for its questions about a rating: a question about a weight is one
for the decision maker, not for the alternative.
"""

import math
from collections.abc import Iterator
from typing import Literal

from mcda_studio.domain.common import DomainModel, Id
from mcda_studio.domain.errors import McdaError, ValidationFailed
from mcda_studio.domain.evidence import Claim, EvidenceDossier
from mcda_studio.domain.preferences import AnalysisConfiguration
from mcda_studio.domain.project import Project
from mcda_studio.domain.results import MavtResult
from mcda_studio.services import analysis_service, evidence_service, feasibility_service
from mcda_studio.services.decision_impact_service import decision_impact
from mcda_studio.services.questions_service import open_questions
from mcda_studio.services.screening_bounds_service import attainable_results

#: At most this many questions come first for one alternative.
ASK_FIRST = 3

#: Open Questions codes about one alternative's rating; the others are about weights or methods.
RATING_CODES = frozenset(
    {
        "MISSING_MEASUREMENT",
        "UNKNOWN_REQUIREMENT",
        "SMAA_INPUT_TO_CHECK",
        "MEASUREMENT_RANGE_CHANGE",
        "MEASUREMENT_WITHOUT_ACCEPTED_SUPPORT",
        "UNREVIEWED_CLAIM",
        "OUTDATED_CLAIM",
        "CONFLICTING_CLAIMS",
    }
)


class Earned(DomainModel):
    """Part of the overall value: what was earned, out of what the weight allows.

    ``lower`` and ``upper`` are the lowest and highest attainable amounts. They are equal unless a
    rating is unknown.
    """

    criterion_id: Id
    available: float  # the global weight, on the 0-1 scale of the overall value
    lower: float
    upper: float


class RatingEvidence(Earned):
    #: ``unknown`` for a missing rating; None when no usable dossier says what it rests on.
    tag: evidence_service.EvidenceTag | None
    outdated: bool  # a live claim for this rating is marked outdated


class AskFirst(DomainModel):
    criterion_id: Id
    #: ``decision``: another label would change the leader or this alternative's class. ``rank``:
    #: another label would change a rank. ``open_question``: next in the Open Questions order.
    basis: Literal["decision", "rank", "open_question"]


class AlternativeReading(DomainModel):
    alternative_id: Id
    ratings: list[RatingEvidence]  # every criterion that carries weight, in tree order
    groups: list[Earned]  # the same amounts added up under each top-level criterion
    tag_counts: dict[evidence_service.EvidenceTag, int] = {}  # tags that occur; empty if untagged
    outdated: int
    unknown: int
    failed_requirements: list[Id] = []  # known failures, also while other ratings are unknown
    ask_first: list[AskFirst]


class ScreeningReadings(DomainModel):
    evidence_used: bool  # a dossier was supplied and is valid for this project revision
    total_ratings: int
    unknown_ratings: int
    unknown_unweighted: int  # missing measurements on criteria that carry no weight
    alternatives: list[AlternativeReading]  # in project order


def usable_dossier(project: Project, dossier: EvidenceDossier | None) -> EvidenceDossier | None:
    """The dossier, only when its binding and reference checks pass for this project revision."""
    if dossier is None:
        return None
    issues = evidence_service.preview(project, dossier).issues
    return None if any(issue.severity.value == "error" for issue in issues) else dossier


def screening_readings(
    project: Project,
    configuration: AnalysisConfiguration | None = None,
    dossier: EvidenceDossier | None = None,
) -> ScreeningReadings | None:
    """One reading per alternative, or None when no value or attainable range can be worked out."""
    requested = (configuration or project.analysis).model_copy(deep=True)
    mavt = requested.model_copy(update={"method": "mavt", "parameters": {}})
    tree = project.tree()
    raw = project.performance_index()
    try:
        if all((a.id, leaf) in raw for a in project.alternatives for leaf in tree.leaves()):
            result = analysis_service.evaluate_project(project, mavt)
            assert isinstance(result, MavtResult)
            lowest = highest = result
        else:
            attainable = attainable_results(project, mavt)
            if isinstance(attainable, str):
                return None
            lowest, highest = attainable
        questions = open_questions(project, requested, dossier).questions
        impact = decision_impact(project, requested, dossier)
    except McdaError:
        return None
    usable = usable_dossier(project, dossier)
    claims: dict[tuple[Id, Id], list[Claim]] = {}
    for claim in usable.claims if usable else []:
        claims.setdefault((claim.alternative_id, claim.criterion_id), []).append(claim)
    weights = lowest.global_weights
    low, high = (
        {a.alternative_id: a.weighted_contributions for a in end.alternatives}
        for end in (lowest, highest)
    )
    scored = [leaf for leaf in tree.leaves() if weights[leaf] > 0]

    def evidence(alternative_id: Id, leaf: Id) -> RatingEvidence:
        measurement = raw.get((alternative_id, leaf))
        cell = claims.get((alternative_id, leaf), [])
        return RatingEvidence(
            criterion_id=leaf,
            available=weights[leaf],
            lower=low[alternative_id][leaf],
            upper=high[alternative_id][leaf],
            tag=evidence_service.cell_tag(measurement, cell)
            if usable or measurement is None
            else None,
            outdated=measurement is not None
            and any(c.outdated and evidence_service.claim_tag(c) is not None for c in cell),
        )

    failed: dict[Id, list[Id]] = {}
    if project.requirements:
        try:
            checked = feasibility_service.check_feasibility(project)
            failed = {a.alternative_id: list(a.failed) for a in checked.alternatives}
        except ValidationFailed:
            pass  # the summary's own column note gives the reason

    def top_level(leaf: Id) -> Id:
        parent = tree.node(leaf).parent_id
        return leaf if parent is None else top_level(parent)

    def added_up(ratings: list[RatingEvidence]) -> list[Earned]:
        groups: dict[Id, list[RatingEvidence]] = {}
        for rating in ratings:
            groups.setdefault(top_level(rating.criterion_id), []).append(rating)
        return [
            Earned(
                criterion_id=group,
                available=math.fsum(r.available for r in members),
                lower=math.fsum(r.lower for r in members),
                upper=math.fsum(r.upper for r in members),
            )
            for group, members in groups.items()
        ]

    def ordered(alternative_id: Id) -> Iterator[AskFirst]:
        for item in impact.cells:
            if item.alternative_id != alternative_id or item.tier == "none":
                continue
            if usable and not item.reasons:
                continue
            basis: Literal["decision", "rank"] = (
                "decision" if item.tier == "leader_or_class" else "rank"
            )
            yield AskFirst(criterion_id=item.criterion_id, basis=basis)
        for question in questions:
            if (
                question.alternative_id == alternative_id
                and question.criterion_id is not None
                and question.code in RATING_CODES
            ):
                yield AskFirst(criterion_id=question.criterion_id, basis="open_question")

    readings: list[AlternativeReading] = []
    for alternative in project.alternatives:
        ratings = [evidence(alternative.id, leaf) for leaf in scored]
        first: dict[Id, AskFirst] = {}
        for item in ordered(alternative.id):
            first.setdefault(item.criterion_id, item)
        tags = [rating.tag for rating in ratings if rating.tag is not None]
        readings.append(
            AlternativeReading(
                alternative_id=alternative.id,
                ratings=ratings,
                groups=added_up(ratings),
                tag_counts={tag: tags.count(tag) for tag in dict.fromkeys(tags)},
                outdated=sum(rating.outdated for rating in ratings),
                unknown=sum(rating.tag == "unknown" for rating in ratings),
                failed_requirements=failed.get(alternative.id, []),
                ask_first=list(first.values())[:ASK_FIRST],
            )
        )
    return ScreeningReadings(
        evidence_used=usable is not None,
        total_ratings=sum(len(reading.ratings) for reading in readings),
        unknown_ratings=sum(reading.unknown for reading in readings),
        unknown_unweighted=sum(
            (alternative.id, leaf) not in raw
            for alternative in project.alternatives
            for leaf in tree.leaves()
            if weights[leaf] <= 0
        ),
        alternatives=readings,
    )
