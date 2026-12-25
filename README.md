# Mini Issue Tracker

Навчальний проєкт з дисципліни «Штучний інтелект у програмній інженерії» (ХНУРЕ, ПЗПІ-23-8, Денисенко Єлизавета).
Локальний REST-сервіс обліку заявок: Python 3.11, FastAPI, SQLite, pytest. Без автентифікації — лише для навчання, на синтетичних даних.

## Запуск
```bash
python3.11 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
python -m pip install -r requirements-lock.txt
python -m uvicorn app.main:create_app --factory --host 127.0.0.1 --reload
```
API: http://127.0.0.1:8000, документація: http://127.0.0.1:8000/docs.
Файл БД — `data/tracker.db` (змінюється змінною `TRACKER_DB`), у git не потрапляє.

## Перевірки
```bash
python -m pytest -q
python -m ruff check app tests --select E4,E7,E9,F,I
```
Тести використовують тимчасову БД у `tmp_path` і не торкаються `data/`.

## Приклад
```bash
curl -s -X POST localhost:8000/issues -H 'Content-Type: application/json' -d '{"title":"Login fails","priority":"high"}'
curl -s -X PATCH localhost:8000/issues/1 -H 'Content-Type: application/json' -d '{"assignee_id":2}'
curl -s -X PATCH localhost:8000/issues/1/status -H 'Content-Type: application/json' -d '{"status":"CLOSED"}'
curl -s "localhost:8000/issues?status=CLOSED&priority=high"
```

## Skill для AI-агентів
`.agents/skills/tracker-slice/` — Skill для реалізації одного зрізу (Codex, Copilot, Cursor, Gemini CLI тощо). Для Claude Code — символьне посилання `.claude/skills/tracker-slice`.

## Лабораторні
| Робота | Тег | Звіт |
|---|---|---|
| Практична. Макет і прототип | – | [practice/00_README.md](practice/00_README.md) |
| ЛР1. Вимоги та проєктування | `lab01-spec` | [docs/lab-01.md](docs/lab-01.md) |
| ЛР2. Реалізація | `lab02-skill-v0`, `lab02-ai-draft`, `lab02-implemented` | [docs/lab-02.md](docs/lab-02.md) |
| ЛР4. AI-компонент | `lab04-triage` | [docs/lab-04.md](docs/lab-04.md) |
| ЛР3. Тестування | `lab03-verified` | [docs/lab-03.md](docs/lab-03.md) |

## Порада щодо заявки (ЛР4)
`POST /issues/{id}/triage` повертає категорію, пріоритет і підсумок. Заявку не змінює. Типово працює без моделі, за правилами (`provider=disabled`).
```bash
python -m pytest -q                      # T1 разом із тестами ЛР4
python scripts/evaluate_triage.py        # 20 заявок, Hit@2, A1-A4, базовий режим і агент з MockLLM
```
Режим алгоритму задається параметром сервісу: `TriageService(provider, algorithm="base")` або `algorithm="agent"`; `provider=None` вимикає провайдера.
Демонстрація агента: останні чотири рядки виводу `evaluate_triage.py` або `python -m pytest -q -k agent`.

**Правила.** Категорія: картка з найбільшою кількістю збігів ключових основ (`data/category_cards.json`), за рівності порядок account, backend, frontend, other; без збігів – other. Пріоритет: high – підтверджена втрата даних чи порушення доступу або функція недоступна всім без обхідного шляху; low – усе працює або це побажання; решта – medium.

Документація: [вимоги](docs/requirements.md) · [архітектура](docs/architecture.md) · [API](docs/api-contract.md) · [простежуваність](docs/traceability.csv) · [AI-журнал](docs/ai-log.md)
