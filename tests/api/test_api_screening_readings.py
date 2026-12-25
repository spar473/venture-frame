"""What the ratings rest on and what to ask first, checked against the raw files.

The expected tags and counts are read from the example's JSON here, by the rules in
``docs/design/evidence-foundation.md``, not through the service under test."""

import json
from collections import Counter
from itertools import pairwise
from typing import Any

import pytest
from conftest import EXAMPLES, dump, import_file, repo
from fastapi.testclient import TestClient

from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.domain.preferences import AnalysisConfiguration
from mcda_studio.services.decision_impact_service import decision_impact
from mcda_studio.services.questions_service import open_questions

STUDY = EXAMPLES / "nz_venture_screening"
VELOCITY = EXAMPLES / "velocity_100k_winners_analyst_2026"
PARTNERS = ["technical_ip", "commercial_traction"]


def read(path: Any) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def ask(client: TestClient, folder: Any, profile: str, **extra: Any) -> dict[str, Any]:
    body = {
        "project": read(folder / "project.json"),
        "configuration": {"method": "mavt", "weight_profile_id": profile},
        "include_readings": True,
        "dossier": read(folder / "evidence.json"),
        **extra,
    }
    response = client.post("/api/screening-summary", json=body)
    assert response.status_code == 200, response.text
    result: dict[str, Any] = response.json()
    return result


def raw_tag(claims: list[dict[str, Any]]) -> str:
    """One accepted claim per cell in the main study, so its own fields settle the tag."""
    (claim,) = [c for c in claims if (c["review"] or {}).get("status") != "rejected"]
    if claim["review"] is None:
        return "unreviewed"
    if claim["source"]["description"].startswith("Judgement"):
        return "judgement"
    return str(claim["source"]["classification"])


@pytest.mark.parametrize("profile", PARTNERS)
def test_counts_match_the_study_files(client: TestClient, profile: str) -> None:
    claims = read(STUDY / "evidence.json")["claims"]
    readings = ask(client, STUDY, profile)["readings"]
    assert readings["evidence_used"] is True
    assert (readings["total_ratings"], readings["unknown_ratings"]) == (8 * 16, 0)
    for reading in readings["alternatives"]:
        alt = reading["alternative_id"]
        tags, outdated = [], 0
        for rating in reading["ratings"]:
            cell = [
                c
                for c in claims
                if (c["alternative_id"], c["criterion_id"]) == (alt, rating["criterion_id"])
            ]
            if len([c for c in cell if (c["review"] or {}).get("status") != "rejected"]) == 1:
                assert rating["tag"] == raw_tag(cell), (alt, rating)
            live = [c for c in cell if (c["review"] or {}).get("status") != "rejected"]
            assert rating["outdated"] is any(c["outdated"] for c in live), (alt, rating)
            tags.append(rating["tag"])
            outdated += rating["outdated"]
        assert reading["tag_counts"] == dict(Counter(tags)) and reading["unknown"] == 0
        assert reading["outdated"] == outdated and len(reading["ratings"]) == 16
    upstock = next(r for r in readings["alternatives"] if r["alternative_id"] == "upstock")
    assert upstock["tag_counts"] == {"self_reported": 4, "judgement": 8, "independent": 4}
    assert upstock["outdated"] == 10


@pytest.mark.parametrize("profile", PARTNERS)
def test_what_to_ask_first_is_decision_impact_then_open_questions(
    client: TestClient, profile: str
) -> None:
    project = repo.load(STUDY / "project.json")
    dossier = EvidenceDossier.model_validate(read(STUDY / "evidence.json"))
    config = AnalysisConfiguration(method="mavt", weight_profile_id=profile)
    impact = decision_impact(project, config, dossier).cells
    questions = open_questions(project, config, dossier).questions
    about_a_rating = {"SMAA_INPUT_TO_CHECK", "UNREVIEWED_CLAIM", "OUTDATED_CLAIM"}
    for reading in ask(client, STUDY, profile)["readings"]["alternatives"]:
        alt = reading["alternative_id"]
        expected = [
            c.criterion_id
            for c in impact
            if c.alternative_id == alt and c.tier != "none" and c.reasons
        ]
        expected += [
            q.criterion_id
            for q in questions
            if q.alternative_id == alt and q.criterion_id and q.code in about_a_rating
        ]
        first = [item["criterion_id"] for item in reading["ask_first"]]
        assert first == list(dict.fromkeys(expected))[:3], alt
        assert len(first) == 3  # every company in the study has three


