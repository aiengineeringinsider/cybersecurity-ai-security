import pytest
from pairs import parse
from parse_log import failed_by_address
from port_scan import scanners
from safe_path import cd
from top_ips import TopSources


def test_top_forgets_old_events():
    top = TopSources(window_seconds=10)
    for t in range(5):
        top.add(t, "a")
    top.add(12, "b"), top.add(13, "b"), top.add(20, "b")
    assert top.top(2) == [("b", 3)] and len(top.events) == 3


def test_log():
    lines = ['192.0.2.1 - - [28/Dec/2026:10:00:00 +0000] "GET /a HTTP/1.1" 401 12',
             '192.0.2.1 - ana [28/Dec/2026:10:00:01 +0000] "GET /a HTTP/1.1" 200 12', "broken"]
    assert failed_by_address(lines) == ({"192.0.2.1": 1}, 1)


def test_scan_and_normal_user():
    scan = [(i, "x", "10.0.0.5", 1000 + i) for i in range(30)]
    user = [(i, "y", "10.0.0.5", 443) for i in range(30)]
    slow = [(i * 60, "z", "10.0.0.5", 2000 + i) for i in range(30)]
    assert scanners(sorted(scan + user + slow)) == {"x": 30}


def test_pairs():
    assert parse("user=ana;device={os=mac;id=7};ok=yes") == {
        "user": "ana", "device": {"os": "mac", "id": "7"}, "ok": "yes"}
    for bad in ("a", "a={b=1", "a=1}", "a=1;a=2", "a={" * 20):
        with pytest.raises(ValueError):
            parse(bad)


def test_cd():
    assert cd("/srv/files/a", "../b/./c") == "/srv/files/b/c"
    assert cd("/srv/files", "/srv/files/x") == "/srv/files/x"
    for bad in ("..", "/etc", "../files2", "../../../.."):
        with pytest.raises(PermissionError):
            cd("/srv/files", bad)
