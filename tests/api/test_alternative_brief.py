"""The alternative brief (the screening memo with Venture Frame's wording): the committed
showcase memos are current, every number is the screening summary's own, a recommendation appears
only from a verified decision record, and the route and command return the service's bytes."""

import json
import re
from collections.abc import Callable
from datetime import date
from html import escape, unescape
from pathlib import Path
from typing import Any

import pytest
from conftest import EXAMPLES, dump, repo
from fastapi.testclient import TestClient
from pydantic import TypeAdapter
from typer.testing import CliRunner

from mcda_studio.cli import app as cli_app
from mcda_studio.domain.errors import McdaError
from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.domain.preferences import AnalysisConfiguration
from mcda_studio.domain.project import Project
from mcda_studio.services.brief_service import (
    TAG_MEANING,
    TAG_TEXT,
    BriefThesis,
    BriefWording,
    alternative_brief,
)
from mcda_studio.services.decision_record_service import DecisionRecordV2
from mcda_studio.services.evidence_service import cell_tag
from mcda_studio.services.screening_summary_service import screening_summary

ROOT = EXAMPLES.parent
STUDY = EXAMPLES / "nz_venture_screening"
VELOCITY = EXAMPLES / "velocity_100k_winners_analyst_2026"
MEMOS = ROOT / "cases" / "memos"
WORDING = BriefWording.model_validate_json((MEMOS / "wording.json").read_bytes())
ON = date(2026, 12, 13)
THESES = TypeAdapter(dict[str, dict[str, BriefThesis]]).validate_json(
    (MEMOS / "theses.json").read_bytes()
)


def dossier(folder: Path) -> EvidenceDossier:
    return EvidenceDossier.model_validate_json((folder / "evidence.json").read_bytes())


def record() -> DecisionRecordV2:
    return DecisionRecordV2.model_validate_json((STUDY / "decision.json").read_bytes())


@pytest.mark.parametrize(
    ("folder", "case", "alternative", "with_record"),
    [
        (STUDY, "case-2", "upstock", True),
        (VELOCITY, "velocity", "ivf-decision-support-tool", False),
    ],
)
def test_the_committed_showcase_memos_are_current(
    folder: Path, case: str, alternative: str, with_record: bool
) -> None:
    project = repo.load(folder / "project.json")
    html = alternative_brief(
        project,
        alternative,
        None,
        dossier(folder),
        record() if with_record else None,
        None,
        ON,
        WORDING,
        thesis=THESES.get(case, {}).get(alternative),
    )
    committed = (MEMOS / case / f"{alternative}.html").read_text(encoding="utf-8")
    assert html == committed, "stale memo: run scripts/build_memos.py"


def test_every_snapshot_number_is_the_screening_summarys_own() -> None:
    project = repo.load(STUDY / "project.json")
    html = (MEMOS / "case-2" / "upstock.html").read_text(encoding="utf-8")
    for profile in project.weight_profiles:
        summary = screening_summary(
            project, AnalysisConfiguration(method="mavt_sorting", weight_profile_id=profile.id)
        )
        row = next(r for r in summary.rows if r.alternative_id == "upstock")
        cells = (
            f"<td>{profile.name}</td><td>{row.rank} of {len(summary.rows)}</td>"
            f'<td class="num">{row.value:.3f}</td><td>{row.class_name}</td>'
        )
        assert cells in html


def test_a_thesis_line_appears_only_when_one_is_recorded() -> None:
    """No empty "Thesis: not recorded" line; contributions read against the total value."""
    project = repo.load(STUDY / "project.json")
    html = alternative_brief(project, "upstock", None, dossier(STUDY), None, None, ON, WORDING)
    assert "Thesis" not in html and "<h2>Main contributions</h2>" in html
    summary = screening_summary(project, AnalysisConfiguration(weight_profile_id="technical_ip"))
    row = next(r for r in summary.rows if r.alternative_id == "upstock")
    top = max(row.drivers, key=lambda d: d.contribution)
    assert f"{escape(top.name)}: {top.contribution:.3f} of the {row.value:.3f} total" in html
    velocity = repo.load(VELOCITY / "project.json")
    alt = "ivf-decision-support-tool"
    thesis = next(a for a in velocity.alternatives if a.id == alt).metadata["screening"]["thesis"]
    shown = alternative_brief(velocity, alt, None, dossier(VELOCITY), None, None, ON, WORDING)
    assert "<h2>Thesis and main contributions</h2>" in shown
    assert f"<strong>Thesis:</strong> {escape(thesis)}" in shown


