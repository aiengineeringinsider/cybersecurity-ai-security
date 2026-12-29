from password_check import problems
def test_long_phrase(): assert problems("green lamp under the old bridge") == []
def test_short(): assert problems("k7Fq2x") == ["shorter than 15 characters"]
def test_second_factor(): assert problems("k7Fq2xWp", second_factor=True) == []
def test_known():
    for word in ("P@$$w0rd", "Summer2026!", "Welcome1"):
        assert "a well-known password with small changes" in problems(word, second_factor=True)
def test_personal(): assert problems("my-Tidewell-login-key", ("tidewell",)) == ["contains a name or a word about you"]
def test_row(): assert "contains a keyboard or number row" in problems("blue-house-12345-x")
def test_reverse_row(): assert "contains a keyboard or number row" in problems("blue-house-98765-x")
def test_repeat(): assert "uses fewer than five different characters" in problems("a" * 20)
