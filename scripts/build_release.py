"""Build and inspect a GUI wheel and a wheel rebuilt from the sdist; never publish."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
NOTICES = "THIRD-PARTY-LICENSES.md"
EXAMPLES = (
    "nz_deeptech_vc",
    "supplier_selection",
    "supplier_qualification",
    "infrastructure_procurement",
    "nz_venture_screening",
    "nz_venture_screening_claims_shaken",
    "nz_venture_screening_claims_haircut",
    "velocity_100k_winners_analyst_2026",
)


def run(*command: str, cwd: Path = ROOT) -> None:
    # On Windows npm is npm.cmd, which only a full path (or a shell) finds.
    program = shutil.which(command[0]) if sys.platform == "win32" else None
    subprocess.run((program or command[0], *command[1:]), cwd=cwd, check=True)


def wheel_contents(path: Path) -> dict[str, bytes]:
    """Every file but RECORD, which only lists the others."""
    with zipfile.ZipFile(path) as archive:
        return {n: archive.read(n) for n in archive.namelist() if not n.endswith("/RECORD")}


def inspect_notices(archive: zipfile.ZipFile) -> None:
    """The project's own licence, and a notice for every package the frontend is built with."""
    names = archive.namelist()
    assert any(n.endswith(".dist-info/licenses/LICENSE") for n in names), "Project licence missing"
    notices = f"mcda_studio/_frontend/{NOTICES}"
    assert notices in names, "Third-party licence notices missing"
    text = archive.read(notices).decode("utf-8")
    # Vite's own preload polyfill is third-party code the notices would not list. It is told apart
    # by its feature test: React DOM also says "modulepreload", but never reads relList.
    scripts = [n for n in names if n.startswith("mcda_studio/_frontend/") and n.endswith(".js")]
    assert not any(b"relList" in archive.read(n) for n in scripts), "Vite polyfill bundled"
    dependencies = json.loads((ROOT / "frontend/package.json").read_bytes())["dependencies"]
    # scheduler is not a direct dependency, but React DOM bundles it.
    for package in (*dependencies, "scheduler"):
        section = text.partition(f"\n## {package} - ")[2].partition("\n## ")[0]
        assert "Copyright (c)" in section and "Permission is hereby granted" in section, package


def inspect_wheel(path: Path) -> dict[str, object]:
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        for asset in ("_frontend/index.html", "_build_info.json"):
            assert f"mcda_studio/{asset}" in names, asset
        for name in EXAMPLES:
            for filename in ("README.md", "project.json"):
                assert f"mcda_studio/_examples/{name}/{filename}" in names
        # The page that shows a recorded decision reads this example's own.
        assert "mcda_studio/_examples/nz_venture_screening/decision.json" in names
        manifests = [
            name
            for name in names
            if name.startswith("mcda_studio/_examples/starter_templates/")
            and name.endswith("/manifest.json")
        ]
        assert len(manifests) == 5, "All five starter manifests must ship"
        in_tree = sorted(
            path.relative_to(ROOT / "examples").as_posix()
            for path in (ROOT / "examples" / "starter_templates").glob("*/manifest.json")
        )
        shipped = sorted(name.removeprefix("mcda_studio/_examples/") for name in manifests)
        assert shipped == in_tree, "The wheel must ship exactly the starter manifests in the tree"
        assert "mcda_studio/_examples/starter_templates/legacy.json" in names
        for manifest in manifests:
            data = json.loads(archive.read(manifest))
            for artifact in data["artifacts"]:
                target = (PurePosixPath(manifest).parent / artifact["path"]).as_posix()
                assert target in names, target
                assert hashlib.sha256(archive.read(target)).hexdigest() == artifact["sha256"]
        assert any(
            n.startswith("mcda_studio/_frontend/assets/") and n.endswith(".js") for n in names
        )
        assert not any(
            part in n.split("/")
            for n in names
            for part in ("node_modules", ".venv", ".git", "private", "test-results", "__pycache__")
        )
        # Source maps are a debugging aid that more than doubles the frontend's size.
        assert not any(n.endswith(".map") for n in names), "Source map in the wheel"
        inspect_notices(archive)
        metadata = next(n for n in names if n.endswith(".dist-info/METADATA"))
        text = archive.read(metadata).decode()
        requirements = [line for line in text.splitlines() if line.startswith("Requires-Dist:")]
        for dependency in ("fastapi", "uvicorn"):
            assert all("extra ==" in line for line in requirements if dependency in line)
        return json.loads(archive.read("mcda_studio/_build_info.json"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-frontend", action="store_true", help="Use an already built frontend"
    )
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not args.skip_frontend:
        run("npm", "ci", cwd=ROOT / "frontend")
        run("npm", "run", "build", cwd=ROOT / "frontend")
    direct, rebuilt = out / "direct", out / "from-sdist"
    direct.mkdir(exist_ok=True)
    rebuilt.mkdir(exist_ok=True)
    run(sys.executable, "-m", "build", "--wheel", "--no-isolation", "--outdir", str(direct))
    run(sys.executable, "-m", "build", "--sdist", "--no-isolation", "--outdir", str(out))
    sdists = sorted(out.glob("*.tar.gz"))
    assert len(sdists) == 1, "Use an output directory containing only this release's sdist"
    with tempfile.TemporaryDirectory(prefix="mcda-sdist-") as tmp:
        with tarfile.open(sdists[0]) as archive:
            names = archive.getnames()
            assert any(n.endswith("/frontend/dist/index.html") for n in names)
            assert any(n.endswith("/frontend/src/main.tsx") for n in names)
            assert not any("node_modules" in n or "/private/" in n for n in names)
            archive.extractall(tmp, filter="data")
        source = next(p for p in Path(tmp).iterdir() if p.is_dir())
        env = dict(os.environ, PIP_NO_INDEX="1")
        env.pop("PYTHONPATH", None)
        subprocess.run(
            [sys.executable, "-m", "build", "--wheel", "--no-isolation", "--outdir", str(rebuilt)],
            cwd=source,
            env=env,
            check=True,
        )
    wheels = [*direct.glob("*.whl"), *rebuilt.glob("*.whl")]
    assert len(wheels) == 2
    identities = [inspect_wheel(w) for w in wheels]
    assert identities[0] == identities[1], "sdist rebuild changed provenance"
    contents = [wheel_contents(w) for w in wheels]
    different = {
        n for n in {*contents[0], *contents[1]} if contents[0].get(n) != contents[1].get(n)
    }
    assert not different, f"The wheel built from the sdist differs: {sorted(different)}"
    # Negative gate: release builds must not silently omit the GUI.
    with tempfile.TemporaryDirectory(prefix="mcda-missing-assets-") as tmp:
        with tarfile.open(sdists[0]) as archive:
            archive.extractall(tmp, filter="data")
        source = next(p for p in Path(tmp).iterdir() if p.is_dir())
        (source / "frontend/dist/index.html").unlink()
        result = subprocess.run(
            [sys.executable, "-m", "build", "--wheel", "--no-isolation"],
            cwd=source,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode != 0 and "GUI assets missing" in result.stdout + result.stderr
    files = [sdists[0], *wheels]
    manifest = "".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out).as_posix()}\n"
        for p in files
    )
    (out / "MANIFEST.sha256").write_text(manifest, newline="\n", encoding="utf-8")
    print(manifest, end="")


if __name__ == "__main__":
    main()
