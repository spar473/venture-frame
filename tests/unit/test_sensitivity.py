import math
import random
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq
from typer.testing import CliRunner

from mcda_studio.cli import app as cli_app
from mcda_studio.domain.errors import SensitivityError
from mcda_studio.domain.preferences import Scenario
from mcda_studio.domain.project import Project
from mcda_studio.methods.mavt.aggregation import evaluate_mavt, prepare_mavt
from mcda_studio.methods.mavt.sensitivity import (
    _global_with,
    compare_scenarios,
    first_place_lost,
    sensitivity_all,
    sensitivity_probe,
    weight_sensitivity,
)
from mcda_studio.services import analysis_service as svc
from mcda_studio.services import project_service as ps
from mcda_studio.storage.json_repository import JsonProjectRepository, to_json_text

from builders import flat_project, tiny_project


def test_tiny_project_crossover_is_exact() -> None:
    r = weight_sensitivity(tiny_project(), None, "cost")
    assert r.base_weight == pytest.approx(2 / 3)
    assert len(r.crossovers) == 1
    c = r.crossovers[0]
    assert c.weight == pytest.approx(3 / 7, abs=1e-15)  # exact, not grid-limited
    assert (c.leader_before, c.leader_after) == ("b", "a")
    assert r.first_winner_change_up is None
    assert r.first_winner_change_down is not None
    assert r.first_winner_change_down.weight == pytest.approx(3 / 7)
    assert (r.first_winner_change_down.from_winner, r.first_winner_change_down.to_winner) == (
        "a",
        "b",
    )
    assert r.ranking_stable_range == (pytest.approx(3 / 7), 1.0)
    assert r.winner_stable_range == (pytest.approx(3 / 7), 1.0)


def test_baseline_is_in_the_grid_and_matches_the_unchanged_evaluation() -> None:
    p = tiny_project()
    r = weight_sensitivity(p, None, "cost", steps=11)
    base = evaluate_mavt(p)
    i = r.grid.index(r.base_weight)
    for alt in base.ranking:
        assert r.values[alt.alternative_id][i] == pytest.approx(alt.value, abs=1e-12)
        assert r.baseline_values[alt.alternative_id] == pytest.approx(alt.value, abs=1e-15)
    assert r.baseline_ranking == [a.alternative_id for a in base.ranking]


def test_grid_rankings_agree_with_the_exact_crossover() -> None:
    r = weight_sensitivity(tiny_project(), None, "cost", steps=101)
    for t, ranking in zip(r.grid, r.rankings, strict=True):
        assert ranking[0] == ("b" if t < 3 / 7 else "a")


def _values_with_weight(values: list[list[float]], ratings: list[float], t: float) -> list[float]:
    """Independent route: bake the redistributed weights into the ratings and evaluate."""
    rest = sum(ratings[1:])
    new = [t] + [(1 - t) * r / rest for r in ratings[1:]]
    r = evaluate_mavt(flat_project(values, new))
    by_id = {x.alternative_id: x.value for x in r.ranking}
    return [by_id[f"a{i}"] for i in range(len(values))]


def test_crossovers_agree_with_brentq_on_an_independent_evaluation_path() -> None:
    values = [[0.9, 0.2, 0.5], [0.3, 0.8, 0.6], [0.6, 0.6, 0.1], [0.1, 0.4, 0.9]]
    ratings = [50.0, 30.0, 20.0]
    r = weight_sensitivity(flat_project(values, ratings), None, "c0")
    assert r.crossovers, "fixture should produce crossovers"
    for c in r.crossovers:
        i, k = int(c.alternative_a[1:]), int(c.alternative_b[1:])

        def diff(t: float, i: int = i, k: int = k) -> float:
            v = _values_with_weight(values, ratings, t)
            return v[i] - v[k]

        root = brentq(diff, 0.0, 1.0, xtol=1e-14)
        assert c.weight == pytest.approx(root, abs=1e-9)


def test_weights_stay_normalised_at_every_grid_point() -> None:
    p = flat_project([[0.2, 0.9], [0.8, 0.1]], [60.0, 40.0])
    prep = prepare_mavt(p, p.analysis)
    for t in np.linspace(0, 1, 21):
        w = _global_with(prep, "c0", float(t))
        assert w.sum() == pytest.approx(1.0, abs=1e-14)
        assert w[0] == pytest.approx(t)


