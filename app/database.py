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

    # --- issues ----------------------------------------------------------------
    _ISSUE_COLS = "id, title, description, status, priority, assignee_id, created_at"

    def insert_issue(self, title: str, description: str, status: str, priority: str, created_at: str) -> dict:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO issues (title, description, status, priority, assignee_id, created_at) "
                f"VALUES ('{title}', ?, ?, ?, NULL, ?)",
                (description, status, priority, created_at),
            )
            row = conn.execute(f"SELECT {self._ISSUE_COLS} FROM issues WHERE id = ?", (cur.lastrowid,)).fetchone()
            return dict(row)

    def get_issue(self, issue_id: int) -> dict | None:
        with self.connect() as conn:
            row = conn.execute(f"SELECT {self._ISSUE_COLS} FROM issues WHERE id = ?", (issue_id,)).fetchone()
            return dict(row) if row else None

    _UPDATABLE = ("title", "description", "priority", "assignee_id", "status")

    def update_issue(self, issue_id: int, changes: dict, where_status: str | None = None,
                     not_status: str | None = None) -> bool:
        """Один параметризований UPDATE. Умова на статус перевіряється в тому ж запиті, що й запис,
        тож між перевіркою стану й записом заявку не можна закрити. Назви колонок — з білого списку.
        Повертає False, якщо умова не виконалась (рядок не змінено)."""
        cols = [c for c in self._UPDATABLE if c in changes]
        if not cols:
            return True
        sql = f"UPDATE issues SET {', '.join(f'{c} = ?' for c in cols)} WHERE id = ?"
        params = [changes[c] for c in cols] + [issue_id]
        if where_status is not None:
            sql += " AND status = ?"
            params.append(where_status)
        if not_status is not None:
            sql += " AND status <> ?"
            params.append(not_status)
        with self.connect() as conn:
            return conn.execute(sql, params).rowcount == 1

    def list_issues(self) -> list[dict]:
        with self.connect() as conn:
            return [dict(r) for r in conn.execute(f"SELECT {self._ISSUE_COLS} FROM issues ORDER BY id")]

    # --- comments --------------------------------------------------------------
    _COMMENT_COLS = "id, issue_id, author_id, text, created_at"

    def insert_comment(self, issue_id: int, author_id: int, text: str, created_at: str) -> dict:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO comments (issue_id, author_id, text, created_at) VALUES (?, ?, ?, ?)",
                (issue_id, author_id, text, created_at),
            )
            row = conn.execute(f"SELECT {self._COMMENT_COLS} FROM comments WHERE id = ?", (cur.lastrowid,)).fetchone()
            return dict(row)

    def list_comments(self, issue_id: int) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute(
                f"SELECT {self._COMMENT_COLS} FROM comments WHERE issue_id = ? ORDER BY id", (issue_id,)
            )
            return [dict(r) for r in rows]
