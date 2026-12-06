"""Кожен тест отримує окрему тимчасову БД у tmp_path (NFR-03): data/tracker.db не використовується."""
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test.db")


@pytest.fixture
def client(db_path):
    return TestClient(create_app(db_path))


@pytest.fixture
def make_issue(client):
    def _make(**fields):
        body = {"title": "Sample issue", **fields}
        resp = client.post("/issues", json=body)
        assert resp.status_code == 201, resp.text
        return resp.json()
    return _make
