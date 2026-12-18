"""SQLite database connection and schema initialization helpers.

This module keeps all database connection logic in one place so every part
of the backend connects to SQLite safely with foreign key enforcement enabled.
"""

import os
import sqlite3
from pathlib import Path

# Directory containing this file (backend/app/database/)
DATABASE_DIR = Path(__file__).resolve().parent

# Default SQLite database file and schema file paths
DEFAULT_DB_PATH = DATABASE_DIR / "transport.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_db_path() -> Path:
    """Return the active SQLite database file path.

    Checks the TRANSPORT_DB_PATH environment variable first (useful for
    automated tests), otherwise defaults to backend/app/database/transport.db.
    """
    env_path = os.environ.get("TRANSPORT_DB_PATH")
    if env_path:
        return Path(env_path)
    return DEFAULT_DB_PATH


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Open and configure a new SQLite database connection.

    - Enables PRAGMA foreign_keys = ON on every connection (SQLite turns this
      off by default, so it must be enabled each time a connection is opened).
    - Sets row_factory = sqlite3.Row so query results can be accessed by
      column name (e.g., row["stop_name"]) instead of only numeric indexes.
    """
    if db_path == ":memory:":
        conn = sqlite3.connect(":memory:")
    else:
        target_path = Path(db_path) if db_path is not None else get_db_path()
        target_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(target_path)

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: str | Path | None = None) -> Path:
    """Create all database tables and indexes defined in schema.sql.

    Safe to call multiple times because schema.sql uses IF NOT EXISTS.
    Returns the path to the initialized SQLite database file.
    """
    target_path = Path(db_path) if db_path is not None else get_db_path()
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

    conn = get_connection(target_path)
    try:
        conn.executescript(schema_sql)
        # Re-assert foreign key enforcement after executescript()
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.commit()
    finally:
        conn.close()

    return target_path


if __name__ == "__main__":
    db_file = init_db()
    print(f"Database initialized successfully at: {db_file}")
