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


ALLOWED_TRANSITIONS = {("OPEN", "IN_PROGRESS"), ("OPEN", "CLOSED"), ("IN_PROGRESS", "CLOSED")}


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

    # --- зріз B ---------------------------------------------------------------
    def update_issue(self, issue_id: int, changes: dict) -> dict:
        """Часткове оновлення (requirements.md, розділ 6). Порядок перевірок 422 → 404 → 409;
        зміни записуються одним UPDATE лише після всіх перевірок (атомарність)."""
        assignee = changes.get("assignee_id")
        if "priority" in changes:  # M2: пріоритет записується до перевірки виконавця
            self.db.update_issue(issue_id, {"priority": changes["priority"]})
        if assignee is not None and not self.db.user_exists(assignee):
            raise Invalid("unknown user", field="assignee_id")
        issue = self.get_issue(issue_id)
        if issue["status"] == "CLOSED" or not self.db.update_issue(issue_id, changes, not_status="CLOSED"):
            raise Conflict("closed issue cannot be edited")
        return self.get_issue(issue_id)

    def change_status(self, issue_id: int, target: str) -> dict:
        """Матриця переходів (requirements.md, розділ 5.1)."""
        issue = self.get_issue(issue_id)
        current = issue["status"]
        if current == target:
            return issue  # повтор поточного статусу — 200 без змін
        if (current, target) not in ALLOWED_TRANSITIONS:
            raise Conflict(f"transition {current} -> {target} is not allowed")
        if not self.db.update_issue(issue_id, {"status": target}, where_status=current):
            raise Conflict("issue status changed concurrently, retry the request")
        return self.get_issue(issue_id)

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
    """value=None — не фільтрувати; інакше точне порівняння зі status заявки."""
    return value is None or issue["status"] == value


def matches_priority(issue: dict, value: Optional[str]) -> bool:
    """value=None — не фільтрувати; інакше точне порівняння з priority заявки.
    Гілка «з AI» мікроексперименту. Не змінює вхід і не звертається до БД."""
    return value is None or issue["priority"] == value
