"""Hunt by rarity: which parent and child program pairs exist on few hosts?"""

from collections import defaultdict


def rare_pairs(events, hosts_total, max_share=0.05):
    """events: (host, user, parent, child). Returns pairs on at most 5% of hosts."""
    where = defaultdict(set)
    for host, user, parent, child in events:
        where[parent.lower(), child.lower()].add((host, user))
    rows = []
    for (parent, child), places in where.items():
        hosts = {h for h, _ in places}
        if len(hosts) / hosts_total <= max_share:
            rows.append((len(hosts), parent, child, sorted(places)))
    return sorted(rows)


def fan_out(logins, window=3600, limit=5):
    """logins: (time, account, target). Accounts that reach many hosts in one hour."""
    by_account = defaultdict(list)
    for when, account, target in logins:
        by_account[account].append((when, target))
    found = []
    for account, rows in by_account.items():
        rows.sort()
        most = max(
            len({t for w, t in rows if start <= w < start + window})
            for start, _ in rows
        )
        if most >= limit:
            found.append((most, account))
    return sorted(found, reverse=True)


if __name__ == "__main__":
    events = [
        (f"PC{i:02}", "user", "explorer.exe", "chrome.exe") for i in range(100)
    ]
    events += [
        (f"PC{i:02}", "user", "outlook.exe", "winword.exe") for i in range(80)
    ]
    events += [("PC22", "ben", "winword.exe", "powershell.exe")]
    events += [("PC07", "it-lea", "mmc.exe", "powershell.exe")]
    for count, parent, child, places in rare_pairs(events, 100):
        print(count, parent, "->", child, places)
    logins = [(i * 60, "svc-backup", f"SRV{i:02}") for i in range(12)] + [
        (0, "ana", "PC01"),
        (90, "ana", "SRV01"),
    ]
    print(fan_out(logins))
