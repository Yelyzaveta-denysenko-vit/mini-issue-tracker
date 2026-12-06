"""FastAPI-застосунок: маршрути перетворюють результати сервісу на HTTP-відповіді."""
from __future__ import annotations

import os

from fastapi import FastAPI

from app.database import Database


def create_app(db_path: str | None = None) -> FastAPI:
    db = Database(db_path or os.environ.get("TRACKER_DB", "data/tracker.db"))
    db.init()
    app = FastAPI(title="Mini Issue Tracker", version="0.1.0")

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/users")
    def list_users() -> list[dict]:
        return db.list_users()

    return app


app = create_app()
