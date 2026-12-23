# tests/test_dos.py - offline: packets construction only (no send, no network)
from sys import flags
from scapy.all import IP, TCP

def test_syn_packet_shape():
    port = 80
    pkt = IP(dst="192.168.50.10") / TCP(dport=port, flags="S")
    assert pkt[TCP].dport == port
    assert "S" in str(pkt[TCP].flags) # SYN set
    