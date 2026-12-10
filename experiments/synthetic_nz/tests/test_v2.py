# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""V2 contracts add checks; original v1 tests and statistical bars remain intact."""

from collections import defaultdict

import pytest
from experiments.synthetic_nz import build_v2, common
from experiments.synthetic_nz.build import simulate
from experiments.synthetic_nz.build_v2 import (
    PANELS,
    build,
    load_truth,
    manifest,
    v2_output,
)
from experiments.synthetic_nz.common import OUTPUT_ROOT, REFERENCE, read_csv, read_json
from experiments.synthetic_nz.config import CONFIG as V1
from experiments.synthetic_nz.config_v2 import CONFIG
from experiments.synthetic_nz.names import NameGuard
from experiments.synthetic_nz.names_v2 import NameGuardV2
from experiments.synthetic_nz.v2_power import endpoint_rows, expected_power, require_power
from experiments.synthetic_nz.v2_validate import names_v2, validate_deciders, validate_v2
from experiments.synthetic_nz.validate import load_panel, validate_provenance
from jsonschema import ValidationError


# The generator refuses any output path outside its authorized roots, so scratch builds go to
# pytest's temporary folder by pointing both roots at the folder, never into ~/synthetic-nz-out.
# Tests that do not take this fixture (the v1-root refusal) keep the real roots.
def point_roots_at(patch, base):
    patch.setattr(common, "OUTPUT_ROOT", base)
    patch.setattr(build_v2, "V2_ROOT", base)


@pytest.fixture(scope="module")
def scratch_v2(tmp_path_factory):
    base = tmp_path_factory.mktemp("synthetic-nz-v2")
    a, b = base / "fixture-a", base / "fixture-b"
    with pytest.MonkeyPatch.context() as patch:
        point_roots_at(patch, base)
        build(a, n=120, fixture=True)
        build(b, n=120, fixture=True)
    return base, a, b


@pytest.fixture
def fixture_v2(scratch_v2, monkeypatch):
    base, a, b = scratch_v2
    point_roots_at(monkeypatch, base)
    return a, b


def test_v2_fixture_regenerates_bytes_and_manifest(fixture_v2):
    a, b = fixture_v2
    assert manifest(a) == manifest(b)
    assert read_json(a / "truth/data-manifest.json") == manifest(a)
    for key in manifest(a):
        assert (a / key).read_bytes() == (b / key).read_bytes()


@pytest.mark.parametrize("panel", PANELS)
def test_v2_schemas_names_and_decider_foreign_key(fixture_v2, panel):
    root = fixture_v2[0]
    counts = validate_v2(root, panel)
    assert counts["ventures"] == 120 and counts["deciders"] == 3
    names_v2(load_panel(root, panel))


def test_unknown_decider_plant_fails(fixture_v2):
    root = fixture_v2[0]
    deciders = read_csv(root / PANELS[0] / "deciders.csv")
    with pytest.raises(AssertionError, match="Unresolved decider"):
        validate_deciders({"decisions": [{"decider_id": "d9"}]}, deciders)


def test_bare_token_plant_is_caught_when_full_name_would_pass():
    guard = object.__new__(NameGuardV2)
    guard.by_length = defaultdict(list, {len("cafebexo"): ["cafebexo"]})
    guard.used = set()
    assert NameGuard.safe(guard, "SynthVenture CaféBexo")
    assert not guard.safe("SynthVenture CaféBexo")
    assert not guard.safe("SynthVenture CafBexo")
    assert guard.safe("SynthVenture QuroNoxaZavi")


def test_future_evidence_plant_still_fails(fixture_v2):
    root = fixture_v2[0]
    panel = PANELS[0]
    tables = load_panel(root, panel)
    links = read_json(root / "truth" / f"links-{panel}.json")
    flags = read_json(root / "truth" / f"snippets-{panel}.json")
    sid = next(row["snippet_ids"][0] for row in links if row["snippet_ids"])
    evidence = next(row for row in tables["evidence"] if row["snippet_id"] == sid)
    evidence["reported_date"] = "2030-01-01"
    with pytest.raises(AssertionError, match="time leakage"):
        validate_provenance(tables, links, flags)


