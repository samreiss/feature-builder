from pathlib import Path

import yaml
from typer.testing import CliRunner

from feature_builder.cli import app


def valid_project(tmp_path: Path, *, executable: str = "codex") -> Path:
    repository = tmp_path / "repository"
    repository.mkdir()
    path = tmp_path / "project.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "id": "test",
                "name": "CLI test project",
                "repository": str(repository),
                "workspace_root": str(tmp_path / "work"),
                "github": {"repository": "example/test"},
                "codex": {"executable": executable},
            }
        ),
        encoding="utf-8",
    )
    return path


def test_doctor_and_validate_commands(tmp_path: Path):
    runner = CliRunner()
    assert runner.invoke(app, ["doctor"]).exit_code == 0
    result = runner.invoke(app, ["validate", "--project", str(valid_project(tmp_path))])
    assert result.exit_code == 0
    assert "Valid project test" in result.output


def test_project_listing_and_empty_status_commands(tmp_path: Path):
    runner = CliRunner()
    config = valid_project(tmp_path)
    listed = runner.invoke(app, ["projects", str(config)])
    assert listed.exit_code == 0
    assert "CLI test project" in listed.output
    status = runner.invoke(
        app, ["status", "--database", str(tmp_path / "missing.sqlite3")]
    )
    assert status.exit_code == 0
    assert "No execution database" in status.output


def test_codex_doctor_missing_executable_fails_clearly(tmp_path: Path):
    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "codex-doctor",
            "--project",
            str(valid_project(tmp_path, executable="codex-that-is-not-installed")),
        ],
    )
    assert result.exit_code == 2


def test_validate_reports_unknown_configuration_file(tmp_path: Path):
    runner = CliRunner()
    result = runner.invoke(
        app,
        ["validate", "--project", str(tmp_path / "missing-project.yaml")],
    )
    assert result.exit_code != 0
