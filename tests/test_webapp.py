# tests/test_webapp.py - offline: proves the SQLi exists (no network, no Pi)
from victim.webapp import app


def test_sqli_bypass_logs_in():
    c = app.test_client()
    # ' OR '1'='1 -> query always true -> login succeeds without real password
    r = c.post("/login", data={"user": "admin", "password": "' OR '1'='1"})
    assert r.status_code == 200
    # a normal wrong password fails
    assert c.post("/login", data={"user": "admin", "password": "nope"}).status_code == 401