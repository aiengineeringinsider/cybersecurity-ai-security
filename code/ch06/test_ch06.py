from review_rules import RULES, covers, review


def test_example():
    assert review(RULES) == [
        ("R2", "allows any port"),
        ("R3", "never matches, because R2 is first"),
    ]


def test_no_default():
    assert ("end", "no final rule that denies all") in review(RULES[:1])


def test_covers_port():
    assert not covers(dict(RULES[0], port=80), RULES[0])
