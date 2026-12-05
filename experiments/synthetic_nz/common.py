# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This
# checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Labels, external-only IO, append-only random stream registry."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np

LABEL = (
    "Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. "
    "This checks methods and pipelines. It says nothing about any real company, investor or fund."
)
REPO = Path(__file__).resolve().parents[2]
OUTPUT_ROOT = Path.home() / "synthetic-nz-out"
REFERENCE = OUTPUT_ROOT / "ref" / "venture_evidence_explorer"
PROCESSES = (
    "population",
    "traits",
    "names",
    "founders",
    "investors",
    "hazards",
    "activity",
    "reporting",
    "opportunities",
    "information",
    "judgement",
    "decisions",
    "followup",
    "counterfactual",
    "assessment",
    "closure_hiding_v2",
)


def validate_output(path: Path) -> Path:
    """Reject checkout paths (including symlinks) and enforce the authorized output root."""
    resolved = path.expanduser().resolve()
    if resolved == REPO or REPO in resolved.parents:
        raise ValueError("Generated data must not be inside the repository")
    base = OUTPUT_ROOT.resolve()
    if resolved != base and base not in resolved.parents:
        raise ValueError("Generated data must remain under ~/synthetic-nz-out")
    # A symlink that redirects the authorized root into another checkout is also refused.
    for ancestor in (resolved, *resolved.parents):
        if (ancestor / ".git").exists():
            raise ValueError("Generated data must not be inside any checkout")
    return resolved


def streams(seed: int) -> dict:
    children = np.random.SeedSequence(seed).spawn(len(PROCESSES))
    return {
        name: np.random.default_rng(child) for name, child in zip(PROCESSES, children, strict=True)
    }


def write_json(path: Path, value) -> None:
    path = validate_output(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {"label": LABEL, "data": value},
            sort_keys=True,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n",
        encoding="utf-8",
    )


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))["data"]


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path = validate_output(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=[*fields, "label"], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "label": LABEL})


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def digest_manifest(root: Path) -> dict:
    root = validate_output(root)
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for folder in ("panel-v1-info25", "panel-v1-info08", "truth", "analysis", "project")
        for p in sorted((root / folder).rglob("*"))
        if p.is_file() and p.name != "manifest.json"
    }
