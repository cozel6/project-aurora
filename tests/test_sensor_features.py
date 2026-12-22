# tests/test_sensor_features.py
# features.py is pure -> a synthetic port scan must show distinct_dst_ports == number of scanned ports.
from common.schema import FEATURE_NAMES
from sensor.features import window_to_vectors


def test_portscan_distinct_dst_ports():
    # 1 src, 1 dst, SYN to ports 1..5 in the same window -> 5 distinct 1-packet flows
    pkts = [
        {"src_ip": "10.0.0.2", "dst_ip": "10.0.0.1", "src_port": 5000 + i,
         "dst_port": p, "protocol": "TCP", "size": 60, "ts": 0.0, "flags": "S"}
        for i, p in enumerate(range(1, 6))
    ]
    vecs = window_to_vectors(pkts, window_seconds=2)
    idx = FEATURE_NAMES.index("distinct_dst_ports")
    assert len(vecs) == 5
    assert all(v[idx] == 5 for _, v in vecs)   # the PORTSCAN signal