@pytest.mark.parametrize("plant", ["zero", "before_tracking"])
def test_missing_zero_and_pretracking_plants_still_fail(fixture_v2, monkeypatch, plant):
    from experiments.synthetic_nz import validate as validation

    root = fixture_v2[0]
    tables = load_panel(root, PANELS[0])
    if plant == "zero":
        next(r for r in tables["observations"] if r["rung_or_missing"] == "missing")[
            "rung_or_missing"
        ] = "0"
    else:
        row = tables["observations"][0]
        tables["ventures"][0]["first_tracked_date"] = "2030-01-01"
        row["rung_or_missing"] = "1"
    monkeypatch.setattr(validation, "load_panel", lambda *_: tables)
    with pytest.raises((AssertionError, ValidationError)):
        validation.validate(root, PANELS[0])


def test_only_information_text_and_derived_observations_change(fixture_v2):
    root = fixture_v2[0]
    for table in (
        "ventures",
        "founders",
        "investors",
        "events",
        "outcomes",
        "decisions",
        "deciders",
    ):
        assert (root / PANELS[0] / f"{table}.csv").read_bytes() == (
            root / PANELS[1] / f"{table}.csv"
        ).read_bytes()
    assert (root / PANELS[0] / "evidence.csv").read_bytes() != (
        root / PANELS[1] / "evidence.csv"
    ).read_bytes()
    assert (root / PANELS[0] / "observations.csv").read_bytes() != (
        root / PANELS[1] / "observations.csv"
    ).read_bytes()


def test_single_hiding_mechanism_has_no_second_loss_gate(fixture_v2):
    root = fixture_v2[0]
    truth = load_truth(root)
    uniforms = truth["closure_hiding_uniforms"]
    closures = [e for e in truth["events"] if e["event_type"] == "closure"]
    assert closures
    level = truth["config"]["closure_hiding_probability"]
    for event in closures:
        assert event["ever_reported"] == (uniforms[event["venture_id"]] >= level)
        assert event["report_probability"] == 1 - level
    public = {
        r["venture_id"]: r
        for r in read_csv(root / PANELS[0] / "outcomes.csv")
        if r["endpoint"] == "closed"
    }
    actual = {
        r["venture_id"]: r
        for r in truth["outcomes"]
        if r["endpoint"] == "closed" and r["status"] == "event"
    }
    for event in closures:
        if event["venture_id"] not in actual:
            continue
        visible = event["ever_reported"] and event["reported_date"] <= truth["config"]["end"]
        assert (public[event["venture_id"]]["status"] == "event") == visible


def test_calibration_core_matches_full_hazard_paths(fixture_v2):
    truth = load_truth(fixture_v2[0])
    _, latent, events, intervals = simulate(
        truth["config"], CONFIG["seed"], REFERENCE, core_only=True
    )
    fields = ("venture_id", "event_date", "event_type", "stage", "stage_label", "amount_nzd")
    assert [[row[k] for k in fields] for row in events] == [
        [row[k] for k in fields] for row in truth["events"]
    ]
    assert intervals == truth["risk_intervals"]
    for vid in latent:
        assert latent[vid]["traits"] == truth["ventures"][vid]["traits"]


def test_power_gate_rejects_weak_fixture_without_changing_bar(fixture_v2):
    truth = load_truth(fixture_v2[0])
    power = expected_power(endpoint_rows(truth), truth["config"])
    assert any(not row["pass_gate"] for row in power)
    with pytest.raises(RuntimeError, match="Power gate failed"):
        require_power(truth)
    assert CONFIG["power_required"] == 0.8
    assert CONFIG["decider_weights"] == V1["decider_weights"]
    assert CONFIG["seed"] == V1["seed"] and CONFIG["recovery_seed"] == V1["recovery_seed"]
    for key in ("recovery_l1_bar", "dd11_ratio_bar", "dd11_questions"):
        assert CONFIG[key] == V1[key]


def test_v2_refuses_v1_output_root():
    with pytest.raises(ValueError, match="overwrite v1"):
        v2_output(OUTPUT_ROOT)
