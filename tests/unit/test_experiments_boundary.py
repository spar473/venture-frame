"""The research code in experiments/ stays beside the product, never inside it.

Nothing under src/mcda_studio/ or frontend/ imports experiments, the API never loads it, the
project metadata gains none of the experiments' machine-learning packages, and the VCBench loader
refuses paths inside the checkout. Like the calibration boundary test, this runs in the normal
test suite without the experiments' own virtual environment.
"""

import ast
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
LOADER_DIR = EXPERIMENTS / "vcbench"

# The experiments' package list (requirements-ml.txt). Two of these were project dependencies
# before experiments/ existed and are pinned here as they are: numpy is a runtime dependency of
# the engine, and scipy is a dev-only dependency for independent cross-checks. No other entry may
# appear, and these two may not spread to another section.
ML_PACKAGES = {
    "scikit-learn", "sklearn", "pandas", "numpy", "scipy", "matplotlib",
    "sentence-transformers", "setfit", "transformers", "torch", "joblib",
}  # fmt: skip
PREEXISTING = {("numpy", "dependencies"), ("scipy", "optional-dependencies.dev")}

FRONTEND_SUFFIXES = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".vue"}
FRONTEND_SKIP = {"node_modules", "dist", "build", "coverage", "playwright-report", "test-results"}
JS_IMPORT = re.compile(
    r"""(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s+|\brequire\s*\(\s*)["'][^"']*\bexperiments\b"""
)


def _python_imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
        elif isinstance(node, ast.Call) and node.args:
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            first = node.args[0]
            if name in {"import_module", "__import__"} and isinstance(first, ast.Constant):
                names.add(str(first.value))
    return names


def _requirement_name(spec: str) -> str:
    name = re.split(r"[\s<>=!~;\[@(]", spec.strip(), maxsplit=1)[0]
    return re.sub(r"[-_.]+", "-", name).lower()


def test_the_engine_never_imports_experiments() -> None:
    files = sorted((ROOT / "src" / "mcda_studio").rglob("*.py"))
    assert files
    for path in files:
        for name in _python_imports(path):
            assert name.split(".")[0] not in {"experiments", "vcbench"}, (path, name)


def test_the_frontend_never_imports_experiments() -> None:
    checked = 0
    for path in (ROOT / "frontend").rglob("*"):
        if FRONTEND_SKIP & set(path.relative_to(ROOT / "frontend").parts):
            continue
        if path.is_file() and path.suffix in FRONTEND_SUFFIXES:
            checked += 1
            text = path.read_text(encoding="utf-8")
            assert not JS_IMPORT.search(text), path
    assert checked > 0


def test_the_api_never_loads_experiments() -> None:
    code = (
        "import sys; from mcda_studio.api import create_app; create_app(); "
        "print(sorted(m for m in sys.modules "
        "if m.split('.')[0] in {'experiments', 'vcbench', 'load'}))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
        cwd=ROOT,
    )
    assert result.stdout.strip() == "[]"


def test_pyproject_gains_no_experiment_package() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    sections: dict[str, list[str]] = {
        "build-system.requires": data.get("build-system", {}).get("requires", []),
        "dependencies": data["project"].get("dependencies", []),
    }
    for extra, specs in data["project"].get("optional-dependencies", {}).items():
        sections[f"optional-dependencies.{extra}"] = specs
    for group, specs in data.get("dependency-groups", {}).items():
        sections[f"dependency-groups.{group}"] = [s for s in specs if isinstance(s, str)]
    found = {
        (_requirement_name(spec), section)
        for section, specs in sections.items()
        for spec in specs
        if _requirement_name(spec) in ML_PACKAGES
    }
    assert found == PREEXISTING


def test_pinned_requirement_files_gain_no_experiment_package() -> None:
    allowed = {name for name, _ in PREEXISTING}
    files = sorted((ROOT / "requirements").glob("*.txt"))
    assert files
    for path in files:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.lstrip().startswith(("#", "-", "--")):
                continue
            name = _requirement_name(line)
            if name in ML_PACKAGES:
                assert name in allowed, (path.name, name)


def test_the_experiments_have_their_own_requirements() -> None:
    listed = {
        _requirement_name(line)
        for line in (EXPERIMENTS / "requirements-ml.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    assert listed == ML_PACKAGES - {"sklearn"}


def test_the_vcbench_loader_refuses_paths_inside_the_checkout(tmp_path: Path) -> None:
    """Runs the loader in an isolated interpreter (-I), so nothing from experiments/ is imported
    into this test process."""
    link = tmp_path / "link_into_repo"
    try:
        link.symlink_to(ROOT / "src", target_is_directory=True)
        has_link = True
    except OSError:  # native Windows without symlink rights: check the other paths
        has_link = False
    probe = (
        "import sys; sys.path.insert(0, sys.argv[1]); import load\n"
        "outcomes = []\n"
        "for p in sys.argv[2:]:\n"
        "    try:\n"
        "        load.outside_repo(p); outcomes.append('accepted')\n"
        "    except load.InsideRepositoryError:\n"
        "        outcomes.append('refused')\n"
        "print(' '.join(outcomes))\n"
    )
    paths = [str(ROOT / "README.md"), str(ROOT / "experiments" / ".." / "out.csv")]
    if has_link:
        paths.append(str(link / "x.csv"))
    paths.append(str(tmp_path / "outside.csv"))
    result = subprocess.run(
        [sys.executable, "-I", "-c", probe, str(LOADER_DIR), *paths],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
        cwd=tmp_path,
    )
    assert result.stdout.split() == ["refused"] * (len(paths) - 1) + ["accepted"]


def test_training_output_and_weights_under_experiments_are_gitignored() -> None:
    probes = [
        "experiments/checkpoints/checkpoint-1/model.safetensors",
        "experiments/vcbench/checkpoints/checkpoint-1/optimizer.pt",
        "experiments/vcbench/weights.bin",
        "experiments/vcbench/embeddings.npy",
    ]
    result = subprocess.run(
        ["git", "-C", str(ROOT), "check-ignore", *probes],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert sorted(result.stdout.split()) == sorted(probes)
