from __future__ import annotations

from pathlib import Path
from typing import Iterable

import oracledb

from .config import settings


def connect() -> oracledb.Connection:
    return oracledb.connect(user=settings.user, password=settings.password, dsn=settings.dsn)


def statements(path: Path) -> Iterable[str]:
    """Split lab SQL on explicit markers; safe for PL/SQL blocks."""
    text = path.read_text(encoding="utf-8")
    for block in text.split("-- @statement"):
        sql = block.strip()
        executable_lines = [
            line for line in sql.splitlines()
            if line.strip() and not line.lstrip().startswith("--")
        ]
        if not executable_lines:
            continue
        # python-oracledb rejects SQL terminators but PL/SQL requires END;.
        if executable_lines[0].lstrip().upper().startswith(("BEGIN", "DECLARE")):
            yield sql
        else:
            yield sql.rstrip().rstrip(";")


def run_script(connection: oracledb.Connection, path: Path) -> None:
    with connection.cursor() as cursor:
        for sql in statements(path):
            cursor.execute(sql)
    connection.commit()
