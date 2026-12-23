"""Контрольні запити карток M1–M3 (крок 4 ЛР3). Запуск з кореня робочої копії: python control_check.py
Кожна перевірка — окрема тимчасова БД. Виводить фактичну поведінку, без оцінки «правильно/неправильно»."""
import os
import sys
import tempfile
import warnings
from pathlib import Path

sys.path.insert(0, os.getcwd())  # app/ поточної робочої копії
warnings.filterwarnings("ignore", category=DeprecationWarning)

from fastapi.testclient import TestClient  # noqa: E402

from app.main import create_app  # noqa: E402


def fresh():
    return TestClient(create_app(str(Path(tempfile.mkdtemp()) / "control.db")))


c = fresh()
i = c.post("/issues", json={"title": "Reopen check"}).json()["id"]
c.patch(f"/issues/{i}/status", json={"status": "CLOSED"})
r = c.patch(f"/issues/{i}/status", json={"status": "OPEN"})
print(f"M1  CLOSED->OPEN: HTTP {r.status_code}; GET status = {c.get(f'/issues/{i}').json()['status']}")

c = fresh()
i = c.post("/issues", json={"title": "Partial check", "priority": "medium"}).json()["id"]
c.patch(f"/issues/{i}", json={"assignee_id": 1})
r = c.patch(f"/issues/{i}", json={"priority": "high", "assignee_id": 999})
g = c.get(f"/issues/{i}").json()
print(f"M2  PATCH priority=high, assignee_id=999: HTTP {r.status_code}; GET priority = {g['priority']}, assignee_id = {g['assignee_id']}")

for title in ("Save button", "O'Brien"):
    c = fresh()
    try:
        r = c.post("/issues", json={"title": title})
        got = c.get(f"/issues/{r.json()['id']}").json()["title"] if r.status_code == 201 else None
        print(f"M3  POST title={title!r}: HTTP {r.status_code}; GET title = {got!r}")
    except Exception as e:  # помилка запису SQL на M3
        print(f"M3  POST title={title!r}: виняток {type(e).__name__}: {e}")
