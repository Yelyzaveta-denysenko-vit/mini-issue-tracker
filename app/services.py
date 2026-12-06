"""Бізнес-правила (docs/requirements.md, розділи 5–8). Не знає про HTTP і SQL."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from app.database import Database


class ServiceError(Exception):
    code = "error"

    def __init__(self, message: str, field: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.field = field


class NotFound(ServiceError):
    code = "not_found"


class Conflict(ServiceError):
    code = "conflict"


class Invalid(ServiceError):
    code = "validation_error"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


class IssueService:
    def __init__(self, db: Database):
        self.db = db

    # --- зріз A ---------------------------------------------------------------
    def create_issue(self, title: str, description: str, priority: str) -> dict:
        return self.db.insert_issue(title, description, "OPEN", priority, utc_now())

    def get_issue(self, issue_id: int) -> dict:
        issue = self.db.get_issue(issue_id)
        if issue is None:
            raise NotFound(f"issue {issue_id} not found")
        return issue

    def list_issues(self, status: Optional[str] = None, priority: Optional[str] = None) -> list[dict]:
        issues = self.db.list_issues()
        # None у фільтрі означає «не фільтрувати» (FR-02); фільтри разом — логічне AND
        if status is not None:
            issues = [i for i in issues if matches_status(i, status)]
        if priority is not None:
            issues = [i for i in issues if matches_priority(i, priority)]
        return issues

    # --- зріз C ---------------------------------------------------------------
    def add_comment(self, issue_id: int, author_id: int, text: str) -> dict:
        if not self.db.user_exists(author_id):  # 422 до 404 (requirements.md, розділ 6, ПРИП-05)
            raise Invalid("unknown user", field="author_id")
        self.get_issue(issue_id)  # 404; коментувати CLOSED дозволено (розділ 5.2)
        return self.db.insert_comment(issue_id, author_id, text, utc_now())

    def list_comments(self, issue_id: int) -> list[dict]:
        self.get_issue(issue_id)
        return self.db.list_comments(issue_id)


# --- зріз D: предикати фільтрів (мікроексперимент ЛР2) -------------------------
def matches_status(issue: dict, value: Optional[str]) -> bool:
    """value=None — не фільтрувати; інакше точне порівняння зі status заявки.
    Гілка «без AI» мікроексперименту: реалізує студентка вручну."""
    raise NotImplementedError("matches_status: реалізувати вручну (гілка без AI)")


def matches_priority(issue: dict, value: Optional[str]) -> bool:
    """value=None — не фільтрувати; інакше точне порівняння з priority заявки.
    Гілка «з AI» мікроексперименту. Не змінює вхід і не звертається до БД."""
    return value is None or issue["priority"] == value
