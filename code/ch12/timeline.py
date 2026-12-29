"""Build one incident timeline in UTC from many sources, and measure the response."""

from datetime import datetime, timezone

MILESTONES = ("first_activity", "detected", "contained", "recovered")


def to_utc(text):
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        raise ValueError(f"{text}: a time without a zone is not evidence")
    return moment.astimezone(timezone.utc)


def build(events):
    """events: dicts with time, source, what, and an optional milestone."""
    return sorted(
        ({**e, "utc": to_utc(e["time"])} for e in events), key=lambda e: e["utc"]
    )


def measure(timeline):
    marks = {e["milestone"]: e["utc"] for e in timeline if e.get("milestone")}
    missing = [m for m in MILESTONES if m not in marks]
    if missing:
        raise ValueError("no event for: " + ", ".join(missing))
    start, seen, held, back = (marks[m] for m in MILESTONES)
    return {
        "time to detect": seen - start,
        "time to contain": held - seen,
        "time to recover": back - held,
    }


if __name__ == "__main__":
    log = [
        dict(
            time="2026-12-14T21:41:00-05:00",
            source="PC02 Sysmon",
            what="many files change",
            milestone="first_activity",
        ),
        dict(
            time="2026-12-15T02:49:10+00:00",
            source="Wazuh",
            what="alert, severity 12",
            milestone="detected",
        ),
        dict(
            time="2026-12-15T03:08:00+00:00",
            source="FW01",
            what="PC02 is isolated",
            milestone="contained",
        ),
        dict(
            time="2026-12-15T07:30:00+00:00",
            source="backup",
            what="files are restored",
            milestone="recovered",
        ),
    ]
    timeline = build(log)
    for e in timeline:
        print(
            e["utc"].strftime("%Y-%m-%d %H:%M:%SZ"), f"{e['source']:12}", e["what"]
        )
    for name, value in measure(timeline).items():
        print(f"{name:16} {value}")
