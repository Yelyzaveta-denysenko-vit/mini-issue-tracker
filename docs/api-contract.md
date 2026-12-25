# API-контракт Mini Issue Tracker

Правила даних, переходів і часткового оновлення — **лише** в [requirements.md](requirements.md) (розділи 4–7). Тут — маршрути, поля та коди; при розбіжності чинний `requirements.md`.

Базова адреса локально: `http://127.0.0.1:8000`. Формат — JSON, UTF-8. Документація API: `/docs` (Swagger UI).

## 1. Маршрути

| # | Метод і шлях | Призначення | Вхід | Успіх | Помилки |
|---|---|---|---|---|---|
| 1 | `GET /health` | Перевірка запуску | — | 200 `{"status":"ok"}` | — |
| 2 | `GET /users` | Два тестові користувачі | — | 200 `[User]` | — |
| 3 | `POST /issues` | Створити заявку (FR-01) | body: `title` (обов.), `description`, `priority` | 201 `Issue` | 422 |
| 4 | `GET /issues` | Список із фільтрами (FR-02) | query: `status`, `priority` (необов., разом — AND) | 200 `[Issue]` (може бути `[]`) | 422 — некоректне значення фільтра |
| 5 | `GET /issues/{id}` | Одна заявка | path: `id` | 200 `Issue` | 404; 422 — `id` не ціле |
| 6 | `PATCH /issues/{id}` | Часткове оновлення (FR-03, FR-05) | body: будь-яка непорожня підмножина `title`, `description`, `priority`, `assignee_id` | 200 `Issue` | 422, 404, 409 (CLOSED) |
| 7 | `PATCH /issues/{id}/status` | Зміна статусу (FR-04) | body: `status` (обов.) | 200 `Issue` | 422, 404, 409 (заборонений перехід) |
| 8 | `POST /issues/{id}/comments` | Додати коментар (FR-06) | body: `author_id`, `text` (обидва обов.) | 201 `Comment` | 422, 404 |
| 9 | `GET /issues/{id}/comments` | Коментарі заявки | path: `id` | 200 `[Comment]` (може бути `[]`) | 404 |

Поля, межі та null — `requirements.md`, розділ 4. Поведінка PATCH — розділ 6. Матриця статусів — розділ 5. Порядок списків — розділ 8. Порядок перевірок при кількох помилках: 422 → 404 → 409.

## 2. Об'єкти

**Issue**
```json
{"id": 1, "title": "Login fails", "description": "", "status": "OPEN",
 "priority": "medium", "assignee_id": null, "created_at": "2026-12-06T10:15:00.000000Z"}
```

**Comment**
```json
{"id": 1, "issue_id": 1, "author_id": 1, "text": "Reproduced", "created_at": "2026-12-06T10:20:00.000000Z"}
```

**User** — `{"id": 1, "name": "Agent A"}`

**Error** — один формат для 404 / 409 / 422:
```json
{"error": "validation_error | not_found | conflict",
 "message": "людиночитний опис",
 "details": [{"field": "title", "message": "length must be 3..120 after trimming"}]}
```
`details` обов'язковий для 422 (NFR-02), для 404/409 — порожній масив.

## 3. Приклади

### 3.1 Створення — успіх
```http
POST /issues
{"title": "  Login fails  ", "priority": "high"}
```
```http
201 Created
{"id": 1, "title": "Login fails", "description": "", "status": "OPEN",
 "priority": "high", "assignee_id": null, "created_at": "2026-12-06T10:15:00.000000Z"}
```

### 3.2 Створення — помилка
```http
POST /issues
{"title": "ab", "status": "CLOSED"}
```
```http
422 Unprocessable Entity
{"error": "validation_error", "message": "invalid request body",
 "details": [{"field": "title", "message": "length must be 3..120 after trimming"},
             {"field": "status", "message": "field is not allowed"}]}
```

### 3.3 Фільтрація
`GET /issues?status=OPEN&priority=high` → `200 [ ...лише OPEN і high... ]`; без збігів → `200 []`.

### 3.4 Часткове оновлення з помилкою (атомарність)
```http
PATCH /issues/1
{"title": "New title", "priority": "urgent"}
```
```http
422 Unprocessable Entity
{"error": "validation_error", "message": "invalid request body",
 "details": [{"field": "priority", "message": "must be one of: low, medium, high"}]}
```
`GET /issues/1` після цього повертає попередні `title` і `priority`.

### 3.5 Зняття виконавця
`PATCH /issues/1` з `{"assignee_id": null}` → `200`, `"assignee_id": null`.

### 3.6 Зміна статусу — успіх і помилка
```http
PATCH /issues/1/status
{"status": "CLOSED"}
```
→ `200`, `"status": "CLOSED"`.
```http
PATCH /issues/1/status
{"status": "OPEN"}
```
```http
409 Conflict
{"error": "conflict", "message": "transition CLOSED -> OPEN is not allowed", "details": []}
```

### 3.7 Коментар — успіх і помилка
```http
POST /issues/1/comments
{"author_id": 2, "text": "Fixed in build 42"}
```
→ `201` з об'єктом Comment.
```http
POST /issues/1/comments
{"author_id": 7, "text": ""}
```
```http
422 Unprocessable Entity
{"error": "validation_error", "message": "invalid request body",
 "details": [{"field": "author_id", "message": "unknown user"},
             {"field": "text", "message": "must not be empty"}]}
```
`POST /issues/999/comments` з коректним тілом → `404 not_found`.

## 4. Порада щодо заявки (FR-08, ЛР4)
`POST /issues/{id}/triage`, тіло не потрібне. `404`, якщо заявки немає; інакше `200`.
```json
{"issue_id": 1, "suggestion": {"category": "frontend", "priority": "low", "summary": "Колір рамки відрізняється від макета."},
 "source": "mock", "fallback_used": false, "error_code": null, "needs_review": true,
 "retrieved_card_ids": ["C-FRONTEND"], "latency_ms": 0.05}
```
`category`: frontend, backend, account, other. `source`: llm, mock, rule_based. `error_code`: null, timeout, invalid_output, unavailable, disabled. Пріоритет заявки користувач змінює окремим `PATCH /issues/{id}`.
