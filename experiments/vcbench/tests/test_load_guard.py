"""The loader refuses paths inside the repository and reads only well-formed files.

Uses a tiny invented fixture (fixtures/invented_public.csv); never VCBench rows.
"""

import os
from pathlib import Path

import pytest

import load

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "invented_public.csv"


def test_repo_root_is_the_checkout_holding_this_file() -> None:
    assert (load.REPO_ROOT / "experiments" / "vcbench" / "load.py").is_file()
    assert (load.REPO_ROOT / "pyproject.toml").is_file()


@pytest.mark.parametrize("relative", [".", "README.md", "experiments", "src/no_such_file.csv"])
def test_paths_inside_the_repo_are_refused(relative: str) -> None:
    with pytest.raises(load.InsideRepositoryError):
        load.outside_repo(load.REPO_ROOT / relative)


def test_dotdot_that_lands_back_inside_is_refused() -> None:
    sneaky = load.REPO_ROOT / "experiments" / ".." / "src"
    with pytest.raises(load.InsideRepositoryError):
        load.outside_repo(sneaky)


def test_a_symlink_outside_pointing_inside_is_refused(tmp_path: Path) -> None:
    link = tmp_path / "looks_outside"
    link.symlink_to(load.REPO_ROOT / "experiments")
    with pytest.raises(load.InsideRepositoryError):
        load.outside_repo(link / "data.csv")


def test_a_relative_path_resolved_from_inside_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(load.REPO_ROOT)
    with pytest.raises(load.InsideRepositoryError):
        load.outside_repo("out.csv")


def test_paths_outside_are_accepted_and_resolved(tmp_path: Path) -> None:
    assert load.outside_repo(tmp_path / "x.csv") == (tmp_path / "x.csv").resolve()


def test_the_guard_takes_any_root(tmp_path: Path) -> None:
    root = tmp_path / "checkout"
    root.mkdir()
    with pytest.raises(load.InsideRepositoryError):
        load.outside_repo(root / "a" / "b.csv", repo_root=root)
    assert load.outside_repo(tmp_path / "elsewhere.csv", repo_root=root)


def test_mcda_data_must_be_set(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MCDA_DATA", raising=False)
    with pytest.raises(RuntimeError):
        load.data_dir()


def test_mcda_data_inside_the_repo_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MCDA_DATA", str(load.REPO_ROOT / "experiments"))
    with pytest.raises(load.InsideRepositoryError):
        load.data_dir()
    with pytest.raises(load.InsideRepositoryError):
        load.output_path("scores.csv")


def test_output_paths_stay_in_the_output_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MCDA_DATA", str(tmp_path))
    assert load.output_path("a.csv") == (tmp_path / "vcbench" / "out" / "a.csv").resolve()
    with pytest.raises(ValueError):
        load.output_path("../escaped.csv")
    with pytest.raises(load.InsideRepositoryError):
        load.output_path(os.fspath(load.REPO_ROOT / "README.md"))


def test_reads_the_invented_fixture(tmp_path: Path) -> None:
    # The fixture is committed, so it sits inside the checkout: pretend the root is elsewhere.
    rows = load.read_rows(FIXTURE, load.PUBLIC_COLUMNS, repo_root=tmp_path / "none")
    assert [r["founder_uuid"] for r in rows] == ["inv-0001", "inv-0002", "inv-0003"]
    assert "\n" in rows[1]["anonymised_prose"]
    assert rows[2]["anonymised_prose"] == ""


def test_the_real_root_refuses_the_committed_fixture() -> None:
    """The guard refuses repo paths, so the fixture test above passes a root that is not the
    checkout. This pins that the real root refuses the same file."""
    with pytest.raises(load.InsideRepositoryError):
        load.read_rows(FIXTURE, load.PUBLIC_COLUMNS, repo_root=load.REPO_ROOT)


def test_wrong_header_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="columns"):
        load.read_rows(FIXTURE, load.PRIVATE_COLUMNS, repo_root=tmp_path / "none")


def test_digest_mismatch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="SHA-256"):
        load.read_rows(
            FIXTURE, load.PUBLIC_COLUMNS, expected_sha256="0" * 64, repo_root=tmp_path / "none"
        )


def test_ragged_rows_are_refused(tmp_path: Path) -> None:
    bad = tmp_path / "bad.csv"
    bad.write_text(",".join(load.PRIVATE_COLUMNS) + "\ninv-9,A,[],[],[],[]\n", encoding="utf-8")
    with pytest.raises(ValueError, match="ragged"):
        load.read_rows(bad, load.PRIVATE_COLUMNS)


def test_recorded_digests_are_sha256_hex() -> None:
    assert set(load.EXPECTED_SHA256) == {load.PUBLIC_NAME, load.PRIVATE_NAME}
    for value in load.EXPECTED_SHA256.values():
        assert len(value) == 64 and int(value, 16) >= 0


def test_label_is_the_fixed_wording() -> None:
    assert load.LABEL.startswith("Research experiment on VCBench founder data.")
    assert "not used by the Venture Frame ranking" in load.LABEL