def test_a_signed_thesis_is_shown_without_changing_the_project() -> None:
    project = repo.load(STUDY / "project.json")
    before = project.fingerprint()
    thesis = THESES["case-2"]["upstock"]
    html = alternative_brief(
        project, "upstock", None, dossier(STUDY), record(), None, ON, WORDING, thesis=thesis
    )
    by = "Kevin Park (owner), 14 December 2026"
    assert f"<strong>Thesis</strong> by {escape(by)}: {escape(thesis.text)}" in html
    assert "Selected: Upstock." in html and project.fingerprint() == before
    assert html.count("<strong>Thesis") == 1


def test_a_recommendation_appears_only_from_a_recorded_decision() -> None:
    project = repo.load(STUDY / "project.json")
    bare = alternative_brief(project, "upstock", None, dossier(STUDY))
    assert "No decision recorded." in bare and "Recorded decision" not in bare
    other = alternative_brief(project, "hnry", None, dossier(STUDY), record())
    assert "Another alternative was selected: Upstock." in other
    chosen = (MEMOS / "case-2" / "upstock.html").read_text(encoding="utf-8")
    assert "Selected: Upstock." in chosen and escape(record().decision.rationale) in chosen
    velocity = (MEMOS / "velocity" / "tango.html").read_text(encoding="utf-8")
    assert "No decision recorded." in velocity


def test_a_record_from_another_project_is_not_shown_as_this_projects_decision() -> None:
    """Two projects can use the same alternative IDs for different alternatives."""
    raw = json.loads((STUDY / "project.json").read_bytes())
    raw |= {"id": "another-project", "title": "Another <study>"}
    for alternative in raw["alternatives"]:
        alternative["name"] = f"Here {alternative['id']}"
    another = Project.model_validate(raw)
    html = alternative_brief(another, "upstock", None, None, record())
    assert "This record belongs to another project:" in html
    recorded = record().project
    assert f"{escape(recorded.title)} (ID {recorded.id})" in html
    assert "Selected: Upstock." in html and "Selected: Here upstock" not in html
    assert "another revision of the project" not in html
    raw |= {"id": recorded.id, "title": recorded.title}  # the same project, renamed since
    renamed = alternative_brief(Project.model_validate(raw), "upstock", None, None, record())
    assert "Selected: Here upstock." in renamed and "another revision of the project" in renamed
    own = alternative_brief(repo.load(STUDY / "project.json"), "upstock", None, None, record())
    assert "belongs to another project" not in own


@pytest.mark.parametrize("command", ["brief", "screening"])
def test_a_document_names_the_scenario_it_was_read_under(command: str, tmp_path: Path) -> None:
    raw = json.loads((STUDY / "project.json").read_bytes())
    scenario = raw["scenarios"][0]
    line = f"<strong>Scenario:</strong> {escape(scenario['name'])} ({scenario['id']})."
    extra = ["--alternative", "wych"] if command == "brief" else []

    def run(saved: str | None, *options: str) -> str:
        raw["analysis"]["scenario_id"] = saved
        file, out = tmp_path / "project.json", tmp_path / "out.html"
        out.unlink(missing_ok=True)
        file.write_text(json.dumps(raw), encoding="utf-8")
        result = CliRunner().invoke(
            cli_app, ["report", command, str(file), *extra, *options, "--out", str(out)]
        )
        assert result.exit_code == 0, result.output
        return out.read_text(encoding="utf-8")

    assert "<strong>Scenario:</strong>" not in run(None)
    assert run(None, "--scenario", scenario["id"]).count(line) == 1
    assert run(scenario["id"]).count(line) == 1  # the saved scenario is the default


def test_a_scenario_that_only_picks_a_profile_does_not_claim_other_figures() -> None:
    raw = json.loads((STUDY / "project.json").read_bytes())
    profile = raw["weight_profiles"][1]["id"]
    raw["scenarios"].append({"id": "profile_only", "name": "Other", "weight_profile_id": profile})
    project = Project.model_validate(raw)
    html = alternative_brief(project, "wych", AnalysisConfiguration(scenario_id="profile_only"))
    assert "Other (profile_only). It changes no value function" in html
    assert "not under the base model" not in html


@pytest.mark.parametrize("command", ["evaluate", "compare-methods"])
def test_an_unknown_scenario_is_a_plain_error(command: str, tmp_path: Path) -> None:
    raw = json.loads((STUDY / "project.json").read_bytes())
    file = tmp_path / "project.json"
    asked = CliRunner().invoke(
        cli_app, [command, str(STUDY / "project.json"), "--scenario", "typo"]
    )
    raw["analysis"]["scenario_id"] = "gone"
    file.write_text(json.dumps(raw), encoding="utf-8")
    saved = CliRunner().invoke(cli_app, [command, str(file)])
    for result, name in ((asked, "typo"), (saved, "gone")):
        assert result.exit_code == 1 and isinstance(result.exception, SystemExit)
        assert "error:" in result.output and name in result.output


