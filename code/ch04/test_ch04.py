from datetime import date
from inventory import ITEMS, needs_change, plan


def test_hybrid_is_done():
    assert not needs_change(ITEMS[4])


def test_order():
    assert [n for _, n in plan(ITEMS, date(2026, 12, 28))] == [
        "VPN",
        "health record API",
        "device firmware key",
        "shop web TLS",
    ]
