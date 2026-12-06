"""Схеми входу/виходу: форма й типи (docs/requirements.md, розділи 4.1–4.4)."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    StrictInt,
    StrictStr,
    field_validator,
    model_validator,
)

Status = Literal["OPEN", "IN_PROGRESS", "CLOSED"]
Priority = Literal["low", "medium", "high"]


class _Strict(BaseModel):
    # невідомі поля (зокрема id, status, created_at) → 422 (requirements.md 4.4, ПРИП-03)
    model_config = ConfigDict(extra="forbid")


def _check_title(value: str) -> str:
    value = value.strip()
    if not 3 <= len(value) <= 120:
        raise ValueError("length must be 3..120 after trimming")
    return value


def _check_description(value: str) -> str:
    if len(value) > 2000:
        raise ValueError("length must be at most 2000")
    return value


class IssueCreate(_Strict):
    title: StrictStr
    description: StrictStr = ""
    priority: Priority = "medium"

    _title = field_validator("title")(lambda cls, v: _check_title(v))
    _description = field_validator("description")(lambda cls, v: _check_description(v))


class IssueUpdate(_Strict):
    """PATCH: передані поля змінюються, відсутні — ні (requirements.md, розділ 6).
    Відрізнити «не передано» від null можна через model_fields_set."""

    title: Optional[StrictStr] = None
    description: Optional[StrictStr] = None
    priority: Optional[Priority] = None
    assignee_id: Optional[StrictInt] = None

    @model_validator(mode="after")
    def _check(self) -> "IssueUpdate":
        if not self.model_fields_set:
            raise ValueError("request body must contain at least one field to change")
        for name in ("title", "description", "priority"):
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"{name}: null is not allowed")
        if self.title is not None:
            self.title = _check_title(self.title)
        if self.description is not None:
            _check_description(self.description)
        return self

    def changes(self) -> dict:
        return {name: getattr(self, name) for name in self.model_fields_set}


class StatusChange(_Strict):
    status: Status


class CommentCreate(_Strict):
    author_id: StrictInt
    text: StrictStr

    @field_validator("text")
    @classmethod
    def _text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be empty")
        if len(value) > 1000:  # довжина за переданим рядком (ПРИП-09)
            raise ValueError("length must be at most 1000")
        return value


class Issue(BaseModel):
    id: int
    title: str
    description: str
    status: Status
    priority: Priority
    assignee_id: Optional[int]
    created_at: str


class Comment(BaseModel):
    id: int
    issue_id: int
    author_id: int
    text: str
    created_at: str


class User(BaseModel):
    id: int
    name: str
