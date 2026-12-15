import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def connect():
    db = sqlite3.connect(os.getenv("ASSET_DB", Path(__file__).resolve().parents[1] / "assetdesk.db"))
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS borrowers (
            id INTEGER PRIMARY KEY, student_code TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL, class_name TEXT NOT NULL, email TEXT NOT NULL)""")
        db.executemany("INSERT OR IGNORE INTO borrowers VALUES (?,?,?,?,?)", [
            (i, f"DEMO{i:03}", f"Người mượn mẫu {i}", "LAB-01", f"demo{i}@example.org")
            for i in range(1, 6)
        ])
