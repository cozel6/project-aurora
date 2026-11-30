# scripts/setup_pc.ps1 - one-time dev setup on Windows (attacker + ML training).
# Runs from anywhere: jumps to the repo root first (.venv/requirements go there, not in scripts/).
# Install FIRST, by hand: Python 3.11, Nmap, Npcap (scapy needs it).
# Linux-only attack tools (hydra, hping3) don't exist on Windows -> use WSL2 or the Mac.
$ErrorActionPreference = "Stop"   # stop on first error

Set-Location (Join-Path $PSScriptRoot '..')   # repo root, indiferent de unde pornesti scriptul

# 1) Project-local virtual environment
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2) Python deps: attacker + ML training stack.
python -m pip install --upgrade pip
pip install -r attacker/requirements.txt
pip install -r ml/requirements-train.txt

Write-Host "PC setup done. Reactivate later with: .\.venv\Scripts\Activate.ps1"