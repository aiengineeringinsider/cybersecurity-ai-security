"""Rank findings by exposure and evidence of use, then by severity."""


def priority(f):
    """f: exposed, kev (bool), epss (0-1), cvss (0-10), critical_asset (bool)."""
    if f["kev"] and f["exposed"]:
        return 1, 3, "used in attacks and reachable from the internet"
    if f["kev"] or (f["exposed"] and f["epss"] >= 0.10):
        return 2, 14, "used in attacks, or reachable and likely"
    if f["cvss"] >= 7 and (f["exposed"] or f["critical_asset"]):
        return 3, 30, "severe, on a system that matters"
    return 4, 90, "normal patch cycle"


def plan(findings):
    rows = [(*priority(f), f) for f in findings]
    return sorted(rows, key=lambda r: (r[0], -r[3]["epss"], -r[3]["cvss"]))


FINDINGS = [
    dict(
        id="A",
        host="reports (internal)",
        cvss=9.8,
        epss=0.01,
        kev=False,
        exposed=False,
        critical_asset=False,
    ),
    dict(
        id="B",
        host="vpn gateway",
        cvss=7.5,
        epss=0.62,
        kev=True,
        exposed=True,
        critical_asset=True,
    ),
    dict(
        id="C",
        host="web shop",
        cvss=6.1,
        epss=0.24,
        kev=False,
        exposed=True,
        critical_asset=True,
    ),
    dict(
        id="D",
        host="ledger database",
        cvss=8.1,
        epss=0.02,
        kev=False,
        exposed=False,
        critical_asset=True,
    ),
]
if __name__ == "__main__":
    for level, days, why, f in plan(FINDINGS):
        print(
            f"P{level} within {days:2} days  {f['id']} {f['host']:19} CVSS {f['cvss']}  {why}"
        )
