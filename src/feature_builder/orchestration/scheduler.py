"""Sequential feature selection and pause controls."""

from __future__ import annotations

from threading import Event
from typing import Protocol


class FeatureSelector(Protocol):
    def eligible(self, project_id: str) -> list[str]: ...


class Scheduler:
    def __init__(self, features: FeatureSelector) -> None:
        self.features = features
        self._paused = Event()
        self._stopped = Event()

    def pause(self) -> None:
        self._paused.set()

    def resume(self) -> None:
        self._paused.clear()

    def stop(self) -> None:
        self._stopped.set()

    @property
    def paused(self) -> bool:
        return self._paused.is_set()

    @property
    def stopped(self) -> bool:
        return self._stopped.is_set()

    def next_feature(self, project_id: str) -> str | None:
        if self.paused or self.stopped:
            return None
        eligible = self.features.eligible(project_id)
        return eligible[0] if eligible else None
