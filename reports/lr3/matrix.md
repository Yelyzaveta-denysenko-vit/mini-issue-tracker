# ЛР3 · Матриця T0/T1 × M1–M3

R0 = `108c91b` (тег `lab02-implemented`), T1 = `d371b3b` (`tests/test_lr3_extra.py`). Прогін: `reports/lr3/run_lr3.sh`, логи в `runs/`.
Кожна копія — окремий `git worktree` від R0 з одним патчем із `mutations/`; кожен тест отримує власну БД у `tmp_path`.

| Копія | Гілка / коміт | Контрольний запит (`runs/*_control.txt`) | T0 | T1 |
|---|---|---|---|---|
| R0 | `lab02-implemented` 108c91b | 409 + CLOSED; 422 + medium/1; обидві назви точні | 66 passed | 82 passed |
| M1 повторне відкриття | `lr3/m1` ede29a9 | CLOSED→OPEN: 200, GET → OPEN | **виявив**: `test_forbidden_transitions_409[CLOSED-OPEN]` 200 ≠ 409 | **виявив**: той самий тест |
| M2 частковий PATCH | `lr3/m2` 747f4c6 | 422, але GET → priority=high, assignee_id=1 | не виявив (66 passed) | **виявив**: `test_patch_priority_kept_when_assignee_unknown` ('high', 1) ≠ ('medium', 1) |
| M3 назва без параметра | `lr3/m3` 4fa16dc | `Save button` 201; `O'Brien` – OperationalError | не виявив (66 passed) | **виявив**: 4 випадки `test_title_with_apostrophe_roundtrip` (O'Brien, Don't panic, '; DROP…: OperationalError; It''s fine: збережено `It's fine`) |

MS(T0) = 1/3 = 33,3 %; MS(T1) = 3/3 = 100 %. Знаменник 3: усі три мутації придатні (контрольний запит показує рівно одну зміну поведінки, запуск без збоїв).

Виправлення: `lr3/m1-fix` a414752 (diff `runs/m1_fix.diff`), `lr3/m3-fix` eb377ab (`runs/m3_fix.diff`). Після них цільовий тест і повний T1 проходять двічі (`runs/m*_after_*.txt`).
