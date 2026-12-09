from common.schema import FEATURE_NAMES, FEATURE_SCHEMA_VERSION, build_features
from common.labels import Label

def make_syn_flow(n, size = 60, start=0.0, step=1.0):
    """n packets, all SYN, same size, spaced by step seconds, starting at start seconds"""
    return [
        {
            "protocol": "TCP",
            "size": size,
            "ts":start + i * step,
            "flags": "S",
        } for i in range(n)
    ]

def feat(vec, name):
    """read a vector by name, not by position"""
    return vec[FEATURE_NAMES.index(name)]

def test_feature_order():
    expected = [
        "proto_tcp", "proto_udp", "proto_icmp",
        "pkt_count", "byte_count",
        "pkts_per_sec", "bytes_per_sec",
        "flow_duration", "pkt_size_mean", "pkt_size_std",
        "iat_mean", "iat_std",
        "syn_count", "ack_count", "fin_count", "rst_count",
        "syn_ack_ratio",
        "distinct_dst_ports"
    ]
    assert FEATURE_NAMES == expected
    assert len(FEATURE_NAMES) == 18
    assert FEATURE_SCHEMA_VERSION == "v1"


def test_labels():
    expected = [
        ("NORMAL", 0),
        ("DDOS", 1),
        ("BRUTEFORCE", 2),
        ("PORTSCAN", 3),
        ("WEB_ATTACK", 4),
    ]
    assert [(m.name, m.value) for m in Label] == expected
    assert "SPOOFING" not in Label.__members__ # milestone 6

def test_feature_values():
    W = 2
    vec = build_features(make_syn_flow(10), window_seconds=W, distinct_dst_ports=1)
    assert len(vec) == len(FEATURE_NAMES)
    assert feat(vec, "proto_tcp") == 1.0
    assert feat(vec,"pkt_count") == 10
    assert feat(vec, "syn_count") == 10
    assert feat(vec, "ack_count") == 0
    assert feat(vec, "pkts_per_sec") == 5.0 # 10 / W
    assert feat(vec, "syn_ack_ratio") == 10.0 # 10 / max(ack_count, 1)
    assert feat(vec, "distinct_dst_ports") == 1