def test_evaluate_and_compare_methods_start_from_the_same_saved_scenario(tmp_path: Path) -> None:
    raw = json.loads((STUDY / "project.json").read_bytes())
    scenario = raw["scenarios"][0]
    file = tmp_path / "project.json"

    def run(command: str, saved: str | None, *options: str) -> str:
        raw["analysis"]["scenario_id"] = saved
        file.write_text(json.dumps(raw), encoding="utf-8")
        result = CliRunner().invoke(cli_app, [command, str(file), *options])
        assert result.exit_code == 0, result.output
        return result.output

    for command in ("evaluate", "compare-methods"):
        base = run(command, None)
        asked = run(command, None, "--scenario", scenario["id"])
        assert "scenario:" not in base
        assert asked.startswith(f"scenario: {scenario['name']}")
        assert run(command, scenario["id"]) == asked != base


def test_an_altered_decision_record_is_refused_not_shown() -> None:
    project = repo.load(STUDY / "project.json")
    raw = json.loads((STUDY / "decision.json").read_bytes())
    raw["decision"]["rationale"] = "Changed after recording."
    changed = DecisionRecordV2.model_validate(raw)
    with pytest.raises(McdaError, match="DECISION_RECORD_CHANGED"):
        alternative_brief(project, "upstock", None, dossier(STUDY), changed)


def test_the_engine_defaults_are_neutral_and_unknown_ids_are_refused() -> None:
    project = repo.load(STUDY / "project.json")
    html = alternative_brief(project, "wych")
    assert "<h1>Alternative brief: Wych</h1>" in html
    assert "Screening memo" not in html and "Not assessed" not in html
    assert "No evidence dossier was supplied." in html
    assert "<script" not in html and "http" not in html.split("<style>")[1].split("</style>")[0]
    with pytest.raises(McdaError, match="Unknown alternative"):
        alternative_brief(project, "nobody")
    with pytest.raises(McdaError, match="weight profile"):
        alternative_brief(project, "wych", profile_ids=["nobody"])


def test_ranged_ratings_show_the_attainable_range_and_unknowns() -> None:
    html = (MEMOS / "velocity" / "ivf-decision-support-tool.html").read_text(encoding="utf-8")
    assert "no single order" in html and "Unknown ratings:" in html
    assert '<span class="tag unknown">Unknown</span>' in html
    assert '<span class="tag judgement">Judgement</span>' in html  # the owner's review
    assert "Rated 3 against 2 for coverage" in html  # the owner's weight reason
    for topic in WORDING.not_assessed:
        assert f"<li>{topic}</li>" in html


def _without_a_rating(alternative: str, leaf: str, home: str = "New Zealand") -> Project:
    """Case 2 with one rating removed, and Captivate's head office moved to ``home``."""
    data = json.loads((STUDY / "project.json").read_bytes())
    data["performances"] = [
        p
        for p in data["performances"]
        if (p["alternative_id"], p["criterion_id"]) != (alternative, leaf)
    ]
    for p in data["performances"]:
        if (p["alternative_id"], p["criterion_id"]) == ("captivate", "hq_country"):
            p["value"] = home
    return Project.model_validate(data)


@pytest.mark.parametrize(
    ("alternative", "leaf", "home", "status", "gaps"),
    [
        # Another company's gap must not hide a failed mandate, nor count against this one.
        ("hnry", "founder_problem_fit", "Australia", "Fails: Head office in New Zealand", None),
        ("captivate", "founder_problem_fit", "Australia", "Fails: Head office in New Zealand", 1),
        ("captivate", "hq_country", "New Zealand", "Unknown: Head office in New Zealand", 1),
        ("hnry", "founder_problem_fit", "New Zealand", "Meets all", None),
    ],
)
def test_a_missing_rating_never_hides_the_mandate(
    alternative: str, leaf: str, home: str, status: str, gaps: int | None
) -> None:
    project = _without_a_rating(alternative, leaf, home)
    assert screening_summary(project, AnalysisConfiguration(method="mavt_sorting")).status != (
        "available"
    )
    html = alternative_brief(project, "captivate", generated_on=ON)
    snapshot = html.split("<h2>Snapshot</h2>")[1].split("</table>")[0]
    assert snapshot.count(f"<td>{status}</td>") == len(project.weight_profiles)
    assert "none stated" not in html and "0 ratings unknown" not in html
    expected = "all rated; others have unknown ratings" if gaps is None else "1 rating unknown"
    assert snapshot.count(expected) == len(project.weight_profiles)
    risk = f"<strong>Mandate:</strong> {status}"
    assert html.count(risk) == (0 if status == "Meets all" else 1)
    assert _contributions(html) == (
        "<p>Largest contributions are not shown: they need a full ranking, and some ratings in "
        "this project are unknown.</p>"
    )


