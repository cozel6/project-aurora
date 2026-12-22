# tests/test_prepare.py
# prepare() is pure -> testable with a tiny CICIDS2017-shaped DataFrame (no real dataset, no scapy).
import pandas as pd

from common.labels import Label
from common.schema import FEATURE_NAMES
from ml.prepare import prepare


def _df():
    # column names mimic CICIDS2017 (leading spaces + "Label"); values are ILLUSTRATIVE
    return pd.DataFrame({
        " Protocol": [6, 6],
        " Flow Duration": [2_000_000, 500_000],      # microseconds
        " Total Fwd Packets": [10, 2],
        " Total Length of Fwd Packets": [600, 120],
        " Flow Packets/s": [5.0, 4.0],
        " Flow Bytes/s": [300.0, 240.0],
        " Fwd Packet Length Mean": [60.0, 60.0],
        " Fwd Packet Length Std": [0.0, 0.0],
        " Flow IAT Mean": [0.2, 0.25],
        " Flow IAT Std": [0.0, 0.0],
        " SYN Flag Count": [10, 0],
        " ACK Flag Count": [1, 2],
        " FIN Flag Count": [0, 0],
        " RST Flag Count": [0, 0],
        " Label": ["PortScan", "BENIGN"],
    })


def test_shape_order_and_labels():
    X, y = prepare(_df())
    assert X.shape == (2, len(FEATURE_NAMES))
    assert list(y) == [int(Label.PORTSCAN), int(Label.NORMAL)]


def test_proto_onehot_and_duration_seconds():
    X, _ = prepare(_df())
    assert X[0][FEATURE_NAMES.index("proto_tcp")] == 1.0
    assert abs(X[0][FEATURE_NAMES.index("flow_duration")] - 2.0) < 1e-9   # 2_000_000 us -> 2 s