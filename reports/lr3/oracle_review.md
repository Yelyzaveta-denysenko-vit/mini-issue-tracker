# ЛР3 · Перевірка тестових оракулів T_AI

Оракул — критерій приймання (AC) або правило `docs/requirements.md`. Звірку виконав AI (Claude Opus 5.5) — **це не незалежне рев'ю**; студентка перевіряє рішення й додає власний сценарій.

| Тест T_AI | Оракул | Рішення | Причина |
|---|---|---|---|
| test_title_with_apostrophe_roundtrip | AC-01-01; перевірка безпеки «Апостроф у назві» | змінено | для випадку `'; DROP TABLE …` додано перевірку, що таблиця ціла (рівно 1 запис) — інакше тест доводить лише читання однієї заявки |
| test_comment_with_apostrophe_roundtrip | AC-06-01 | прийнято | — |
| test_error_order_422_before_404 | ПРИП-05 (розділ 6) | прийнято | — |
| test_error_order_422_before_409 | ПРИП-05 | прийнято | — |
| test_status_change_missing_issue_404 | розділ 7 | прийнято | у T0 404 перевірявся лише для GET і PATCH /issues/{id} |
| test_patch_title_trim_and_limits | AC-03-01; розділ 4.1 | прийнято | T0 перевіряв межі назви лише під час створення |
| test_patch_description_limit | розділ 4.1 | прийнято | — |
| test_patch_atomic_multiple_fields | AC-03-02 | прийнято | — |
| test_closed_issue_unassign_409 | AC-03-05; розділ 5.2 | прийнято | — |
| test_issue_ids_increase | — | **відхилено** | жоден AC не вимагає послідовних id; специфікація каже лише «id генерує система» — оракул вигаданий AI |

Прогін T_AI на поточному коді: 15 passed (06.12.2026), до правок.

## Доповнення під час фіксації T1 (23.12.2026)

| Тест T1 | Оракул | Джерело | Причина |
|---|---|---|---|
| test_title_with_apostrophe_roundtrip[Save button] | картка M3 (контрольна назва) | агент | картка вимагає контрольну назву без апострофа поруч з O'Brien |
| test_patch_priority_kept_when_assignee_unknown | AC-03-02, AC-05-03; картка M2 | агент | T0 (`test_patch_atomic_with_unknown_assignee`) перевіряв атомарність лише для `title`; картка M2 вимагає `priority` + відомий виконавець і обидва поля в повторному GET |

Картку M2 у `mutations/M2_partial_patch.patch` приведено до методички: частково записується `priority` (раніше — `title`).
Власний сценарій студентки в T1 на момент фіксації відсутній; місце позначено в `tests/test_lr3_extra.py`.
