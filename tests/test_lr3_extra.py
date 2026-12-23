"""T1-доповнення ЛР3 (зафіксовано до прогонів на M1–M3).
Джерело кожного тесту — reports/lr3/oracle_review.md: [AI] — з T_AI (reports/lr3/t-ai-draft.txt) без змістовних правок;
[AI→змінено] — виправлено після звірки оракула; [агент] — дописано агентом під час рев'ю за карткою ЛР3; [студентка] — власний сценарій."""
import pytest


@pytest.mark.parametrize("title", ["Save button", "O'Brien", "Don't panic", "It''s fine", "'; DROP TABLE issues; --"])
def test_title_with_apostrophe_roundtrip(client, title):
    """AC-01-01, перевірка безпеки 'Апостроф у назві'."""
    created = client.post("/issues", json={"title": title})
    assert created.status_code == 201
    got = client.get(f"/issues/{created.json()['id']}").json()
    assert got["title"] == title
    assert len(client.get("/issues").json()) == 1  # [AI→змінено] таблиця ціла, запис рівно один


def test_comment_with_apostrophe_roundtrip(client, make_issue):
    issue = make_issue()
    client.post(f"/issues/{issue['id']}/comments", json={"author_id": 1, "text": "It's O'Brien's bug"})
    assert client.get(f"/issues/{issue['id']}/comments").json()[0]["text"] == "It's O'Brien's bug"


def test_error_order_422_before_404(client):
    """ПРИП-05: некоректне тіло для неіснуючої заявки → 422, а не 404."""
    resp = client.post("/issues/999/comments", json={"author_id": 9, "text": ""})
    assert resp.status_code == 422


def test_error_order_422_before_409(client, make_issue):
    """ПРИП-05: некоректне тіло для CLOSED → 422, а не 409."""
    issue = make_issue()
    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    assert client.patch(f"/issues/{issue['id']}", json={"priority": "urgent"}).status_code == 422


def test_status_change_missing_issue_404(client):
    assert client.patch("/issues/999/status", json={"status": "CLOSED"}).status_code == 404


@pytest.mark.parametrize("title, expected", [("  New name  ", 200), ("ab", 422), ("x" * 121, 422)])
def test_patch_title_trim_and_limits(client, make_issue, title, expected):
    """AC-03-01 + межі назви з розділу 4.1 для PATCH."""
    issue = make_issue()
    resp = client.patch(f"/issues/{issue['id']}", json={"title": title})
    assert resp.status_code == expected
    if expected == 200:
        assert resp.json()["title"] == "New name"


def test_patch_description_limit(client, make_issue):
    issue = make_issue()
    assert client.patch(f"/issues/{issue['id']}", json={"description": "d" * 2001}).status_code == 422


def test_patch_atomic_multiple_fields(client, make_issue):
    """AC-03-02: три коректні поля + одне некоректне → нічого не змінено."""
    issue = make_issue(title="Before", priority="low", description="old")
    resp = client.patch(f"/issues/{issue['id']}",
                        json={"title": "After", "description": "new", "assignee_id": 1, "priority": "HIGH"})
    assert resp.status_code == 422
    after = client.get(f"/issues/{issue['id']}").json()
    assert after == issue


def test_closed_issue_unassign_409(client, make_issue):
    """AC-03-05: зняти виконавця з CLOSED не можна."""
    issue = make_issue()
    client.patch(f"/issues/{issue['id']}", json={"assignee_id": 1})
    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    assert client.patch(f"/issues/{issue['id']}", json={"assignee_id": None}).status_code == 409
    assert client.get(f"/issues/{issue['id']}").json()["assignee_id"] == 1


def test_patch_priority_kept_when_assignee_unknown(client, make_issue):
    """[агент] AC-03-02 + AC-05-03, картка M2: medium + відомий виконавець; PATCH priority=high і assignee_id=999
    → 422, повторний GET показує обидва поля без змін. T0 перевіряв атомарність лише для title."""
    issue = make_issue(priority="medium")
    client.patch(f"/issues/{issue['id']}", json={"assignee_id": 1})
    before = client.get(f"/issues/{issue['id']}").json()
    assert (before["priority"], before["assignee_id"]) == ("medium", 1)
    resp = client.patch(f"/issues/{issue['id']}", json={"priority": "high", "assignee_id": 999})
    assert resp.status_code == 422
    after = client.get(f"/issues/{issue['id']}").json()
    assert (after["priority"], after["assignee_id"]) == ("medium", 1)
    assert after == before


# [студентка] місце для власного сценарію (вимога ЛР3: кожен учасник додає щонайменше один).
