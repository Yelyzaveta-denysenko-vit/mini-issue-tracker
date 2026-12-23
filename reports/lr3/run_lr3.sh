#!/usr/bin/env bash
# Відтворюваний прогін ЛР3 (кроки 4–5). Запуск з кореня репозиторію.
# R0 — код для вимірювань (типово lab02-implemented), T1 — коміт із зафіксованим tests/test_lr3_extra.py.
set -euo pipefail
ROOT=$PWD; PY=$ROOT/.venv/bin/python
R0=${R0:-$(git rev-parse lab02-implemented)}
T1=${T1:-$(git rev-parse HEAD)}
OUT=$ROOT/reports/lr3/runs; mkdir -p "$OUT"
echo "R0=$R0 T1=$T1" > "$OUT/matrix_hashes.txt"
WT=$(mktemp -d)
for M in R0 M1_reopen_closed M2_partial_patch M3_unsafe_sql_title; do
  git worktree add -q --detach "$WT/$M" "$R0"
  if [ "$M" != R0 ]; then git -C "$WT/$M" apply "$ROOT/reports/lr3/mutations/$M.patch"; fi
  echo "$M patch sha1=$( [ "$M" = R0 ] && echo - || shasum reports/lr3/mutations/$M.patch | cut -c1-12)" >> "$OUT/matrix_hashes.txt"
  ( cd "$WT/$M" && "$PY" "$ROOT/reports/lr3/control_check.py" > "$OUT/${M}_control.txt" 2>&1 || true )
  ( cd "$WT/$M" && "$PY" -m pytest -q -p no:randomly -rf > "$OUT/${M}_T0.txt" 2>&1 || true )
  git show "$T1:tests/test_lr3_extra.py" > "$WT/$M/tests/test_lr3_extra.py"
  ( cd "$WT/$M" && "$PY" -m pytest -q -p no:randomly -rf > "$OUT/${M}_T1.txt" 2>&1 || true )
  git worktree remove --force "$WT/$M"
done
for f in "$OUT"/*_T0.txt "$OUT"/*_T1.txt; do echo "$(basename "$f"): $(tail -1 "$f")"; done
