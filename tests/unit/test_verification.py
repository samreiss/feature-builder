from pathlib import Path

import pytest

from feature_builder.config import VerificationCommand
from feature_builder.exceptions import ConfigurationError
from feature_builder.verification.runner import VerificationRunner


def test_verification_runs_configured_command_and_captures_output(tmp_path: Path):
    runner = VerificationRunner(tmp_path)
    result = runner.run(
        VerificationCommand(
            name="small-check",
            command=["python", "-c", "print('passed')"],
            working_directory=".",
            timeout_seconds=5,
        )
    )
    assert result.passed
    assert result.stdout.strip() == "passed"
    assert result.required


def test_verification_rejects_working_directory_escape(tmp_path: Path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (tmp_path / "outside").mkdir()
    runner = VerificationRunner(workspace)
    with pytest.raises(ConfigurationError, match="escapes"):
        runner.run(
            VerificationCommand(
                name="escape",
                command=["python", "-c", "pass"],
                working_directory="../outside",
            )
        )


def test_verification_reports_disk_requirement_failure(tmp_path: Path):
    runner = VerificationRunner(tmp_path)
    with pytest.raises(ConfigurationError, match="requires"):
        runner.run(
            VerificationCommand(
                name="disk",
                command=["python", "-c", "pass"],
                working_directory=".",
                minimum_free_disk_mb=10**12,
            )
        )
