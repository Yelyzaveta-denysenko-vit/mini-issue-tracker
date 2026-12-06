# 04 · Developer-Verifiable Screen Contracts

Вхід: Input Pack v1.0, Decision Log, Screen Map. Рівні перевірки: **M** — видно в макеті; **P** — перевіряється проходженням прототипу; **I** — лише в реалізації (сервер, БД, права).

## 1. Матриця прав (role × відношення до issue)

| Дія | TM не-assignee | TM assignee | TL не-assignee | TL assignee | Джерело |
|---|---|---|---|---|---|
| View list / details | так | так | так | так | US-02 |
| Create issue | так | так | так | так | BR-02 |
| Comment | так | так | так | так | US-06 |
| Assign / reassign | ні (disabled) | ні (disabled) | так | так | US-03 п.3; D-04, D-05 |
| Change priority | ні (disabled) | ні (disabled) | так | так | BR-06, AC-04.2 |
| Change status | ні (disabled) | за BR-08.1 | ні (disabled) | за BR-08.1 | BR-08, AC-07.4 |

Assignee — відношення користувача до issue, а не глобальна роль. Team Lead **не** отримує права на status автоматично. Якщо assignee відсутній, status не може змінити ніхто.

## 2. Матриця переходів статусу (поточний → цільовий)

| з \ у | Open | In Progress | Resolved | Closed |
|---|---|---|---|---|
| **Open** | поточний | дозволено | заборонено | заборонено |
| **In Progress** | заборонено | поточний | дозволено | заборонено |
| **Resolved** | заборонено | дозволено | поточний | дозволено |
| **Closed** | заборонено | заборонено | заборонено | поточний |

[S1: BR-08.1]. «Поточний» — не перехід. Status-контрол містить лише дозволені цільові значення; для Closed — disabled для всіх.

## 3. Important predicate

`Important = priority ∈ {High, Critical} AND status ≠ Closed` [BR-09, BR-09.1, AC-08.1–08.4]

| Приклад | Important? | Підстава |
|---|---|---|
| High + Open | так | AC-08.1 |
| Critical + In Progress | так | AC-08.2 |
| High + Resolved | так | BR-09.1 |
| Critical + Closed | ні | AC-08.4 |
| Normal + Open | ні | AC-08.3 |
| Not Set + Open | ні | DERIVED: Not Set ∉ {High, Critical} (не дослівний AC-08.3) |

## 4. Контракти екранів

### S-01 Authentication boundary
- Призначення: межа автентифікації [BR-01, NFR-02, D-02]. Entry: старт застосунку.
- Дані: назва «Mini Issue Tracker»; текст «Authentication entry — mechanism TBD».
- Controls: **C-01-1** Button «Continue» → T-01 → S-02-A (симуляція, D-08).
- Перевірка: M — немає полів пароля; P — T-01; I — справжня автентифікація.

### S-02 Issues List (стани A All, B Important, C Empty)
- Entry: T-01, T-03, T-08, T-16.
- Дані (таблиця): ID; Title (одним рядком, повний — у S-03); Status; Priority («Not Set», якщо не встановлено); Assignee («—», якщо немає) [AC-02.2, AC-05.3].
- Controls:
  - **C-02-1** Tabs «All» / «Important» → T-02 / T-03; активна вкладка виділена [D-01, US-08].
  - **C-02-2** Button «New Issue» → T-04 → M-01 [US-01].
  - **C-02-3** Issue row (весь рядок клікабельний) → T-09 → S-03 [AC-02.3].
- S-02-B показує лише issues за predicate розділу 3; порожній — «No important open issues».
- S-02-C: «No issues yet» + C-02-2 [AC-02.5].
- Перевірка: M — колонки, Not Set, «—», порожні стани; P — T-02/T-03/T-09; I — правильність вибірки Important на реальних даних.

### M-01 Create Issue (modal)
- Entry: C-02-2. Поля користувача: **Title*** (C-M1-1, text), **Description*** (C-M1-2, multiline). Автоматичні поля (ID, status, priority, created_at, author) **не** показуються як input [AC-01.4, AC-01.5].
- Controls: **C-M1-3** «Create» → T-05 / T-06 / T-07; **C-M1-4** «Cancel» → T-08.
- Стани: default; validation — під Title «Title is required» [Gherkin S1], під Description «Description is required» [D-10]; issue не створюється.
- Перевірка: M — лише 2 поля; P — T-05…T-08; I — збереження, унікальний ID, author = поточний користувач.

### S-03 Issue Details
- Entry: T-09. Дані: ID, Title (повний), Description, Status, Priority (Not Set), Assignee («Unassigned»), Author, Created at [AC-02.4, AC-05.2, US-03 п.4].
- Controls:
  - **C-03-1** «← Back to list» → T-16 (повернення на вкладку походження, D-07).
  - **C-03-2** Assignee select (Agent A, Agent B, Team Lead — члени команди) + **C-03-3** Apply → T-10. Enabled: поточний користувач = Team Lead; інакше disabled із підказкою «Only Team Lead can assign» [US-03 п.1–3, D-04, D-05, D-06].
  - **C-03-4** Priority select (Low, Normal, High, Critical; «Not Set» лише як поточне значення, не як вибір) + **C-03-5** Apply → T-11. Enabled: Team Lead; інакше disabled «Only Team Lead can set priority» [AC-04.1, AC-04.2, D-03].
  - **C-03-6** Status select (лише дозволені наступні статуси з розділу 2) + **C-03-7** Apply → T-12. Enabled: поточний користувач = assignee **і** є дозволений перехід; інакше disabled «Only the assignee can change status» або «Closed issue has no further transitions» [BR-08, BR-08.1, AC-07.4, AC-07.5].
  - **C-03-8** Comment textarea + **C-03-9** «Add comment» → T-13 / T-14 / T-15 [US-06]. Доступно всім, також для Closed [D-09].
  - **C-03-10** Список коментарів: author, created at, text, у порядку додавання; порожній — «No comments yet» [AC-06.2–06.4].
- Стани: порожній коментар — «Comment cannot be empty»; помилка збереження — «Comment was not saved. Try again.», текст лишається в полі, нового коментаря немає [AC-06.5, D-10].
- Перевірка: M — 4 контексти користувача (розділ 1) як компактні приклади станів контролів, 4 статуси; P — T-10…T-16; I — серверна перевірка прав, збереження status/priority/коментаря.

### REF-01 Review notes (поза продуктовими frames)
Матриці розділів 1–3, приклади помилок, легенда симуляцій (D-08). Не є частиною клікабельного інтерфейсу.

## 5. Бізнес-рішення, потрібні від людини
Погодження D-01…D-10 (02_Decision_Log.md), особливо D-04 (перепризначення) і D-09 (дії над Closed).
