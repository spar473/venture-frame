# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Panel v2.2 screener-rating layer; see DESIGN_V2_2.md.

A mechanics demo: any lift it produces measures the generator's own assumptions, not evidence
about NZ ventures. This module reads only the v2.1 criterion latents and the public venture
table. Its source must not name any other v2.1 truth field or panel table (a test enforces it).
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path

import numpy as np

from .build import rubric, rung
from .build_v21 import V2_ROOT
from .common import LABEL, OUTPUT_ROOT, PROCESSES, read_csv, validate_output, write_json
from .config_v21 import CONFIG

VERSION = "synthetic-nz.v2.2"
RATER = "screener-s0"
SEED = CONFIG["seed"]
CHILD = 16
GATES = ("2020-06-30", "2022-06-30", "2025-06-30")
NOISE = {"low": 0.10, "high": 0.30}
BIAS_SD = 0.05
SUBSTREAMS = ("bias", "noise", "control_b", "control_a", "random")
V22_ROOT = OUTPUT_ROOT / "v2.2"
FIELDS = [
    "venture_id",
    "as_of_date",
    "criterion_id",
    "rung",
    "evidence_origin",
    "rater_id",
    "noise_setting",
    "version",
]
assert len(PROCESSES) == CHILD, "The screener stream must be a new, unused panel child"


def v22_output(path):
    resolved = validate_output(path)
    base = V22_ROOT.resolve()
    if resolved != base and base not in resolved.parents:
        raise ValueError("Panel v2.2 writes only under ~/synthetic-nz-out/v2.2")
    return resolved


def substreams():
    """Fresh generators for each call, so every build starts from the same state."""
    children = np.random.SeedSequence(SEED, spawn_key=(CHILD,)).spawn(len(SUBSTREAMS))
    return {
        name: np.random.default_rng(child) for name, child in zip(SUBSTREAMS, children, strict=True)
    }


def read_latents(path=V2_ROOT / "truth/ventures.json"):
    """Return only the 16 criterion latents per venture; every other field is dropped here."""
    return {vid: [float(x) for x in row["criteria"]] for vid, row in sorted(read_json_data(path))}


def read_json_data(path):
    with Path(path).open(encoding="utf-8") as file:
        return json.load(file)["data"].items()


def tracked(ventures, gate):
    return sorted(v["venture_id"] for v in ventures if v["first_tracked_date"] <= gate)


def generate(latents, ventures, *, permute_latents=False, gates=GATES):
    """Ratings[setting][gate][venture_id] = 16 rung strings in rubric order.

    permute_latents=True is control (b): each gate's latents are permuted among the ventures
    rated at that gate before the same model is applied, with the same bias and noise draws.
    """
    rub = rubric()
    rng = substreams()
    bias = rng["bias"].normal(0, BIAS_SD, len(rub))
    ratings = {setting: {} for setting in NOISE}
    for gate in gates:
        ids = tracked(ventures, gate)
        z = rng["noise"].standard_normal((len(ids), len(rub)))
        latent = np.asarray([latents[vid] for vid in ids])
        if permute_latents:
            latent = latent[rng["control_b"].permutation(len(ids))]
        for setting, sigma in NOISE.items():
            x = np.clip(latent + bias + sigma * z, 0, 1)
            ratings[setting][gate] = {
                vid: [rung(float(x[i, j]), c) for j, c in enumerate(rub)]
                for i, vid in enumerate(ids)
            }
    return ratings


def rows(ratings_for_setting, setting):
    rub = rubric()
    for gate, by_venture in sorted(ratings_for_setting.items()):
        for vid, values in sorted(by_venture.items()):
            for criterion, value in zip(rub, values, strict=True):
                yield dict(
                    venture_id=vid,
                    as_of_date=gate,
                    criterion_id=criterion["id"],
                    rung=value,
                    evidence_origin="judgement_only",
                    rater_id=RATER,
                    noise_setting=setting,
                    version=VERSION,
                )


def write_csv_gz(path, records):
    """Deterministic gzip (mtime 0, no file name) of the panel's labelled CSV format."""
    path = v22_output(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=[*FIELDS, "label"], lineterminator="\n")
    writer.writeheader()
    for record in records:
        writer.writerow({**record, "label": LABEL})
    with path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
        gz.write(text.getvalue().encode("utf-8"))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_ratings(path):
    """Ratings[gate][venture_id] = 16 rung strings, from a written gzip CSV."""
    order = {c["id"]: j for j, c in enumerate(rubric())}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as file:
        records = list(csv.DictReader(file))
    out = {}
    for r in records:
        if r["label"] != LABEL or r["evidence_origin"] != "judgement_only":
            raise ValueError("A v2.2 rating lacks the label or the judgement-only flag")
        out.setdefault(r["as_of_date"], {}).setdefault(r["venture_id"], [None] * len(order))
        out[r["as_of_date"]][r["venture_id"]][order[r["criterion_id"]]] = r["rung"]
    return out


def build(out):
    out = v22_output(out)
    ventures = read_csv(V2_ROOT / "panel-v21-info25/ventures.csv")
    latents = read_latents()
    digests = {}
    for name, permuted in (("screener", False), ("control-b", True)):
        ratings = generate(latents, ventures, permute_latents=permuted)
        for setting in NOISE:
            target = out / "ratings" / f"{name}-{setting}.csv.gz"
            digests[target.name] = write_csv_gz(target, rows(ratings[setting], setting))
    write_json(
        out / "ratings" / "manifest.json",
        dict(
            version=VERSION,
            seed=SEED,
            spawn_key=[CHILD],
            substreams=list(SUBSTREAMS),
            gates=list(GATES),
            noise=NOISE,
            bias_sd=BIAS_SD,
            files=digests,
        ),
    )
    return digests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=V22_ROOT)
    print(json.dumps(build(parser.parse_args().out), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
