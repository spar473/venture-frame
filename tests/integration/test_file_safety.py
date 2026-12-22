"""Commands and saves that must fail plainly, not hang, overwrite or print a traceback."""

import getpass
import json
import os
import stat
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from mcda_studio.api import create_app
from mcda_studio.cli import app
from mcda_studio.domain.errors import StorageWriteError
from mcda_studio.services import templates
from mcda_studio.startup import run_server
from mcda_studio.storage import json_repository
from mcda_studio.storage.json_repository import JsonProjectRepository
from mcda_studio.storage.library_backup import BackupError, create_backup
from mcda_studio.storage.project_store import ProjectStore

ROOT = Path(__file__).resolve().parents[2]
runner = CliRunner()
repo = JsonProjectRepository()


@pytest.fixture
def denied(tmp_path: Path) -> Iterator[Path]:
    """A folder this user may read but not create files in."""
    folder = tmp_path / "denied"
    folder.mkdir()
    if sys.platform == "win32":
        user = getpass.getuser()
        subprocess.run(["icacls", str(folder), "/deny", f"{user}:(WD,AD)"], check=True)
        yield folder
        subprocess.run(["icacls", str(folder), "/remove:d", user], check=True)
    else:
        if os.geteuid() == 0:
            pytest.skip("root may write anywhere")
        folder.chmod(stat.S_IRUSR | stat.S_IXUSR)
        yield folder
        folder.chmod(stat.S_IRWXU)


def test_a_write_protected_folder_fails_at_once(denied: Path, tmp_path: Path) -> None:
    """On Windows ``tempfile.mkstemp`` retried for minutes here."""
    project = templates.from_template("blank", "P")
    library = tmp_path / "library"
    ProjectStore(library).create(project)
    started = time.monotonic()
    with pytest.raises(StorageWriteError, match="cannot create a file in"):
        repo.save(project, denied / "p.json")
    with pytest.raises(BackupError, match="cannot create a file in"):
        create_backup(library, denied / "b.zip")
    result = runner.invoke(app, ["new", "P", "-o", str(denied / "p.json")])
    assert result.exit_code == 1
    assert "error:" in result.output and "Traceback" not in result.output
    assert time.monotonic() - started < 10
    assert list(denied.iterdir()) == []


def test_new_and_duplicate_never_replace_a_file(tmp_path: Path) -> None:
    source = tmp_path / "p.json"
    assert runner.invoke(app, ["new", "P", "-o", str(source)]).exit_code == 0
    before = source.read_bytes()
    for command in (["new", "Q"], ["duplicate", str(source)]):
        result = runner.invoke(app, [*command, "-o", str(source)])
        assert result.exit_code == 1
        assert "already exists" in result.output
        assert source.read_bytes() == before
    copy = tmp_path / "copy.json"
    assert runner.invoke(app, ["duplicate", str(source), "-o", str(copy)]).exit_code == 0
    assert repo.load(copy).id != repo.load(source).id


@pytest.mark.parametrize(
    "command",
    [
        ["evaluate"],
        ["compare-methods"],
        ["sensitivity", "--criterion", "team"],
        ["sensitivity", "--all"],
        ["feasibility"],
    ],
)
def test_a_result_never_replaces_the_project_it_came_from(
    command: list[str], tmp_path: Path
) -> None:
    source = tmp_path / "p.json"
    source.write_bytes((ROOT / "examples/nz_venture_screening/project.json").read_bytes())
    before = source.read_bytes()
    call = [command[0], str(source), *command[1:]]
    result = runner.invoke(app, [*call, "-o", str(source)])
    assert result.exit_code == 1, result.output
    assert "is the project itself" in " ".join(result.output.split())
    assert source.read_bytes() == before
    other = tmp_path / "result.json"
    for _ in range(2):  # an earlier result may be replaced
        done = runner.invoke(app, [*call, "-o", str(other)])
        assert done.exit_code == 0, done.output


