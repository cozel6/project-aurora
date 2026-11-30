#!/usr/bin/env bash
# scripts/setup_pi.sh - one-time setup on the Raspberry Pi (victim + sensor + inference + API).
# Runs from anywhere: jumps to the repo root first (.venv/requirements go there, not in scripts/).
set -euo pipefail

cd "$(dirname "$0")/.."    # repo root, indiferent de unde pornesti scriptul

# 1) System tools: venv support + capture tools (nmap for checks, tshark for pcap).
sudo apt update
sudo apt install -y python3-venv nmap tshark

# 2) Project-local virtual environment (never committed).
python3 -m venv .venv
source .venv/bin/activate

# 3) Python deps: Pi runtime ONLY (light, no TF/PyTorch).
pip install --upgrade pip
pip install -r requirements-pi.txt

echo "Pi setup done. Reactivate later with: source .venv/bin/activate"