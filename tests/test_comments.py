"""Зріз C (коментарі). Сценарії T11, T12; AC-06-01…05."""
import pytest


def test_add_comment_and_list(client, make_issue):
    """T11, AC-06-01, AC-06-05."""
    issue = make_issue()
    assert client.get(f"/issues/{issue['id']}/comments").json() == []
    first = client.post(f"/issues/{issue['id']}/comments", json={"author_id": 1, "text": "Reproduced"})
    second = client.post(f"/issues/{issue['id']}/comments", json={"author_id": 2, "text": "Fixed"})
    assert first.status_code == 201 and second.status_code == 201
    c = first.json()
    assert set(c) == {"id", "issue_id", "author_id", "text", "created_at"}
    assert c["issue_id"] == issue["id"] and c["author_id"] == 1
    listed = client.get(f"/issues/{issue['id']}/comments").json()
    assert [x["text"] for x in listed] == ["Reproduced", "Fixed"]


@pytest.mark.parametrize("text, expected", [("", 422), ("   ", 422), ("t" * 1000, 201), ("t" * 1001, 422)])
def test_comment_text_boundaries(client, make_issue, text, expected):
    """T11, AC-06-02."""
    issue = make_issue()
    resp = client.post(f"/issues/{issue['id']}/comments", json={"author_id": 1, "text": text})
    assert resp.status_code == expected


def test_comment_unknown_author_or_issue(client, make_issue):
    """T12, AC-06-03."""
    issue = make_issue()
    bad_author = client.post(f"/issues/{issue['id']}/comments", json={"author_id": 5, "text": "hi"})
    assert bad_author.status_code == 422
    assert bad_author.json()["details"][0]["field"] == "author_id"
    assert client.post("/issues/999/comments", json={"author_id": 1, "text": "hi"}).status_code == 404
    assert client.get("/issues/999/comments").status_code == 404


def test_comment_on_closed_issue_allowed(client, make_issue):
    """T12, AC-06-04."""
    issue = make_issue()
    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    resp = client.post(f"/issues/{issue['id']}/comments", json={"author_id": 2, "text": "Post-mortem"})
    assert resp.status_code == 201
