# sensor/capture.py
# pi-only live sensor: sniff one window of packets -> feature vectors (print). Needs root (scapy)

import sys
from pathlib import Path

import yaml
from scapy.all import sniff, IP, TCP, UDP, ICMP

from common.schema import FEATURE_NAMES
from sensor.features import window_to_vectors

# config
CONFIG = Path(__file__).resolve().parents[1] / "config"/ "lab.yaml"

# load config
def load_config():
    if not CONFIG.exists():
        sys.exit(f"Missing {CONFIG} - please copy from config/lab.example.yaml")
    return yaml.safe_load(CONFIG.read_text())

# one scapy packet -> dict shape that build_features expects (None if not TCP/UDP/ICMP)
def packet_to_dict(pkt):
    if IP not in pkt:
        return None
    ip = pkt[IP]
    if TCP in pkt:
        proto, l4, flags = "TCP", pkt[TCP], str(pkt[TCP].flags)
    elif UDP in pkt:
        proto, l4, flags = "UDP", pkt[UDP], ""
    elif ICMP in pkt:
        proto, l4, flags = "ICMP" , None, "" # icmp has no ports
    else: 
        return None
    return {
        "src_ip": ip.src, "dst_ip": ip.dst,
        "src_port": l4.sport if l4 is not None else 0,
        "dst_port": l4.dport if l4 is not None else 0,
        "protocol": proto,
        "size": len(pkt),        # shortcut: frame length; align to CICFlowMeter byte count at M3
        "ts": float(pkt.time),
        "flags": flags,          # e.g. "S", "SA"; "S" in flags -> SYN seen
    }


# sniff ONE tumbling  window and emit vectors
def capture_window(iface, window_seconds):
    pkts = sniff(iface = iface, timeout=window_seconds) # batch ~= one window (precise ts windowing at M3)
    packets = [d for d in (packet_to_dict(p) for p in pkts) if d is not None]
    return window_to_vectors(packets, window_seconds)

# main loop
if __name__=="__main__":
    lab = load_config()
    iface = lab["lab"]["sensor_iface"]
    W = lab["sensor"]["window_seconds"]
    dpp_i = FEATURE_NAMES.index("distinct_dst_ports")
    syn_i = FEATURE_NAMES.index("syn_count")
    print(f"sensor on {iface} W={W}s - Ctrl + C to stop")
    while True:
        for key, vector in capture_window(iface, W):
            # key = (src_ip, dst_ip, src_port, dst_port, proto); vector in FEATURE_NAMES order
            print(f"{key[0]}->{key[1]} {key[4]} syn={vector[syn_i]:.0f} distinct_dst_ports={vector[dpp_i]:.0f}")