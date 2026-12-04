"""Rung 5 fixed inputs (no model is loaded here)."""

from pathlib import Path

import laya_rung
from nli import HYPOTHESES

PROTOCOL = Path(__file__).resolve().parents[1] / "PROTOCOL.md"
REQS = Path(__file__).resolve().parents[2] / "requirements-laya.txt"


def test_questions_are_the_fixed_wordings_as_yes_no_questions() -> None:
    assert list(laya_rung.QUESTIONS) == ["q1", "q2", "q3", "q4"]
    for q, h in zip(laya_rung.QUESTIONS.values(), HYPOTHESES.values(), strict=True):
        assert q == {"type": "noul", "instructions": laya_rung.PREFIX + h}


def test_the_prefix_and_revision_are_the_ones_in_the_protocol() -> None:
    text = PROTOCOL.read_text(encoding="utf-8")
    assert f'"{laya_rung.PREFIX}"' in text
    assert laya_rung.LAYA_REVISION[:7] in text


def test_laya_requirements_are_exact_and_hashed() -> None:
    lines = [
        ln for ln in REQS.read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")
    ]
    names = {ln.split("==")[0] for ln in lines}
    assert names == {"laya", "vegaml", "cryptography", "cffi", "pycparser"}
    assert all("==" in ln and "--hash=sha256:" in ln for ln in lines)
