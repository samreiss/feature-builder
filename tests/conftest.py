from pathlib import Path

import pytest

from feature_builder.persistence.database import connect_database


@pytest.fixture
def database(tmp_path: Path):
    connection = connect_database(tmp_path / "state.sqlite3")
    yield connection
    connection.close()
