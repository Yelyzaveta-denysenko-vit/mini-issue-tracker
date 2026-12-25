# Практичне заняття: від специфікації до перевіреного UX/UI-макета

Денисенко Єлизавета, ПЗПІ-23-8 (індивідуально). Вхід — S1: `SD_Spec.docx` викладача (Mini Issue Tracker, Release MVP US-01…US-08).
AI: Claude Opus 5.5 (Claude Code) замість ChatGPT Free — методика від назви моделі не залежить.

| Крок | Артефакт | Статус |
|---|---|---|
| G1 | [01_Input_Pack_v1.0.md](01_Input_Pack_v1.0.md) + Source Check (8 US, 33 AC) | готово, чекає контролю B |
| — | [02_Decision_Log.md](02_Decision_Log.md) D-01…D-10 | APPROVED — Денисенко Є., 21.12.2026 |
| G2 | [03_Screen_Map.md](03_Screen_Map.md) | готово |
| G3 | [04_Screen_Contracts.md](04_Screen_Contracts.md), [05_Traceability.csv](05_Traceability.csv), [06_Test_Cases.md](06_Test_Cases.md) | готово |
| G4 | [07_Plan_Review.md](07_Plan_Review.md) | AI-рецензія + контроль B (Денисенко Є., 21.12.2026) |
| G5 | [08_Figma_Brief_v1.0.md](08_Figma_Brief_v1.0.md) | готово |
| F1/F2 | [макет у Figma](https://www.figma.com/design/5GvfC1F4FdxcfWlejEeGc8/Mini-Issue-Tracker) | готово: студентка імпортувала `wireframes/*.svg`, екран S-02-A-NEW додав AI-агент |
| P1 | [клікабельний прототип](https://www.figma.com/proto/5GvfC1F4FdxcfWlejEeGc8/Mini-Issue-Tracker?node-id=1-295&starting-point-node-id=1%3A295&scaling=scale-down) | готово: переходи налаштував AI-агент за 03_Screen_Map |
| G6 | [09_Review_Defect_Change_Log.md](09_Review_Defect_Change_Log.md) | R-01…R-06 заповнено; R-07 – власна перевірка студентки |

## Wireframes
`wireframes/` — SVG-кадри S-01, S-02-A, S-02-B, S-02-C, M-01, M-01-V, S-03, REF-01, згенеровані скриптом `make_wireframes.py` за брифом (ручний резервний маршрут, розділ 16 методички). Перетягніть SVG у Figma — шари стануть редагованими векторами й текстом; далі зберіть локальні компоненти та зв'яжіть переходи у вкладці Prototype за 03_Screen_Map, розділ 2.
