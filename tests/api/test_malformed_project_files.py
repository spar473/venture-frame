"""One malformed project file never takes the rest of the library down with it.

Each case is valid enough to get past a plain JSON check and used to raise an error the library
did not expect, so the Projects list, Recently deleted, backup or import failed as a whole."""

import json
from pathlib import Path

import pytest
from conftest import VC_FILE, dump, import_file, repo
from fastapi.testclient import TestClient

from mcda_studio.storage.library_backup import create_backup, verify_backup


def _changed(**changes: object) -> str:
    raw = dump(repo.load(VC_FILE))
    raw.update(changes)
    return json.dumps(raw)


def _with_metadata(text: str) -> str:
    """The project with ``text`` as raw JSON inside its first alternative's metadata."""
    raw = dump(repo.load(VC_FILE))
    raw["alternatives"][0]["metadata"] = {"note": "PLACEHOLDER"}
    return json.dumps(raw).replace('"PLACEHOLDER"', text)


MALFORMED = {
    "smaa_groups_not_a_list": _changed(schema_version=6, smaa={"groups": 5}),
    "weight_profiles_not_a_list": _changed(schema_version=5, weight_profiles=5),
    "nested_past_the_parser": "[" * 200_000 + "]" * 200_000,
    "nested_past_the_writer": _with_metadata("[" * 600 + "]" * 600),
    "integer_too_long": _with_metadata("9" * 5000),
    "not_unicode": _with_metadata('"\\ud800"'),
}
CASES = pytest.mark.parametrize("text", MALFORMED.values(), ids=MALFORMED.keys())


@CASES
def test_the_list_names_the_bad_file_and_keeps_the_rest(
    client: TestClient, store_dir: Path, text: str
) -> None:
    good = import_file(client, VC_FILE)["project"]["id"]
    (store_dir / "bad.json").write_text(text, encoding="utf-8")
    response = client.get("/api/projects")
    assert response.status_code == 200, response.text
    body = response.json()
    assert [p["id"] for p in body["projects"]] == [good]
    assert [u["file"] for u in body["unreadable"]] == ["bad.json"]
    assert body["unreadable"][0]["error"]


@CASES
def test_recently_deleted_and_backup_survive_it(
    client: TestClient, store_dir: Path, tmp_path: Path, text: str
) -> None:
    good = import_file(client, VC_FILE)["project"]["id"]
    trash = store_dir / ".trash"
    trash.mkdir()
    entry = trash / "bad.20261026T000000000000Z.json"
    entry.write_text(text, encoding="utf-8")
    rows = client.get("/api/trash").json()
    assert [(r["readable"], bool(r["error"])) for r in rows] == [(False, True)]
    assert client.post(f"/api/trash/{entry.name}/restore", json={}).status_code == 422
    (store_dir / "bad.json").write_text(text, encoding="utf-8")
    archive = tmp_path / "backup.zip"
    stopped = tmp_path / "stopped"  # a backup refuses the library this server has open
    for file in (store_dir / "bad.json", entry):
        copy = stopped / file.relative_to(store_dir)
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(file.read_bytes())
    create_backup(stopped, archive)
    unchecked = [path for path, _ in verify_backup(archive).unchecked]
    assert sorted(unchecked) == ["projects/bad.json", f"trash/{entry.name}"]
    assert entry.read_text(encoding="utf-8") == text
    assert client.get(f"/api/projects/{good}").status_code == 200


@CASES
def test_import_refuses_it_and_stores_nothing(
    client: TestClient, store_dir: Path, text: str
) -> None:
    response = client.post(
        "/api/projects/import", content=text, headers={"content-type": "application/json"}
    )
    assert response.status_code in {400, 422}, response.text
    assert client.get("/api/projects").json() == {"projects": [], "unreadable": []}


def test_ratings_too_large_to_add_up_are_reported_not_raised(client: TestClient) -> None:
    raw = dump(repo.load(VC_FILE))
    judgements = raw["weight_profiles"][0]["judgements"]
    raw["weight_profiles"][0]["judgements"] = dict.fromkeys(judgements, 1e308)
    imported = client.post("/api/projects/import", json=raw)
    assert imported.status_code == 201, imported.text
    codes = {e["code"] for e in imported.json()["validation"]["issues"]}
    assert "INVALID_JUDGEMENT" in codes
    checked = client.post("/api/elicitation/check", json={"project": raw})
    assert checked.status_code == 200, checked.text
    findings = [f for group in checked.json()["groups"] for f in group["findings"]]
    assert "The swing ratings are too large to add up." in findings
    assert client.post("/api/elicitation/preview", json={"project": raw}).status_code < 500
    listed = client.get("/api/projects").json()
    assert [p["id"] for p in listed["projects"]] == [raw["id"]] and not listed["unreadable"]
