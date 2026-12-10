# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This
# checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Experiment imports cannot enter production; generated paths cannot enter a checkout."""

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def assert_no_imports(root):
    for folder in (root / "src/mcda_studio", root / "frontend"):
        if not folder.exists():
            continue
        for path in folder.rglob("*"):
            if (
                not path.is_file()
                or path.name.lower().startswith("vcbench")
                or any(x in path.parts for x in ("node_modules", "dist", ".git"))
            ):
                continue
            if path.suffix not in {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}:
                continue
            text = path.read_text(encoding="utf-8")
            if path.suffix == ".py":
                for node in ast.walk(ast.parse(text)):
                    if isinstance(node, ast.Import):
                        assert all(not a.name.startswith("experiments") for a in node.names), path
                    if isinstance(node, ast.ImportFrom):
                        assert not (node.module or "").startswith("experiments"), path
                    if isinstance(node, ast.Call) and isinstance(
                        node.func, (ast.Name, ast.Attribute)
                    ):
                        name = node.func.id if isinstance(node.func, ast.Name) else node.func.attr
                        if name in {"import_module", "__import__"}:
                            assert not any(
                                isinstance(a, ast.Constant)
                                and isinstance(a.value, str)
                                and a.value.startswith("experiments")
                                for a in node.args
                            ), path
            else:
                assert not re.search(
                    r"(?:from\s*|import\s*\(?\s*|require\s*\(\s*)[\'\"][^\'\"]*\bexperiments(?:[/\.\'\"])",
                    text,
                ), path


def assert_output_defaults(source, root):
    """Conservatively inspect literal/dynamic output defaults, including common Path aliases."""
    tree = ast.parse(source)
    env = {"ROOT": root, "REPO": root, "__file__": root / "experiments/synthetic_nz/planted.py"}

    def evaluate(node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            return env.get(node.id)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            a, b = evaluate(node.left), evaluate(node.right)
            return Path(a) / b if a is not None and b is not None else None
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "Path" and node.args:
                value = evaluate(node.args[0])
                return Path(value) if value is not None else None
            if isinstance(node.func, ast.Attribute):
                name = node.func.attr
                if name == "home":
                    return Path.home()
                if name == "cwd":
                    return root
                value = evaluate(node.func.value)
                if value is not None and name in {"resolve", "expanduser"}:
                    return getattr(Path(value), name)()
        if isinstance(node, ast.Attribute) and node.attr == "parent":
            value = evaluate(node.value)
            return Path(value).parent if value is not None else None
        if (
            isinstance(node, ast.Subscript)
            and isinstance(node.value, ast.Attribute)
            and node.value.attr == "parents"
        ):
            value, index = evaluate(node.value.value), evaluate(node.slice)
            return Path(value).parents[index] if value is not None and index is not None else None
        return None

    def external(value):
        if isinstance(value, (str, Path)):
            path = Path(value).expanduser()
            if not path.is_absolute():
                path = root / path
            path = path.resolve()
            assert path != root.resolve() and root.resolve() not in path.parents, str(path)

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            value = evaluate(node.value)
            for target in node.targets:
                if isinstance(target, ast.Name):
                    env[target.id] = value
                    if any(t in target.id.lower() for t in ("output", "destination", "out_dir")):
                        external(value)
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr
            in {"write_text", "write_bytes", "to_csv", "to_parquet", "mkdir", "open"}
        ):
            mode = evaluate(node.args[0]) if node.args else ""
            if node.func.attr != "open" or isinstance(mode, str) and any(x in mode for x in "wax"):
                external(evaluate(node.func.value))


def test_production_never_imports_experiments():
    assert_no_imports(ROOT)


def test_generator_defaults_and_resolved_output_boundary(tmp_path):
    from experiments.synthetic_nz.common import OUTPUT_ROOT, validate_output

    for path in (ROOT / "experiments/synthetic_nz").rglob("*.py"):
        assert_output_defaults(path.read_text(encoding="utf-8"), ROOT)
    for path in (ROOT, ROOT / "data", ROOT / ".." / ROOT.name / "data"):
        with pytest.raises(ValueError):
            validate_output(path)
    link = tmp_path / "checkout-link"
    link.symlink_to(ROOT, target_is_directory=True)
    with pytest.raises(ValueError):
        validate_output(link / "data")
    assert validate_output(OUTPUT_ROOT / "fixture") == (OUTPUT_ROOT / "fixture").resolve()


def test_planted_import_and_output_violations_are_rejected(tmp_path):
    source = tmp_path / "src/mcda_studio"
    source.mkdir(parents=True)
    (source / "plant.py").write_text("import experiments.synthetic_nz\n", encoding="utf-8")
    with pytest.raises(AssertionError):
        assert_no_imports(tmp_path)
    with pytest.raises(AssertionError):
        assert_output_defaults(
            "from pathlib import Path\nOUTPUT_DIR = Path.cwd() / 'generated'\n", ROOT
        )
