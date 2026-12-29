"""Check that each log source still reports, and find the silent ones."""
from datetime import datetime, timedelta, timezone

EXPECTED = {  # source: the longest normal silence
    "FW01 firewall": timedelta(minutes=5),
    "DC01 security": timedelta(minutes=10),
    "PC01 sysmon": timedelta(hours=1),
    "WEB01 auditd": timedelta(minutes=30),
    "identity provider": timedelta(minutes=30),
}


def silent(last_seen, now, expected=EXPECTED):
    """last_seen: {source: datetime in UTC}. Returns (source, problem) pairs."""
    problems = []
    for source, limit in expected.items():
        seen = last_seen.get(source)
        if seen is None:
            problems.append((source, "never reported"))
        elif seen > now + timedelta(minutes=2):
            problems.append((source, "clock is wrong: time is in the future"))
        elif now - seen > limit:
            problems.append((source, f"silent for {now - seen}, limit {limit}"))
    problems += [(s, "reports, but has no owner") for s in last_seen if s not in expected]
    return problems


if __name__ == "__main__":
    now = datetime(2026, 12, 28, 12, 0, tzinfo=timezone.utc)
    seen = {
        "FW01 firewall": now - timedelta(minutes=1),
        "DC01 security": now - timedelta(hours=9),
        "PC01 sysmon": now + timedelta(hours=5),
        "WEB01 auditd": now - timedelta(minutes=12),
        "old mail relay": now - timedelta(minutes=3),
    }
    for source, problem in silent(seen, now):
        print(f"{source:18} {problem}")
