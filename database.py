"""SQLite database management for Unique Fabricators Smart Company Portal."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Any, Generator, Optional

from config import Config

DEFAULT_DB_PATH = Config.DATABASE_PATH


def get_db_path(db_path: Optional[Path | str] = None) -> Path:
    """Resolve the active SQLite database path."""
    if db_path is not None:
        return Path(db_path)
    return Path(DEFAULT_DB_PATH)


@contextmanager
def get_db_connection(
    db_path: Optional[Path | str] = None,
) -> Generator[sqlite3.Connection, None, None]:
    """Yield a configured SQLite connection with row access by column name."""
    target = get_db_path(db_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Optional[Path | str] = None) -> None:
    """Create required database tables and indexes if they do not exist."""
    with get_db_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_email ON users (email COLLATE NOCASE)"
        )


def create_user(
    full_name: str,
    email: str,
    password_hash: str,
    db_path: Optional[Path | str] = None,
) -> tuple[bool, Optional[int], Optional[str]]:
    """Insert a new user record.

    Returns (success, user_id, error_code) where error_code is None on success,
    'duplicate_email' if the email already exists, or 'db_error' otherwise.
    """
    normalized_name = full_name.strip()
    normalized_email = email.strip().lower()
    if not normalized_name or not normalized_email or not password_hash:
        return False, None, "invalid_input"

    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO users (full_name, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (normalized_name, normalized_email, password_hash),
            )
            return True, int(cursor.lastrowid), None
    except sqlite3.IntegrityError:
        return False, None, "duplicate_email"
    except sqlite3.Error:
        return False, None, "db_error"


def get_user_by_email(
    email: str, db_path: Optional[Path | str] = None
) -> Optional[dict[str, Any]]:
    """Fetch a single user row by email address (case-insensitive)."""
    normalized_email = email.strip().lower()
    if not normalized_email:
        return None
    with get_db_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT id, full_name, email, password_hash, created_at
            FROM users
            WHERE email = ? COLLATE NOCASE
            """,
            (normalized_email,),
        ).fetchone()
    return dict(row) if row else None


def get_user_by_id(
    user_id: int, db_path: Optional[Path | str] = None
) -> Optional[dict[str, Any]]:
    """Fetch a single user row by primary key."""
    with get_db_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT id, full_name, email, password_hash, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()
    return dict(row) if row else None


def update_user_full_name(
    user_id: int, full_name: str, db_path: Optional[Path | str] = None
) -> tuple[bool, Optional[str]]:
    """Update a user's display full name."""
    cleaned_name = full_name.strip()
    if len(cleaned_name) < 2:
        return False, "invalid_name"
    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.execute(
                "UPDATE users SET full_name = ? WHERE id = ?",
                (cleaned_name, user_id),
            )
            if cursor.rowcount == 0:
                return False, "not_found"
            return True, None
    except sqlite3.Error:
        return False, "db_error"


def update_user_password(
    user_id: int, password_hash: str, db_path: Optional[Path | str] = None
) -> tuple[bool, Optional[str]]:
    """Update a user's hashed password."""
    if not password_hash:
        return False, "invalid_input"
    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (password_hash, user_id),
            )
            if cursor.rowcount == 0:
                return False, "not_found"
            return True, None
    except sqlite3.Error:
        return False, "db_error"


def count_users(db_path: Optional[Path | str] = None) -> int:
    """Return total number of registered portal accounts."""
    with get_db_connection(db_path) as conn:
        row = conn.execute("SELECT COUNT(*) AS total FROM users").fetchone()
    return int(row["total"]) if row else 0


if __name__ == "__main__":
    init_db()
    print(f"Initialized SQLite database at: {get_db_path()}")
