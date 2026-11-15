from src.tracert_lab.benchmark import percentile
from src.tracert_lab.compare import change_percent
from src.tracert_lab.db import statements
from pathlib import Path


def test_percentile_uses_nearest_rank():
    assert percentile([1, 2, 3, 4, 5], 0.95) == 5
    assert percentile([], 0.95) == 0


def test_change_percent():
    assert change_percent(100, 70) == -30
    assert change_percent(0, 10) == 0


def test_sql_splitter_preserves_plsql_terminator():
    parsed = list(statements(Path("sql/00_schema.sql")))
    assert parsed[0].endswith("END;")
    assert parsed[-1].startswith("CREATE SEQUENCE")
    assert not parsed[-1].endswith(";")
