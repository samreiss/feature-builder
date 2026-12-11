from pathlib import Path

import pytest

from feature_builder.adapters.codex import CodexFailure, classify_codex_failure
from feature_builder.adapters.subprocess import run_process
from feature_builder.exceptions import ConfigurationError
from feature_builder.security.policies import require_within
from feature_builder.security.redaction import redact_secrets


def test_failure_classification_recognizes_known_signals():
    assert classify_codex_failure(1, "Usage limit reached") is CodexFailure.USAGE_LIMIT
    assert classify_codex_failure(1, "login required") is CodexFailure.AUTHENTICATION
    assert classify_codex_failure(1, "unknown failure") is CodexFailure.UNKNOWN


def test_subprocess_executes_argv_and_times_out(tmp_path: Path):
    success = run_process(
        ["python", "-c", "print('ok')"], cwd=tmp_path, timeout_seconds=2
    )
    assert success.exit_code == 0
    assert success.stdout.strip() == "ok"
    timeout = run_process(
        ["python", "-c", "import time; time.sleep(2)"],
        cwd=tmp_path,
        timeout_seconds=0.1,
    )
    assert timeout.timed_out


def test_redacts_secrets_and_enforces_filesystem_boundary(tmp_path: Path):
    assert redact_secrets("token=abc password:xyz") == (
        "token=[REDACTED] password:[REDACTED]"
    )
    root = tmp_path / "root"
    root.mkdir()
    assert require_within(root / "child", root) == root / "child"
    with pytest.raises(ConfigurationError):
        require_within(tmp_path / "outside", root)
