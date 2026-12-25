# Зрізи Mini Issue Tracker

Розділи вказано посиланнями — контракт має одне джерело в `docs/`.
Маршрути розміщено в `app/main.py`.

## A. Створення й читання
- Код (app/): schemas.py, services.py, main.py, database.py
- Тести (tests/): conftest.py, test_issues.py
- Читати: docs/requirements.md — розділи 4.1, 4.4, 7, 8; docs/api-contract.md — маршрути 3, 5, розділ 2
- Критерії: docs/requirements.md — US-01 (AC-01-01…04), US-02 (AC-02-04, AC-02-05), US-07 (AC-07-01, AC-07-02)
- Сценарії: T01, T02, T03, T13

## B. Зміни й стани
- Код (app/): schemas.py, services.py, main.py
- Тести (tests/): test_issues.py
- Читати: docs/requirements.md — розділи 5, 6, 7; docs/api-contract.md — маршрути 6, 7
- Критерії: docs/requirements.md — US-03 (AC-03-01…05), US-04 (AC-04-01…05), US-05 (AC-05-01…03)
- Сценарії: T07, T08, T09, T10, T14

## C. Коментарі
- Код (app/): schemas.py, services.py, main.py, database.py
- Тести (tests/): test_comments.py
- Читати: docs/requirements.md — розділи 4.2, 5.2, 8; docs/api-contract.md — маршрути 8, 9
- Критерії: docs/requirements.md — US-06 (AC-06-01…05)
- Сценарії: T11, T12

## D. Фільтри
- Код (app/): services.py, main.py
- Тести (tests/): test_issues.py
- Читати: docs/requirements.md — розділ 2 (FR-02); docs/api-contract.md — маршрут 4
- Критерії: docs/requirements.md — US-02 (AC-02-01…03)
- Сценарії: T04, T05, T06

## E. Рекомендація FR-08
- Код (app/): triage.py, main.py; дані: data/category_cards.json
- Тести (tests/): test_triage.py
- Читати: docs/requirements.md – US-08; docs/api-contract.md – розділ 4
- Критерії: AC-08-01…05
- Заборонено: змінювати заявку з triage, читати файли поза картками, виконувати код із відповіді провайдера
