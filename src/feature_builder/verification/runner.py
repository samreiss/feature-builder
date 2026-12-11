"""Independent verification runner driven only by trusted local configuration."""

from __future__ import annotations

import shutil
from pathlib import Path

from feature_builder.adapters.subprocess import run_process
from feature_builder.config import VerificationCommand
from feature_builder.exceptions import ConfigurationError
from feature_builder.verification.results import VerificationResult


class VerificationRunner:
    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace.resolve(strict=True)

    def run(self, specification: VerificationCommand) -> VerificationResult:
        working_directory = (self.workspace / specification.working_directory).resolve(
            strict=True
        )
        if not working_directory.is_relative_to(self.workspace):
            raise ConfigurationError("Verification working directory escapes workspace")
        if specification.minimum_free_disk_mb:
            free_mb = shutil.disk_usage(working_directory).free // (1024 * 1024)
            if free_mb < specification.minimum_free_disk_mb:
                raise ConfigurationError(
                    f"{specification.name} requires {specification.minimum_free_disk_mb} "
                    f"MB free; only {free_mb} MB available"
                )
        process = run_process(
            specification.command,
            cwd=working_directory,
            timeout_seconds=specification.timeout_seconds,
        )
        return VerificationResult.from_process(
            specification.name, process, specification.required
        )