def test_the_questions_for_upstock(client: TestClient) -> None:
    def first(profile: str) -> list[tuple[str, str]]:
        rows = ask(client, STUDY, profile)["readings"]["alternatives"]
        row = next(r for r in rows if r["alternative_id"] == "upstock")
        return [(item["criterion_id"], item["basis"]) for item in row["ask_first"]]

    assert first("technical_ip") == [
        ("readiness", "decision"),
        ("defensibility", "open_question"),
        ("competitive_intensity", "open_question"),
    ]
    assert first("commercial_traction") == [
        ("commercial_stage", "open_question"),
        ("problem_severity", "open_question"),
        ("team_completeness", "open_question"),
    ]


def test_unknown_ratings_are_counted_and_asked_about_first(client: TestClient) -> None:
    result = ask(client, VELOCITY, "generalist")
    assert result["status"] == "unavailable" and result["bounds"]["status"] == "available"
    readings = result["readings"]
    assert (readings["unknown_ratings"], readings["total_ratings"]) == (12, 54)
    for reading in readings["alternatives"]:
        assert reading["unknown"] == 2 and reading["tag_counts"]["unknown"] == 2
        assert [i["criterion_id"] for i in reading["ask_first"]][:2] == ["economics", "opportunity"]


def value_of(project: dict[str, Any], leaf: str, measurement: Any) -> float:
    """A rating's value on the 0-1 scale, straight from the stated value function."""
    function = next(c for c in project["criteria"] if c["id"] == leaf)["value_function"]
    if function["kind"] == "qualitative":
        return float(function["mapping"][measurement])
    if function["kind"] == "linear":
        scale = next(c for c in project["criteria"] if c["id"] == leaf)["scale"]
        return float((measurement - scale["lower"]) / (scale["upper"] - scale["lower"]))
    points = function["points"]
    for left, right in pairwise(points):
        if left["x"] <= measurement <= right["x"]:
            share = (measurement - left["x"]) / (right["x"] - left["x"])
            return float(left["value"] + share * (right["value"] - left["value"]))
    raise AssertionError(measurement)


def raw_weights(project: dict[str, Any], profile: str) -> dict[str, float]:
    swings = next(p for p in project["weight_profiles"] if p["id"] == profile)["judgements"]
    parents = {c["id"]: c.get("parent_id") for c in project["criteria"]}

    def weight(node: str) -> float:
        total = sum(swings[n] for n, parent in parents.items() if parent == parents[node])
        above = parents[node]
        return swings[node] / total * (weight(above) if above else 1.0)

    return {node: weight(node) for node in parents if node not in parents.values()}


@pytest.mark.parametrize(
    ("folder", "profile"),
    [(STUDY, "technical_ip"), (STUDY, "commercial_traction"), (VELOCITY, "technical")],
)
def test_points_are_the_weight_times_the_stated_value(
    client: TestClient, folder: Any, profile: str
) -> None:
    project = read(folder / "project.json")
    weights = raw_weights(project, profile)
    entered = {
        (p["alternative_id"], p["criterion_id"]): p["value"] for p in project["performances"]
    }
    result = ask(client, folder, profile)
    overall = {r["alternative_id"]: (r["value"], r["value"]) for r in result["rows"]}
    if not overall:
        overall = {r["alternative_id"]: (r["lower"], r["upper"]) for r in result["bounds"]["rows"]}
    for reading in result["readings"]["alternatives"]:
        alt = reading["alternative_id"]
        for rating in reading["ratings"]:
            leaf = rating["criterion_id"]
            assert rating["available"] == pytest.approx(weights[leaf], abs=1e-12)
            if (alt, leaf) in entered:
                earned = weights[leaf] * value_of(project, leaf, entered[alt, leaf])
                expected = (earned, earned)
            else:
                expected = (0.0, weights[leaf])  # every scale in the study runs from 0 to 1
            assert (rating["lower"], rating["upper"]) == pytest.approx(expected, abs=1e-12)
        for part in ("lower", "upper", "available"):
            whole = sum(group[part] for group in reading["groups"])
            assert whole == pytest.approx(sum(r[part] for r in reading["ratings"]), abs=1e-12)
        assert sum(g["available"] for g in reading["groups"]) == pytest.approx(1.0, abs=1e-12)
        assert (
            sum(g["lower"] for g in reading["groups"]),
            sum(g["upper"] for g in reading["groups"]),
        ) == pytest.approx(overall[alt], abs=1e-12)