def _contributions(html: str) -> str:
    """The contributions section, without its heading."""
    return html.split("ain contributions</h2>")[1].split("<h2>")[0].strip()


def _edited_study(edit: Callable[[dict[str, Any]], None]) -> Project:
    data = json.loads((STUDY / "project.json").read_bytes())
    edit(data)
    return Project.model_validate(data)


def test_contributions_are_shown_for_every_profile_that_can_be_read() -> None:
    project = repo.load(STUDY / "project.json")
    shown = _contributions(alternative_brief(project, "upstock"))
    assert shown.count("<ol>") == len(project.weight_profiles) and "not shown" not in shown

    def break_the_second_profile(data: dict[str, Any]) -> None:
        data["weight_profiles"][1]["name"] = "Growth <b>&"
        data["weight_profiles"][1]["method"] = "unsupported"

    partly = _contributions(alternative_brief(_edited_study(break_the_second_profile), "upstock"))
    assert partly.count("<ol>") == 1
    assert (
        "<p>Largest contributions are not shown under Growth &lt;b&gt;&amp;: they need a full "
        "ranking, and it is unavailable (see Snapshot).</p>"
    ) in partly


def test_an_unknown_rating_is_not_given_as_the_only_reason_when_there_is_another() -> None:
    def drop_one_and_spoil_another(data: dict[str, Any]) -> None:
        cells = {(p["alternative_id"], p["criterion_id"]): p for p in data["performances"]}
        data["performances"].remove(cells["captivate", "founder_problem_fit"])
        cells["hnry", "founder_problem_fit"]["value"] = "no such level"

    html = alternative_brief(_edited_study(drop_one_and_spoil_another), "captivate")
    assert _contributions(html) == (
        "<p>Largest contributions are not shown: they need a full ranking, and it is unavailable "
        "(see Snapshot).</p>"
    )
    snapshot = html.split("<h2>Snapshot</h2>")[1].split("<h2>")[0]
    assert "Ranking unavailable: " in snapshot


def test_a_value_of_zero_says_that_nothing_contributes() -> None:
    folder = EXAMPLES / "velocity_100k_winners_evidence_only"
    data = json.loads((folder / "project.json").read_bytes())
    data["weight_profiles"][0]["name"] = "Early <b>&"
    zero = _contributions(alternative_brief(Project.model_validate(data), "tango"))
    for name in ("Early &lt;b&gt;&amp;", data["weight_profiles"][1]["name"]):
        assert f"<p>No criterion adds to the value under {name}: the total is 0.</p>" in zero
    assert "<ol>" not in zero


@pytest.mark.parametrize(
    ("home", "status"),
    [("Australia", "Fails: Head office in New Zealand"), ("New Zealand", "Meets all")],
)
def test_the_mandate_is_stated_when_no_score_range_is_available(home: str, status: str) -> None:
    project = _without_a_rating("hnry", "market_size", home)  # a number, so no bounds either
    html = alternative_brief(project, "captivate", generated_on=ON)
    snapshot = html.split("<h2>Snapshot</h2>")[1].split("<h2>")[0]
    assert "<table" not in snapshot
    assert snapshot.count(f"<p><strong>Mandate:</strong> {status}</p>") == 1


def _legend(html: str) -> list[str]:
    """The names the evidence legend explains, in order."""
    line = html.split("under each profile. Evidence: ")[1].split(".</p>")[0]
    return re.findall(r"(?:^|, )([^(),]+) \(", line)


def test_the_evidence_legend_uses_the_names_on_the_tags() -> None:
    assert set(TAG_MEANING) == set(TAG_TEXT)
    for folder in (STUDY, VELOCITY):
        project = repo.load(folder / "project.json")
        for alternative in project.alternatives:
            html = alternative_brief(
                project, alternative.id, None, dossier(folder), None, None, ON, WORDING
            )
            shown = {unescape(x) for x in re.findall(r'<span class="tag \w+">([^<]+)</span>', html)}
            assert shown and shown <= set(_legend(html))
    assert _legend(html) == [
        "Independent source",
        "Company-reported",
        "Judgement",
        "Unreviewed draft",
        "Unknown",
    ]


