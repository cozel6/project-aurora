#!/usr/bin/env bash
# scripts/setup_mac.sh - one-time dev setup on macOS (attacker + ML training).
# Run from the repo root:  bash scripts/setup_mac.sh
set -euo pipefail   # stop on first error / unset var / failed pipe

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