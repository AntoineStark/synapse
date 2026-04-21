#!/usr/bin/env bash
# Playground setup script for synapse development.
# This installs Ollama and pulls the test model.
#
# Usage: ./playground/setup.sh

set -euo pipefail

echo "=== Synapse Playground Setup ==="

# --- Ollama ---
if command -v ollama &>/dev/null; then
    echo "[✓] Ollama is already installed."
else
    echo "[→] Installing Ollama..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install ollama
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        curl -fsSL https://ollama.com/install.sh | sh
    else
        echo "[✗] Unsupported OS. Install Ollama manually: https://ollama.com"
        exit 1
    fi
    echo "[✓] Ollama installed."
fi

# --- Pull model ---
MODEL="qwen3:32b"
echo "[→] Pulling $MODEL model with Ollama..."
ollama pull "$MODEL"
echo "[✓] Model $MODEL ready."

# --- Python environment ---
echo "[→] Setting up Python environment..."
cd "$(dirname "$0")/.."

if ! command -v uv &>/dev/null; then
    echo "[→] Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo "[✓] uv installed."
fi

uv sync --dev
echo "[✓] Python dependencies installed."

echo ""
echo "=== Setup complete ==="
echo "Start Ollama:  ollama serve"
echo "Run playground: uv run python playground/example.py"
echo "Run tests:      uv run pytest"
