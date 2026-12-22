# ml/prepare.py
# PC/Mac only: CICDS2017 CSVs -> (X, y) aligned to common.schema FEATURE_NAMES + the 5 Labels.
# Never on the Pi (pandas/sklearn stack). Run from repo root: python -m ml.prepare
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common.labels import Label
from common.schema import FEATURE_NAMES, FEATURE_SCHEMA_VERSION

DATASETS = Path(__file__).resolve().parents[1] / "data" / "datasets"
OUT = DATASETS / "aurora_train.npz"

# CICIDS2017 Label string -> our 5 classes. Rows whose label isn't here are DROPPED (out of scope v1).
LABEL_MAP = {
    "BENIGN": Label.NORMAL,
    "DDoS": Label.DDOS,
    "DoS Hulk": Label.DDOS, "DoS GoldenEye": Label.DDOS,
    "DoS slowloris": Label.DDOS, "DoS Slowhttptest": Label.DDOS,
    "PortScan": Label.PORTSCAN,
    "FTP-Patator": Label.BRUTEFORCE, "SSH-Patator": Label.BRUTEFORCE,
    "Web Attack - Brute Force": Label.WEB_ATTACK,   # NOTE: CICIDS2017 uses en-dash "–", not "-"
    "Web Attack - XSS": Label.WEB_ATTACK,
    "Web Attack - Sql Injection": Label.WEB_ATTACK,
}

# CICFlowMeter column (AFTER stripping spaces) -> our feature name. Rest handled in prepare().
COLUMN_MAP = {
    "Total Fwd Packets": "pkt_count",
    "Total Length of Fwd Packets": "byte_count",
    "Flow Packets/s": "pkts_per_sec",
    "Flow Bytes/s": "bytes_per_sec",
    "Flow Duration": "flow_duration",          # CICIDS2017 is in MICROSECONDS -> convert to seconds below
    "Fwd Packet Length Mean": "pkt_size_mean",
    "Fwd Packet Length Std": "pkt_size_std",
    "Flow IAT Mean": "iat_mean",
    "Flow IAT Std": "iat_std",
    "SYN Flag Count": "syn_count",
    "ACK Flag Count": "ack_count",
    "FIN Flag Count": "fin_count",
    "RST Flag Count": "rst_count",
}


def prepare(df):
    """CICIDS2017 dataframe -> (X: np.ndarray [n, len(FEATURE_NAMES)], y: np.ndarray[int]). Pure."""
    df = df.copy()
    df.columns = df.columns.str.strip()                 # CICIDS2017 headers have leading spaces

    df = df[df["Label"].isin(LABEL_MAP)]                # drop out-of-scope classes (Bot/Infiltration/...)
    y = df["Label"].map(LABEL_MAP).map(int).to_numpy()

    out = pd.DataFrame(index=df.index)
    for src, dst in COLUMN_MAP.items():
        out[dst] = pd.to_numeric(df[src], errors="coerce")
    out["flow_duration"] = out["flow_duration"] / 1_000_000.0    # us -> s, match sensor/features.py

    # derived / not-in-CICFlowMeter features (feature_schema s3, s4)
    proto = pd.to_numeric(df.get("Protocol", 0), errors="coerce")  # 6=TCP 17=UDP 1=ICMP
    out["proto_tcp"] = (proto == 6).astype(float)
    out["proto_udp"] = (proto == 17).astype(float)
    out["proto_icmp"] = (proto == 1).astype(float)
    out["syn_ack_ratio"] = out["syn_count"] / out["ack_count"].clip(lower=1)
    out["distinct_dst_ports"] = 0.0     # shortcut: host-level, absent in CICFlowMeter -> 0; revisit at M3 eval

    out = out.replace([np.inf, -np.inf], np.nan).fillna(0.0)     # CICIDS2017 has Inf/NaN in rate columns
    X = out[FEATURE_NAMES].to_numpy(dtype=float)        # reorder to the single source of truth
    assert X.shape[1] == len(FEATURE_NAMES)
    return X, y


def main():
    csvs = sorted(DATASETS.glob("*.csv"))
    if not csvs:
        sys.exit(f"No CSV in {DATASETS} - download CICIDS2017 (MachineLearningCVE) first")
    df = pd.concat((pd.read_csv(c, low_memory=False) for c in csvs), ignore_index=True)
    X, y = prepare(df)
    dist = {Label(i).name: int((y == i).sum()) for i in sorted(set(y.tolist()))}
    print(f"loaded {len(df)} rows -> {len(y)} kept; classes: {dist}")
    np.savez(OUT, X=X, y=y, feature_schema_version=FEATURE_SCHEMA_VERSION, feature_names=FEATURE_NAMES)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()