# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Reuse every v1 row/provenance assertion and add the public decider foreign key."""

import json
from pathlib import Path

from jsonschema import Draft202012Validator

from .common import LABEL, REFERENCE, read_csv
from .names import normalize
from .names_v2 import NameGuardV2
from .validate import load_panel, validate


def validate_deciders(tables, deciders):
    schema = json.loads((Path(__file__).parent / "schemas/deciders.schema.json").read_text())
    validator = Draft202012Validator(schema)
    for row in deciders:
        validator.validate(row)
    ids = {row["id"] for row in deciders}
    assert len(ids) == len(deciders) == 3
    assert all(row["decider_id"] in ids for row in tables["decisions"]), (
        "Unresolved decider foreign key"
    )
    assert all(row["label"] == LABEL for row in deciders)


def validate_v2(root, panel):
    counts = validate(root, panel)
    tables = load_panel(root, panel)
    deciders = read_csv(root / panel / "deciders.csv")
    validate_deciders(tables, deciders)
    counts["deciders"] = len(deciders)
    return counts


def names_v2(tables, reference=REFERENCE):
    guard = NameGuardV2(reference)
    seen = set()
    for table in ("ventures", "founders", "investors"):
        for row in tables[table]:
            assert guard.safe(row["name"]), "Full-name or bare-token blocklist distance violation"
            value = normalize(row["name"])
            assert value not in seen
            seen.add(value)
    return dict(
        checked=len(seen),
        blocklist_size=guard.size,
        full_name_collisions=0,
        bare_token_collisions=0,
    )