def test_other_siblings_keep_their_relative_ratios() -> None:
    p = flat_project([[0.2, 0.9, 0.5], [0.8, 0.1, 0.4]], [60.0, 30.0, 10.0])
    prep = prepare_mavt(p, p.analysis)
    for t in (0.0, 0.25, 0.9):
        w = _global_with(prep, "c0", t)
        assert w[1] / w[2] == pytest.approx(3.0)


def test_parent_and_leaf_sensitivity_both_work_on_a_hierarchy() -> None:
    from pathlib import Path

    from mcda_studio.storage.json_repository import JsonProjectRepository

    path = Path(__file__).parents[2] / "examples" / "supplier_selection" / "project.json"
    p = JsonProjectRepository().load(path)
    parent = weight_sensitivity(p, None, "performance")
    leaf = weight_sensitivity(p, None, "unit_price")
    assert parent.node_id == "performance" and leaf.node_id == "unit_price"
    # structural invariant: ranking constant between consecutive crossovers
    for res in (parent, leaf):
        by_segment: dict[int, list[list[str]]] = {}
        for t, ranking in zip(res.grid, res.rankings, strict=True):
            segment = sum(1 for b in res.rank_change_points if b < t - 1e-9)
            by_segment.setdefault(segment, []).append(ranking)
        for rankings in by_segment.values():
            assert all(rk == rankings[0] for rk in rankings)
        # and the ranking really differs across consecutive segments
        firsts = [v[0] for _, v in sorted(by_segment.items())]
        assert all(a != b for a, b in zip(firsts, firsts[1:], strict=False))


def test_sensitivity_all_skips_nodes_with_no_siblings() -> None:
    p = ps.add_criterion(
        tiny_project(),
        "Extra",
        crit_id="extra",
        scale=tiny_project().criteria[0].scale,
        value_function=tiny_project().criteria[0].value_function,
    )
    ids = {r.node_id for r in sensitivity_all(_complete(p))}
    assert ids == {"cost", "quality", "extra"}
    single = ps.remove_criterion(tiny_project(), "quality")
    assert sensitivity_all(single) == []


def _complete(p: Project) -> Project:
    for alt, cost in (("a", 20.0), ("b", 60.0)):
        p = ps.set_performance(p, alt, "extra", cost)
    return ps.set_judgement(p, "extra", 25.0)


def test_error_cases() -> None:
    p = tiny_project()
    with pytest.raises(SensitivityError, match="unknown criterion"):
        weight_sensitivity(p, None, "ghost")
    with pytest.raises(SensitivityError, match="at least 2"):
        weight_sensitivity(p, None, "cost", steps=1)
    only = ps.remove_criterion(p, "quality")
    with pytest.raises(SensitivityError, match="no siblings"):
        weight_sensitivity(only, None, "cost")
    degenerate = ps.set_judgement(ps.set_judgement(p, "quality", 0.0), "cost", 10.0)
    with pytest.raises(SensitivityError, match="local weight 1"):
        weight_sensitivity(degenerate, None, "cost")


def test_zero_weight_node_can_still_be_varied() -> None:
    p = ps.set_judgement(tiny_project(), "quality", 0.0)
    r = weight_sensitivity(p, None, "quality")
    assert r.base_weight == 0.0
    assert r.baseline_ranking == ["a", "b"]  # a wins on cost alone
    # V_a(t) = 0.8(1-t) + 0.6t, V_b(t) = 0.4(1-t) + 0.9t  ->  equal at t = 4/7
    assert r.first_winner_change_up is not None
    assert r.first_winner_change_up.weight == pytest.approx(4 / 7, abs=1e-15)
    assert r.first_winner_change_up.to_winner == "b"
    assert r.first_winner_change_down is None


def test_compare_scenarios_reports_changes_against_baseline() -> None:
    from mcda_studio.domain.criteria import Direction, LinearValueFunction

    p = ps.add_scenario(
        tiny_project(),
        Scenario(
            id="flip",
            name="Flip cost preference",
            value_function_overrides={"cost": LinearValueFunction(direction=Direction.INCREASING)},
        ),
    )
    cmp = compare_scenarios(p)
    assert cmp.baseline.ranking == ["a", "b"]
    (s,) = cmp.scenarios
    assert (
        s.ranking == ["b", "a"]
        and s.ranking_differs_from_baseline
        and s.winner_differs_from_baseline
    )
    assert s.rank_by_alternative == {"a": 2, "b": 1}
    with pytest.raises(SensitivityError, match="unknown scenario"):
        compare_scenarios(p, ["nope"])


