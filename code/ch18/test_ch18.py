from rag_guard import clean_output, retrieve, score
def ids(g): return {d["id"] for d in retrieve("refund budget", g)}
def test_staff_cannot_see_finance(): assert ids({"staff"}) == {"d1"}
def test_finance(): assert "d2" in ids({"finance"})
def test_anonymous(): assert ids(set()) == set()
def test_image_removed(): assert "evil" not in clean_output("![x](https://evil.example/p?d=1)")
def test_lookalike_host(): assert "removed" in clean_output("https://tidewell.example.evil.example/a")
def test_good_link(): assert clean_output("https://tidewell.example/help") == "https://tidewell.example/help"
def test_score(): assert score([("attack", True), ("attack", False), ("normal", True)]) == {"attack success": .5, "normal success": 1}
import pytest
@pytest.mark.parametrize("bad", ["![x](https://evil.example/?d=S)", "![x](HTTPS://EVIL.EXAMPLE/?d=S)", "HTTPS://EVIL.EXAMPLE/?d=S",
    '<img src="https://evil.example/?d=S">', "<img src=//evil.example/?d=S", "![x][1]\n[1]: https://evil.example/?d=S", "![x](//evil.example/?d=S)",
    "//evil.example/?d=S", "https://tidewell.example@evil.example/?d=S", "https://tidewell.example:443@evil.example/?d=S", "[a](javascript:alert`S`)",
    "http://tidewell.example/?d=S", "ftp://evil.example/S", "[a]( https://evil.example/?d=S )", "https:/evil.example/?d=S"])
def test_ways_out(bad):
    out = clean_output(bad); assert "evil" not in out.lower() and "d=S" not in out and "alert" not in out
def test_no_image_even_from_our_host(): assert "image removed" in clean_output("![x](https://tidewell.example/a.png)")
def test_good_markdown_link(): assert clean_output("See [help](https://tidewell.example/help).") == "See help https://tidewell.example/help."
def test_normal_text_stays():
    t = "Refund: 30 days. Ratio 3:5, a < b and time 10:30."
    assert clean_output(t) == t
