"""Read the VCBench files from $MCDA_DATA/vcbench and refuse any path inside the repository.

Research experiment on VCBench founder data. It tests a method. It says nothing about New
Zealand deals, and it is not used by the Venture Frame ranking.

Every input and output path goes through ``outside_repo``, which resolves the path (following
symlinks) and refuses it if it is the repository checkout or anything under it. The VCBench
files therefore cannot be read from, or results written to, a tracked location by accident.
Standard library only, so the guard also runs in the repository's own test environment.
"""

from __future__ import annotations

import csv
import hashlib
import os
import sys
from pathlib import Path

LABEL = (
    "Research experiment on VCBench founder data. It tests a method. It says nothing about New "
    "Zealand deals, and it is not used by the Venture Frame ranking."
)

# experiments/vcbench/load.py -> the checkout that contains this file.
REPO_ROOT = Path(__file__).resolve().parents[2]

PUBLIC_NAME = "vcbench_final_public.csv"
PRIVATE_NAME = "vcbench_final_private_nolabels.csv"

FEATURE_COLUMNS = (
    "founder_uuid", "industry", "ipos", "acquisitions", "educations_json", "jobs_json",
    "anonymised_prose",
)  # fmt: skip
PUBLIC_COLUMNS = ("founder_uuid", "success", *FEATURE_COLUMNS[1:])
PRIVATE_COLUMNS = FEATURE_COLUMNS

# SHA-256 of the files as received on 5 Dec 2026 (recorded in $MCDA_DATA/HANDOFF-VCBENCH.md).
# A digest is not data; it lets every run prove it read the same bytes.
EXPECTED_SHA256 = {
    PUBLIC_NAME: "339ea4d83c01947296c00d82a0f0da28c93d97d9d8b75072aca7c26227609da9",
    PRIVATE_NAME: "e3519ef53b40b5a87b861e16fb90f5514ca1d868088e357cc0c5afe386234dc5",
}


class InsideRepositoryError(ValueError):
    """A path resolves to the repository checkout or somewhere under it."""


def _is_same_or_under(path: Path, root: Path) -> bool:
    if path == root or root in path.parents:
        return True
    # Case-insensitive file systems (macOS, Windows): compare existing ancestors by identity.
    for candidate in (path, *path.parents):
        try:
            if candidate.exists() and os.path.samefile(candidate, root):
                return True
        except OSError:
            continue
    return False


def outside_repo(path: str | os.PathLike[str], repo_root: Path = REPO_ROOT) -> Path:
    """Return ``path`` fully resolved, or raise if it lies inside the repository checkout."""
    resolved = Path(path).expanduser().resolve(strict=False)
    root = Path(repo_root).resolve(strict=False)
    if _is_same_or_under(resolved, root):
        raise InsideRepositoryError(
            f"refused: {path} resolves to {resolved}, inside the repository {root}. "
            "VCBench data and outputs stay in $MCDA_DATA."
        )
    return resolved


def data_dir(repo_root: Path = REPO_ROOT) -> Path:
    """$MCDA_DATA/vcbench, checked to be outside the repository."""
    base = os.environ.get("MCDA_DATA", "").strip()
    if not base:
        raise RuntimeError("MCDA_DATA is not set; the VCBench files live in $MCDA_DATA/vcbench.")
    return outside_repo(Path(base) / "vcbench", repo_root)


def output_dir(repo_root: Path = REPO_ROOT) -> Path:
    """$MCDA_DATA/vcbench/out, checked to be outside the repository (not created here)."""
    return outside_repo(data_dir(repo_root) / "out", repo_root)


def output_path(name: str, repo_root: Path = REPO_ROOT) -> Path:
    """A file path under the output folder, checked again after joining (no ``..`` escapes)."""
    out = output_dir(repo_root)
    target = outside_repo(out / name, repo_root)
    if out not in target.parents:
        raise ValueError(f"refused: {name!r} escapes the output folder {out}")
    return target


def sha256(path: str | os.PathLike[str], repo_root: Path = REPO_ROOT) -> str:
    digest = hashlib.sha256()
    with outside_repo(path, repo_root).open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_rows(
    path: str | os.PathLike[str],
    columns: tuple[str, ...],
    *,
    expected_sha256: str | None = None,
    repo_root: Path = REPO_ROOT,
) -> list[dict[str, str]]:
    """Read a CSV whose header is exactly ``columns``; optionally check its digest first."""
    source = outside_repo(path, repo_root)
    if expected_sha256 is not None:
        actual = sha256(source, repo_root)
        if actual != expected_sha256:
            raise ValueError(f"{source.name}: SHA-256 {actual} does not match {expected_sha256}")
    csv.field_size_limit(sys.maxsize)
    with source.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        header = tuple(reader.fieldnames or ())
        if header != columns:
            raise ValueError(f"{source.name}: columns {header} differ from expected {columns}")
        rows = []
        for line_no, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{source.name}: record ending near line {line_no} is ragged")
            rows.append(row)
    return rows


def load_public(repo_root: Path = REPO_ROOT) -> list[dict[str, str]]:
    return read_rows(
        data_dir(repo_root) / PUBLIC_NAME,
        PUBLIC_COLUMNS,
        expected_sha256=EXPECTED_SHA256[PUBLIC_NAME],
        repo_root=repo_root,
    )


def load_private(repo_root: Path = REPO_ROOT) -> list[dict[str, str]]:
    return read_rows(
        data_dir(repo_root) / PRIVATE_NAME,
        PRIVATE_COLUMNS,
        expected_sha256=EXPECTED_SHA256[PRIVATE_NAME],
        repo_root=repo_root,
    )
