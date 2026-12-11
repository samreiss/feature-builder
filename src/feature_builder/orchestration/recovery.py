"""Interrupted execution recovery classification."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class RecoveryAction(StrEnum):
    RECONCILE = "reconcile"
    RETRY = "retry"
    PRESERVE_AND_BLOCK = "preserve_and_block"


@dataclass(frozen=True)
class InterruptedOperation:
    operation: str
    external_identifier: str | None
    started: bool
    completed_locally: bool


def recovery_action(operation: InterruptedOperation) -> RecoveryAction:
    """Require external reconciliation when an operation may have succeeded."""
    if operation.started and not operation.completed_locally:
        if operation.external_identifier:
            return RecoveryAction.RECONCILE
        return RecoveryAction.PRESERVE_AND_BLOCK
    return RecoveryAction.RETRY

