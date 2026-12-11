"""Durable lifecycle transition service."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

from feature_builder.exceptions import InvalidTransitionError
from feature_builder.models import WorkflowState, require_transition


class Lifecycle:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def transition(
        self,
        execution_id: str,
        target: WorkflowState,
        *,
        reason: str = "",
    ) -> None:
        with self.connection:
            row = self.connection.execute(
                "SELECT feature_id,state FROM executions WHERE id=?", (execution_id,)
            ).fetchone()
            if row is None:
                raise KeyError(execution_id)
            current = WorkflowState(row["state"])
            require_transition(current, target)
            changed = self.connection.execute(
                "UPDATE executions SET state=?,updated_at=? WHERE id=? AND state=?",
                (target.value, datetime.now(timezone.utc).isoformat(), execution_id,
                 current.value),
            )
            if changed.rowcount != 1:
                raise InvalidTransitionError("Execution state changed concurrently")
            self.connection.execute(
                "UPDATE features SET state=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (target.value, row["feature_id"]),
            )
            self.connection.execute(
                "INSERT INTO state_transitions(execution_id,previous_state,new_state,reason) "
                "VALUES(?,?,?,?)",
                (execution_id, current.value, target.value, reason),
            )

