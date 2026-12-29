"""Calculate the four dashboard panels from login.csv, to compare them with Splunk."""
import csv
from collections import Counter
from pathlib import Path

LOGIN = Path(__file__).parents[2] / "kit" / "data" / "login.csv"


def panels(path=LOGIN):
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    failed = [r for r in rows if r["result"] == "fail"]
    return {
        "failed logins per day": dict(sorted(Counter(r["time"][:10] for r in failed).items())),
        "most failures by user": Counter(r["user"] for r in failed).most_common(5),
        "logins from a new device": [(r["time"], r["user"], r["country"], r["result"])
                                     for r in rows if r["device"] == "new"],
        "sources of svc-backup": dict(Counter(r["src"] for r in rows if r["user"] == "svc-backup")),
    }


if __name__ == "__main__":
    for name, values in panels().items():
        print(name)
        for value in (values.items() if isinstance(values, dict) else values):
            print("  ", *value)
