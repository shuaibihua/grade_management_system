#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if [ -x ".venv/bin/python" ] && ! ".venv/bin/python" --version >/dev/null 2>&1; then
  echo "Existing virtual environment is not usable. Recreating..."
  rm -rf .venv
fi

if [ ! -x ".venv/bin/python" ]; then
  python3 -m venv .venv
fi

if ! ".venv/bin/python" -m pip --version >/dev/null 2>&1; then
  echo "pip is missing in the virtual environment. Trying to install pip..."
  ".venv/bin/python" -m ensurepip --upgrade
fi

if ! ".venv/bin/python" -m pip --version >/dev/null 2>&1; then
  echo "pip is still unavailable. Please install a full Python 3 distribution with pip."
  exit 1
fi

".venv/bin/python" -m pip install --upgrade pip
".venv/bin/python" -m pip install -r requirements.txt

export HOST="${HOST:-127.0.0.1}"
export PORT="${PORT:-5000}"
export FLASK_DEBUG="${FLASK_DEBUG:-0}"

echo "App URL: http://127.0.0.1:${PORT}"
echo "Default account: admin / admin123"
".venv/bin/python" run.py
