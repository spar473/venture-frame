"""Evidence tags are derived from stored claims; missing stays unknown, never low or judged."""

import json
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from mcda_studio.domain.evidence import Claim, EvidenceDossier, Origin, Review, Source
from mcda_studio.services import screening_details_service
from mcda_studio.services.brief_service import alternative_brief
from mcda_studio.services.decision_impact_service import decision_impact
from mcda_studio.services.evidence_service import cell_tag, claim_tag
from mcda_studio.services.evidence_workspace_service import inspect
from mcda_studio.services.screening_report_service import screening_report
from mcda_studio.storage.json_repository import JsonProjectRepository

ROOT = Path(__file__).parents[2]


def claim(
    claim_id="c",
    description="Observed: a figure",
    classification="independent",
    review=None,
    kind="human",
):
    return Claim(
        id=claim_id,
        alternative_id="a",
        criterion_id="x",
        value=1.0,
        unit=None,
        source=Source(
            name="Source",
            reference="https://example.invalid",
            date=date(2026, 11, 1),
            description=description,
            classification=classification,
        ),
        origin=Origin(kind=kind, proposed_by="someone", tool_id="t" if kind == "tool" else None),
        review=None
        if review is None
        else Review(
            status=review,
            reviewer="Reviewer",
            reviewed_at=datetime(2026, 11, 2, tzinfo=UTC),
            corrected_value=2.0 if review == "corrected" else None,
        ),
    )


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({"review": "accepted"}, "independent"),
        ({"review": "corrected"}, "independent"),
        ({"classification": "self_reported", "review": "accepted"}, "self_reported"),
        ({"classification": "unknown", "review": "accepted"}, "unreviewed"),
        ({}, "unreviewed"),
        ({"kind": "tool"}, "unreviewed"),
        ({"description": "Judgement: rubric level", "review": "accepted"}, "judgement"),
        ({"description": "Judgement: rubric level", "kind": "tool"}, "unreviewed"),
        ({"description": "Judgement: rubric level"}, "unreviewed"),
        ({"classification": "self_reported"}, "unreviewed"),
        ({"review": "rejected"}, None),
        ({"description": "Judgement: rubric level", "review": "rejected"}, None),
    ],
)
def test_claim_tag(kwargs, expected):
    assert claim_tag(claim(**kwargs)) == expected


def test_cell_tag_missing_is_unknown_even_with_claims():
    assert cell_tag(None, [claim(review="accepted")]) == "unknown"


def test_cell_tag_rated_without_live_claim_is_unreviewed():
    assert cell_tag(3.0, []) == "unreviewed"
    assert cell_tag(3.0, [claim(review="rejected")]) == "unreviewed"


def test_cell_tag_prefers_the_matching_claim_otherwise_the_weakest():
    strong = claim("s", review="accepted")
    weak = claim("w", classification="self_reported", review="accepted")
    assert cell_tag(1.0, [strong, weak]) == "self_reported"
    assert cell_tag(1.0, [strong, weak], preferred="s") == "independent"
    assert cell_tag(1.0, [strong, claim("r", review="rejected")], preferred="r") == "independent"


@pytest.mark.parametrize("classification", ["independent", "self_reported", "unknown"])
def test_a_rating_no_review_settled_on_differs_whatever_its_source(classification):
    accepted = claim("a", classification=classification, review="accepted")  # settles on 1.0
    corrected = claim("c", classification=classification, review="corrected")  # settles on 2.0
    assert cell_tag(3.0, [accepted]) == cell_tag(1.0, [corrected]) == "differs"
    assert cell_tag(1.0, [accepted]) == cell_tag(2.0, [corrected]) == claim_tag(accepted)
    # A draft that happens to agree does not outvote the review.
    assert cell_tag(1.0, [corrected, claim("draft")]) == "differs"


def test_only_a_review_can_make_a_rating_differ():
    assert cell_tag(3.0, [claim()]) == "unreviewed"
    assert cell_tag(3.0, [claim(review="rejected"), claim("draft")]) == "unreviewed"
    assert cell_tag(None, [claim(review="corrected")]) == "unknown"


def test_every_view_says_when_a_rating_differs_from_its_reviewed_claim():
    folder = ROOT / "examples/nz_venture_screening"
    project = JsonProjectRepository().load(folder / "project.json")
    raw = json.loads((folder / "evidence.json").read_text("utf-8"))
    cell = ("captivate", "readiness")
    before = alternative_brief(
        project, cell[0], project.analysis, EvidenceDossier.model_validate(raw)
    )
    assert "Differs from review" not in before
    rated = project.performance_index()[cell]
    labels = project.tree().node(cell[1]).scale.labels
    other = next(label for label in labels if label != rated)
    for c in raw["claims"]:
        if (c["alternative_id"], c["criterion_id"]) == cell:
            c["review"] = {
                "status": "corrected",
                "reviewer": "Reviewer",
                "reviewed_at": "2026-12-01T00:00:00Z",
                "corrected_value": other,
            }
    dossier = EvidenceDossier.model_validate(raw)
    support = {(s.alternative_id, s.criterion_id): s.tag for s in inspect(project, dossier).support}
    details = screening_details_service.screening_details(
        project, project.analysis, dossier=dossier, alternative_id=cell[0]
    )
    ratings = {r.criterion_id: r.tag for r in details.alternative.ratings}
    memo = alternative_brief(project, cell[0], project.analysis, dossier)
    assert support[cell] == ratings[cell[1]] == "differs"
    assert [c for c, tag in support.items() if tag == "differs"] == [cell]
    name = project.tree().node(cell[1]).name
    assert f"<strong>Rated differently from the reviewed evidence:</strong> {name}<" in memo
    assert "Differs from review (a person's review settled on another value)" in memo


