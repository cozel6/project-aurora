#test/interface.py
# predict() is a pure rule -> testable on PC without scapy

from common.labels import Label
from common.schema import FEATURE_NAMES
from ml.inference import predict, PORTSCAN_MIN_DISTINCT_PORTS

def _vec(distinct):
    v = [0.0] * len(FEATURE_NAMES)
    v[FEATURE_NAMES.index("distinct_dst_ports")] = distinct
    return v

def test_rule_flasgs_portscan():
    assert predict(_vec(PORTSCAN_MIN_DISTINCT_PORTS))[0] is Label.PORTSCAN
    assert predict(_vec(PORTSCAN_MIN_DISTINCT_PORTS - 1))[0] is Label.NORMAL 