def test_an_unknown_that_carries_no_weight_is_counted_apart_and_known_failures_stay(
    client: TestClient,
) -> None:
    project = read(STUDY / "project.json")
    project["performances"] = [
        p
        for p in project["performances"]
        if (p["alternative_id"], p["criterion_id"]) != ("captivate", "stage")
    ]
    response = client.post(
        "/api/screening-summary", json={"project": project, "include_readings": True}
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["status"] == "unavailable" and result["bounds"]["status"] == "available"
    readings = result["readings"]
    assert (readings["unknown_ratings"], readings["unknown_unweighted"]) == (0, 1)
    failed = {a["alternative_id"]: a["failed_requirements"] for a in readings["alternatives"]}
    assert {k: v for k, v in failed.items() if v} == {"hnry": ["stage_at_most_series_a"]}
    # The weightless unknown leaves every value fully known.
    assert all(row["lower"] == row["upper"] for row in result["bounds"]["rows"])


def test_without_a_usable_dossier_nothing_is_said_about_the_evidence(client: TestClient) -> None:
    stale = read(STUDY / "evidence.json")
    project = read(STUDY / "project.json")
    project["title"] = "Changed since the dossier was bound"
    for extra in ({"dossier": None}, {"project": project, "dossier": stale}):
        readings = ask(client, STUDY, "technical_ip", **extra)["readings"]
        assert readings["evidence_used"] is False
        for reading in readings["alternatives"]:
            assert {rating["tag"] for rating in reading["ratings"]} == {None}
            assert reading["tag_counts"] == {} and reading["outdated"] == 0


def test_readings_are_opt_in_and_leave_the_summary_alone(client: TestClient) -> None:
    project_id = import_file(client, STUDY / "project.json")["project"]["id"]
    url = f"/api/projects/{project_id}/screening-summary"
    plain = client.post(url, json={}).json()
    assert "readings" not in plain
    asked = client.post(url, json={"include_readings": True}).json()
    assert asked.pop("readings")["total_ratings"] == 128
    assert asked == plain
    broken = dump(repo.load(STUDY / "project.json"))
    broken["weight_profiles"] = []
    body = {"project": broken, "include_readings": True}
    assert "readings" not in client.post("/api/screening-summary", json=body).json()


def test_an_example_is_served_without_being_stored(client: TestClient) -> None:
    before = client.get("/api/projects").json()
    served = client.get("/api/examples/nz_venture_screening/project")
    assert served.status_code == 200
    project = repo.load(STUDY / "project.json")
    assert served.json() == {
        "name": "nz_venture_screening",
        "project_fingerprint": project.fingerprint(),
        "project": dump(project),
    }
    missing = client.get("/api/examples/nope/project")
    assert missing.status_code == 404 and missing.json()["error"]["code"] == "EXAMPLE_NOT_FOUND"
    assert client.get("/api/projects").json() == before


def test_the_three_readings_of_first_place(client: TestClient) -> None:
    """The figures the company page shows: the ordinary re-run service on the sibling examples."""
    shares = []
    for name in ("", "_claims_shaken", "_claims_haircut"):
        served = client.get(f"/api/examples/nz_venture_screening{name}/project").json()
        body = {"project": served["project"], "configuration": {
            "method": "mavt_sorting", "weight_profile_id": "technical_ip"}}  # fmt: skip
        rows = client.post("/api/screening-summary/robustness", json=body).json()["rows"]
        row = next(r for r in rows if r["alternative_id"] == "upstock")
        shares.append(round(100 * row["first"]["share"]))
    assert shares == [97, 79, 41]
