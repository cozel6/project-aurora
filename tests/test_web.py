# tests/test_web.py — offline: dead target -> error entries, no exception (no live victim)
from attacker.modules.web import run, PAYLOADS


def test_run_handles_dead_target():
    assert len(PAYLOADS) >= 1
    res = run("127.0.0.1", 9)        # port 9 (discard) refuses/times out
    assert len(res) == len(PAYLOADS)
    assert all(isinstance(status, int) or str(status).startswith("err:") for _, status in res)