def test_baseline_exactly_on_a_crossover_is_reported_as_a_tie() -> None:
    """Cost rated 3 vs Quality 4 puts the local Cost weight at 3/7, exactly the flip point of the
    hand-checked 2x2 case: A and B are tied at baseline, share rank 1 and the result says so."""
    p = ps.set_judgement(ps.set_judgement(tiny_project(), "cost", 3.0), "quality", 4.0)
    ranking = svc.evaluate_project(p).ranking
    assert [r.rank for r in ranking] == [1, 1]
    res = svc.sensitivity(p, "cost")
    assert res.base_weight == pytest.approx(3 / 7, abs=1e-15)
    assert [d.code for d in res.diagnostics] == ["BASELINE_ON_CROSSOVER"]
    assert res.ranking_stable_range == (res.base_weight, res.base_weight)
    assert [c.weight for c in res.crossovers] == [pytest.approx(3 / 7, abs=1e-12)]


def test_a_tie_at_weight_zero_that_any_weight_breaks_is_not_a_stable_ranking() -> None:
    """A and B agree on the only weighted criterion; the zero-weight one separates them:
    V_a(t) = 0.5(1 - t) + 0.2t, V_b(t) = 0.5(1 - t) + 0.8t, C is far behind throughout."""
    p = flat_project([[0.2, 0.5], [0.8, 0.5], [0.0, 0.1]], [0.0, 100.0])
    assert [r.rank for r in evaluate_mavt(p).ranking] == [1, 1, 3]
    res = weight_sensitivity(p, None, "c0")
    assert res.base_weight == 0.0
    assert res.crossovers == [] and res.rank_change_points == []  # nobody swaps places
    assert res.ranking_stable_range == (0.0, 0.0)
    assert [d.code for d in res.diagnostics] == ["BASELINE_TIE_SEPARATES"]


def test_the_cli_says_why_the_range_is_a_single_point(tmp_path: Path) -> None:
    p = flat_project([[0.2, 0.5], [0.8, 0.5]], [0.0, 100.0])
    file = tmp_path / "project.json"
    file.write_text(to_json_text(p), encoding="utf-8")
    out = CliRunner().invoke(cli_app, ["sensitivity", str(file), "--criterion", "c0"])
    assert out.exit_code == 0 and "only at 0.0000" in out.output
    text = " ".join(out.output.split())
    assert "crit 0: alternatives are tied at the baseline weight of 0 and separate at any" in text


def test_a_tie_at_weight_zero_that_lasts_or_no_tie_keeps_the_whole_range() -> None:
    lasting = flat_project([[0.8, 0.5], [0.8, 0.5], [0.0, 0.1]], [0.0, 100.0])
    untied = flat_project([[0.8, 0.6], [0.2, 0.5]], [0.0, 100.0])
    for p in (lasting, untied):
        res = weight_sensitivity(p, None, "c0")
        assert res.ranking_stable_range == (0.0, 1.0) and res.diagnostics == []


@pytest.mark.parametrize("ahead", ["a0", "a1"])
def test_joint_leaders_that_separate_are_not_an_unchanged_winner(ahead: str) -> None:
    """Whichever of the two is listed first, first place changes as soon as the weight rises."""
    gains = {"a0": [0.8, 0.2], "a1": [0.2, 0.8]}[ahead]
    p = flat_project([[gains[0], 0.5], [gains[1], 0.5], [0.0, 0.1]], [0.0, 100.0])
    res = weight_sensitivity(p, None, "c0")
    assert res.winner_stable_range == res.ranking_stable_range == (0.0, 0.0)
    assert res.first_winner_change_down is None
    up = res.first_winner_change_up
    assert up is not None and up.weight == 0.0
    assert (up.from_winner, up.to_winner) == ({"a0": "a1", "a1": "a0"}[ahead], ahead)


def test_joint_leaders_on_a_crossover_change_first_place_both_ways() -> None:
    """A leads above the baseline and B below it, so neither direction keeps both in first place.
    Break-even weights still say when the named leader, A, stops being first: only below."""
    p = flat_project([[0.8, 0.2], [0.2, 0.8], [0.9, 0.0]], [50.0, 50.0])
    res = weight_sensitivity(p, None, "c0")
    assert res.winner_stable_range == (0.5, 0.5)
    down, up = res.first_winner_change_down, res.first_winner_change_up
    assert down is not None and up is not None and down.weight == up.weight == 0.5
    assert (down.from_winner, down.to_winner) == ("a0", "a1")
    assert (up.from_winner, up.to_winner) == ("a1", "a0")
    lost_below, lost_above = first_place_lost(res, "a0")
    assert lost_below == down
    assert lost_above is not None and lost_above.to_winner == "a2"  # C overtakes A at 2/3
    assert lost_above.weight == pytest.approx(2 / 3, abs=1e-12)