def test_the_legend_explains_an_unreviewed_tag_truly_for_every_showcase_rating() -> None:
    """A rating takes its weakest claim's tag: here each has a reviewed claim beside a draft."""
    seen = 0
    for folder in (STUDY, VELOCITY):
        project, evidence = repo.load(folder / "project.json"), dossier(folder)
        for (alternative, leaf), value in project.performance_index().items():
            claims = [
                c
                for c in evidence.claims
                if (c.alternative_id, c.criterion_id) == (alternative, leaf)
            ]
            if not claims or cell_tag(value, claims) != "unreviewed":
                continue
            seen += 1
            assert any(c.review is None for c in claims)
            assert any(c.review is not None and c.review.status != "rejected" for c in claims)
    assert seen == 10  # one, Kea Aerospace's stage, only feeds the mandate and is in no memo
    shown = sum(
        path.read_text(encoding="utf-8").count('<span class="tag unreviewed">')
        for path in MEMOS.glob("*/*.html")
    )
    assert shown == 9
    html = alternative_brief(repo.load(STUDY / "project.json"), "scentian_bio", wording=WORDING)
    assert (
        "Unreviewed draft (at least one claim for this rating has not been reviewed by a person "
        "yet, or it has none)"
    ) in html


def test_a_products_own_tag_names_reach_the_legend_escaped() -> None:
    project = repo.load(STUDY / "project.json")
    words = BriefWording(tag_labels={"independent": "Outside <source>"})
    html = alternative_brief(project, "upstock", None, dossier(STUDY), wording=words)
    assert "Evidence: Outside &lt;source&gt; (a person accepted an independent source), " in html
    assert "Self-reported (a person accepted the company's own statement)" in html
    assert "Outside <source>" not in html


def test_the_route_returns_the_services_brief(client: TestClient) -> None:
    project = repo.load(STUDY / "project.json")
    expected = alternative_brief(
        project, "upstock", None, dossier(STUDY), record(), None, ON, WORDING
    )
    response = client.post(
        "/api/alternative-brief",
        json={
            "project": dump(project),
            "alternative_id": "upstock",
            "dossier": dossier(STUDY).model_dump(mode="json"),
            "decision": json.loads((STUDY / "decision.json").read_bytes()),
            "generated_on": "2026-12-13",
            "wording": WORDING.model_dump(mode="json"),
        },
    )
    assert response.status_code == 200, response.text
    assert response.text == expected
    assert 'filename="brief-upstock.html"' in response.headers["content-disposition"]
    assert response.headers["x-project-fingerprint"] == project.fingerprint()
    # The browser sends the file's own text: -0.0 must reach the digest check unchanged.
    text = (STUDY / "decision.json").read_text(encoding="utf-8")
    assert '"promethee_contribution": -0.0' in text
    as_text = client.post(
        "/api/alternative-brief",
        json={
            "project": dump(project),
            "alternative_id": "upstock",
            "dossier": dossier(STUDY).model_dump(mode="json"),
            "decision_text": text,
            "generated_on": "2026-12-13",
            "wording": WORDING.model_dump(mode="json"),
        },
    )
    assert as_text.status_code == 200, as_text.text
    assert as_text.text == expected
    for body in (
        {"decision_text": "not json"},
        {"decision_text": "[]"},
        {"decision_text": text, "decision": json.loads(text)},
    ):
        refused = client.post(
            "/api/alternative-brief",
            json={"project": dump(project), "alternative_id": "upstock", **body},
        )
        assert refused.status_code == 422
        assert refused.json()["error"]["code"] == "INVALID_DECISION_RECORD"
    bad = client.post(
        "/api/alternative-brief",
        json={"project": dump(project), "alternative_id": "upstock", "decision": {"x": 1}},
    )
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "INVALID_DECISION_RECORD"


def test_the_command_writes_the_same_bytes(tmp_path: Path) -> None:
    out = tmp_path / "memo.html"
    thesis = tmp_path / "thesis.json"
    thesis.write_text(THESES["case-2"]["upstock"].model_dump_json(), encoding="utf-8")
    result = CliRunner().invoke(
        cli_app,
        [
            "report", "brief", str(STUDY / "project.json"), "--alternative", "upstock",
            "--evidence", str(STUDY / "evidence.json"), "--decision", str(STUDY / "decision.json"),
            "--generated-on", "2026-12-13", "--wording", str(MEMOS / "wording.json"),
            "--thesis", str(thesis), "--out", str(out),
        ],
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    expected = (MEMOS / "case-2" / "upstock.html").read_text(encoding="utf-8")
    assert out.read_text(encoding="utf-8") == expected
