"""
Database logger for assistant interactions.
Stores logs in SQLite and supports CSV export.
"""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from threading import Lock
from typing import Any, Dict, Optional


class DatabaseLogger:
    """SQLite-backed logger for user-assistant interactions."""

    def __init__(self, db_path: str = "logs.db") -> None:
        self.db_path = Path(db_path)
        self._lock = Lock()
        self._ensure_database()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _ensure_database(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS interaction_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                    query TEXT NOT NULL,
                    response TEXT NOT NULL,
                    source TEXT,
                    user_id INTEGER,
                    username TEXT,
                    from_cache INTEGER NOT NULL DEFAULT 0,
                    response_time_ms INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.commit()

    def log_interaction(
        self,
        query: str,
        response: str,
        source: Optional[str],
        user_id: Optional[int],
        username: Optional[str],
        from_cache: bool,
        response_time_ms: int,
    ) -> None:
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    """
                    INSERT INTO interaction_logs (
                        query,
                        response,
                        source,
                        user_id,
                        username,
                        from_cache,
                        response_time_ms
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        query,
                        response,
                        source,
                        user_id,
                        username,
                        1 if from_cache else 0,
                        response_time_ms,
                    ),
                )
                conn.commit()

    def get_stats(self) -> Dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) as total_logs,
                    COALESCE(SUM(from_cache), 0) as cache_hits,
                    COUNT(DISTINCT user_id) as unique_users,
                    COALESCE(AVG(response_time_ms), 0) as avg_response_time_ms
                FROM interaction_logs
                """
            ).fetchone()
        total_logs, cache_hits, unique_users, avg_response_time_ms = row or (0, 0, 0, 0.0)
        return {
            "total_logs": int(total_logs or 0),
            "cache_hits": int(cache_hits or 0),
            "unique_users": int(unique_users or 0),
            "avg_response_time_ms": int(avg_response_time_ms or 0),
        }

    def export_to_csv(self, csv_path: str = "interaction_logs.csv") -> Path:
        output_path = Path(csv_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT
                    id,
                    created_at,
                    user_id,
                    username,
                    query,
                    response,
                    source,
                    response_time_ms,
                    from_cache
                FROM interaction_logs
                ORDER BY id ASC
                """
            ).fetchall()

        with output_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(
                [
                    "id",
                    "created_at",
                    "user_id",
                    "username",
                    "query",
                    "response",
                    "source",
                    "response_time_ms",
                    "from_cache",
                ]
            )
            writer.writerows(rows)

        return output_path


_db_logger_instance: Optional[DatabaseLogger] = None


def init_database_logger(db_path: str = "logs.db") -> DatabaseLogger:
    """Initialize global database logger instance."""
    global _db_logger_instance
    _db_logger_instance = DatabaseLogger(db_path)
    return _db_logger_instance


def get_database_logger() -> DatabaseLogger:
    """Get global database logger instance."""
    global _db_logger_instance
    if _db_logger_instance is None:
        _db_logger_instance = DatabaseLogger("logs.db")
    return _db_logger_instance
