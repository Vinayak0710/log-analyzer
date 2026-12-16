"""All SQLite access lives here. Every query is parameterized — never f-strings."""

import os
import sqlite3
from datetime import datetime, timezone

DB_PATH = os.environ.get("DB_PATH", "data/logs.db")


def _connect() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS uploads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                uploaded_at TEXT NOT NULL,
                total_lines INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS log_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                upload_id INTEGER NOT NULL REFERENCES uploads(id),
                line_number INTEGER NOT NULL,
                timestamp TEXT,
                level TEXT NOT NULL,
                message TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_entries_upload ON log_entries(upload_id);
            """
        )


def save_upload(filename: str, entries: list[dict]) -> int:
    """Insert one upload plus all its entries in a single transaction."""
    uploaded_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect() as conn:
        cursor = conn.execute(
            "INSERT INTO uploads (filename, uploaded_at, total_lines) VALUES (?, ?, ?)",
            (filename, uploaded_at, len(entries)),
        )
        upload_id = cursor.lastrowid
        conn.executemany(
            "INSERT INTO log_entries (upload_id, line_number, timestamp, level, message)"
            " VALUES (?, ?, ?, ?, ?)",
            [(upload_id, e["line_number"], e["timestamp"], e["level"], e["message"])
             for e in entries],
        )
    return upload_id


def list_uploads() -> list[sqlite3.Row]:
    with _connect() as conn:
        return conn.execute(
            "SELECT * FROM uploads ORDER BY id DESC"
        ).fetchall()


def get_upload(upload_id: int) -> sqlite3.Row | None:
    with _connect() as conn:
        return conn.execute(
            "SELECT * FROM uploads WHERE id = ?", (upload_id,)
        ).fetchone()


def get_level_counts(upload_id: int) -> list[sqlite3.Row]:
    with _connect() as conn:
        return conn.execute(
            "SELECT level, COUNT(*) AS count FROM log_entries"
            " WHERE upload_id = ? GROUP BY level ORDER BY count DESC",
            (upload_id,),
        ).fetchall()


def get_top_messages(upload_id: int, limit: int = 5) -> list[sqlite3.Row]:
    """Most frequent ERROR/CRITICAL messages — repeats usually mean one bug."""
    with _connect() as conn:
        return conn.execute(
            "SELECT message, COUNT(*) AS count FROM log_entries"
            " WHERE upload_id = ? AND level IN ('ERROR', 'CRITICAL')"
            " GROUP BY message ORDER BY count DESC, message LIMIT ?",
            (upload_id, limit),
        ).fetchall()


def get_entries(upload_id: int, level: str | None, start: str | None,
                end: str | None, keyword: str | None,
                limit: int = 500) -> tuple[list[sqlite3.Row], int]:
    """Return (rows, total_match_count). `limit` caps rows; total is unfiltered by it."""
    clauses = ["upload_id = ?"]
    params: list = [upload_id]
    if level:
        clauses.append("level = ?")
        params.append(level)
    if start:
        clauses.append("timestamp >= ?")
        params.append(start)
    if end:
        clauses.append("timestamp <= ?")
        params.append(end)
    if keyword:
        clauses.append("message LIKE ?")
        params.append(f"%{keyword}%")

    where = " AND ".join(clauses)
    with _connect() as conn:
        total = conn.execute(
            f"SELECT COUNT(*) AS c FROM log_entries WHERE {where}", params
        ).fetchone()["c"]
        rows = conn.execute(
            f"SELECT line_number, timestamp, level, message FROM log_entries"
            f" WHERE {where} ORDER BY line_number LIMIT ?",
            params + [limit],
        ).fetchall()
    return rows, total
