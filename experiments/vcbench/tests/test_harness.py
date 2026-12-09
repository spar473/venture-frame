"""The harness implements PROTOCOL.md exactly. Invented data only (never VCBench rows)."""

import math
from pathlib import Path

import numpy as np
import pytest
from sklearn.metrics import average_precision_score

import evaluate as ev
from models import Majority, PriorIndustry, StructGB, StructLR
from text import Combined, TfidfLR, TfidfSVM


def invented(n: int = 400, seed: int = 0) -> ev.Data:
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.15).astype(int)
    words = np.where(y == 1, "alpha beta", "gamma delta")
    noise = rng.choice(["one", "two", "three", "alpha", "gamma"], n)
    text = np.array([f"{w} {z} invented" for w, z in zip(words, noise, strict=True)], dtype=object)
    X = rng.normal(size=(n, 3)) + y[:, None] * 0.5
    X[rng.random(n) < 0.1, 0] = np.nan
    industry = rng.choice(["Invented A", "Invented B", "Invented C"], n).astype(object)
    return ev.Data(
        ids=np.array([f"inv-{i}" for i in range(n)], dtype=object),
        y=y,
        text=text,
        X=X,
        industry=industry,
    )


@pytest.mark.parametrize("seed", range(5))
def test_weighted_ap_matches_sklearn_with_ties_and_weights(seed: int) -> None:
    rng = np.random.default_rng(seed)
    y = (rng.random(200) < 0.2).astype(int)
    s = np.round(rng.random(200), 1)  # many ties
    assert ev.weighted_ap(y, s) == pytest.approx(average_precision_score(y, s))
    w = rng.integers(0, 4, 200).astype(float)
    assert ev.weighted_ap(y, s, w) == pytest.approx(average_precision_score(y, s, sample_weight=w))
    rep = np.repeat(np.arange(200), w.astype(int))
    assert ev.weighted_ap(y, s, w) == pytest.approx(average_precision_score(y[rep], s[rep]))


def test_threshold_maximises_f05_and_prefers_the_higher_on_ties() -> None:
    y = np.array([1, 0, 1, 0, 0, 0])
    s = np.array([0.9, 0.8, 0.7, 0.3, 0.2, 0.1])
    t = ev.best_threshold(y, s)
    best = max(ev.f_beta(y, s >= c) for c in np.unique(s))
    assert ev.f_beta(y, s >= t) == pytest.approx(best)
    # two thresholds tie (0.9 alone vs 0.9+0.8+0.7 give different F); build an exact tie:
    y2, s2 = np.array([1, 0, 0, 1]), np.array([0.9, 0.8, 0.7, 0.6])
    f = {c: ev.f_beta(y2, s2 >= c) for c in s2}
    top = max(f.values())
    assert ev.best_threshold(y2, s2) == max(c for c, v in f.items() if v == top)


def test_threshold_groups_tied_scores() -> None:
    y = np.array([1, 0, 0, 0])
    s = np.array([0.5, 0.5, 0.1, 0.1])
    assert ev.best_threshold(y, s) == 0.5


def test_f_beta_is_zero_with_no_flags() -> None:
    assert ev.f_beta(np.array([1, 0]), np.array([False, False])) == 0.0


def test_temperature_recovers_a_planted_scale() -> None:
    rng = np.random.default_rng(1)
    z_true = rng.normal(0, 2, 20000)
    y = (rng.random(20000) < ev.sigmoid(z_true)).astype(int)
    assert ev.fit_temperature(3 * z_true, y) == pytest.approx(3, rel=0.08)
    assert ev.fit_temperature(np.zeros(10), y[:10]) == 1.0


def test_ece_is_zero_when_calibrated_per_bin_and_positive_otherwise() -> None:
    p = np.array([0.1] * 10 + [0.9] * 10)
    y = np.array([1] + [0] * 9 + [1] * 9 + [0])
    assert ev.ece(y, p) == pytest.approx(0.0)
    assert ev.ece(y, np.full(20, 0.5)) == pytest.approx(0.0)
    assert ev.ece(np.array([1, 1]), np.array([0.2, 0.2])) == pytest.approx(0.8)


