"""Documents round as the app does. ``frontend/tests/results/numberDisplay.test.ts`` checks the
app against the same file, so the two cannot drift apart."""

import html
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from mcda_studio.domain.project import Project
from mcda_studio.services.brief_service import alternative_brief
from mcda_studio.services.feasibility_service import number
from mcda_studio.services.number_text import fixed, nonzero, percent, significant
from mcda_studio.services.screening_report_service import _share_text, screening_report
from mcda_studio.services.screening_robustness_service import ShareEstimate

SHARED = Path(__file__).resolve().parents[2] / "frontend/tests/fixtures/halfway-rounding.json"
CASES = json.loads(SHARED.read_text(encoding="utf-8"))["cases"]


@pytest.mark.parametrize("case", CASES, ids=lambda c: f"{c['value']}-{c['digits']}")
def test_documents_and_the_app_write_the_same_text(case):
    assert fixed(case["value"], case["digits"]) == case["text"]


def nearest(value: float, step: Fraction) -> Fraction:
    """The multiple of ``step`` nearest to the exact stored value, an exact half away from zero."""
    whole = (abs(Fraction(value)) / step + Fraction(1, 2)).__floor__() * step
    return -whole if value < 0 else whole


@settings(deadline=None)
@given(
    st.floats(-1e6, 1e6) | st.integers(-(2**16), 2**16).map(lambda n: n / 64),
    st.integers(0, 4),
)
def test_fixed_is_the_nearest_decimal_and_differs_from_python_only_at_exact_halves(value, digits):
    step = Fraction(1, 10**digits)
    text = fixed(value, digits)
    assert Fraction(text) == nearest(value, step)
    assert len(text.partition(".")[2]) == digits
    if (Fraction(value) / step * 2).denominator != 1:
        assert text == f"{value:.{digits}f}"


@settings(deadline=None)
@given(st.floats(1e-4, 1e6) | st.integers(1, 2**16).map(lambda n: n / 64), st.integers(1, 6))
def test_significant_digits_differ_from_python_only_at_exact_halves(value, digits):
    text = Fraction(significant(value, digits))
    usual = Fraction(f"{value:.{digits}g}")
    assert abs(text - Fraction(value)) == abs(usual - Fraction(value))  # both are nearest
    assert text >= usual


def test_percentages_and_prose_numbers_round_exact_halves_up():
    assert percent(0.125, 0) == "13%" and percent(0.125, 1) == "12.5%"
    assert percent(0.0625, 1) == "6.3%" and percent(1 / 3, 1) == "33.3%"
    assert number(0.40625, significant_digits=4) == "0.4063"
    assert number(-0.40625, significant_digits=4) == "-0.4063"
    assert number(123456.0, significant_digits=4) == "123500"
    assert number(0.0, significant_digits=4) == number(-0.0, significant_digits=4) == "0"
    assert fixed(-0.0, 3) == "0.000"


@settings(deadline=None)
@given(st.floats(-1, 1) | st.floats(-1e-3, 1e-3), st.integers(0, 4))
def test_only_zero_reads_as_zero(value, digits):
    text = nonzero(value, digits)
    if value == 0 or abs(Fraction(value)) * 2 >= Fraction(1, 10**digits):
        assert text == fixed(value, digits)
    else:
        assert text == ("−" if value < 0 else "") + f"< {10**-digits:.{digits}f}"


def test_small_numbers_name_the_smallest_one_shown():
    assert nonzero(0.0004, 3) == "< 0.001" and nonzero(0.0005, 3) == "0.001"
    assert nonzero(0.0, 3) == nonzero(-0.0, 3) == "0.000"
    assert percent(0.0004, 1) == "< 0.1%" and percent(0.004, 0) == "< 1%"
    assert percent(0.0, 1) == "0.0%" and percent(0.0, 0) == "0%"


