import logging
import threading
import time
from pathlib import Path

import pytest

from feature_builder.exceptions import ConfigurationError
from feature_builder.models import ExecutionEvent, WorkflowState
from feature_builder.observability.artifacts import ArtifactStore
from feature_builder.observability.logging import JsonFormatter
from feature_builder.observability.reporting import verification_summary
from feature_builder.orchestration.recovery import (
    InterruptedOperation,
    RecoveryAction,
    recovery_action,
)
from feature_builder.orchestration.resource_manager import ResourceManager
from feature_builder.security.policies import ensure_distinct_repositories
from feature_builder.verification.results import VerificationResult


def test_artifact_store_redacts_and_rejects_escaping_paths(tmp_path: Path):
    store = ArtifactStore(tmp_path / "artifacts")
    written = store.write_text("execution_1", "output.log", "token=abc")
    assert written.read_text() == "token=[REDACTED]"
    with pytest.raises(ConfigurationError):
        store.write_text("../escape", "output.log", "unsafe")
    with pytest.raises(ConfigurationError):
        store.write_text("execution_1", "../escape.log", "unsafe")


def test_artifact_store_rejects_symlinked_artifact_file(tmp_path: Path):
    store = ArtifactStore(tmp_path / "artifacts")
    directory = store.execution_directory("execution_2")
    outside = tmp_path / "outside.txt"
    outside.write_text("preserve")
    (directory / "linked.txt").symlink_to(outside)
    with pytest.raises(ConfigurationError):
        store.write_text("execution_2", "linked.txt", "overwrite")
    assert outside.read_text() == "preserve"


def test_logging_redacts_and_verification_summary_uses_results():
    record = logging.LogRecord("fb", logging.INFO, "", 0, "token=secret", (), None)
    formatted = JsonFormatter().format(record)
    assert "[REDACTED]" in formatted
    result = VerificationResult(
        name="unit",
        command=("pytest",),
        exit_code=0,
        stdout="ok",
        stderr="",
        started_at=1.0,
        ended_at=2.0,
        required=True,
        timed_out=False,
    )
    assert verification_summary([result]) == {
        "checks": 1,
        "passed": 1,
        "failed": [],
        "required_passed": True,
    }


def test_recovery_reconciles_ambiguous_external_operations():
    assert (
        recovery_action(InterruptedOperation("pull_request_create", "123", True, False))
        is RecoveryAction.RECONCILE
    )
    assert (
        recovery_action(InterruptedOperation("codex", None, True, False))
        is RecoveryAction.PRESERVE_AND_BLOCK
    )
    assert (
        recovery_action(InterruptedOperation("verification", None, False, False))
        is RecoveryAction.RETRY
    )


def test_resource_manager_serializes_shared_groups():
    manager = ResourceManager()
    entered: list[int] = []

    def worker(number: int) -> None:
        with manager.acquire({"browser"}):
            entered.append(number)
            time.sleep(0.01)

    threads = [threading.Thread(target=worker, args=(number,)) for number in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=2)
    assert sorted(entered) == [0, 1]
    assert all(not thread.is_alive() for thread in threads)


def test_read_only_repository_policy_rejects_same_target(tmp_path: Path):
    target = tmp_path / "target"
    target.mkdir()
    with pytest.raises(ConfigurationError):
        ensure_distinct_repositories(target, target / ".")
    ensure_distinct_repositories(target, tmp_path / "legacy")


def test_execution_event_default_timestamp_and_state_enum():
    event = ExecutionEvent(execution_id="exec", event_type="started")
    assert event.occurred_at.tzinfo is not None
    assert WorkflowState.QUEUED.value == "QUEUED"
