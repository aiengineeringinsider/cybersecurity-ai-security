from rank import FINDINGS, plan


def test_order():
    assert [r[3]["id"] for r in plan(FINDINGS)] == ["B", "C", "D", "A"]


def test_highest_cvss_is_last():
    assert plan(FINDINGS)[-1][3]["cvss"] == 9.8