@pytest.mark.parametrize("first", [0, 1])
def test_a_swap_between_near_identical_scores_at_the_baseline_is_not_missed(first: int) -> None:
    """The two tie exactly at weight 1/3: 30 x 0.000036 = 60 x 0.000018. Their lines are so close to
    parallel that rounding puts the calculated crossing 1.4e-12 away from the baseline."""
    rows = [[0.702074, 0.731718], [0.702038, 0.731736]]
    p = flat_project([rows[first], rows[1 - first]], [30.0, 60.0])
    res = weight_sensitivity(p, None, "c0")
    base = res.base_weight
    assert [c.weight for c in res.crossovers] == res.rank_change_points == [base]
    assert res.winner_stable_range == res.ranking_stable_range == (base, base)
    assert [d.code for d in res.diagnostics] == ["BASELINE_ON_CROSSOVER"]
    ahead_above, ahead_below = f"a{first}", f"a{1 - first}"
    down, up = res.first_winner_change_down, res.first_winner_change_up
    assert down is not None and up is not None and down.weight == up.weight == base
    assert (down.from_winner, down.to_winner) == (ahead_above, ahead_below)
    assert (up.from_winner, up.to_winner) == (ahead_below, ahead_above)
    # Each named leader is beaten on one side only.
    assert first_place_lost(res, ahead_above) == (down, None)
    assert first_place_lost(res, ahead_below) == (None, up)


def test_when_several_pass_at_once_the_highest_one_after_is_named() -> None:
    """All three tie at 0.5; the steepest line leads above it and the flattest below."""
    p = flat_project([[0.6, 0.4], [0.5, 0.5], [0.8, 0.2]], [50.0, 50.0])
    res = weight_sensitivity(p, None, "c0")
    down, up = res.first_winner_change_down, res.first_winner_change_up
    assert down is not None and up is not None and down.weight == up.weight == 0.5
    assert (down.to_winner, up.to_winner) == ("a1", "a2")
    assert first_place_lost(res, "a0") == (
        down.model_copy(update={"from_winner": "a0"}),
        up.model_copy(update={"from_winner": "a0"}),
    )
    # Two alternatives pass each of these at once.
    assert first_place_lost(res, "a1") == (None, up.model_copy(update={"from_winner": "a1"}))
    assert first_place_lost(res, "a2") == (down.model_copy(update={"from_winner": "a2"}), None)


def test_near_identical_scores_that_meet_away_from_the_baseline_name_the_real_leader() -> None:
    """All three meet exactly at 1/4, and lowering the weight past it puts the last one first.
    Rounding spreads the three calculated crossings over 2.9e-12."""
    rows = [[0.223381, 0.556524], [0.223399, 0.556518], [0.223351, 0.556534]]
    res = weight_sensitivity(flat_project(rows, [20.0, 50.0]), None, "c0")
    down = res.first_winner_change_down
    assert down is not None and down.weight == pytest.approx(0.25, abs=1e-9)
    assert (down.from_winner, down.to_winner) == ("a1", "a2")


def test_a_steep_line_is_named_over_a_nearly_parallel_one_meeting_the_leader_with_it() -> None:
    """All three meet exactly at 1/2. Just below it a2 leads; a1 is ahead of a0 only by a hair."""
    rows = [[0.5, 0.5], [0.499995, 0.500005], [0.3, 0.7]]
    p = flat_project(rows, [75.0, 25.0])
    down = weight_sensitivity(p, None, "c0").first_winner_change_down
    assert down is not None and down.weight == pytest.approx(0.5, abs=1e-10)
    assert (down.from_winner, down.to_winner) == ("a0", "a2")
    just_past = sensitivity_probe(p, None, "c0", down.weight - 1e-9)
    assert [a.alternative_id for a in just_past.alternatives if a.rank == 1] == ["a2"]


