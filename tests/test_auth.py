# tests/test_auth.py — offline: walks the whole list, no real network (paramiko mocked)
from unittest.mock import patch

import paramiko

from attacker.modules.auth import ssh_brute, load_wordlist, WORDLIST


def test_tries_all_and_returns_none_on_all_fail():
    assert len(WORDLIST) >= 1
    with patch("paramiko.SSHClient.connect", side_effect=paramiko.AuthenticationException):
        assert ssh_brute("192.168.50.10", passwords=["a", "b", "c"]) is None


def test_load_wordlist_skips_blanks_and_comments(tmp_path):
    f = tmp_path / "wl.txt"
    f.write_text("# comment\nadmin\n\n  root  \n", encoding="utf-8")
    assert load_wordlist(f) == ["admin", "root"]