#!/bin/bash
BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export OLLAMA_MODELS="$BASE_DIR/models"
export OLLAMA_HOST="127.0.0.1:11434"
echo "Starting Ollama..."
ollama serve > /dev/null 2>&1 &
OLLAMA_PID=$!
sleep 3
cd "$BASE_DIR/portable" || exit
python3 main.py
kill $OLLAMA_PID 2>/dev/null
echo "Done."
