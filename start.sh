#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then
    PY_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PY_CMD="python"
else
    echo "[Error] Python 3 was not found. Please install Python 3 first."
    exit 1
fi

if [ ! -x ".venv/bin/python" ]; then
    echo "[Setup] Creating virtual environment (.venv)..."
    "$PY_CMD" -m venv .venv 2>/dev/null || true
fi

if [ -x ".venv/bin/python" ]; then
    RUN_PY=".venv/bin/python"
else
    RUN_PY="$PY_CMD"
fi

if ! "$RUN_PY" -c "import flask, pymysql, dotenv, cryptography" >/dev/null 2>&1; then
    echo "[Setup] Installing required Python packages..."
    "$RUN_PY" -m pip install -r app/requirements.txt
fi

exec "$RUN_PY" run.py "$@"
