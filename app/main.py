"""FastAPI-застосунок: маршрути перетворюють результати сервісу на HTTP-відповіді."""
from __future__ import annotations

import os
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import schemas
from app.database import Database
from app.services import Conflict, Invalid, IssueService, NotFound, ServiceError
from app.triage import TriageResponse, TriageService

_HTTP = {NotFound: 404, Conflict: 409, Invalid: 422}


def _field(loc: tuple) -> str:
    parts = [str(p) for p in loc if p not in ("body", "query", "path")]
    return ".".join(parts) or "body"


def _message(err: dict) -> str:
    if err.get("type") == "extra_forbidden":
        return "field is not allowed"
    msg = err.get("msg", "invalid value")
    return msg.removeprefix("Value error, ")


def create_app(db_path: Optional[str] = None, triage: Optional[TriageService] = None) -> FastAPI:
    db = Database(db_path or os.environ.get("TRACKER_DB", "data/tracker.db"))
    db.init()
    service = IssueService(db)
    triage = triage or TriageService()  # типово provider=disabled: порада за правилами
    app = FastAPI(title="Mini Issue Tracker", version="0.2.0")

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, exc: RequestValidationError):
        details = [{"field": _field(e["loc"]), "message": _message(e)} for e in exc.errors()]
        return JSONResponse(status_code=422, content={
            "error": "validation_error", "message": "invalid request", "details": details})

    @app.exception_handler(ServiceError)
    async def _service(_: Request, exc: ServiceError):
        status = _HTTP.get(type(exc), 400)
        details = [{"field": exc.field, "message": exc.message}] if exc.field else []
        return JSONResponse(status_code=status, content={
            "error": exc.code, "message": exc.message, "details": details})

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/users", response_model=list[schemas.User])
    def list_users():
        return db.list_users()

    # --- зріз A ---------------------------------------------------------------
    @app.post("/issues", status_code=201, response_model=schemas.Issue)
    def create_issue(body: schemas.IssueCreate):
        return service.create_issue(body.title, body.description, body.priority)

    @app.get("/issues", response_model=list[schemas.Issue])
    def list_issues(status: Optional[schemas.Status] = None, priority: Optional[schemas.Priority] = None):
        return service.list_issues(status, priority)

    @app.get("/issues/{issue_id}", response_model=schemas.Issue)
    def get_issue(issue_id: int):
        return service.get_issue(issue_id)

    # --- зріз B ---------------------------------------------------------------
    @app.patch("/issues/{issue_id}", response_model=schemas.Issue)
    def update_issue(issue_id: int, body: schemas.IssueUpdate):
        return service.update_issue(issue_id, body.changes())

    @app.patch("/issues/{issue_id}/status", response_model=schemas.Issue)
    def change_status(issue_id: int, body: schemas.StatusChange):
        return service.change_status(issue_id, body.status)

    # --- зріз C ---------------------------------------------------------------
    @app.post("/issues/{issue_id}/comments", status_code=201, response_model=schemas.Comment)
    def add_comment(issue_id: int, body: schemas.CommentCreate):
        return service.add_comment(issue_id, body.author_id, body.text)

    @app.get("/issues/{issue_id}/comments", response_model=list[schemas.Comment])
    def list_comments(issue_id: int):
        return service.list_comments(issue_id)

    # --- FR-08 (ЛР4) ----------------------------------------------------------
    @app.post("/issues/{issue_id}/triage", response_model=TriageResponse)
    def triage_issue(issue_id: int):
        return triage.triage(service.get_issue(issue_id))

    return app

