"""Safe subprocess execution with process-group timeout handling."""

from __future__ import annotations

import os
import signal
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from feature_builder.exceptions import ProcessExecutionError


@dataclass(frozen=True)
class ProcessResult:
    command: tuple[str, ...]
    started_at: float
    ended_at: float
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool = False

    @property
    def duration_seconds(self) -> float:
        return self.ended_at - self.started_at


def run_process(
    command: list[str],
    *,
    cwd: Path,
    timeout_seconds: int,
    environment: dict[str, str] | None = None,
) -> ProcessResult:
    """Run an argv command without a shell; kill its process group on timeout."""
    if not command or any(not part for part in command):
        raise ProcessExecutionError("Command must contain non-empty arguments")
    started = time.monotonic()
    try:
        process = subprocess.Popen(
            command,
            cwd=cwd,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
    except OSError as error:
        raise ProcessExecutionError(f"Could not start {command[0]}: {error}") from error

    try:
        stdout, stderr = process.communicate(timeout=timeout_seconds)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGTERM)
            stdout, stderr = process.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate()
        return ProcessResult(
            tuple(command), started, time.monotonic(), process.returncode or -signal.SIGKILL,
            stdout, stderr, True
        )
    return ProcessResult(
        tuple(command), started, time.monotonic(), process.returncode, stdout, stderr
    )

