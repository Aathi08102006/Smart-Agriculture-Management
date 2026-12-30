from contextlib import contextmanager
from pathlib import Path
import os
import sqlite3

def database_path():
    return Path(os.getenv("AGRISMART_DB", str(Path(__file__).resolve().parent.parent / "data" / "farm.db")))

@contextmanager
def connect():
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def initialize_database():
    with connect() as db:
        db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
