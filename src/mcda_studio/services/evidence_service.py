"""Reviewable compilation of accepted evidence into a separate project copy."""

import hashlib
import json
from collections import Counter, defaultdict
from collections.abc import Iterable
from typing import Literal

from mcda_studio.domain.common import DomainModel, Issue, Severity
from mcda_studio.domain.errors import ModelStructureError, StaleRevisionError, ValidationFailed
from mcda_studio.domain.evidence import Claim, EvidenceDossier
from mcda_studio.domain.measurements import Measurement
from mcda_studio.domain.project import Project
from mcda_studio.domain.scales import ScaleType
from mcda_studio.domain.validation import ValidationReport, validate_structure
from mcda_studio.services import project_service as ps


class EvidenceChange(DomainModel):
    alternative_id: str
    criterion_id: str
    claim_id: str
    before: Measurement | None
    after: Measurement


class EvidenceCell(DomainModel):
    alternative_id: str
    criterion_id: str


class EvidencePreview(DomainModel):
    project_fingerprint: str
    evidence_digest: str
    review_digest: str
    changes: list[EvidenceChange]
    issues: list[Issue]
    missing_measurements: list[EvidenceCell]
    unreviewed_claims: list[str]
    outdated_claims: list[str]
    conflicting_cells: list[EvidenceCell]


def _digest(value: object) -> str:
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def claim_value(claim: Claim) -> Measurement:
    """The value a claim stands for: the reviewer's correction when there is one."""
    corrected = claim.review.corrected_value if claim.review is not None else None
    return claim.value if corrected is None else corrected


def preview(project: Project, dossier: EvidenceDossier) -> EvidencePreview:
    """Validate all references and describe the exact changes without modifying either input."""
    issues = list(validate_structure(project).issues)

    def error(code: str, message: str, path: str = "") -> None:
        issues.append(Issue(severity=Severity.ERROR, code=code, message=message, path=path))

    if project.fingerprint() != dossier.project_fingerprint:
        error("EVIDENCE_STALE_PROJECT", "dossier does not match this project revision")
    counts = Counter(c.id for c in dossier.claims)
    for claim_id, count in sorted(counts.items()):
        if count > 1:
            error("DUPLICATE_CLAIM_ID", "claim id is used more than once", f"claims[{claim_id}]")
    try:
        tree = project.tree()
    except ModelStructureError:
        # The structural report already describes a malformed tree.
        tree = None
    accepted: dict[tuple[str, str], list[tuple[str, Measurement]]] = defaultdict(list)
    for claim in dossier.claims:
        path = f"claims[{claim.id}]"
        if claim.alternative_id not in project.alternative_ids():
            error("EVIDENCE_UNKNOWN_ALTERNATIVE", "unknown alternative", path)
            continue
        if tree is None or claim.criterion_id not in tree or not tree.is_leaf(claim.criterion_id):
            error("EVIDENCE_UNKNOWN_CRITERION", "criterion must be a known leaf", path)
            continue
        scale = tree.node(claim.criterion_id).scale
        if scale is None:
            error("EVIDENCE_MISSING_SCALE", "criterion has no scale", path)
            continue
        if claim.unit != scale.unit:
            error("EVIDENCE_UNIT_MISMATCH", "claim unit must match the criterion exactly", path)
            continue
        review = claim.review
        if review is None or review.status == "rejected":
            continue
        value = claim_value(claim)
        if scale.is_numeric:
            if isinstance(value, str) or (scale.type is ScaleType.RATIO and value < 0):
                error(
                    "EVIDENCE_INVALID_VALUE",
                    "accepted value is invalid for the numeric scale",
                    path,
                )
                continue
        elif not isinstance(value, str) or value not in scale.labels:
            error("EVIDENCE_INVALID_VALUE", "accepted value is not a scale label", path)
            continue
        accepted[(claim.alternative_id, claim.criterion_id)].append((claim.id, value))
    raw = project.performance_index()
    existing_counts = Counter((p.alternative_id, p.criterion_id) for p in project.performances)
    changes = []
    for (alt, criterion), items in sorted(accepted.items()):
        if len(items) != 1:
            error(
                "EVIDENCE_MULTIPLE_ACCEPTED",
                "only one claim may be accepted for a cell",
                f"performances[{alt},{criterion}]",
            )
            continue
        if existing_counts[(alt, criterion)] > 1:
            error(
                "EVIDENCE_DUPLICATE_MEASUREMENT",
                "resolve duplicate project measurements before compiling",
                f"performances[{alt},{criterion}]",
            )
            continue
        claim_id, value = items[0]
        changes.append(
            EvidenceChange(
                alternative_id=alt,
                criterion_id=criterion,
                claim_id=claim_id,
                before=raw.get((alt, criterion)),
                after=value,
            )
        )
    # These lists describe the proposed copy, not a claim that evidence is accurate.
    after = dict(raw)
    after.update({(c.alternative_id, c.criterion_id): c.after for c in changes})
    missing = (
        [
            EvidenceCell(alternative_id=a.id, criterion_id=leaf)
            for a in project.alternatives
            for leaf in tree.leaves()
            if (a.id, leaf) not in after
        ]
        if tree is not None
        else []
    )
    unreviewed = sorted(c.id for c in dossier.claims if c.review is None)
    outdated = sorted(c.id for c in dossier.claims if c.outdated)
    claims_by_cell: dict[tuple[str, str], set[Measurement]] = defaultdict(set)
    for claim in dossier.claims:
        if claim.review is None or claim.review.status != "rejected":
            claims_by_cell[(claim.alternative_id, claim.criterion_id)].add(claim_value(claim))
    conflicts = [
        EvidenceCell(alternative_id=alt, criterion_id=criterion)
        for (alt, criterion), values in sorted(claims_by_cell.items())
        if len(values) > 1
    ]
    evidence_digest = _digest(dossier.model_dump(mode="json"))
    review_body = {
        "project_fingerprint": project.fingerprint(),
        "evidence_digest": evidence_digest,
        "changes": [c.model_dump(mode="json") for c in changes],
        "issues": [i.model_dump(mode="json") for i in issues],
        "missing_measurements": [c.model_dump(mode="json") for c in missing],
        "unreviewed_claims": unreviewed,
        "outdated_claims": outdated,
        "conflicting_cells": [c.model_dump(mode="json") for c in conflicts],
    }
    return EvidencePreview(
        project_fingerprint=project.fingerprint(),
        evidence_digest=evidence_digest,
        review_digest=_digest(review_body),
        changes=changes,
        issues=issues,
        missing_measurements=missing,
        unreviewed_claims=unreviewed,
        outdated_claims=outdated,
        conflicting_cells=conflicts,
    )


