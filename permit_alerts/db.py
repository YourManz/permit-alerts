import os
import sqlite3
from pathlib import Path

from permit_alerts.paths import db_path


def get_conn() -> sqlite3.Connection:
    path = db_path()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def run_migrations() -> None:
    migrations_dir = Path(__file__).parent / "migrations"
    conn = get_conn()
    with conn:
        for sql_file in sorted(migrations_dir.glob("*.sql")):
            conn.executescript(sql_file.read_text())
    conn.close()
