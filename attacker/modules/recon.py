# attacker/modules/recon.py
# Rules - only lab config/lab.yaml

import socket
import sys
from pathlib import Path

import yaml

CONFIG = Path(__file__).resolve().parents[2] / "config" / "lab.yaml"

# load config
def load_lab():
    if not CONFIG.exists():
        sys.exit(f"Missing {CONFIG} - please copy from config/lab.example.yaml")
    return yaml.safe_load(CONFIG.read_text())


# guard
def guard(target, lab):
    """Reject any target != lab.pi_ip. A single point of verification."""
    allowed = lab["lab"]["pi_ip"]
    if target != allowed:
        sys.exit(f"Target refused {target!r} != lab.pi_ip (allowed {allowed!r})")
    return target

# scan ports
def scan(target, ports, timeout=0.3):
    """TCP connect scan, returns only open ports (without print)"""
    open_ports = []
    for port in ports:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        if s.connect_ex((target, port)) == 0:
            open_ports.append(port)
        s.close()
    return open_ports

# main function
if __name__=="__main__":
    lab = load_lab()
    target = guard(sys.argv[1] if len(sys.argv) > 1 else lab["lab"]["pi_ip"], lab)
    ports = range(1, 1025)   # short interval ->  distinct_dst_ports (signature PORTSCAN at M1.2)
    found = scan(target, ports)
    print(f"{target}: ports open = {found or 'none'}")