# tests/test_cli.py — offline: class map + ground-truth write (temp DB, no network)
import sqlite3

from common.labels import Label
from attacker import cli


def test_module_class_map():
    assert cli.MODULES["recon"][1] is Label.PORTSCAN
    assert cli.MODULES["dos"][1] is Label.DDOS
    assert cli.MODULES["auth"][1] is Label.BRUTEFORCE
    assert cli.MODULES["web"][1] is Label.WEB_ATTACK


def test_log_session_writes_row(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "DB", tmp_path / "s.db")
    cli.log_session(1.0, 2.0, "recon", Label.PORTSCAN, "192.168.50.10")
    rows = sqlite3.connect(cli.DB).execute(
        "SELECT module, true_label, target_ip FROM attack_sessions").fetchall()
    assert rows == [("recon", "PORTSCAN", "192.168.50.10")]