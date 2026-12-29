from datetime import datetime, timedelta, timezone
from coverage import EXPECTED, silent
NOW = datetime(2026, 12, 28, tzinfo=timezone.utc)
ALL = {s: NOW for s in EXPECTED}
def test_all_good(): assert silent(ALL, NOW) == []
def test_silent(): assert "silent" in silent({**ALL, "DC01 security": NOW - timedelta(hours=1)}, NOW)[0][1]
def test_missing(): assert len(silent({}, NOW)) == len(EXPECTED)
def test_future(): assert "clock" in silent({**ALL, "PC01 sysmon": NOW + timedelta(hours=5)}, NOW)[0][1]
