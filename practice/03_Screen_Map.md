# 03 · Screen Map і переходи

Вхід: 01_Input_Pack_v1.0, 02_Decision_Log (D-01…D-10). Одна user story ≠ один екран: керування assignee / priority / status / comments зібране в деталях заявки.

## 1. Поверхні та стани

| ID | Назва | Тип | Призначення | Actors | Вхід | Видимі дані | Дії | Умови ролі / стану | Порожній / помилка | Вихід | Джерело |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S-01 | Authentication boundary | screen (placeholder) | позначити межу автентифікації | усі | старт | назва застосунку, «Authentication entry — mechanism TBD» | Continue (симуляція) | — | — | S-02-A | BR-01, NFR-02, D-02 |
| S-02-A | Issues List — All | state екрана S-02 | усі issues | TM, TL | S-01; Back з S-03 | ID, Title, Status, Priority, Assignee | вкладка Important, New Issue, відкрити рядок | — | → S-02-C, якщо issues немає | S-02-B, M-01, S-03 | US-02, US-05, D-01 |
| S-02-B | Issues List — Important | state екрана S-02 | issues з priority ∈ {High, Critical} і status ≠ Closed | TM, TL | вкладка; Back з S-03 | ті самі колонки | вкладка All, New Issue, відкрити рядок | — | порожній стан «No important open issues» | S-02-A, M-01, S-03 | US-08, BR-09/09.1 |
| S-02-C | Issues List — Empty | state екрана S-02 | issues немає | TM, TL | — | «No issues yet» | New Issue | — | це і є порожній стан | M-01 | AC-02.5 |
| M-01 | Create Issue | modal над S-02 | створити issue | TM, TL | New Issue | поля Title*, Description* | Create, Cancel | — | валідаційні стани: «Title is required», «Description is required» | S-02-A (успіх), S-02 (Cancel) | US-01, BR-02, D-10 |
| S-03 | Issue Details | screen | деталі й керування | TM, TL | рядок списку (T-09) | ID, Title, Description, Status, Priority, Assignee, Author, Created at; коментарі | Back; Assignee+Apply; Priority+Apply; Status+Apply; Comment+Add | див. 04: матриця прав | коментарів немає — «No comments yet»; помилка збереження коментаря | S-02-A / S-02-B (D-07) | US-02…07, D-04…D-06, D-09 |
| REF-01 | Review notes | annotation (поза продуктом) | матриці прав і переходів, приклади помилок | розробник | — | — | — | — | — | — | — |

**Figma frames для демонстрації:** S-01, S-02-A, S-02-B, S-02-C, M-01 (default + validation), S-03 у 4 контекстах користувача (компактні приклади control states) + REF-01. Продуктових поверхонь — 4 (S-01, S-02, M-01, S-03).

## 2. Переходи

| T-ID | Звідки | Actor | Тригер | Передумови | Куди | Видимий результат | Джерело |
|---|---|---|---|---|---|---|---|
| T-01 | S-01 | будь-хто | Continue | — | S-02-A | список усіх issues | D-02 |
| T-02 | S-02-A | TM/TL | вкладка Important | — | S-02-B | лише High/Critical, не Closed | US-08 |
| T-03 | S-02-B | TM/TL | вкладка All | — | S-02-A | усі issues | US-02 |
| T-04 | S-02-* | TM/TL | New Issue | — | M-01 | порожні поля | US-01 |
| T-05 | M-01 | TM/TL | Create | Title і Description заповнені | S-02-A | новий рядок: Status Open, Priority Not Set, Assignee — | AC-01.4/01.5 |
| T-06 | M-01 | TM/TL | Create | Title порожній | M-01 | «Title is required», issue не створено | AC-01.2, Gherkin |
| T-07 | M-01 | TM/TL | Create | Description порожній | M-01 | «Description is required» | AC-01.3, D-10 |
| T-08 | M-01 | TM/TL | Cancel | — | S-02 (попередній стан) | issue не створено | D-01 |
| T-09 | S-02-A/B | TM/TL | клік по рядку | — | S-03 | деталі обраного issue | AC-02.3 |
| T-10 | S-03 | TL | Assignee → Apply | — | S-03 | новий assignee у деталях | US-03, D-04, D-06 |
| T-11 | S-03 | TL | Priority → Apply | — | S-03 | новий priority | US-04, D-06 |
| T-12 | S-03 | assignee | Status → Apply | дозволений перехід BR-08.1 | S-03 | новий status | US-07, BR-08.1 |
| T-13 | S-03 | будь-хто | Add comment | текст не порожній | S-03 | коментар з автором і часом унизу списку | AC-06.2–06.4 |
| T-14 | S-03 | будь-хто | Add comment | текст порожній | S-03 | «Comment cannot be empty», коментар не створено | AC-06.1 |
| T-15 | S-03 | будь-хто | Add comment | помилка збереження (симуляція) | S-03 | «Comment was not saved. Try again.», введений текст лишається | AC-06.5 |
| T-16 | S-03 | будь-хто | Back | прийшов з All / Important | S-02-A / S-02-B | та сама вкладка | D-07 |

Недопустима дія (наприклад, TM не-assignee натискає disabled Status) **не створює переходу**.

## 3. Сценарії (user flows)

1. Створення й перегляд: S-01 → T-01 → S-02-A → T-04 → M-01 → T-06 (порожній Title) → T-05 → S-02-A → T-09 → S-03.
2. Team Lead: S-03 (TL) → T-10 призначає Agent B → T-11 priority High → S-02-B містить issue.
3. Статуси assignee: S-03 (assignee) Open → In Progress → Resolved → Closed (T-12 ×3); у Closed Status-контрол disabled.
4. Повернення в роботу: Resolved → In Progress (T-12).
5. Коментар: T-14 (порожній) → T-13 (успіх) → T-15 (помилка збереження).
6. Important: issue High+Resolved видно в S-02-B; Critical+Closed — ні; Not Set — ні.
7. Заборонена дія: TM не-assignee і TL не-assignee бачать Status disabled; TM бачить Assignee/Priority disabled.
8. Порожній список: S-02-C → T-04.

## 4. Чого НЕ додавати
- окремі сторінки Assignment / Priority / Status / Comments;
- пошук, фільтри крім All/Important, сортування, bulk-дії, вибір рядків чекбоксами;
- форму пароля / SSO, історію змін, видалення issues, вкладення (US-09 Deferred), AI-рекомендації (SR-10/11 Future).
