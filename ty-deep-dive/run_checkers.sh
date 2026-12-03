#!/usr/bin/env bash
# Run all four type checkers on one file, against the same Python environment.
set -u
FILE="${1:-sales_report.py}"
PY=.venv/bin/python
unset VIRTUAL_ENV  # keep checkers from picking up another project's environment

echo "== ty"
.venv/bin/ty check --python .venv --warn unsound-return "$FILE"
echo "== Pyrefly"
.venv/bin/pyrefly check --preset strict --python-interpreter-path "$PY" "$FILE"
echo "== Pyright"
.venv/bin/pyright --pythonpath "$PY" "$FILE"
echo "== mypy"
.venv/bin/mypy --strict --python-executable "$PY" "$FILE"
echo "== mypy + Pydantic plugin"
.venv/bin/mypy --strict --config-file mypy-pydantic.ini --python-executable "$PY" "$FILE"
