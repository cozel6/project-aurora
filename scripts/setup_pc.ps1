# scripts/setup_pc.ps1 - one-time dev setup on Windows (attacker + ML training).
# Run from the repo root in PowerShell:  .\scripts\setup_pc.ps1
# Install FIRST, by hand: Python 3.11, Nmap, Npcap (scapy needs it).
# Linux-only attack tools (hydra, hping3) don't exist on Windows -> use WSL2 or the Mac.
$ErrorActionPreference = "Stop"   # stop on first error

# 1) Project-local virtual environment
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2) Python deps: attacker + ML training stack.
python -m pip install --upgrade pip
pip install -r attacker/requirements.txt
pip install -r ml/requirements-train.txt

Write-Host "PC setup done. Reactivate later with: .\.venv\Scripts\Activate.ps1"