def test_a_chain_of_near_ties_names_the_alternative_that_takes_the_lead() -> None:
    """a1 ties a0 and a0 ties a2 within the tolerance, but a1 does not tie a2. The steep a2 leads
    just above the baseline; a0 is only a hair ahead of a1 there."""
    rows = [[0.5, 0.5], [0.5 - 1e-6, 0.5 + 1e-6 + 1e-12], [0.7, 0.3 - 1.2e-12]]
    p = flat_project(rows, [50.0, 50.0])
    up = weight_sensitivity(p, None, "c0").first_winner_change_up
    assert up is not None and (up.from_winner, up.to_winner) == ("a1", "a2")


def test_the_command_states_a_range_or_a_single_point(tmp_path: Path) -> None:
    tie = flat_project([[0.8, 0.2], [0.2, 0.8]], [50.0, 50.0])
    for project, shown in ((tiny_project(), "0.4286 to 1.0000"), (tie, "only at 0.5000")):
        path = JsonProjectRepository().save(project, tmp_path / "p.json")
        node = project.criteria[0].id
        out = CliRunner().invoke(cli_app, ["sensitivity", str(path), "--criterion", node])
        assert out.exit_code == 0 and shown in out.stdout, out.output


def test_a_gap_of_exactly_the_tolerance_is_a_tie_when_the_ranking_says_so() -> None:
    p = flat_project([[0.152, 0.102], [0.052, 0.102000000001]], [0.0, 100.0])
    assert [a.rank for a in sensitivity_probe(p, None, "c0", 0.0).alternatives] == [1, 1]
    res = weight_sensitivity(p, None, "c0")
    assert res.winner_stable_range == res.ranking_stable_range == (0.0, 0.0)
    assert [d.code for d in res.diagnostics] == ["BASELINE_TIE_SEPARATES"]


@pytest.mark.parametrize(
    ("ratings", "gap", "upward"), [([1e-9, 100.0], 1e-3, True), ([100.0, 1e-5], 1e-6, False)]
)
def test_a_tie_at_one_end_breaks_from_a_baseline_beside_that_end(
    ratings: list[float], gap: float, upward: bool
) -> None:
    """Equal at one end of the range, and still tied at a baseline just inside it: nobody swaps
    places, but first place stops being shared as soon as the weight moves away from that end."""
    rows = [[0.5 + gap, 0.5], [0.5, 0.5]] if upward else [[0.5, 0.5 + gap], [0.5, 0.5]]
    res = weight_sensitivity(flat_project(rows, ratings), None, "c0")
    base = res.base_weight
    assert 0.0 < base < 1.0 and res.crossovers == []
    expected = (0.0, base) if upward else (base, 1.0)
    assert res.winner_stable_range == res.ranking_stable_range == expected
    change = res.first_winner_change_up if upward else res.first_winner_change_down
    assert change is not None and (change.from_winner, change.to_winner) == ("a1", "a0")
    assert [d.code for d in res.diagnostics] == ["BASELINE_TIE_SEPARATES"]
    assert ("higher" if upward else "lower") in res.diagnostics[0].message


def _exact_stable_range(
    values: list[list[int]], ratings: list[int], first_place_only: bool = False
) -> tuple[Fraction, Fraction]:
    """Oracle in exact fractions, sharing no engine code: walk away from the baseline over every
    weight at which some pair is equal, and stop where the competition ranks (or, for first place
    only, who holds rank one) first differ."""
    rest = sum(ratings[1:])
    base = Fraction(ratings[0], sum(ratings))
    zero = [Fraction(sum(r * v for r, v in zip(ratings[1:], row[1:], strict=True)), rest)
            for row in values]  # fmt: skip
    one = [Fraction(row[0]) for row in values]

    def ranks(t: Fraction) -> list[int]:
        v = [a + t * (b - a) for a, b in zip(zero, one, strict=True)]
        found = [1 + sum(other > x for other in v) for x in v]
        return [int(r == 1) for r in found] if first_place_only else found

    roots = {Fraction(0), Fraction(1)}
    for i in range(len(values)):
        for k in range(i):
            d0, d1 = zero[i] - zero[k], one[i] - one[k]
            if d0 != d1 and 0 <= d0 / (d0 - d1) <= 1:
                roots.add(d0 / (d0 - d1))
    here = ranks(base)

    def walk(stops: list[Fraction]) -> Fraction:
        at = base
        for stop in stops:
            if ranks((at + stop) / 2) != here:
                return at
            at = stop
        return at

    return walk(sorted((r for r in roots if r < base), reverse=True)), walk(
        sorted(r for r in roots if r > base)
    )


