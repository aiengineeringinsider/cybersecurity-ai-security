from rare import fan_out, rare_pairs
E = [(f"P{i}", "u", "a", "b") for i in range(100)] + [("P1", "u", "Word", "Shell")]
def test_rare(): assert [(r[1], r[2]) for r in rare_pairs(E, 100)] == [("word", "shell")]
def test_fan_out(): assert fan_out([(i, "x", str(i)) for i in range(6)]) == [(6, "x")]
def test_slow_is_missed(): assert fan_out([(i * 3600, "x", str(i)) for i in range(6)]) == []
