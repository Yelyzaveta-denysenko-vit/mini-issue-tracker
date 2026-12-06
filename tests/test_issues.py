"""Зріз A (створення й читання). Сценарії T01–T03, T13; AC з docs/requirements.md."""
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def test_create_issue_defaults(client):
    """T01, AC-01-01."""
    resp = client.post("/issues", json={"title": "Login fails"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] > 0
    assert body["status"] == "OPEN"
    assert body["priority"] == "medium"
    assert body["description"] == ""
    assert body["assignee_id"] is None
    assert body["created_at"].endswith("Z")


@pytest.mark.parametrize(
    "title, expected",
    [(" ab ", 422), ("  abc  ", 201), ("x" * 120, 201), ("x" * 121, 422), ("   ", 422)],
)
def test_title_trimmed_boundaries(client, title, expected):
    """T02, AC-01-02, AC-01-03."""
    resp = client.post("/issues", json={"title": title})
    assert resp.status_code == expected
    if expected == 201:
        assert resp.json()["title"] == title.strip()


@pytest.mark.parametrize("length, expected", [(2000, 201), (2001, 422)])
def test_description_max_length(client, length, expected):
    """AC-01-03."""
    resp = client.post("/issues", json={"title": "Desc test", "description": "d" * length})
    assert resp.status_code == expected


@pytest.mark.parametrize("field, value", [("status", "CLOSED"), ("id", 7), ("created_at", "2020-01-01T00:00:00Z")])
def test_create_rejects_system_fields(client, field, value):
    """AC-01-04: клієнт не задає системні поля."""
    resp = client.post("/issues", json={"title": "System field", field: value})
    assert resp.status_code == 422
    assert resp.json()["details"][0]["field"] == field
    assert client.get("/issues").json() == []


@pytest.mark.parametrize("body", [{"title": "Null desc", "description": None}, {"title": "Bad prio", "priority": "High"}])
def test_create_rejects_null_and_wrong_case(client, body):
    """ПРИП-08; регістр пріоритету важливий."""
    assert client.post("/issues", json=body).status_code == 422


def test_list_and_get_match_created(client, make_issue):
    """T03, AC-02-04, AC-02-05: порядок створення, деталі, 404."""
    a = make_issue(title="First issue")
    b = make_issue(title="Second issue", priority="high")
    listed = client.get("/issues").json()
    assert [i["id"] for i in listed] == [a["id"], b["id"]]
    assert client.get(f"/issues/{b['id']}").json() == b
    missing = client.get("/issues/999")
    assert missing.status_code == 404
    assert missing.json()["error"] == "not_found"


def test_data_survives_restart(db_path):
    """T13, AC-07-01: новий екземпляр застосунку з тим самим файлом БД."""
    first = TestClient(create_app(db_path))
    issue = first.post("/issues", json={"title": "Persistent"}).json()
    first.post(f"/issues/{issue['id']}/comments", json={"author_id": 1, "text": "Keep me"})
    second = TestClient(create_app(db_path))
    assert second.get(f"/issues/{issue['id']}").json() == issue
    assert second.get(f"/issues/{issue['id']}/comments").json()[0]["text"] == "Keep me"
    assert len(second.get("/users").json()) == 2  # повторна ініціалізація не дублює користувачів


def test_malformed_json_422(client):
    """AC-07-02."""
    resp = client.post("/issues", content=b"{not json", headers={"Content-Type": "application/json"})
    assert resp.status_code == 422
    assert client.get("/issues").json() == []


def test_validation_error_has_field_and_message(client):
    """NFR-02."""
    details = client.post("/issues", json={"title": "ab"}).json()["details"]
    assert details and all(d["field"] and d["message"] for d in details)


def test_users_list_two(client):
    """AC-05-04."""
    assert client.get("/users").json() == [{"id": 1, "name": "Agent A"}, {"id": 2, "name": "Agent B"}]
