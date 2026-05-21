#!/bin/zsh

set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

PYTHON="$PROJECT_DIR/.venv/bin/python"

if [ ! -x "$PYTHON" ]; then
  echo "BioLabMate virtual environment was not found."
  echo "Please install dependencies first:"
  echo "  python3 -m venv .venv"
  echo "  source .venv/bin/activate"
  echo "  python -m pip install --upgrade pip"
  echo "  python -m pip install -r requirements.txt -c constraints.txt"
  echo ""
  echo "Press Enter to close this window."
  read
  exit 1
fi

echo "Starting BioLabMate..."
"$PYTHON" app.py

echo ""
echo "BioLabMate has closed. Press Enter to close this window."
read
