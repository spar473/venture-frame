# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This
# checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Validation is independent of the event generation loop."""

import json
from datetime import date
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from .build import rubric
from .common import LABEL, read_csv, read_json
from .names import NameGuard, normalize

TABLES = (
    "ventures",
    "founders",
    "events",
    "investors",
    "evidence",
    "observations",
    "outcomes",
    "decisions",
)


def load_panel(root, panel):
    return {table: read_csv(root / panel / f"{table}.csv") for table in TABLES}


def validate_provenance(tables, links, flags):
    evidence = {x["snippet_id"]: x for x in tables["evidence"]}
    events = {x["event_id"]: x for x in tables["events"]}
    truth = {x["snippet_id"]: x for x in flags}
    provenance = {
        (x["venture_id"], x["as_of_date"], x["criterion_id"]): x["snippet_ids"] for x in links
    }
    assert len(provenance) == len(tables["observations"])
    for row in tables["observations"]:
        key = row["venture_id"], row["as_of_date"], row["criterion_id"]
        ids = provenance[key]
        if row["evidence_origin"] == "reported":
            assert ids, ("reported rating lacks provenance", key)
        else:
            assert not ids, ("judgement must not claim public provenance", key)
        if row["rung_or_missing"] == "missing":
            assert not ids
        for sid in ids:
            s = evidence[sid]
            assert s["venture_id"] == row["venture_id"] and s["criterion_id"] == row["criterion_id"]
            assert s["reported_date"] <= row["as_of_date"], ("time leakage", key, sid)
            assert truth[sid]["informative"]
            assert truth[sid]["true_rung"] == row["rung_or_missing"]
            event = events[truth[sid]["event_id"]]
            assert event["reported_date"] == s["reported_date"]
            assert event["event_date"] < s["reported_date"] <= row["as_of_date"]


def validate(root, panel):
    tables = load_panel(root, panel)
    for table, rows in tables.items():
        schema = json.loads(
            (Path(__file__).parent / "schemas" / f"{table}.schema.json").read_text()
        )
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        for row in rows:
            validator.validate(row)
            assert row["label"] == LABEL
        keys = {
            "observations": ("venture_id", "as_of_date", "criterion_id"),
            "outcomes": ("venture_id", "anchor_date", "endpoint"),
        }
        cols = keys.get(
            table,
            (
                {
                    "ventures": "venture_id",
                    "founders": "founder_id",
                    "events": "event_id",
                    "investors": "investor_id",
                    "evidence": "snippet_id",
                    "decisions": "decision_id",
                }.get(table),
            ),
        )
        assert len({tuple(row[k] for k in cols) for row in rows}) == len(rows), table
    vmap = {v["venture_id"]: v for v in tables["ventures"]}
    imap = {v["investor_id"]: v for v in tables["investors"]}
    for table in TABLES:
        if table not in {"ventures", "investors"}:
            assert all(row["venture_id"] in vmap for row in tables[table])
    for event in tables["events"]:
        assert event["event_date"] < event["reported_date"]
        assert event["event_date"] >= vmap[event["venture_id"]]["founded_date"]
        assert (event["event_type"] in {"funding_round", "grant"}) == bool(event["amount_nzd"])
        assert (event["event_type"] == "funding_round") == bool(event["stage_label"])
        assert not event["lead_investor_id"] or event["lead_investor_id"] in imap
        assert all(x in imap for x in json.loads(event["syndicate_ids"]))
    assert set(vmap) <= {
        e["venture_id"]
        for e in tables["events"]
        if e["event_type"] not in {"closure", "exit"} and e["event_date"] >= "2020-01-01"
    }
    leaves = {r["id"]: r for r in rubric()}
    for row in tables["observations"]:
        value = row["rung_or_missing"]
        assert value != "0"
        if row["as_of_date"] < vmap[row["venture_id"]]["first_tracked_date"]:
            assert value == "missing"
        if value != "missing":
            spec = leaves[row["criterion_id"]]
            if spec["numeric"]:
                assert 0 <= float(value) <= (200 if row["criterion_id"] == "market_size" else 40)
            else:
                assert 1 <= int(value) <= len(spec["labels"])
    assert len(tables["observations"]) == len(vmap) * 12 * 16
    for row in tables["outcomes"]:
        if row["status"] in {"unknown", "no_event"}:
            assert row["event_date"] == ""
        else:
            assert row["event_date"] >= row["anchor_date"]
            date.fromisoformat(row["event_date"])
    validate_provenance(
        tables,
        read_json(root / "truth" / f"links-{panel}.json"),
        read_json(root / "truth" / f"snippets-{panel}.json"),
    )
    assert not {"informative", "true_rung", "uniform"} & set(tables["evidence"][0])
    return {name: len(rows) for name, rows in tables.items()}


def validate_names(tables, reference):
    guard = NameGuard(reference)
    seen = set()
    for table in ("ventures", "founders", "investors"):
        for row in tables[table]:
            assert guard.safe(row["name"])
            value = normalize(row["name"])
            assert value not in seen
            seen.add(value)
    return {"checked": len(seen), "blocklist_size": guard.size, "collisions": 0}