def test_a_file_that_cannot_be_replaced_is_a_plain_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows refuses to replace a read-only or open file; other systems are made to refuse."""
    library = tmp_path / "library"
    store = ProjectStore(library)
    stored = store.create(templates.from_template("blank", "P"))
    file = library / f"{stored.project.id}.json"
    before = file.read_bytes()
    if sys.platform == "win32":
        file.chmod(stat.S_IREAD)
    else:

        def refuse(*_args: object, **_kwargs: object) -> None:
            raise PermissionError(13, "Permission denied")

        monkeypatch.setattr(json_repository.os, "replace", refuse)
    client = TestClient(create_app(library), base_url="http://127.0.0.1")
    response = client.put(
        f"/api/projects/{stored.project.id}", json=stored.project.model_dump(mode="json")
    )
    assert response.status_code == 500, response.text
    error = response.json()["error"]
    assert error["code"] == "STORAGE_NOT_WRITABLE"
    assert "read-only or open in another program" in error["message"]
    file.chmod(stat.S_IRUSR | stat.S_IWUSR)
    assert file.read_bytes() == before
    assert [p for p in library.iterdir() if p.suffix == ".tmp"] == []


def test_a_project_that_cannot_be_moved_to_the_trash_is_a_plain_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows refuses to move a file another program holds open."""
    library = tmp_path / "library"
    stored = ProjectStore(library).create(templates.from_template("blank", "P"))
    file = library / f"{stored.project.id}.json"
    client = TestClient(create_app(library), base_url="http://127.0.0.1")
    url = f"/api/projects/{stored.project.id}"
    if sys.platform == "win32":
        with file.open("rb"):
            response = client.delete(url)
    else:

        def refuse(*_args: object) -> None:
            raise PermissionError(13, "Permission denied")

        with monkeypatch.context() as patch:
            patch.setattr(Path, "replace", refuse)
            response = client.delete(url)
    assert response.status_code == 500, response.text
    error = response.json()["error"]
    assert error["code"] == "STORAGE_NOT_WRITABLE"
    assert "the project is unchanged" in error["message"]
    assert file.is_file()
    assert client.delete(url).status_code == 204


def test_a_report_without_alternatives_is_not_a_server_error(tmp_path: Path) -> None:
    source = ROOT / "examples/nz_venture_screening/project.json"
    project = json.loads(source.read_text(encoding="utf-8"))
    project.update(alternatives=[], performances=[], smaa=None)
    client = TestClient(create_app(tmp_path / "library"), base_url="http://127.0.0.1")
    response = client.post("/api/screening-report", json={"project": project})
    assert response.status_code == 200, response.text
    assert "unavailable" in response.text


def test_an_empty_name_is_one_plain_line(tmp_path: Path) -> None:
    source = tmp_path / "p.json"
    assert runner.invoke(app, ["new", "P", "-o", str(source)]).exit_code == 0
    before = source.read_bytes()
    for command in (
        ["new", "", "-o", str(tmp_path / "x.json")],
        ["alternative", "add", str(source), ""],
    ):
        result = runner.invoke(app, command)
        assert result.exit_code == 1
        assert result.output.startswith("error: ")
        assert "at least 1 character" in result.output
        assert result.exception is None or isinstance(result.exception, SystemExit)
    assert source.read_bytes() == before
    assert not (tmp_path / "x.json").exists()


def test_serve_refuses_a_file_as_the_library(tmp_path: Path) -> None:
    source = tmp_path / "p.json"
    assert runner.invoke(app, ["new", "P", "-o", str(source)]).exit_code == 0
    result = runner.invoke(app, ["serve", "--store", str(source), "--port", "0", "--no-open"])
    assert result.exit_code == 1
    assert "Cannot write project library" in " ".join(result.output.split())
    assert "is a file" in " ".join(result.output.split())
    assert "Serving at" not in result.output


def test_serve_refuses_a_library_it_cannot_write(denied: Path) -> None:
    started = time.monotonic()
    with pytest.raises(ValueError, match="Cannot write project library"):
        run_server(create_app(denied), "127.0.0.1", 0, open_browser=False)
    assert time.monotonic() - started < 10
