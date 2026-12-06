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


# --- Зріз B (зміни й стани). Сценарії T07–T10, T14 ---------------------------------


def test_patch_changes_only_given_field(client, make_issue):
    """T07, AC-03-01."""
    issue = make_issue(title="Old title", priority="low", description="keep")
    resp = client.patch(f"/issues/{issue['id']}", json={"priority": "high"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["priority"] == "high"
    assert {k: body[k] for k in ("title", "description", "assignee_id", "status")} == {
        "title": "Old title", "description": "keep", "assignee_id": None, "status": "OPEN"}


@pytest.mark.parametrize("field", ["title", "priority", "description"])
def test_patch_null_forbidden(client, make_issue, field):
    """T07: null заборонено для title/description/priority."""
    issue = make_issue()
    assert client.patch(f"/issues/{issue['id']}", json={field: None}).status_code == 422
    assert client.get(f"/issues/{issue['id']}").json() == issue


def test_patch_atomic_on_partial_error(client, make_issue):
    """AC-03-02: коректне + некоректне поле → нічого не змінено."""
    issue = make_issue(title="Original", priority="low")
    resp = client.patch(f"/issues/{issue['id']}", json={"title": "New title", "priority": "urgent"})
    assert resp.status_code == 422
    assert client.get(f"/issues/{issue['id']}").json() == issue


def test_patch_atomic_with_unknown_assignee(client, make_issue):
    """AC-03-02 + AC-05-03: помилка в assignee_id не зберігає нову назву."""
    issue = make_issue(title="Original")
    resp = client.patch(f"/issues/{issue['id']}", json={"title": "Changed", "assignee_id": 3})
    assert resp.status_code == 422
    assert client.get(f"/issues/{issue['id']}").json()["title"] == "Original"


@pytest.mark.parametrize("body", [{}, {"foo": 1}, {"status": "CLOSED"}, {"id": 5}])
def test_patch_empty_unknown_or_status_field_422(client, make_issue, body):
    """T14, AC-03-03, AC-03-04."""
    issue = make_issue()
    assert client.patch(f"/issues/{issue['id']}", json=body).status_code == 422
    assert client.get(f"/issues/{issue['id']}").json() == issue


def test_patch_missing_issue_404(client):
    assert client.patch("/issues/999", json={"title": "Whatever"}).status_code == 404


def test_patch_closed_issue_409(client, make_issue):
    """AC-03-05."""
    issue = make_issue()
    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    resp = client.patch(f"/issues/{issue['id']}", json={"title": "Reopen by edit"})
    assert resp.status_code == 409
    assert client.get(f"/issues/{issue['id']}").json()["title"] == issue["title"]


def test_assign_and_unassign(client, make_issue):
    """T08, AC-05-01, AC-05-02."""
    issue = make_issue()
    assert client.patch(f"/issues/{issue['id']}", json={"assignee_id": 2}).json()["assignee_id"] == 2
    assert client.patch(f"/issues/{issue['id']}", json={"assignee_id": None}).json()["assignee_id"] is None


@pytest.mark.parametrize("value", [3, 0, -1, "2", 2.0])
def test_unknown_or_wrong_type_assignee_422(client, make_issue, value):
    """T08, AC-05-03."""
    issue = make_issue()
    assert client.patch(f"/issues/{issue['id']}", json={"assignee_id": value}).status_code == 422
    assert client.get(f"/issues/{issue['id']}").json()["assignee_id"] is None


@pytest.mark.parametrize("path", [["IN_PROGRESS"], ["CLOSED"], ["IN_PROGRESS", "CLOSED"]])
def test_allowed_transitions(client, make_issue, path):
    """T09, AC-04-01."""
    issue = make_issue()
    for target in path:
        resp = client.patch(f"/issues/{issue['id']}/status", json={"status": target})
        assert resp.status_code == 200
        assert resp.json()["status"] == target


@pytest.mark.parametrize("state", ["OPEN", "IN_PROGRESS", "CLOSED"])
def test_same_status_is_noop(client, make_issue, state):
    """T09, AC-04-03, ПРИП-01."""
    issue = make_issue()
    if state != "OPEN":
        client.patch(f"/issues/{issue['id']}/status", json={"status": state})
    before = client.get(f"/issues/{issue['id']}").json()
    resp = client.patch(f"/issues/{issue['id']}/status", json={"status": state})
    assert resp.status_code == 200
    assert resp.json() == before


@pytest.mark.parametrize("start, target", [("CLOSED", "OPEN"), ("CLOSED", "IN_PROGRESS"), ("IN_PROGRESS", "OPEN")])
def test_forbidden_transitions_409(client, make_issue, start, target):
    """T10, AC-04-02, AC-04-04: статус не змінюється."""
    issue = make_issue()
    client.patch(f"/issues/{issue['id']}/status", json={"status": start})
    resp = client.patch(f"/issues/{issue['id']}/status", json={"status": target})
    assert resp.status_code == 409
    assert resp.json()["error"] == "conflict"
    assert client.get(f"/issues/{issue['id']}").json()["status"] == start


@pytest.mark.parametrize("body", [{"status": "DONE"}, {"status": "open"}, {}, {"status": None}])
def test_invalid_status_value_422(client, make_issue, body):
    """AC-04-05."""
    issue = make_issue()
    assert client.patch(f"/issues/{issue['id']}/status", json=body).status_code == 422



def test_edit_rejected_if_closed_between_check_and_write(client, make_issue, monkeypatch):
    """Рев'ю AI-draft: перевірка стану й запис — один умовний UPDATE.
    Імітуємо застарілий стан: сервіс бачить OPEN, а в БД заявка вже CLOSED."""
    issue = make_issue(title="Race")
    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    from app import services
    monkeypatch.setattr(services.IssueService, "get_issue", lambda self, _id: {**issue, "status": "OPEN"})
    assert client.patch(f"/issues/{issue['id']}", json={"title": "Sneaky edit"}).status_code == 409
    monkeypatch.undo()
    assert client.get(f"/issues/{issue['id']}").json()["title"] == "Race"
