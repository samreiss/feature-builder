"""Codex CLI capability detection and conservative failure classification."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from feature_builder.adapters.subprocess import ProcessResult, run_process
from feature_builder.exceptions import AdapterUnavailableError


class CodexFailure(StrEnum):
    USAGE_LIMIT = "usage_limit"
    AUTHENTICATION = "authentication"
    PERMISSION = "permission"
    TEMPORARY_SERVICE = "temporary_service"
    UNKNOWN = "unknown"


def classify_codex_failure(exit_code: int, output: str) -> CodexFailure:
    """Classify recognizable errors without converting unknown errors to success."""
    lowered = output.lower()
    if any(token in lowered for token in ("usage limit", "rate limit", "quota exceeded")):
        return CodexFailure.USAGE_LIMIT
    if any(token in lowered for token in ("unauthorized", "not authenticated", "login required")):
        return CodexFailure.AUTHENTICATION
    if any(token in lowered for token in ("permission denied", "approval required", "forbidden")):
        return CodexFailure.PERMISSION
    if any(token in lowered for token in ("temporarily unavailable", "service unavailable", "timed out")):
        return CodexFailure.TEMPORARY_SERVICE
    return CodexFailure.UNKNOWN if exit_code else CodexFailure.UNKNOWN


class CodexAdapter:
    """Inspect an installed CLI; do not invoke work with unverified flags."""

    def __init__(self, executable: str = "codex") -> None:
        self.executable = executable
        self.version_output: str | None = None
        self.help_output: str | None = None

    def inspect(self, cwd: Path, timeout_seconds: int = 10) -> tuple[str, str]:
        version = run_process(
            [self.executable, "--version"], cwd=cwd, timeout_seconds=timeout_seconds
        )
        help_result = run_process(
            [self.executable, "--help"], cwd=cwd, timeout_seconds=timeout_seconds
        )
        if version.exit_code != 0 or help_result.exit_code != 0:
            raise AdapterUnavailableError(
                f"Unable to inspect Codex CLI {self.executable!r}"
            )
        self.version_output = version.stdout.strip()
        self.help_output = help_result.stdout
        return self.version_output, self.help_output

    def execute(self, *_: object, **__: object) -> ProcessResult:
        raise AdapterUnavailableError(
            "Codex execution is disabled until this CLI version's documented "
            "noninteractive, JSONL, sandbox, and resume interfaces are validated."
        )

