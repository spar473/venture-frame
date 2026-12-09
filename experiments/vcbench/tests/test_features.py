"""Structured features: missing stays NaN, empty lists count 0. Invented rows only."""

import math

import numpy as np
import pytest

import features as ft


def row(**kw: str) -> dict[str, str]:
    base = {
        "founder_uuid": "inv-1",
        "industry": "Invented A",
        "ipos": "",
        "acquisitions": "",
        "educations_json": "",
        "jobs_json": "",
        "anonymised_prose": "invented",
    }
    base.update(kw)
    return base


def test_blank_fields_give_nan_and_a_zero_presence_flag() -> None:
    f = ft.founder_features(row())
    assert f["exits_present"] == 0 and f["edu_present"] == 0 and f["jobs_present"] == 0
    for name in (
        "n_ipos",
        "n_exits",
        "n_educations",
        "deg_phd",
        "best_qs",
        "n_jobs",
        "role_ceo",
        "years_total",
        "max_size",
    ):
        assert math.isnan(f[name]), name


def test_empty_lists_count_zero_not_missing() -> None:
    f = ft.founder_features(row(ipos="[]", acquisitions="[]", jobs_json="[]", educations_json="[]"))
    assert f["exits_present"] == 1 and f["n_exits"] == 0 and f["n_jobs"] == 0
    assert math.isnan(f["max_acq_price_band"])


def test_python_literal_lists_parse_and_strings_are_not_truthy() -> None:
    assert ft.parse_list("[]") == []
    assert ft.parse_list("[{'price_usd': '>500M'}]") == [{"price_usd": ">500M"}]
    assert ft.parse_list("  ") is None
    with pytest.raises(ValueError):
        ft.parse_list('{"a": 1}')


def test_counts_bands_and_vocabularies() -> None:
    f = ft.founder_features(
        row(
            acquisitions='[{"price_usd": "Undisclosed"}, {"price_usd": "50M - 150M"}]',
            ipos="[]",
            educations_json='[{"degree": "PhD", "field": "x", "qs_ranking": "7"},'
            ' {"degree": "MBA", "field": "y", "qs_ranking": "200+"}]',
            jobs_json='[{"role": "Co-Founder, CEO", "company_size": "(11-50 employees)", '
            '"industry": "Invented A", "duration": "2-3"},'
            ' {"role": "VP Sales", "company_size": "10001+", "industry": "Invented B"}]',
        )
    )
    assert f["n_acquisitions"] == 2 and f["n_acq_undisclosed"] == 1 and f["max_acq_price_band"] == 3
    assert f["deg_phd"] == 1 and f["deg_mba"] == 1 and f["deg_jd"] == 0
    assert f["best_qs"] == 7 and f["any_qs_top10"] == 1 and f["n_qs_200plus"] == 1
    assert f["role_founder"] == 1 and f["role_ceo"] == 1 and f["role_vp"] == 1
    assert f["role_sales_marketing"] == 1
    assert f["max_size"] == 8 and f["n_bigco"] == 1 and f["n_smallco"] == 1
    assert f["years_total"] == 2.5 and f["n_duration_missing"] == 1
    assert f["n_job_industries"] == 2 and f["n_jobs_same_industry"] == 1


def test_matrix_shape_and_order() -> None:
    m = ft.feature_matrix([row(), row(jobs_json="[]")])
    assert m.shape == (2, len(ft.FEATURE_NAMES))
    assert len(set(ft.FEATURE_NAMES)) == len(ft.FEATURE_NAMES)


def test_feature_rows_do_not_depend_on_position() -> None:
    rows = [row(jobs_json="[]"), row(), row(ipos="[]", acquisitions="[]")]
    m = ft.feature_matrix(rows)
    m_rev = ft.feature_matrix(rows[::-1])
    assert np.array_equal(m[::-1], m_rev, equal_nan=True)