def test_a_rating_that_differs_from_a_judgement_does_not_rest_on_it():
    """The report's count and the decision impact follow the tag, not the claim's description."""
    folder = ROOT / "examples/nz_venture_screening"
    project = JsonProjectRepository().load(folder / "project.json")
    raw = json.loads((folder / "evidence.json").read_text("utf-8"))
    cell = ("captivate", "customer_validation")

    def reasons(dossier):
        cells = decision_impact(project, project.analysis, dossier=dossier).cells
        return next(c.reasons for c in cells if (c.alternative_id, c.criterion_id) == cell)

    before = EvidenceDossier.model_validate(raw)
    assert "71 of 128 scored ratings rest on judgement alone" in screening_report(
        project, project.analysis, before
    )
    assert "judgement_only" in reasons(before) and "missing" not in reasons(before)
    rated = project.performance_index()[cell]
    labels = project.tree().node(cell[1]).scale.labels
    for c in raw["claims"]:
        if (c["alternative_id"], c["criterion_id"]) == cell and c["review"]:
            c["review"] |= {
                "status": "corrected",
                "corrected_value": next(label for label in labels if label != rated),
            }
    after = EvidenceDossier.model_validate(raw)
    assert "70 of 128 scored ratings rest on judgement alone" in screening_report(
        project, project.analysis, after
    )
    assert "missing" in reasons(after) and "judgement_only" not in reasons(after)


def test_case2_claim_tags_match_the_shipped_dossier():
    dossier = EvidenceDossier.model_validate(
        json.loads((ROOT / "examples/nz_venture_screening/evidence.json").read_text("utf-8"))
    )
    counts = Counter(claim_tag(c) for c in dossier.claims)
    assert counts == {"judgement": 82, "independent": 40, "self_reported": 30, "unreviewed": 2}


def test_inspection_and_details_carry_engine_tags_without_changing_inputs():
    folder = ROOT / "examples/nz_venture_screening"
    project = JsonProjectRepository().load(folder / "project.json")
    raw = (folder / "evidence.json").read_text("utf-8")
    dossier = EvidenceDossier.model_validate_json(raw)
    before = project.fingerprint()
    result = inspect(project, dossier)
    assert result.claim_tags == {c.id: t for c in dossier.claims if (t := claim_tag(c)) is not None}
    assert {s.tag for s in result.support} <= {
        "independent",
        "self_reported",
        "judgement",
        "unreviewed",
        "unknown",
    }
    for cell in result.support:
        assert (cell.tag == "unknown") == (cell.measurement is None)
    details = screening_details_service.screening_details(
        project, project.analysis, dossier=dossier, alternative_id=project.alternatives[0].id
    )
    ratings = details.alternative.ratings
    assert ratings and all(r.tag is not None for r in ratings)
    assert all(set(r.claim_tags) <= set(r.claim_ids) for r in ratings)
    no_dossier = screening_details_service.screening_details(
        project, project.analysis, alternative_id=project.alternatives[0].id
    )
    assert all(r.tag is None and r.claim_tags == {} for r in no_dossier.alternative.ratings)
    assert project.fingerprint() == before and dossier.model_dump_json() == (
        EvidenceDossier.model_validate_json(raw).model_dump_json()
    )


def test_unreviewed_drafts_never_pass_for_judgement():
    """Model-drafted claims nobody has reviewed show as unreviewed, not as a rater's judgement."""
    dossier = EvidenceDossier.model_validate(
        json.loads(
            (ROOT / "examples/nz_first_round_retrospective/evidence.json").read_text("utf-8")
        )
    )
    assert all(c.review is None for c in dossier.claims)
    assert Counter(claim_tag(c) for c in dossier.claims) == {"unreviewed": 95}


def test_velocity_ratings_carry_the_owners_review_and_supporting_sources_stay_drafts():
    """After the owner's review the 42 rated claims read as judgement; the 8 second sources,
    which the engine cannot also accept for the same cell, stay unreviewed drafts."""
    dossier = EvidenceDossier.model_validate(
        json.loads(
            (ROOT / "examples/velocity_100k_winners_analyst_2026/evidence.json").read_text("utf-8")
        )
    )
    reviewed = [c for c in dossier.claims if c.review is not None]
    assert {c.review.reviewer for c in reviewed} == {"Kevin Park (owner)"}
    assert Counter(c.review.status for c in reviewed) == {"accepted": 40, "corrected": 2}
    assert Counter(claim_tag(c) for c in dossier.claims) == {"judgement": 42, "unreviewed": 8}
    assert all(c.id.endswith("-0") for c in reviewed)
