"""Solutions for the practice exercises and the Tidewell Case. Run: python3 solutions.py"""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean, pstdev

DATA = Path(__file__).parent / "data"


def rows(name):
    with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def when(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def methods_by_role():
    role = {r["user"]: r["role"] for r in rows("staff")}
    count = defaultdict(Counter)
    for r in rows("login"):
        if r["result"] == "ok" and r["user"] in role:
            count["it" if role[r["user"]].startswith("it") else "others"][r["method"]] += 1
    return {group: dict(c) for group, c in count.items()}


def new_devices():
    return [(r["time"], r["user"], r["country"]) for r in rows("login") if r["device"] == "new" and r["result"] == "ok"]


def beacons(minimum=50, limit=0.1):
    times = defaultdict(list)
    for r in rows("conn"):
        times[r["src"], r["dst"]].append(when(r["time"]))
    found = []
    for pair, seen in times.items():
        gaps = [(b - a).total_seconds() for a, b in zip(sorted(seen), sorted(seen)[1:])]
        if len(seen) >= minimum and pstdev(gaps) / mean(gaps) < limit:
            found.append((*pair, len(seen), round(mean(gaps))))
    return sorted(found)


def office_starts_shell():
    office = {"winword.exe", "excel.exe", "outlook.exe"}
    return [r for r in rows("process") if r["parent"] in office and r["image"] in {"powershell.exe", "cmd.exe"}]


def backup_sources():
    return dict(Counter(r["src"] for r in rows("login") if r["user"] == "svc-backup"))


def outbound(source, target):
    return sum(int(r["bytes_out"]) for r in rows("conn") if (r["src"], r["dst"]) == (source, target))


def rank(findings):
    def points(f):
        return (int(f["kev"]) * 4 + int(f["exposed"]) * 2 + int(f["critical_asset"]) + (float(f["epss"]) >= 0.1) * 2, float(f["cvss"]))
    return sorted(findings, key=points, reverse=True)


def agent_decisions():
    return dict(Counter(r["decision"].split(":")[0] for r in rows("agent")))


def timeline():
    events = [(r["time"], "login", f"{r['user']} from {r['country']}, {r['method']}, new device") for r in rows("login")
              if r["device"] == "new" and r["result"] == "ok"]
    events += [(r["time"], "change", f"{r['actor']}: {r['action']} ({r['detail']})") for r in rows("change")]
    events += [(r["time"], "process", f"{r['host']}: {r['parent']} started {r['image']}") for r in rows("process")
               if r["host"] == "PC39" and r["parent"] in ("outlook.exe", "winword.exe", "powershell.exe")]
    wrong = [r for r in rows("login") if r["user"] == "svc-backup" and r["src"] != "10.10.10.12"]
    events.append((wrong[0]["time"], "login", f"svc-backup from {wrong[0]['src']}, {len(wrong)} servers"))
    drop = [r for r in rows("conn") if r["dst"] == "198.51.100.200"]
    events.append((drop[0]["time"], "conn", f"{drop[0]['src']} sends data out, {len(drop)} transfers"))
    return sorted(events)


if __name__ == "__main__":
    print("login methods:", methods_by_role())
    print("new devices:", new_devices())
    print("regular connections:", beacons())
    print("Office starts a shell:", len(office_starts_shell()), "of",
          sum(r["image"] == "powershell.exe" for r in rows("process")), "PowerShell starts")
    print("svc-backup sources:", backup_sources())
    print("bytes out:", outbound("10.10.10.7", "198.51.100.200"))
    ranked = rank(rows("findings"))
    print("first:", [f["id"] for f in ranked[:4]], "F403 is number", [f["id"] for f in ranked].index("F403") + 1)
    print("agent decisions:", agent_decisions())
    for event in timeline():
        print(*event, sep=" | ")
