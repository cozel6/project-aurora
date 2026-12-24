# attacker/cli.py — M2.5: single guarded entry point + ground-truth sessions. Lab-only.
import argparse
import sqlite3
import time
from pathlib import Path

from common.labels import Label
from attacker.modules import recon, dos, auth, web

DB = Path(__file__).resolve().parents[1] / "data" / "attack_sessions.db"

# module -> (how to run it with a validated target, its true ML class)
MODULES = {
    "recon": (lambda t, lab: recon.scan(t, range(1, 1025)),            Label.PORTSCAN),
    "dos":   (lambda t, lab: dos.syn_flood(t, lab["ports"]["http"]),  Label.DDOS),
    "auth":  (lambda t, lab: auth.ssh_brute(t, lab["ports"]["ssh"], user=lab["lab"]["ssh_user"]),  Label.BRUTEFORCE),
    "web":   (lambda t, lab: web.run(t, lab["ports"]["web_app"]),     Label.WEB_ATTACK),
}


# ground-truth row, exact columns from db_schema.md s2 (local MVP; move to Pi via API at M4)
def log_session(ts_start, ts_end, module, label, target):
    DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS attack_sessions (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        ts_start   REAL NOT NULL,
        ts_end     REAL,
        module     TEXT NOT NULL,
        true_label TEXT NOT NULL,
        target_ip  TEXT NOT NULL,
        scenario   TEXT,
        notes      TEXT)""")
    con.execute(
        "INSERT INTO attack_sessions (ts_start, ts_end, module, true_label, target_ip) VALUES (?,?,?,?,?)",
        (ts_start, ts_end, module, label.name, target),
    )
    con.commit()
    con.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Aurora attacker — lab only")
    ap.add_argument("module", choices=MODULES)
    name = ap.parse_args().module

    lab = recon.load_lab()
    target = recon.guard(lab["lab"]["pi_ip"], lab)     # single IP guard (gap #7)
    run_fn, label = MODULES[name]

    t0 = time.time()
    result = run_fn(target, lab)
    t1 = time.time()
    log_session(t0, t1, name, label, target)
    print(f"{name} -> {label.name} on {target} ({t1 - t0:.1f}s); result={result}")