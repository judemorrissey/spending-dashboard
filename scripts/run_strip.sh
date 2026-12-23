#!/bin/bash
# run_strip.sh — activate venv and run strip_pdfs.py
# Colocate with strip_pdfs.py. Usage: ./run_strip.sh <input-dir> --pages <ranges>
# Example: ./run_strip.sh ./statements --pages 3-

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$SCRIPT_DIR/venv"

# Create venv if missing
if [ ! -f "$VENV/bin/activate" ]; then
  echo "Creating venv at $VENV..."
  python3 -m venv "$VENV"
fi

source "$VENV/bin/activate"

# Install dependencies if missing
if ! python3 -c "import pikepdf" 2>/dev/null; then
  echo "Installing dependencies..."
  pip install -r "$SCRIPT_DIR/requirements.txt"
fi

python3 "$SCRIPT_DIR/strip_pdfs.py" "$@"
