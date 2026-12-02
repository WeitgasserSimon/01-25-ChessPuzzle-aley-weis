import sqlite3
from functools import lru_cache
from pathlib import Path

from pipeline import eroeffnungen, tags

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "db" / "schema.sql"
DEFAULT_DB = Path(__file__).resolve().parent.parent / "db" / "positions.db"
SCHEMA_VERSION = 1


@lru_cache(maxsize=1)
def _eco_eintraege():
    return tuple(eroeffnungen.lesen())


def connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def delete_db(db_path):
    for suffix in ("", "-wal", "-shm"):
        Path(str(db_path) + suffix).unlink(missing_ok=True)


def init_db(db_path, force=False):
    """Legt die Datenbank aus schema.sql an und trägt Tag-Katalog und Eröffnungen ein.
    Mit force wird eine vorhandene Datenbank ersetzt. Gebaut wird zuerst in einer
    Temp-Datei, bei einem Fehler bleibt also nichts Halbes liegen."""
    db_path = Path(db_path)
    if db_path.exists() and not force:
        raise FileExistsError(f"Datenbank existiert schon: {db_path} (mit --force neu anlegen)")

    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    eintraege = _eco_eintraege()

    db_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = db_path.with_name(db_path.name + ".tmp")
    delete_db(tmp)
    conn = connect(tmp)
    try:
        conn.executescript(schema)
        tags.katalog_eintragen(conn)
        eroeffnungen.eintragen(conn, eintraege)
        conn.commit()
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        if version != SCHEMA_VERSION:
            raise RuntimeError(f"schema.sql hat Version {version}, erwartet {SCHEMA_VERSION}")
        # WAL-Datei in die Hauptdatei schreiben, damit nur eine Datei verschoben werden muss
        conn.execute("PRAGMA journal_mode = DELETE")
    except BaseException:
        conn.close()
        delete_db(tmp)
        raise
    conn.close()

    delete_db(db_path)
    tmp.replace(db_path)
