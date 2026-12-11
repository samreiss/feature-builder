"""Resource-group leases for sequential and exclusive work."""

from __future__ import annotations

import threading
from contextlib import contextmanager
from collections.abc import Iterator


class ResourceManager:
    """In-process exclusive resource lock manager."""

    def __init__(self) -> None:
        self._guard = threading.Lock()
        self._locks: dict[str, threading.Lock] = {}

    @contextmanager
    def acquire(self, groups: set[str]) -> Iterator[None]:
        locks = self._get_locks(groups)
        for lock in locks:
            lock.acquire()
        try:
            yield
        finally:
            for lock in reversed(locks):
                lock.release()

    def _get_locks(self, groups: set[str]) -> list[threading.Lock]:
        with self._guard:
            return [
                self._locks.setdefault(group, threading.Lock())
                for group in sorted(groups)
            ]

