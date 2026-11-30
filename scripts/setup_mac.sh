#!/usr/bin/env bash
# scripts/setup_mac.sh - one-time dev setup on macOS (attacker + ML training).
# Runs from anywhere: jumps to the repo root first (.venv/requirements go there, not in scripts/).
set -euo pipefail   # stop on first error / unset var / failed pipe

cd "$(dirname "$0")/.."    # repo root, indiferent de unde pornesti scriptul

# 1) System tools via Homebrew: Python 3.11 + nmap (recon + the M0.7 check).
brew install python@3.11 nmap

# 2) Project-local virtual environment (never committed).
python3.11 -m venv .venv
source .venv/bin/activate

# 3) Python deps: attacker always, plus the ML training stack.
pip install --upgrade pip
pip install -r attacker/requirements.txt
pip install -r ml/requirements-train.txt

echo "Mac setup done. Reactivate later with: source .venv/bin/activate"