def compile_copy(project: Project, dossier: EvidenceDossier, review_digest: str) -> Project:
    """Compile only an explicitly reviewed, still-current preview; never edit the source."""
    report = preview(project, dossier)
    if report.review_digest != review_digest:
        raise StaleRevisionError("Evidence preview changed; review it again before compiling.")
    validation = ValidationReport(issues=report.issues)
    if not validation.ok:
        raise ValidationFailed(validation)
    result = project.model_copy(deep=True)
    for change in report.changes:
        result = ps.set_performance(
            result, change.alternative_id, change.criterion_id, change.after
        )
    return result


#: A dossier marks a rating that rests on judgement by starting its source description with this.
JUDGEMENT_PREFIX = "Judgement"

#: How far a rating's evidence has been checked, derived from stored claims only (no stored tag).
#: ``independent`` names the source's kind, not a fact-check: a person accepted or corrected a
#: claim from an independent source. Whoever that person was is in the claim's review.
#: ``differs`` and ``unknown`` describe a rating, never a claim.
EvidenceTag = Literal[
    "independent", "self_reported", "judgement", "unreviewed", "differs", "unknown"
]

#: Weakest first: a cell with several live claims takes the weakest tag among them.
_TAG_ORDER: tuple[EvidenceTag, ...] = ("unreviewed", "judgement", "self_reported", "independent")


def claim_tag(claim: Claim) -> EvidenceTag | None:
    """Tag one claim; a rejected claim has none.

    Review comes first: a claim no person has accepted or corrected is unreviewed, whatever its
    source or description says, so a model's or a rater's draft never passes for checked work.
    A reviewed claim is a judgement when its source description starts with the judgement
    prefix, otherwise it takes its source's class: independent or self-reported. A reviewed
    claim whose source class is unknown stays unreviewed: nothing says what kind of evidence it is.
    """
    review = claim.review.status if claim.review else None
    if review == "rejected":
        return None
    if review not in ("accepted", "corrected"):
        return "unreviewed"
    if claim.source.description.startswith(JUDGEMENT_PREFIX):
        return "judgement"
    if claim.source.classification == "independent":
        return "independent"
    if claim.source.classification == "self_reported":
        return "self_reported"
    return "unreviewed"


def cell_tag(
    measurement: Measurement | None, claims: Iterable[Claim], preferred: str | None = None
) -> EvidenceTag:
    """Tag one rating cell. Missing is unknown, never a low or a judged value.

    A rating differs when people reviewed claims for the cell and none of those reviews settled
    on the rating's value: the claims then support another value, whatever their source.
    Otherwise ``preferred`` names the claim whose value the cell holds, when one does, and
    without it the weakest tag among the cell's live claims is used. A rated cell with no live
    claim is unreviewed.
    """
    if measurement is None:
        return "unknown"
    claims = list(claims)
    settled = [
        claim_value(c) for c in claims if c.review is not None and c.review.status != "rejected"
    ]
    if settled and measurement not in settled:
        return "differs"
    tags = {c.id: tag for c in claims if (tag := claim_tag(c)) is not None}
    if preferred in tags:
        return tags[preferred]
    live = list(tags.values())
    return min(live, key=_TAG_ORDER.index) if live else "unreviewed"
