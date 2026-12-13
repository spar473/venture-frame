"""The CLI reports a project whose only gaps are unknown ratings as open, not as broken."""

from pathlib import Path

from typer.testing import CliRunner

from mcda_studio.cli import app

ROOT = Path(__file__).parents[2]


def test_unknown_ratings_are_named_as_open_questions(tmp_path):
    project = ROOT / "examples/velocity_100k_winners_analyst_2026/project.json"
    result = CliRunner().invoke(app, ["evaluate", str(project), "-o", str(tmp_path / "r.json")])
    assert result.exit_code == 1
    text = " ".join(result.output.split())
    assert "12 ratings are unknown" in text and "unknown is not zero" in text
    assert "error:" not in text and "validation error" not in text
    assert not (tmp_path / "r.json").exists()


def test_other_validation_errors_still_fail_as_errors(tmp_path):
    broken = tmp_path / "p.json"
    source = (ROOT / "examples/supplier_selection/project.json").read_text(encoding="utf-8")
    broken.write_text(source.replace('"weight_profiles": [', '"weight_profiles_x": [', 1), "utf-8")
    result = CliRunner().invoke(app, ["evaluate", str(broken)])
    assert result.exit_code == 1 and "unknown ratings" not in result.output