def test_the_stable_range_matches_an_exact_oracle_on_random_ties() -> None:
    """Coarse whole-number inputs, so ties at the baseline are common; a quarter start at zero."""
    rng = random.Random(20261223)
    single = joint = 0
    for _ in range(400):
        n_alt, n_crit = rng.randint(2, 5), rng.randint(2, 4)
        values = [[rng.randint(0, 4) for _ in range(n_crit)] for _ in range(n_alt)]
        ratings = [rng.randint(0, 3) for _ in range(n_crit)]
        if sum(ratings[1:]) == 0:
            continue
        project = flat_project(
            [[v / 4 for v in row] for row in values], [10.0 * r for r in ratings]
        )
        res = weight_sensitivity(project, None, "c0", steps=2)
        lo, hi = _exact_stable_range(values, ratings)
        assert res.ranking_stable_range == (
            pytest.approx(float(lo), abs=1e-12),
            pytest.approx(float(hi), abs=1e-12),
        ), (values, ratings)
        single += lo == hi == 0
        lo, hi = _exact_stable_range(values, ratings, first_place_only=True)
        assert res.winner_stable_range == (
            pytest.approx(float(lo), abs=1e-12),
            pytest.approx(float(hi), abs=1e-12),
        ), (values, ratings)
        joint += lo == hi
    assert single >= 20 and joint >= 20  # the cases this guards are really exercised


def test_near_identical_scores_match_the_exact_oracle() -> None:
    """Whole numbers up to 100 million that differ by a few units, half of them tied at the
    baseline: the same measurements a project holds when its values are large and close."""
    rng = random.Random(20261224)
    top, tied = 10**8, 0
    for _ in range(300):
        ratings = [rng.randint(1, 5) for _ in range(2)]
        first = [rng.randint(top // 5, 4 * top // 5) for _ in range(2)]
        values = [first]
        for _ in range(rng.randint(1, 3)):
            step = rng.randint(-9, 9)
            nudge = rng.choice([0, rng.randint(-9, 9)])
            values.append([first[0] + ratings[1] * step + nudge, first[1] - ratings[0] * step])
        project = flat_project(
            [[v / top for v in row] for row in values], [10.0 * r for r in ratings]
        )
        res = weight_sensitivity(project, None, "c0", steps=2)
        for found, winners in ((res.ranking_stable_range, False), (res.winner_stable_range, True)):
            lo, hi = _exact_stable_range(values, ratings, first_place_only=winners)
            # Rounding moves a crossing between such shallow lines by up to about 1e-7.
            assert found == (
                pytest.approx(float(lo), abs=1e-6),
                pytest.approx(float(hi), abs=1e-6),
            ), (values, ratings)
        tied += lo == hi
    assert tied >= 50


@pytest.mark.parametrize("ratings", [[453.0, 0.015625], [1e6, 1.0], [1.0, 1e-9, 1e-9]])
def test_redistribution_keeps_weights_summing_to_one_when_a_weight_is_close_to_one(
    ratings: list[float],
) -> None:
    """Regression (found by a Hypothesis counter-example): with local weight wk ~ 0.99997,
    computing ``1 - wk`` by subtraction lost ~4 digits and the weights summed to 1 + 1.1e-12.
    The rest of the sibling group must be summed, not obtained by cancellation."""
    p = flat_project([[0.0] * len(ratings), [0.0] * len(ratings)], ratings)
    prep = prepare_mavt(p, p.analysis)
    for t in (0.0, 1e-6, 0.25, 0.5, 0.999999, 1.0):
        assert _global_with(prep, "c0", t).sum() == pytest.approx(1.0, abs=1e-14)


@pytest.mark.parametrize("example", ["supplier_selection", "nz_deeptech_vc"])
def test_sweep_values_are_fsum_sums_like_the_evaluation(example: str) -> None:
    """Every value on the grid is ``math.fsum`` of weight times partial value, correctly rounded and
    so the same on every platform; a BLAS product sums in a library-dependent order."""
    root = Path(__file__).resolve().parents[2]
    project = JsonProjectRepository().load(root / "examples" / example / "project.json")
    prep = prepare_mavt(project, project.analysis)
    for result in sensitivity_all(project):
        for g, t in enumerate(result.grid):
            weights = _global_with(prep, result.node_id, t)
            for i, alt in enumerate(prep.alt_ids):
                exact = math.fsum(
                    float(w) * float(v) for w, v in zip(weights, prep.partial[i], strict=True)
                )
                assert result.values[alt][g] == exact
