# 06 · Тест-кейси для макета й прототипу

Результат (PASS / FAIL) заповнюється **лише після** перевірки фактичного макета/прототипу у Figma — у 09_Review_Defect_Change_Log.md. До того всі кейси мають статус NOT RUN.
Користувачі прикладу: Agent A, Agent B (Team Member), Lead (Team Lead).

| ID | Actor / контекст | Передумова | Дія | Очікуваний видимий результат | Що цим не доводиться |
|---|---|---|---|---|---|
| TC-01 | будь-хто | є 6 issues (дані розділу 20 методички / набір нижче) | відкрити S-02-A | колонки ID, Title, Status, Priority, Assignee; Not Set і «—» видно | збереження в БД |
| TC-02 | будь-хто | issues немає | відкрити S-02-C | «No issues yet» і New Issue | — |
| TC-03 | Agent A | S-02-A | New Issue → Title «Login fails», Description «Crash after login» → Create | новий рядок: Open, Not Set, Assignee «—»; у деталях Author = Agent A, Created at | унікальність ID, реальний author |
| TC-04 | Agent A | M-01 | Title порожній → Create | «Title is required», modal відкритий, рядок не додано | серверна валідація |
| TC-05 | Agent A | M-01 | Description порожній → Create | «Description is required» | серверна валідація |
| TC-06 | будь-хто | дані: #1 High/Open, #2 Critical/In Progress, #3 High/Resolved, #4 Critical/Closed, #5 Normal/Open, #6 Not Set/Open | вкладка Important | видно #1, #2, #3; немає #4, #5, #6 | обчислення на реальних даних |
| TC-07 | будь-хто | S-02-A | клік по #3 | S-03 з усіма 8 полями | — |
| TC-08 | Lead | S-03 #6, Unassigned | Assignee = Agent B → Apply | Assignee Agent B у деталях і в списку | збереження |
| TC-09 | Agent A (не-assignee) | S-03 | огляд контролів | Assignee, Priority, Status — disabled із підказками; Comment доступний | серверна авторизація |
| TC-10 | Lead | S-03 #5 | Priority: перелік | лише Low, Normal, High, Critical; Not Set не є вибором | — |
| TC-11 | Agent B (assignee) | S-03 #6, Open | Status In Progress → Resolved → Closed | кожен крок показує новий статус; перелік щоразу лише з дозволених | збереження |
| TC-12 | Lead (не-assignee) | S-03, assignee = Agent B | Status-контрол | disabled «Only the assignee can change status» | серверна авторизація |
| TC-13 | Agent B (assignee) | S-03, Closed | Status-контрол | disabled «Closed issue has no further transitions»; у Resolved доступні лише In Progress і Closed | — |
| TC-14 | Agent A | S-03 | текст «Reproduced» → Add comment | коментар унизу: Agent A, час, текст | збереження |
| TC-15 | Agent A | S-03 | порожній текст → Add comment | «Comment cannot be empty», коментар не додано | — |
| TC-16 | Agent A | S-03, симуляція збою | Add comment | «Comment was not saved. Try again.», текст лишився в полі, коментаря немає | реальна обробка збою |
| TC-17 | будь-хто | прийшов у S-03 з Important | Back | відкрито вкладку Important (D-07) | — |
| TC-18 | Agent A | Closed issue | Add comment | коментар додано (D-09) | — |
