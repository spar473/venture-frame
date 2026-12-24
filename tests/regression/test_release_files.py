"""The files a release touches agree with each other: one version, and published reports that the
current engine still writes byte for byte. (The Velocity reports and the memos have their own
``--check`` builds; nothing covered the reports of Cases 1 to 3.)"""

import json
import re
import tomllib
from datetime import date
from pathlib import Path

import pytest

from mcda_studio import __version__
from mcda_studio.domain.evidence import EvidenceDossier
from mcda_studio.domain.project import Project
from mcda_studio.services import screening_report_service

ROOT = Path(__file__).resolve().parents[2]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_every_file_that_states_the_version_states_the_same_one():
    lock = json.loads(read("frontend/package-lock.json"))
    citation = read("CITATION.cff")
    assert {
        "pyproject.toml": tomllib.loads(read("pyproject.toml"))["project"]["version"],
        "frontend/package.json": json.loads(read("frontend/package.json"))["version"],
        "frontend/package-lock.json": lock["version"],
        "frontend/package-lock.json, root package": lock["packages"][""]["version"],
        "docs/api/openapi.json": json.loads(read("docs/api/openapi.json"))["info"]["version"],
        "CITATION.cff": re.search(r"^version: (\S+)$", citation, re.M)[1],
    } == dict.fromkeys(
        (
            "pyproject.toml",
            "frontend/package.json",
            "frontend/package-lock.json",
            "frontend/package-lock.json, root package",
            "docs/api/openapi.json",
            "CITATION.cff",
        ),
        __version__,
    )


def test_the_changelog_and_citation_give_the_release_the_same_date():
    released = date.fromisoformat(
        re.search(r"^date-released: (\S+)$", read("CITATION.cff"), re.M)[1]
    )
    heading = f"## {__version__} — {released.day} {released:%B %Y}"
    assert heading in read("CHANGELOG.md").splitlines()


def test_the_readme_installs_this_version():
    readme = read("README.md")
    named = re.findall(r"venture-frame/(?:releases/download/)?v(\d+\.\d+\.\d+)/", readme)
    named += re.findall(r"mcda_studio-(\d+\.\d+\.\d+)-py3", readme)
    assert len(named) == 4 and set(named) == {__version__}


@pytest.mark.parametrize(
    ("case", "example", "generated_on"),
    [
        ("1-original-deep-tech-study", "nz_deeptech_vc", "2026-11-17"),
        ("2-venture-screening", "nz_venture_screening", "2026-12-12"),
        ("3-first-round-retrospective", "nz_first_round_retrospective", "2026-12-12"),
    ],
)
def test_the_published_case_reports_are_what_the_engine_writes_now(case, example, generated_on):
    folder = ROOT / "examples" / example
    project = Project.model_validate_json((folder / "project.json").read_text(encoding="utf-8"))
    evidence = folder / "evidence.json"
    dossier = (
        EvidenceDossier.model_validate_json(evidence.read_text(encoding="utf-8"))
        if evidence.is_file()
        else None
    )
    html = screening_report_service.screening_report(
        project, None, dossier, generated_on=date.fromisoformat(generated_on)
    )
    assert read(f"cases/{case}/screening-report.html") == html
