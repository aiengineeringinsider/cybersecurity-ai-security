import pytest
from timeline import build, measure, to_utc


def ev(t, m=None):
    return dict(time=t, source="s", what="w", milestone=m)


def test_zone_needed():
    with pytest.raises(ValueError):
        to_utc("2026-12-15T02:49:10")


def test_sorted_across_zones():
    t = build([ev("2026-12-15T03:00:00+00:00"), ev("2026-12-14T21:41:00-05:00")])
    assert t[0]["utc"].hour == 2


def test_missing():
    with pytest.raises(ValueError):
        measure(build([ev("2026-12-15T03:00:00+00:00", "detected")]))
