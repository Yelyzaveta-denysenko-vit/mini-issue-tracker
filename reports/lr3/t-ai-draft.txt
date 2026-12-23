# T_AI — первинна відповідь AI (Claude Opus 5.5), збережена ДО будь-яких правок.
# Запит: «Напиши тести pytest для критеріїв, які T0 перевіряє частково або не перевіряє:
#   точне збереження назви з апострофом, порядок помилок 422 → 404 → 409 (ПРИП-05),
#   межі й нормалізація title/description у PATCH, 404 для операції статусу,
#   атомарність PATCH для кількох полів. Використай фікстури client і make_issue з conftest.py.
#   Для кожного випадку вкажи AC і очікувані дані після повторного GET. Змінювати можна лише новий файл тестів.»
# Передано: docs/requirements.md (розділи 4, 6, 7, 10), docs/api-contract.md (розділ 2), tests/conftest.py.
import pytest


@pytest.mark.parametrize("title", ["O'Brien", "Don't panic", "It''s fine", "'; DROP TABLE issues; --"])
def test_title_with_apostrophe_roundtrip(client, title):
    """AC-01-01, перевірка безпеки 'Апостроф у назві'."""
    created = client.post("/issues", json={"title": title})
    assert created.status_code == 201
    got = client.get(f"/issues/{created.json()['id']}").json()
    assert got["title"] == title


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


def test_issue_ids_increase(client, make_issue):
    a, b = make_issue(), make_issue()
    assert b["id"] == a["id"] + 1
