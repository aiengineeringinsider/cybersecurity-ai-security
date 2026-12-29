"""Find gaps in a breach timeline (CSV: time,action,technique,source,prevent,detect)."""
import csv
import re
import sys

TECHNIQUE = re.compile(r"^T\d{4}(\.\d{3})?$")
REQUIRED = ("time", "action", "source", "prevent", "detect")


def find_gaps(rows):
    gaps = []
    for number, row in enumerate(rows, start=1):
        for field in REQUIRED:
            if not (row.get(field) or "").strip():
                gaps.append(f"step {number}: no {field}")
        if not TECHNIQUE.match((row.get("technique") or "").strip()):
            gaps.append(f"step {number}: technique ID is missing or incorrect")
    return gaps


if __name__ == "__main__":
    with open(sys.argv[1], newline="", encoding="utf-8") as handle:
        problems = find_gaps(list(csv.DictReader(handle)))
    print("\n".join(problems) or "No gaps found.")
    sys.exit(1 if problems else 0)
