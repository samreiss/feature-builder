"""Typed domain models and workflow invariants."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
from typing import Self
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from feature_builder.exceptions import InvalidTransitionError


class WorkflowState(StrEnum):
    QUEUED = "QUEUED"
    DISCOVERING = "DISCOVERING"
    PLANNING = "PLANNING"
    IMPLEMENTING = "IMPLEMENTING"
    VERIFYING = "VERIFYING"
    REMEDIATING = "REMEDIATING"
    REVIEWING = "REVIEWING"
    ACCEPTANCE_TESTING = "ACCEPTANCE_TESTING"
    PREPARING_PULL_REQUEST = "PREPARING_PULL_REQUEST"
    READY_FOR_REVIEW = "READY_FOR_REVIEW"
    COMPLETED = "COMPLETED"
    WAITING_FOR_DEPENDENCY = "WAITING_FOR_DEPENDENCY"
    WAITING_FOR_USAGE_RESET = "WAITING_FOR_USAGE_RESET"
    WAITING_FOR_RETRY = "WAITING_FOR_RETRY"
    PAUSED = "PAUSED"
    BLOCKED = "BLOCKED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"


TRANSITIONS: dict[WorkflowState, frozenset[WorkflowState]] = {
    WorkflowState.QUEUED: frozenset(
        {WorkflowState.DISCOVERING, WorkflowState.PLANNING,
         WorkflowState.WAITING_FOR_DEPENDENCY, WorkflowState.PAUSED,
         WorkflowState.CANCELLED, WorkflowState.FAILED}
    ),
    WorkflowState.DISCOVERING: frozenset(
        {WorkflowState.PLANNING, WorkflowState.BLOCKED, WorkflowState.FAILED,
         WorkflowState.PAUSED, WorkflowState.CANCELLED}
    ),
    WorkflowState.PLANNING: frozenset(
        {WorkflowState.IMPLEMENTING, WorkflowState.BLOCKED, WorkflowState.FAILED,
         WorkflowState.PAUSED, WorkflowState.CANCELLED}
    ),
    WorkflowState.IMPLEMENTING: frozenset(
        {WorkflowState.VERIFYING, WorkflowState.BLOCKED, WorkflowState.FAILED,
         WorkflowState.WAITING_FOR_USAGE_RESET, WorkflowState.PAUSED,
         WorkflowState.CANCELLED}
    ),
    WorkflowState.VERIFYING: frozenset(
        {WorkflowState.REMEDIATING, WorkflowState.REVIEWING,
         WorkflowState.ACCEPTANCE_TESTING, WorkflowState.BLOCKED,
         WorkflowState.FAILED, WorkflowState.PAUSED, WorkflowState.CANCELLED}
    ),
    WorkflowState.REMEDIATING: frozenset(
        {WorkflowState.VERIFYING, WorkflowState.BLOCKED, WorkflowState.FAILED,
         WorkflowState.WAITING_FOR_USAGE_RESET, WorkflowState.PAUSED,
         WorkflowState.CANCELLED}
    ),
    WorkflowState.REVIEWING: frozenset(
        {WorkflowState.REMEDIATING, WorkflowState.ACCEPTANCE_TESTING,
         WorkflowState.BLOCKED, WorkflowState.FAILED, WorkflowState.PAUSED,
         WorkflowState.CANCELLED}
    ),
    WorkflowState.ACCEPTANCE_TESTING: frozenset(
        {WorkflowState.PREPARING_PULL_REQUEST, WorkflowState.REMEDIATING,
         WorkflowState.BLOCKED, WorkflowState.FAILED, WorkflowState.PAUSED,
         WorkflowState.CANCELLED}
    ),
    WorkflowState.PREPARING_PULL_REQUEST: frozenset(
        {WorkflowState.READY_FOR_REVIEW, WorkflowState.BLOCKED,
         WorkflowState.FAILED, WorkflowState.PAUSED, WorkflowState.CANCELLED}
    ),
    WorkflowState.READY_FOR_REVIEW: frozenset(
        {WorkflowState.COMPLETED, WorkflowState.PAUSED, WorkflowState.CANCELLED}
    ),
    WorkflowState.WAITING_FOR_DEPENDENCY: frozenset(
        {WorkflowState.QUEUED, WorkflowState.PAUSED, WorkflowState.CANCELLED}
    ),
    WorkflowState.WAITING_FOR_USAGE_RESET: frozenset(
        {WorkflowState.IMPLEMENTING, WorkflowState.REMEDIATING,
         WorkflowState.WAITING_FOR_RETRY, WorkflowState.PAUSED,
         WorkflowState.CANCELLED, WorkflowState.BLOCKED}
    ),
    WorkflowState.WAITING_FOR_RETRY: frozenset(
        {WorkflowState.QUEUED, WorkflowState.PAUSED, WorkflowState.CANCELLED,
         WorkflowState.BLOCKED}
    ),
    WorkflowState.PAUSED: frozenset(
        {WorkflowState.QUEUED, WorkflowState.DISCOVERING, WorkflowState.PLANNING,
         WorkflowState.IMPLEMENTING, WorkflowState.VERIFYING,
         WorkflowState.REMEDIATING, WorkflowState.REVIEWING,
         WorkflowState.ACCEPTANCE_TESTING,
         WorkflowState.PREPARING_PULL_REQUEST, WorkflowState.BLOCKED,
         WorkflowState.CANCELLED, WorkflowState.FAILED}
    ),
    WorkflowState.BLOCKED: frozenset(
        {WorkflowState.QUEUED, WorkflowState.CANCELLED}
    ),
    WorkflowState.FAILED: frozenset({WorkflowState.QUEUED, WorkflowState.CANCELLED}),
    WorkflowState.CANCELLED: frozenset(),
    WorkflowState.COMPLETED: frozenset(),
}


def transition_allowed(current: WorkflowState, target: WorkflowState) -> bool:
    """Return whether a state transition is allowed."""
    return target in TRANSITIONS[current]


def require_transition(current: WorkflowState, target: WorkflowState) -> None:
    """Raise when a lifecycle transition is invalid."""
    if not transition_allowed(current, target):
        raise InvalidTransitionError(f"Cannot transition from {current} to {target}")


class Feature(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str = Field(default_factory=lambda: str(uuid4()))
    project_id: str
    title: str
    description: str = ""
    issue_number: int | None = Field(default=None, gt=0)
    dependencies: tuple[str, ...] = ()
    state: WorkflowState = WorkflowState.QUEUED

    def transition(self, target: WorkflowState) -> Self:
        require_transition(self.state, target)
        return self.model_copy(update={"state": target})


class ExecutionEvent(BaseModel):
    model_config = ConfigDict(frozen=True)

    execution_id: str
    event_type: str
    occurred_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    stage: str | None = None
    detail: str = ""
    data: dict[str, str | int | float | bool | None] = Field(default_factory=dict)

