"""Transactional repositories for features and workflow state."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from uuid import uuid4

from feature_builder.exceptions import InvalidTransitionError
from feature_builder.models import Feature, WorkflowState, require_transition


class FeatureRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def register_project(self, project_id: str, name: str, repository: str) -> None:
        self.connection.execute(
            "INSERT INTO projects(id,name,repository) VALUES(?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET name=excluded.name,repository=excluded.repository",
            (project_id, name, repository),
        )

    def add(self, feature: Feature) -> None:
        with self.connection:
            self.connection.execute(
                "INSERT INTO features(id,project_id,issue_number,title,description,state) "
                "VALUES(?,?,?,?,?,?)",
                (
                    feature.id, feature.project_id, feature.issue_number, feature.title,
                    feature.description, feature.state.value,
                ),
            )
            for dependency in feature.dependencies:
                self.connection.execute(
                    "INSERT INTO feature_dependencies(feature_id,depends_on) VALUES(?,?)",
                    (feature.id, dependency),
                )

    def get(self, feature_id: str) -> Feature | None:
        row = self.connection.execute(
            "SELECT * FROM features WHERE id=?", (feature_id,)
        ).fetchone()
        if row is None:
            return None
        dependencies = tuple(
            item[0]
            for item in self.connection.execute(
                "SELECT depends_on FROM feature_dependencies WHERE feature_id=? "
                "ORDER BY depends_on",
                (feature_id,),
            )
        )
        return Feature(
            id=row["id"], project_id=row["project_id"], title=row["title"],
            description=row["description"], issue_number=row["issue_number"],
            state=WorkflowState(row["state"]), dependencies=dependencies,
        )

    def transition(self, feature_id: str, target: WorkflowState, reason: str = "") -> None:
        with self.connection:
            row = self.connection.execute(
                "SELECT state FROM features WHERE id=?", (feature_id,)
            ).fetchone()
            if row is None:
                raise KeyError(feature_id)
            current = WorkflowState(row["state"])
            require_transition(current, target)
            self.connection.execute(
                "UPDATE features SET state=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (target.value, feature_id),
            )
            execution = self.connection.execute(
                "SELECT id FROM executions WHERE feature_id=? ORDER BY started_at DESC LIMIT 1",
                (feature_id,),
            ).fetchone()
            if execution:
                self.connection.execute(
                    "INSERT INTO state_transitions(execution_id,previous_state,new_state,reason) "
                    "VALUES(?,?,?,?)",
                    (execution["id"], current.value, target.value, reason),
                )

    def eligible(self, project_id: str) -> list[str]:
        rows = self.connection.execute(
            """
            SELECT f.id FROM features f
            WHERE f.project_id=? AND f.state='QUEUED'
              AND NOT EXISTS (
                SELECT 1 FROM feature_dependencies d
                JOIN features prerequisite ON prerequisite.id=d.depends_on
                WHERE d.feature_id=f.id AND prerequisite.state!='COMPLETED'
              )
            ORDER BY f.created_at, f.id
            """,
            (project_id,),
        )
        return [row["id"] for row in rows]

    def create_execution(self, feature_id: str) -> str:
        execution_id = str(uuid4())
        with self.connection:
            claimed = self.connection.execute(
                "UPDATE features SET state='DISCOVERING',updated_at=CURRENT_TIMESTAMP "
                "WHERE id=? AND state='QUEUED' AND NOT EXISTS ("
                "SELECT 1 FROM feature_dependencies d JOIN features p ON p.id=d.depends_on "
                "WHERE d.feature_id=features.id AND p.state!='COMPLETED')",
                (feature_id,),
            )
            if claimed.rowcount != 1:
                raise InvalidTransitionError(
                    f"Feature {feature_id} is unavailable or has unmet dependencies"
                )
            self.connection.execute(
                "INSERT INTO executions(id,feature_id,state) VALUES(?,?,?)",
                (execution_id, feature_id, WorkflowState.DISCOVERING.value),
            )
        return execution_id

    def record_event(
        self,
        execution_id: str,
        event_type: str,
        *,
        stage: str | None = None,
        detail: str = "",
        data: dict[str, object] | None = None,
    ) -> None:
        with self.connection:
            self.connection.execute(
                "INSERT INTO execution_events(execution_id,event_type,stage,detail,data_json) "
                "VALUES(?,?,?,?,?)",
                (
                    execution_id, event_type, stage, detail,
                    json.dumps(data or {}, sort_keys=True),
                ),
            )

    def set_retry_time(self, feature_id: str, retry_at: datetime | None) -> None:
        iso_time = retry_at.astimezone(timezone.utc).isoformat() if retry_at else None
        self.connection.execute(
            "UPDATE features SET retry_at=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (iso_time, feature_id),
        )

