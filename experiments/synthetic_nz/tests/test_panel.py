# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This
# checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Small external fixture, strict identity and explicit negative controls."""

import copy
import hashlib

import pytest
from experiments.synthetic_nz import common
from experiments.synthetic_nz.build import build
from experiments.synthetic_nz.common import REFERENCE, digest_manifest, read_json
from experiments.synthetic_nz.names import within_two
from experiments.synthetic_nz.validate import (
    load_panel,
    validate,
    validate_names,
    validate_provenance,
)


# The generator refuses any output path outside its authorized root, so scratch builds go to
# pytest's temporary folder by pointing that root at the folder, never into ~/synthetic-nz-out.
@pytest.fixture(scope="session")
def scratch_panels(tmp_path_factory):
    base = tmp_path_factory.mktemp("synthetic-nz-panel")
    a, b = base / "test-build-a", base / "test-build-b"
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(common, "OUTPUT_ROOT", base)
        build(a, n=120)
        build(b, n=120)
    return base, a, b


@pytest.fixture
def generated(scratch_panels, monkeypatch):
    base, a, b = scratch_panels
    monkeypatch.setattr(common, "OUTPUT_ROOT", base)
    return a, b


def test_byte_determinism_and_manifest(generated):
    a, b = generated
    assert digest_manifest(a) == digest_manifest(b)
    for root in (a, b):
        manifest = read_json(root / "truth/manifest.json")
        assert manifest == digest_manifest(root)
        for name, digest in manifest.items():
            assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest


@pytest.mark.parametrize("panel", ["panel-v1-info25", "panel-v1-info08"])
def test_schema_relations_temporal_and_missing(generated, panel):
    root = generated[0]
    counts = validate(root, panel)
    assert counts["ventures"] == 120
    assert counts["outcomes"] == 360
    validate_names(load_panel(root, panel), REFERENCE)


def test_paired_panels_share_everything_except_information(generated):
    root = generated[0]
    a, b = (load_panel(root, p) for p in ("panel-v1-info25", "panel-v1-info08"))
    for name in ("ventures", "founders", "investors", "events", "decisions", "outcomes"):
        assert a[name] == b[name]
    assert len(a["evidence"]) == len(b["evidence"])
    fa = read_json(root / "truth/snippets-panel-v1-info25.json")
    fb = read_json(root / "truth/snippets-panel-v1-info08.json")
    assert all(not sb["informative"] or sa["informative"] for sa, sb in zip(fa, fb, strict=True))
    for table in (a, b):
        assert any(r["rung_or_missing"] == "missing" for r in table["observations"])


def test_planted_time_leak_is_rejected(generated):
    root = generated[0]
    panel = "panel-v1-info25"
    tables = load_panel(root, panel)
    links = read_json(root / "truth" / f"links-{panel}.json")
    flags = read_json(root / "truth" / f"snippets-{panel}.json")
    original = copy.deepcopy(tables)
    row = next(x for x in tables["observations"] if x["evidence_origin"] == "reported")
    row["as_of_date"] = "1900-01-01"
    key = next(
        x
        for x in links
        if x["venture_id"] == row["venture_id"]
        and x["criterion_id"] == row["criterion_id"]
        and x["as_of_date"]
        == original["observations"][tables["observations"].index(row)]["as_of_date"]
    )
    key["as_of_date"] = "1900-01-01"
    with pytest.raises(AssertionError, match="time leakage"):
        validate_provenance(tables, links, flags)


def test_terminal_events_stop_activity_and_capacities_hold(generated):
    root = generated[0]
    events = read_json(root / "truth/events.json")
    terminal = {
        e["venture_id"]: e["event_date"] for e in events if e["event_type"] in {"closure", "exit"}
    }
    for event in events:
        if event["venture_id"] in terminal:
            assert event["event_date"] <= terminal[event["venture_id"]]
    rows = load_panel(root, "panel-v1-info25")["decisions"]
    capacity = read_json(root / "truth/config.json")["capacity"]
    for cohort in {r["cohort_id"] for r in rows}:
        group = [r for r in rows if r["cohort_id"] == cohort]
        assert (
            sum(r["action"] == "advance" for r in group)
            <= capacity[int(group[0]["decider_id"][1:])]
        )
        assert all(int(r["capacity_remaining"]) >= 0 for r in group)


def test_edit_distance_is_exact_for_near_names():
    assert within_two("cafe", "cafe")
    assert within_two("cafe", "caffee")
    assert not within_two("cafe", "synthventurequrozavixel")


def test_public_template_assertions_reproduce_ratings_without_truth(generated):
    from experiments.synthetic_nz.build import rubric
    from experiments.synthetic_nz.text import rating_from_text

    specs = {c["id"]: c for c in rubric()}
    root = generated[0]
    for panel in ("panel-v1-info25", "panel-v1-info08"):
        flags = {x["snippet_id"]: x for x in read_json(root / "truth" / f"snippets-{panel}.json")}
        for row in load_panel(root, panel)["evidence"]:
            parsed = rating_from_text(row["text"], specs[row["criterion_id"]])
            truth = flags[row["snippet_id"]]
            assert parsed == (truth["true_rung"] if truth["informative"] else "missing")
