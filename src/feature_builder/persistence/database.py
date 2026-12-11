"""SQLite connection lifecycle and migration setup."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from feature_builder.persistence.migrations import migrate


def connect_database(path: str | Path) -> sqlite3.Connection:
    """Open and initialize a SQLite database with safe concurrency defaults."""
    database_path = Path(path).expanduser()
    if str(database_path) != ":memory:":
        database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path, timeout=30, isolation_level="DEFERRED")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA busy_timeout = 30000")
    migrate(connection)
    return connection

