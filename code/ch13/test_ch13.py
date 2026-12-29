from evidence import add, verify
def make(tmp_path):
    f = tmp_path / "disk.img"; f.write_bytes(b"evidence"); log = []
    add(log, "lea", "collected", f); add(log, "omar", "copied", f); return f, log
def test_clean(tmp_path): assert verify(make(tmp_path)[1]) == []
def test_changed_file(tmp_path):
    f, log = make(tmp_path); f.write_bytes(b"other"); add(log, "omar", "opened", f)
    assert "not the original" in verify(log)[0]
def test_changed_log(tmp_path):
    _, log = make(tmp_path); log[0]["person"] = "someone else"
    assert verify(log) == ["entry 1: the log was changed"]