def halves(judgements: list[int], *, unknown: bool = False) -> Project:
    """Three criteria rated none, half or full (0, 0.5, 1), so values are exact halves of 1/16."""
    names = ("one", "two", "three")
    ratings = {
        "x": ("none", "half", "none"),
        "y": ("none", "full", "none"),
        "z": ("half", "none", "none"),
    }
    levels = ("none", "half", "full")
    return Project.model_validate(
        {
            "id": "halves",
            "title": "Halves",
            "alternatives": [{"id": a, "name": a.upper()} for a in ratings],
            "criteria": [
                {
                    "id": n,
                    "name": n.capitalize(),
                    "scale": {"type": "ordinal", "labels": list(levels)},
                    "value_function": {
                        "kind": "qualitative",
                        "mapping": dict(zip(levels, (0.0, 0.5, 1.0), strict=True)),
                    },
                }
                for n in names
            ],
            "performances": [
                {"alternative_id": a, "criterion_id": n, "value": rating}
                for a, row in ratings.items()
                for n, rating in zip(names, row, strict=True)
                if not (unknown and a == "z" and n == "three")
            ],
            "weight_profiles": [
                {
                    "id": "default",
                    "name": "Default",
                    "judgements": dict(zip(names, judgements, strict=True)),
                    "elicitation": {"groups": [{"parent_id": None, "reasons": {"one": "Because"}}]},
                }
            ],
        }
    )


def plain(page: str) -> str:
    """The document's text as a reader sees it, with one bar for each run of tags."""
    body = page[page.index("<body") :]
    return html.unescape(re.sub(r"\s*\|[\s|]*", "|", re.sub(r"<[^>]*>", "|", body)))


def test_a_memo_rounds_every_kind_of_number_as_the_app_does():
    # Weights 1/2, 5/16 and 3/16: Y is worth exactly 0.3125.
    memo = plain(alternative_brief(halves([8, 5, 3]), "y"))
    assert "|0.313|" in memo  # the value in the snapshot
    assert "Two: 0.313 of the 0.313 total" in memo
    assert "|31.3%|" in memo  # a criterion's weight
    # Weights 1/8, 3/8 and 1/2.
    assert "Default (13%): Because" in plain(alternative_brief(halves([1, 3, 4]), "y"))


def test_a_memo_rounds_an_attainable_range_as_the_app_does():
    assert "|0.313–0.313|" in plain(alternative_brief(halves([8, 5, 3], unknown=True), "y"))


def test_a_report_rounds_every_kind_of_number_as_the_app_does():
    # X is worth exactly 0.15625.
    assert "|0.1563|Two 0.1563|" in plain(screening_report(halves([8, 5, 3])))
    ranges = plain(
        screening_report(halves([8, 5, 3], unknown=True), include_incomplete_bounds=True)
    )
    assert "|0.1563 to 0.1563|" in ranges
    assert "|81.3%|" in ranges  # Z is rated on 13/16 of the weight
    assert _share_text(ShareEstimate(share=0.125)) == "13%"


def test_a_memo_never_shows_a_nonzero_number_as_zero():
    # Weights near 100%, 0.01% and 0.05%: Y is worth 0.0001.
    memo = plain(alternative_brief(halves([10000, 1, 5]), "y"))
    assert "|< 0.001|" in memo  # the value in the snapshot
    assert "Two: < 0.001 of the < 0.001 total" in memo
    assert "|< 0.1%|" in memo  # a criterion's weight
    assert "Default (< 1%): Because" in plain(alternative_brief(halves([1, 3000, 4]), "y"))
    ranges = plain(alternative_brief(halves([10000, 1, 5], unknown=True), "y"))
    assert "|< 0.001–< 0.001|" in ranges


def test_a_report_never_shows_a_nonzero_range_or_coverage_as_zero():
    page = screening_report(halves([100000, 1, 5], unknown=True), include_incomplete_bounds=True)
    assert "<td>&lt; 0.0001 to &lt; 0.0001</td>" in page
    page = screening_report(halves([1, 1, 100000], unknown=True), include_incomplete_bounds=True)
    assert "<td>&lt; 0.1%</td>" in page  # Z is rated on almost none of the weight
