from pathlib import Path

from feature_builder.persistence.database import connect_database


def test_database_enables_foreign_keys_and_reopens(tmp_path: Path):
    path = tmp_path / "state.sqlite3"
    connection = connect_database(path)
    assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    connection.close()
    second = connect_database(path)
    assert second.execute("SELECT version FROM schema_migrations").fetchone()[0] == 1
    second.close()
