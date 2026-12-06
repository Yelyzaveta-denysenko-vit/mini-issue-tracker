# 01 · UX/UI Design Input Pack — Mini Issue Tracker

Версія: v1.0 (статус: **PROPOSED**, стає APPROVED після контролю B — див. 07_Plan_Review.md).
Джерело **S1** — `SD_Spec.docx` (специфікація викладача, отримана з курсу dl.nure.ua 06.12.2026, файл без змін).
Типи тверджень: **SOURCE** — дослівно зі S1; **DERIVED** — виведено з кількох місць S1 (з обґрунтуванням); **PROPOSED** — UX-рішення, що потребує погодження (D-ID у 02_Decision_Log.md); **UNRESOLVED** — відкрите питання.

Прочитано розділи S1: Customer Request; Discovery (Problem Statement, Stakeholders, Constraints KC-01…07, Assumptions A-01…09, Open Questions); Product Vision + Scope; Stakeholder Requirements SR-01…11; Business Rules BR-01…12; Prioritization + Candidate MVP; User Stories US-01…09 з AC; NFR-приклади; Feasibility; **MVP / Release Scope**.

---

## 1. Product purpose, actors, межі

- Внутрішня вебсистема невеликої команди для реєстрації, відстеження й координації вирішення проблем продукту. **SOURCE** [S1: Product Vision]
- Actors: **Team Member** (2 користувачі), **Team Lead** (1 користувач); лише автентифіковані члени команди. **SOURCE** [S1: BR-01; Open Questions]
- Перший реліз — web application для внутрішньої команди без зовнішніх інтеграцій. **SOURCE** [S1: KC-01, KC-03, KC-04, KC-05]

## 2. Обсяг

| Категорія | Склад | Тип / джерело |
|---|---|---|
| **Included (Release MVP)** | US-01 … US-08 | SOURCE [S1: MVP / Release Scope] |
| Deferred | US-09 Attach files | SOURCE [S1: Release Scope; Feasibility R-03] |
| Future | SR-10 Automatic categorization, SR-11 Automatic priority recommendation | SOURCE [S1: Release Scope] — це SR, а не US; US-10/US-11 не існують |
| Out of scope | Customer portal, billing, source-code hosting, CI/CD, time tracking, full project management, mobile app; видалення issues; історія змін | SOURCE [S1: Out of Scope; BR-10; BR-11] |

Примітка: Candidate MVP (SR-01…SR-09) звужено фінальним Release Scope до US-01…US-08. Пізніший розділ не скасовує бізнес-правил BR-01…BR-12. **DERIVED**

## 3. Included user stories і всі AC (8 US, 33 AC)

### US-01 Create Issue — actor: Team Member (будь-який автентифікований член команди, BR-02)
Мета: зареєструвати проблему для відстеження.
| AC | Зміст (без втрати змісту S1) |
|---|---|
| AC-01.1 | Користувач може ввести Title і Description |
| AC-01.2 | Title обов'язковий |
| AC-01.3 | Description обов'язковий |
| AC-01.4 | Після створення заявка отримує ID, status = Open, created_at, author |
| AC-01.5 | Після створення priority не встановлено |
Gherkin-приклади S1 (не окремі AC): успішне створення «Login fails»; порожній Title → заявку не створено, повідомлення **«Title is required»**. **SOURCE**

### US-02 View Issues — actor: Team Member
Мета: бачити зареєстровані проблеми та їхні деталі.
| AC | Зміст |
|---|---|
| AC-02.1 | Авторизований член команди переглядає список issues |
| AC-02.2 | У списку для кожного issue щонайменше: ID, Title, Status, Priority, Assignee (якщо призначений) |
| AC-02.3 | Можна вибрати issue зі списку й відкрити сторінку деталей |
| AC-02.4 | На сторінці issue: ID, Title, Description, Status, Priority, Assignee (якщо є), Author, Created at |
| AC-02.5 | Якщо issues немає — порожній список або повідомлення про відсутність |

### US-03 Assign Issue — actor: Team Lead
Мета: зрозуміло, хто відповідає за виконання. Критерії в S1 **ненумеровані**; посилання — «US-03, AC, пункт N».
| Посилання | Зміст |
|---|---|
| US-03 п.1 | Можна вибрати одного assignee |
| US-03 п.2 | Assignee повинен бути членом команди |
| US-03 п.3 | Призначати заявку може лише Team Lead |
| US-03 п.4 | Поточний assignee відображається у заявці |

### US-04 Set Issue Priority — actor: Team Lead
| AC | Зміст |
|---|---|
| AC-04.1 | Допустимі значення встановленого priority: Low, Normal, High, Critical |
| AC-04.2 | Встановлювати й змінювати priority може лише Team Lead |

### US-05 Track Issue Progress — actor: Team Member
| AC | Зміст |
|---|---|
| AC-05.1 | Поточний status відображається для кожного issue |
| AC-05.2 | Status відображається на сторінці issue |
| AC-05.3 | Status відображається у списку issues |

### US-06 Add Comment — actor: Team Member
| AC | Зміст |
|---|---|
| AC-06.1 | Текст коментаря не може бути порожнім |
| AC-06.2 | Доданий коментар зберігається й показується для issue |
| AC-06.3 | Автор коментаря зберігається й відображається |
| AC-06.4 | Дата/час створення зберігається й відображається |
| AC-06.5 | Невдале збереження не створює коментар і показує помилку |

