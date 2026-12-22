# ml/inference.py
# Pi-only runner: capture windows -> provisional classify -> write detections -> log PORTSCAN. Needs root.
import sqlite3
import time
from pathlib import Path

from common.labels import Label
from common.schema import FEATURE_NAMES

DB = Path(__file__).resolve().parents[1] / "data" / "aurora.db"
MODEL_VERSION = "rule_v0"               # provisional marker; real RF .joblib at M3
PORTSCAN_MIN_DISTINCT_PORTS = 5         # shortcut: provisional rule threshold, replaced by trained RF at M3

_DPP_I = FEATURE_NAMES.index("distinct_dst_ports")


# provisional classifier (rule) -> (Label, confidence). Replaced by RF.predict at M3.
def predict(vector):
    if vector[_DPP_I] >= PORTSCAN_MIN_DISTINCT_PORTS:
        return Label.PORTSCAN, 1.0
    return Label.NORMAL, 1.0


# open DB (WAL) and ensure the detections table exists (contract: db_schema.md s1)
def init_db():
    DB.parent.mkdir(exist_ok=True)     # data/ must exist before connect
    con = sqlite3.connect(DB)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("""CREATE TABLE IF NOT EXISTS detections (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        ts              REAL    NOT NULL,
        src_ip          TEXT    NOT NULL,
        dst_ip          TEXT,
        dst_port        INTEGER,
        protocol        TEXT,
        predicted_label TEXT    NOT NULL,
        confidence      REAL,
        model_version   TEXT,
        window_id       TEXT)""")
    con.commit()
    return con


# write one classified window to detections (parameterized INSERT)
def save_detection(con, ts, key, label, confidence, window_id):
    src_ip, dst_ip, _sport, dst_port, proto = key
    con.execute(
        "INSERT INTO detections (ts, src_ip, dst_ip, dst_port, protocol, "
        "predicted_label, confidence, model_version, window_id) VALUES (?,?,?,?,?,?,?,?,?)",
        (ts, src_ip, dst_ip, dst_port, proto.lower(), label.name, confidence, MODEL_VERSION, window_id),
    )


# main loop (Pi-only: pulls scapy via sensor.capture, needs root)
if __name__ == "__main__":
    from sensor.capture import load_config, capture_window   # lazy: keeps predict() importable off-Pi (no scapy)

    lab = load_config()
    iface = lab["lab"]["sensor_iface"]
    W = lab["sensor"]["window_seconds"]
    con = init_db()
    print(f"inference on {iface}, W={W}s, model={MODEL_VERSION} - Ctrl+C to stop")
    while True:
        ts = time.time()
        for key, vector in capture_window(iface, W):
            label, conf = predict(vector)
            window_id = str(hash((key, round(ts, 3))))       # shortcut: provisional id; feature_schema s2 at M3
            save_detection(con, ts, key, label, conf, window_id)
            if label is not Label.NORMAL:
                print(f"{label.name} {key[0]}->{key[1]} {key[4]} distinct_dst_ports={vector[_DPP_I]:.0f}")
        con.commit()