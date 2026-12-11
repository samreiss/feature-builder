import sqlite3

import pytest

from feature_builder.exceptions import InvalidTransitionError
from feature_builder.models import WorkflowState
from feature_builder.orchestration.lifecycle import Lifecycle
from feature_builder.orchestration.scheduler import Scheduler


class FakeFeatures:
    def __init__(self) -> None:
        self.ready = ["feature-a"]

    def eligible(self, project_id: str) -> list[str]:
        assert project_id == "demo"
        return self.ready


def test_scheduler_pause_resume_and_stop() -> None:
    scheduler = Scheduler(FakeFeatures())
    assert scheduler.next_feature("demo") == "feature-a"
    scheduler.pause()
    assert scheduler.next_feature("demo") is None
    scheduler.resume()
    assert scheduler.next_feature("demo") == "feature-a"
    scheduler.stop()
    assert scheduler.stopped
    assert scheduler.next_feature("demo") is None


def test_lifecycle_persists_allowed_state_transition() -> None:
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript(
        """
        CREATE TABLE features(id TEXT PRIMARY KEY, state TEXT, updated_at TEXT);
        CREATE TABLE executions(
          id TEXT PRIMARY KEY, feature_id TEXT, state TEXT, updated_at TEXT
        );
        CREATE TABLE state_transitions(
          execution_id TEXT, previous_state TEXT, new_state TEXT, reason TEXT
        );
        INSERT INTO features VALUES ('feature', 'QUEUED', '');
        INSERT INTO executions VALUES ('execution', 'feature', 'QUEUED', '');
        """
    )
    Lifecycle(connection).transition(
        "execution", WorkflowState.DISCOVERING, reason="claimed"
    )
    assert (
        connection.execute(
            "SELECT state FROM executions WHERE id='execution'"
        ).fetchone()["state"]
        == "DISCOVERING"
    )
    assert (
        connection.execute("SELECT COUNT(*) FROM state_transitions").fetchone()[0] == 1
    )
    connection.close()


def test_lifecycle_rejects_invalid_transition() -> None:
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript(
        """
        CREATE TABLE features(id TEXT PRIMARY KEY, state TEXT, updated_at TEXT);
        CREATE TABLE executions(
          id TEXT PRIMARY KEY, feature_id TEXT, state TEXT, updated_at TEXT
        );
        CREATE TABLE state_transitions(
          execution_id TEXT, previous_state TEXT, new_state TEXT, reason TEXT
        );
        INSERT INTO features VALUES ('feature', 'COMPLETED', '');
        INSERT INTO executions VALUES ('execution', 'feature', 'COMPLETED', '');
        """
    )
    with pytest.raises(InvalidTransitionError):
        Lifecycle(connection).transition("execution", WorkflowState.QUEUED)
    connection.close()
