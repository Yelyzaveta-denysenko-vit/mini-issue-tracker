"""Сховище SQLite: схема, з'єднання, параметризовані запити (docs/architecture.md, розділ 1)."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

USERS = [(1, "Agent A"), (2, "Agent B")]

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS issues (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status      TEXT NOT NULL CHECK (status IN ('OPEN', 'IN_PROGRESS', 'CLOSED')),
    priority    TEXT NOT NULL CHECK (priority IN ('low', 'medium', 'high')),
    assignee_id INTEGER REFERENCES users(id),
    created_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS comments (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_id   INTEGER NOT NULL REFERENCES issues(id),
    author_id  INTEGER NOT NULL REFERENCES users(id),
    text       TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class Database:
    def __init__(self, path: str | Path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self):
        """Одне з'єднання = одна транзакція: commit при успіху, rollback при винятку."""
        conn = sqlite3.connect(self.path)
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

    def init(self) -> None:
        """Повторна ініціалізація не дублює користувачів і не стирає заявки."""
        with self.connect() as conn:
            conn.executescript(SCHEMA)
            conn.executemany("INSERT OR IGNORE INTO users (id, name) VALUES (?, ?)", USERS)

    # --- users -----------------------------------------------------------------
    def list_users(self) -> list[dict]:
        with self.connect() as conn:
            return [dict(r) for r in conn.execute("SELECT id, name FROM users ORDER BY id")]

    def user_exists(self, user_id: int) -> bool:
        with self.connect() as conn:
            return conn.execute("SELECT 1 FROM users WHERE id = ?", (user_id,)).fetchone() is not None