def test_seeds_are_fixed_and_distinct() -> None:
    assert ev.outer_seed(0) == ev.outer_seed(0)
    seeds = {ev.outer_seed(r) for r in range(5)} | {
        ev.inner_seed(r, k) for r in range(5) for k in range(5)
    }
    assert len(seeds) == 30


def test_top_k_breaks_ties_by_the_key_not_by_position() -> None:
    s = np.array([0.5, 0.9, 0.5, 0.5])
    assert list(ev.top_k_order(s, np.array([3, 0, 1, 2]))) == [1, 2, 3, 0]


def test_tiebreak_keys_are_deterministic_and_ignore_row_order() -> None:
    ids = np.array(["inv-a", "inv-b", "inv-c"], dtype=object)
    k = ev.tiebreak_keys(ids)
    assert list(ev.tiebreak_keys(ids[::-1])) == list(k[::-1])
    assert len(set(k.tolist())) == 3


def test_constant_scores_give_chance_budget_metrics_even_if_the_file_is_label_sorted() -> None:
    n = 2000
    y = np.r_[np.ones(200, int), np.zeros(n - 200, int)]  # positives first, like the real file
    ids = np.array([f"inv-{i}" for i in range(n)], dtype=object)
    m = ev.fold_metrics(y, np.full(n, 0.1), ev.tiebreak_keys(ids), "proba", 0.5, 1.0)
    assert abs(m["precision_at_10"] - 0.1) < 0.04


class Spy:
    """Records which founders it was fitted on and asserts it never scores one of them."""

    kind = "proba"
    seen: list[set[int]] = []

    def fit(self, data, idx, seed):  # type: ignore[no-untyped-def]
        self.fitted = set(idx.tolist())
        Spy.seen.append(self.fitted)
        return self

    def score(self, data, idx):  # type: ignore[no-untyped-def]
        assert not (self.fitted & set(idx.tolist())), "scored a founder it was fitted on"
        return np.random.default_rng(len(idx)).random(len(idx))


def test_nested_cv_never_scores_a_training_founder_and_test_folds_partition() -> None:
    data = invented(200)
    Spy.seen = []
    results = ev.run_model(data, [ev.Candidate("spy", Spy)], repeats=[0, 1])
    assert len(results) == 10
    for rep in (0, 1):
        te = np.concatenate([r["te"] for r in results if r["metrics"]["repeat"] == rep])
        assert sorted(te.tolist()) == list(range(200))
    assert len(Spy.seen) == 10 * (ev.N_INNER + 1)


def test_ties_in_inner_ap_keep_the_first_candidate() -> None:
    data = invented(200)
    res = ev.run_model(
        data, [ev.Candidate("first", Majority), ev.Candidate("second", Majority)], repeats=[0]
    )
    assert {r["selected"] for r in res} == {"first"}


def test_majority_never_flags_and_has_prevalence_ap() -> None:
    data = invented(300)
    res = ev.run_model(data, [ev.Candidate("majority", Majority)], repeats=[0])
    for r in res:
        m = r["metrics"]
        assert m["n_flagged"] == 0 and m["f05"] == 0.0
        assert m["ap"] == pytest.approx(m["positives"] / m["n"])


def test_prior_industry_shrinks_and_handles_unseen() -> None:
    data = invented(300)
    idx = np.flatnonzero(data.industry != "Invented C")
    model = PriorIndustry(m=20).fit(data, idx, 0)
    unseen = np.flatnonzero(data.industry == "Invented C")[:3]
    assert np.allclose(model.score(data, unseen), model.overall)
    a = idx[data.industry[idx] == "Invented A"]
    raw = data.y[a].mean()
    assert (
        min(raw, model.overall) - 1e-12
        <= model.rates["Invented A"]
        <= max(raw, model.overall) + 1e-12
    )


@pytest.mark.parametrize(
    "model", [StructLR(), StructGB(max_iter=20), TfidfLR(), TfidfSVM(), Combined()]
)
def test_models_learn_the_planted_signal(model) -> None:  # type: ignore[no-untyped-def]
    data = invented(400)
    tr, te = np.arange(300), np.arange(300, 400)
    s = model.fit(data, tr, 0).score(data, te)
    assert ev.weighted_ap(data.y[te], s) > data.y[te].mean() + 0.1


def test_tfidf_vocabulary_comes_from_training_rows_only() -> None:
    data = invented(50)
    data.text[40:] = "zzzonlyintest " + data.text[40:]
    model = TfidfLR().fit(data, np.arange(40), 0)
    assert not any("zzzonlyintest" in t for t in model.vec.get_feature_names_out())


