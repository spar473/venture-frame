"""Step 4 transforms: deterministic, content-preserving where they should be. Invented text only."""

import json
import re

import pytest

import checks as ck

PROSE = (
    "This founder leads a startup in the Invented Widgets industry.\n"
    "Education:\n"
    "* BS in Computer Science (Institution QS rank 200+)\n"
    "* MBA (Institution QS rank 7)\n"
    "\n"
    "Professional experience:\n"
    "* Founder, CEO for 2-3 years in the `Invented Widgets` industry (11-50 employees)\n"
    "* Engineer for <2 years in the `Invented Tools` industry ((10001+ employees))\n"
    "* Advisor for <2 years\n"
    " They have overseen one acquisition as a founder: one Undisclosed in value.\n"
)
ROW = {
    "founder_uuid": "inv-1", "industry": "Invented Widgets", "ipos": "[]",
    "acquisitions": json.dumps([{"price_usd": "Undisclosed", "acquired_by_well_known": False}]),
    "educations_json": json.dumps([
        {"degree": "BS", "field": "Computer Science", "qs_ranking": "200+"},
        {"degree": "MBA", "field": "", "qs_ranking": "7"},
    ]),
    "jobs_json": json.dumps([
        {"role": "Founder, CEO", "company_size": "11-50 employees", "industry": "Invented Widgets",
         "duration": "2-3"},
        {"role": "Engineer", "company_size": "(10001+ employees)", "industry": "Invented Tools",
         "duration": "<2"},
        {"role": "Advisor", "company_size": "", "industry": "", "duration": "<2"},
    ]),
    "anonymised_prose": PROSE,
}  # fmt: skip


def words(text: str) -> list[str]:
    return sorted(re.findall(r"[A-Za-z0-9+<>-]+", text))


def test_parse_and_join_round_trip_exactly() -> None:
    assert ck.join_items(ck.parse_items(PROSE)) == PROSE
    moved = PROSE.replace("Education:", " They previously led one IPO.\nEducation:")
    assert ck.join_items(ck.parse_items(moved)) == moved


@pytest.mark.parametrize("name", ck.TEMPLATES)
def test_templates_keep_every_content_word(name: str) -> None:
    out = ck.template(PROSE, name)
    assert out != PROSE
    labels = re.compile(
        r"^- |(Education|Professional experience): |Their (education|professional experience): ",
        re.M,
    )
    original = [
        w
        for w in words(labels.sub("", PROSE))
        if w not in {"Education", "Professional", "experience"}
    ]
    kept = [
        w
        for w in words(labels.sub("", out))
        if w not in {"Education", "Professional", "experience"}
    ]
    assert kept == original
    assert ck.template(PROSE, name) == out  # deterministic


def test_reordered_puts_experience_before_education() -> None:
    out = ck.template(PROSE, "reordered")
    assert out.index("Professional experience:") < out.index("Education:")


def test_ablations_remove_only_their_group() -> None:
    edu = ck.ablate_text(PROSE, "education")
    assert "QS rank" not in edu and "Founder, CEO" in edu and "acquisition" in edu
    size = ck.ablate_text(PROSE, "company_size")
    assert "employees" not in size and "QS rank 7" in size
    ind = ck.ablate_text(PROSE, "industry")
    assert "industry" not in ind and ind.startswith("This founder leads a startup.")
    ex = ck.ablate_text(PROSE, "prior_exits")
    assert "acquisition" not in ex and ex.replace("\n", "") == PROSE.split(" They")[0].replace(
        "\n", ""
    )


def test_ablate_row_blanks_the_structured_fields_too() -> None:
    assert ck.ablate_row(ROW, "education")["educations_json"] == ""
    assert ck.ablate_row(ROW, "prior_exits")["acquisitions"] == ""
    jobs = json.loads(ck.ablate_row(ROW, "company_size")["jobs_json"])
    assert {j["company_size"] for j in jobs} == {""}
    r = ck.ablate_row(ROW, "industry")
    assert r["industry"] == "" and {j["industry"] for j in json.loads(r["jobs_json"])} == {""}


def test_swaps_change_json_and_prose_together_and_nothing_else() -> None:
    by_name = {s[0]: s for s in ck.SWAPS}
    new, changed = ck.apply_swap(ROW, by_name["qs_200plus_to_5"])
    assert changed and "(Institution QS rank 5)" in new["anonymised_prose"]
    assert "QS rank 200+" not in new["anonymised_prose"] and "QS rank 7" in new["anonymised_prose"]
    assert new["jobs_json"] == ROW["jobs_json"]
    new, changed = ck.apply_swap(ROW, by_name["size_10001plus_to_11_50"])
    assert changed and "((10001+ employees))" not in new["anonymised_prose"]
    assert new["anonymised_prose"].count("(11-50 employees)") == 2
    new, changed = ck.apply_swap(ROW, by_name["field_computer_science_to_history"])
    assert changed and "BS in History (Institution" in new["anonymised_prose"]
    new, changed = ck.apply_swap(ROW, by_name["field_history_to_computer_science"])
    assert not changed and new["anonymised_prose"] == PROSE
