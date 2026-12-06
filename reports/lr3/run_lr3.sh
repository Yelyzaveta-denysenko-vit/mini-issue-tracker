#!/usr/bin/env bash
# Відтворюваний прогін ЛР3. Запускати з кореня репозиторію ПІСЛЯ тегу lab02-implemented.
set -euo pipefail
PY=.venv/bin/python
R0=${R0:-$(git rev-parse lab02-implemented)}
mkdir -p reports/lr3/runs
echo "R0=$R0  python=$($PY --version)" | tee reports/lr3/runs/env.txt
$PY -m pip freeze 2>/dev/null | grep -E "^(pytest|pytest-cov|bandit|ruff|fastapi|pydantic)==" >> reports/lr3/runs/env.txt || true

run_suite () {  # $1 = тека коду, $2 = мітка, $3 = набір (t0|t1)
  local dir=$1 label=$2 suite=$3
  ( cd "$dir" && { /usr/bin/time -p $OLDPWD/$PY -m pytest -q -p no:randomly > "$OLDPWD/reports/lr3/runs/${label}_${suite}.txt" 2>&1 || true; } )
}

WT=$(mktemp -d)
for M in R0 M1_reopen_closed M2_partial_patch M3_unsafe_sql_title; do
  git worktree add -q "$WT/$M" "$R0"
  [ "$M" != R0 ] && git -C "$WT/$M" apply "$PWD/reports/lr3/mutations/$M.patch"
  run_suite "$WT/$M" "$M" t0
  cp reports/lr3/T1_test_lr3_extra.py "$WT/$M/tests/test_lr3_extra.py"
  run_suite "$WT/$M" "$M" t1
done
for M in R0 M1_reopen_closed M2_partial_patch M3_unsafe_sql_title; do git worktree remove --force "$WT/$M"; done
grep -H -E "passed|failed" reports/lr3/runs/*_t?.txt