### US-07 Update Issue Status — actor: член команди, відповідальний за заявку (assignee)
| AC | Зміст |
|---|---|
| AC-07.1 | Нова заявка створюється зі статусом Open |
| AC-07.2 | Допустимі статуси: Open, In Progress, Resolved, Closed |
| AC-07.3 | Після зміни статусу нове значення зберігається й відображається при наступному перегляді |
| AC-07.4 | Користувач, який не є виконавцем заявки, не може змінити її статус |
| AC-07.5 | Не можна встановити статус поза визначеним переліком |

### US-08 View Important Open Issues — actor: Team Member
| AC | Зміст |
|---|---|
| AC-08.1 | priority = High і status ≠ Closed → у списку Important Issues |
| AC-08.2 | priority = Critical і status ≠ Closed → у списку Important Issues |
| AC-08.3 | priority = Low або Normal → не відображаються в Important Issues |
| AC-08.4 | status = Closed → не відображаються незалежно від priority |

Залежність: US-08 → US-04, US-07. **SOURCE** [S1: Dependencies]

## 4. UI-релевантні бізнес-правила

| ID | Правило | Тип |
|---|---|---|
| BR-01 | Лише автентифіковані члени команди; 3 користувачі: 2 Team Member, 1 Team Lead | SOURCE |
| BR-02 | Створювати issue може будь-який автентифікований член команди | SOURCE |
| BR-03 | Початковий status = Open | SOURCE |
| BR-04 | Початковий priority = Not Set | SOURCE |
| BR-05 | Встановлений priority ∈ {Low, Normal, High, Critical}; до встановлення допускається «не встановлено» | SOURCE |
| BR-06 | Встановлювати й змінювати priority може лише Team Lead | SOURCE |
| BR-07 | Status ∈ {Open, In Progress, Resolved, Closed} | SOURCE |
| BR-08 | Змінювати status може член команди, відповідальний за виконання issue (assignee) | SOURCE |
| BR-08.1 | Переходи лише: Open→In Progress, In Progress→Resolved, Resolved→Closed, Resolved→In Progress. Інші заборонені; **Closed не має вихідних переходів** | SOURCE |
| BR-09 | Important: priority = High або Critical | SOURCE |
| BR-09.1 | Resolved — вирішена, але не закрита; лишається активною й може бути серед Important | SOURCE |
| BR-10 | Issues не видаляються | SOURCE |
| BR-11 | Окремої історії змін немає | SOURCE |
| BR-12 | AI лише рекомендує (поза MVP) | SOURCE |
| — | Important = priority ∈ {High, Critical} **AND** status ≠ Closed; Not Set не входить | DERIVED [BR-09, BR-09.1, AC-08.1–08.4] |
| — | Право призначення має лише Team Lead | SOURCE [US-03 п.3; Open Questions] — **не** BR-06 (той стосується priority) |
| — | Право змінювати status: BR-08 надає право assignee, AC-07.4 забороняє не-assignee; Team Lead без призначення **не** змінює status | DERIVED [BR-08 + AC-07.4] |

## 5. NFR

| ID | Вимога | Перевіряється макетом? |
|---|---|---|
| NFR-01 | Response time < 1 s | ні — лише реалізацією |
| NFR-02 | Authentication required | частково: S-01 лише як межа автентифікації; механізм не проєктується |
| NFR-03 | HTTPS only | ні |
| NFR-04 | Backup усіх даних | ні; окремих екранів не потребує |

## 6. Відкриті питання (Q-ID)

| Q-ID | Питання | Чому важливо | Пропозиція |
|---|---|---|---|
| Q-01 | Чи може Team Lead перепризначати заявку, якщо assignee вже є? | S1 каже «призначати може лише Team Lead», про перепризначення прямо не сказано | D-04 |
| Q-02 | Як показувати дії, недоступні поточній ролі: приховувати чи disabled? | UX-рішення, S1 не визначає | D-05 |
| Q-03 | Як підтверджується зміна assignee/priority/status (миттєво чи кнопкою)? | S1 не визначає | D-06 |
| Q-04 | Чи можна скинути priority назад у Not Set? | BR-05 допускає «не встановлено» лише до встановлення | D-03: reset не додавати |
| Q-05 | Чи може Team Lead змінювати priority закритої заявки, коментувати закриту? | Closed забороняє лише переходи статусу; інших заборон S1 не містить | Не блокувати (не вигадувати заборону) |
| Q-06 | Тексти помилок, крім «Title is required» | S1 містить лише цей приклад | Тексти — PROPOSED у Screen Contracts |
| Q-07 | Чи є обмеження довжини Title/Description/коментаря? | S1 не задає | UNRESOLVED; макет не вводить меж |

## 7. Source Check

| US | Кількість AC у S1 | У Pack |
|---|---|---|
| US-01 | 5 (AC-01.1–01.5) | розділ 3, US-01 — 5 |
| US-02 | 5 (AC-02.1–02.5) | 5 |
| US-03 | 4 ненумеровані пункти | 4 (п.1–п.4) |
| US-04 | 2 | 2 |
| US-05 | 3 | 3 |
| US-06 | 5 | 5 |
| US-07 | 5 | 5 |
| US-08 | 4 | 4 |
| **Разом** | **33** | **33** |

Gherkin-приклади US-01 не враховуються вдруге. Виключено: US-09 (Deferred), SR-10/SR-11 (Future), NFR-03/04 як екрани. Відкриті питання — розділ 6. Pack не оголошено погодженим до контролю B.
