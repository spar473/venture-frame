"""Write the showcase screening memos: one per company for Case 2 and the Velocity analyst case.

Each memo is the engine's alternative brief with Venture Frame's wording
(``cases/memos/wording.json``). Case 2 passes its decision record, so its recommendation line is
the recorded (illustrative) decision; the Velocity case has none, so its memos say so. A thesis
written by a person outside the project (``cases/memos/theses.json``) is shown signed and dated;
it never changes the project or its fingerprint.

    python scripts/build_memos.py          # rewrite cases/memos/
    python scripts/build_memos.py --check  # exit 1 if any committed memo is stale
"""

import argparse
import sys
from datetime import date
from pathlib import Path

from pydantic import TypeAdapter

from mcda_studio.domain.decision import DecisionRecord
from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.services.brief_service import BriefThesis, BriefWording, alternative_brief
from mcda_studio.services.decision_record_service import DecisionRecordV2
from mcda_studio.storage.json_repository import JsonProjectRepository

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "cases" / "memos"
GENERATED_ON = date(2026, 12, 13)
CASES = {
    "case-2": ROOT / "examples" / "nz_venture_screening",
    "velocity": ROOT / "examples" / "velocity_100k_winners_analyst_2026",
}
THESES: TypeAdapter[dict[str, dict[str, BriefThesis]]] = TypeAdapter(
    dict[str, dict[str, BriefThesis]]
)
RECORDS: TypeAdapter[DecisionRecord | DecisionRecordV2] = TypeAdapter(
    DecisionRecord | DecisionRecordV2
)


def memos() -> dict[Path, str]:
    wording = BriefWording.model_validate_json((OUT / "wording.json").read_bytes())
    theses = THESES.validate_json((OUT / "theses.json").read_bytes())
    repo = JsonProjectRepository()
    out: dict[Path, str] = {}
    for folder, example in CASES.items():
        project = repo.load(example / "project.json")
        dossier = EvidenceDossier.model_validate_json((example / "evidence.json").read_bytes())
        record_file = example / "decision.json"
        record = RECORDS.validate_json(record_file.read_bytes()) if record_file.exists() else None
        for alternative in project.alternatives:
            out[OUT / folder / f"{alternative.id}.html"] = alternative_brief(
                project,
                alternative.id,
                None,
                dossier,
                record,
                None,
                GENERATED_ON,
                wording,
                thesis=theses.get(folder, {}).get(alternative.id),
            )
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for path, html in memos().items():
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != html:
                stale.append(path.relative_to(ROOT))
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html, encoding="utf-8", newline="\n")
    if stale:
        print("Stale memos: " + ", ".join(map(str, stale)), file=sys.stderr)
        return 1
    print("Memos current" if args.check else f"Wrote memos in {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
