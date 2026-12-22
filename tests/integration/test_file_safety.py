"""Commands and saves that must fail plainly, not hang, overwrite or print a traceback."""

import getpass
import os
import stat
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from typer.testing import CliRunner

from mcda_studio.cli import app
from mcda_studio.domain.errors import StorageWriteError
from mcda_studio.services import templates
from mcda_studio.startup import run_server
from mcda_studio.storage.json_repository import JsonProjectRepository
from mcda_studio.storage.library_backup import BackupError, create_backup
from mcda_studio.storage.project_store import ProjectStore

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
    assert "is a file" in " ".join(result.output.split())
    assert "Serving at" not in result.output


def test_serve_refuses_a_library_it_cannot_write(denied: Path) -> None:
    from mcda_studio.api import create_app

    started = time.monotonic()
    with pytest.raises(ValueError, match="Cannot write project library"):
        run_server(create_app(denied), "127.0.0.1", 0, open_browser=False)
    assert time.monotonic() - started < 10