def test_fold_metrics_budget_and_coverage() -> None:
    y = np.array([1, 0, 0, 0, 0, 0, 0, 0, 0, 1] * 2)
    s = np.linspace(1, 0, 20)
    m = ev.fold_metrics(y, s, np.arange(20, dtype=np.uint64), "proba", 0.5, 1.0)
    assert m["precision_at_5"] == 1.0 and m["recall_at_5"] == 0.25
    assert 0 <= m["aurc"] <= 1 and not math.isnan(m["precision_at_cov_50"])


def test_paired_bootstrap_of_a_model_against_itself_is_exactly_zero() -> None:
    data = invented(300)
    res = ev.run_model(data, [ev.Candidate("lr", TfidfLR)], repeats=[0])
    table = {(r["metrics"]["repeat"], r["metrics"]["fold"]): (r["te"], r["scores"]) for r in res}
    out = ev.paired_bootstrap(data.y, table, table, n_boot=50)
    assert out["delta_ap"] == 0.0 and out["ci95"] == [0.0, 0.0] and not out["beats_baseline"]


def test_paired_bootstrap_detects_a_clearly_better_model() -> None:
    rng = np.random.default_rng(3)
    y = (rng.random(1000) < 0.2).astype(int)
    folds = np.array_split(rng.permutation(1000), 5)
    good = {(0, k): (f, y[f] + rng.normal(0, 0.3, len(f))) for k, f in enumerate(folds)}
    bad = {(0, k): (f, rng.random(len(f))) for k, f in enumerate(folds)}
    out = ev.paired_bootstrap(y, good, bad, n_boot=200)
    assert out["beats_baseline"] and out["ci95"][0] > 0
    assert not ev.paired_bootstrap(y, bad, good, n_boot=200)["beats_baseline"]


def test_gradient_boosting_survives_a_column_missing_in_all_training_rows() -> None:
    data = invented(200)
    data.X[:150, 1] = np.nan
    model = StructGB(max_iter=10).fit(data, np.arange(150), 0)
    assert model.score(data, np.arange(150, 200)).shape == (50,)


def test_setfit_never_writes_checkpoints_inside_the_repo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import load
    from text import setfit_args

    monkeypatch.setenv("MCDA_DATA", str(tmp_path))
    args = setfit_args(1, 16, 20)
    assert args["save_strategy"] == "no"
    out = Path(args["output_dir"]).resolve()
    assert load.REPO_ROOT not in out.parents and out != load.REPO_ROOT
    monkeypatch.setenv("MCDA_DATA", str(load.REPO_ROOT / "experiments"))
    with pytest.raises(load.InsideRepositoryError):
        setfit_args(1, 16, 20)


@pytest.mark.parametrize("make", [StructLR, TfidfLR, PriorIndustry])
def test_scores_do_not_depend_on_row_position(make) -> None:  # type: ignore[no-untyped-def]
    """Deviation 3: permuting the rows permutes the scores and changes nothing else."""
    data = invented(300)
    perm = np.random.default_rng(7).permutation(300)
    shuffled = data.subset(perm)
    tr = np.arange(200)
    a = make().fit(data, perm[tr], 0).score(data, perm[200:])
    b = make().fit(shuffled, tr, 0).score(shuffled, np.arange(200, 300))
    assert np.allclose(a, b)


def test_nli_hypotheses_are_the_protocol_wording_verbatim() -> None:
    import re

    from nli import HYPOTHESES

    protocol = (Path(__file__).resolve().parents[1] / "PROTOCOL.md").read_text(encoding="utf-8")
    found = dict(re.findall(r'- (H[1-4]) "([^"]+)"', protocol))
    assert found == HYPOTHESES


def test_precomputed_scores_fit_nothing_and_average_columns() -> None:
    from models import Precomputed

    data = invented(10)
    data.extra["z"] = np.arange(20, dtype=float).reshape(10, 2)
    m = Precomputed("z").fit(data, np.arange(5), 0)
    assert np.allclose(m.score(data, np.array([0, 9])), [0.5, 18.5])
    assert np.allclose(Precomputed("z", 1).score(data, np.array([3])), [7.0])
