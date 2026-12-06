"""Зріз D (фільтри). Сценарії T04–T06; AC-02-01…03.
Перевірки предикатів однакові за логікою для status і priority (мікроексперимент ЛР2)."""
import copy

import pytest

from app.services import matches_priority, matches_status

ISSUE = {"id": 1, "title": "x", "description": "", "status": "IN_PROGRESS", "priority": "high",
         "assignee_id": None, "created_at": "2026-12-06T00:00:00.000000Z"}


@pytest.mark.parametrize("pred, field, other", [(matches_status, "status", "OPEN"),
                                                (matches_priority, "priority", "low")])
def test_predicate_contract(pred, field, other):
    original = copy.deepcopy(ISSUE)
    assert pred(ISSUE, None) is True                    # None — не фільтрувати
    assert pred(ISSUE, ISSUE[field]) is True             # точний збіг
    assert pred(ISSUE, other) is False                   # інше значення
    assert pred(ISSUE, ISSUE[field].swapcase()) is False  # регістр важливий
    assert ISSUE == original                             # вхід не змінено


@pytest.fixture
def four(make_issue, client):
    a = make_issue(title="A open high", priority="high")
    b = make_issue(title="B open low", priority="low")
    c = make_issue(title="C closed high", priority="high")
    d = make_issue(title="D progress low", priority="low")
    client.patch(f"/issues/{c['id']}/status", json={"status": "CLOSED"})
    client.patch(f"/issues/{d['id']}/status", json={"status": "IN_PROGRESS"})
    return a, b, c, d


def titles(resp):
    assert resp.status_code == 200
    return [i["title"] for i in resp.json()]


def test_filter_status_only(client, four):
    """T04."""
    assert titles(client.get("/issues", params={"status": "OPEN"})) == ["A open high", "B open low"]


def test_filter_priority_only(client, four):
    """T05."""
    assert titles(client.get("/issues", params={"priority": "high"})) == ["A open high", "C closed high"]


def test_filter_status_and_priority_is_and(client, four):
    """T06, AC-02-01: перетин, а не об'єднання."""
    assert titles(client.get("/issues", params={"status": "OPEN", "priority": "high"})) == ["A open high"]


def test_filter_no_match_returns_empty(client, four):
    """T04, AC-02-02."""
    assert titles(client.get("/issues", params={"status": "IN_PROGRESS", "priority": "high"})) == []


@pytest.mark.parametrize("params", [{"status": "open"}, {"priority": "urgent"}, {"status": "DONE"}])
def test_filter_invalid_value_422(client, params):
    """T05, AC-02-03."""
    assert client.get("/issues", params=params).status_code == 422
