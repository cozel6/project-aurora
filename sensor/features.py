# sensor/features.py
# pure windowing: a winodw's raw packet dict -> feature vectors.

from common.schema import build_features

# flow key
def flow_key(pkt):
    return (pkt["src_ip"], pkt["dst_ip"], pkt["src_port"], pkt["dst_port"], pkt["protocol"])

# one window - one vector per flow
def window_to_vectors(packets, window_seconds):
    """Group a window's packets by flow; emit (flow_key, vector) per flow.
    distinct_dst_ports is per-src-ip accros the wole window (feature_scema s3)"""

    # distinct dst ports seen by eac scr in this window
    dst_ports_by_src = {}
    for p in packets:
        dst_ports_by_src.setdefault(p["src_ip"], set()).add(p["dst_port"])
    
    # group packets per flow
    flows = {}
    for p in packets:
        flows.setdefault(flow_key(p), []).append(p)
    
    out = []
    for key, flow_pkts in flows.items():
        distinct = len(dst_ports_by_src[key[0]]) # key[0] = src_ip
        out.append((key, build_features(flow_pkts, window_seconds, distinct)))
    return out
