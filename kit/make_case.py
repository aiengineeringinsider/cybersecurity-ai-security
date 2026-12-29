"""Create the invented logs of the Tidewell Case. The same seed gives the same case."""
import csv
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUT = Path(__file__).parent / "data"
RNG = random.Random(2027)
START = datetime(2026, 11, 2, tzinfo=timezone.utc)  # a Monday
DAYS = 14
STAFF = {f"user{i:02}": ("support", "warehouse", "sales", "it")[i % 4] for i in range(1, 38)}
STAFF.update(ana="support", ben="finance", lea="it-admin")
PC = {name: f"PC{i:02}" for i, name in enumerate(STAFF, 1)}
IP = {name: f"10.10.20.{20 + i}" for i, name in enumerate(STAFF, 1)}
SERVERS = [f"SRV{i:02}" for i in range(1, 13)]


def at(day, hour, minute=0, second=0):
    return START + timedelta(days=day, hours=hour, minutes=minute, seconds=second)


def text(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


login, process, dns, conn, change, agent = [], [], [], [], [], []


def add_login(t, user, src, country, method, result, target="sso", device="known"):
    login.append(dict(time=text(t), user=user, src=src, country=country, method=method,
                      result=result, target=target, device=device))


def add_process(t, host, user, parent, image, line=""):
    process.append(dict(time=text(t), host=host, user=user, parent=parent, image=image, command=line))


def add_conn(t, src, dst, port, out, back):
    conn.append(dict(time=text(t), src=src, dst=dst, port=port, bytes_out=out, bytes_in=back))


def normal_life():
    sites = ["shop.tidewell.example", "mail.tidewell.example", "news.example", "maps.example",
             "supplier.example", "updates.example"]
    for day in range(DAYS):
        if day % 7 > 4:
            continue
        for user in STAFF:
            begin = at(day, 8, RNG.randint(0, 55), RNG.randint(0, 59))
            method = "passkey" if STAFF[user].startswith("it") else "code"
            if RNG.random() < 0.12:
                add_login(begin - timedelta(minutes=1), user, "198.51.100.10", "US", method, "fail")
            add_login(begin, user, "198.51.100.10", "US", method, "ok")
            for child in RNG.sample(["chrome.exe", "outlook.exe", "excel.exe", "winword.exe"], 3):
                add_process(begin + timedelta(minutes=RNG.randint(1, 60)), PC[user], user, "explorer.exe", child)
            for _ in range(RNG.randint(25, 45)):
                t = begin + timedelta(seconds=RNG.randint(60, 30_000))
                site = RNG.choice(sites)
                dns.append(dict(time=text(t), client=IP[user], query=site))
                add_conn(t, IP[user], f"192.0.2.{10 + sites.index(site)}", 443,
                         RNG.randint(400, 60_000), RNG.randint(2_000, 900_000))
        add_process(at(day, 9, 30), PC["lea"], "lea", "mmc.exe", "powershell.exe", "Get-EventLog -LogName System")
        for n, server in enumerate(SERVERS):  # the normal backup job runs from SRV12
            add_login(at(day, 1, n), "svc-backup", "10.10.10.12", "US", "key", "ok", server)
    for n in range(DAYS * 24 * 6):  # a monitoring agent: regular, and normal
        add_conn(START + timedelta(seconds=600 * n + RNG.uniform(-3, 3)), "10.10.20.21", "192.0.2.50", 443, 300, 300)
    for day in (2, 3):  # a sales person who travels, with an approved trip
        add_login(at(day, 7, 40), "user03", "203.0.113.77", "PT", "code", "ok", device="known")


def the_case():
    d, bad_ip, beacon, drop = 8, "203.0.113.140", "203.0.113.9", "198.51.100.200"
    add_login(at(d, 13, 58), "ben", bad_ip, "NL", "code", "fail", device="new")
    add_login(at(d, 14, 2, 11), "ben", bad_ip, "NL", "code", "ok", device="new")
    change.append(dict(time=text(at(d, 14, 4, 40)), actor="ben", action="mfa.device.add", detail="phone-2", src=bad_ip))
    change.append(dict(time=text(at(d, 14, 9, 5)), actor="ben", action="mail.rule.add",
                       detail="move messages with 'invoice' to RSS", src=bad_ip))
    host = PC["ben"]
    add_process(at(d, 14, 31, 20), host, "ben", "outlook.exe", "winword.exe", "supplier-form.docm")
    add_process(at(d, 14, 31, 52), host, "ben", "winword.exe", "powershell.exe", "[removed by the authors]")
    add_process(at(d, 14, 33, 7), host, "ben", "powershell.exe", "schtasks.exe", "/create /tn OfficeSync /sc minute /mo 5")
    dns.append(dict(time=text(at(d, 14, 33, 10)), client=IP["ben"], query="cdn-sync.example"))
    t = at(d, 14, 33, 12)
    while t < at(d + 2, 9, 41):  # stops when the PC is isolated
        add_conn(t, IP["ben"], beacon, 443, 512, 512)
        t += timedelta(seconds=300 + RNG.uniform(-12, 12))
    for n, server in enumerate(SERVERS[:9]):  # the backup account, from the wrong machine
        add_login(at(d + 1, 2, 10 + 2 * n), "svc-backup", IP["ben"], "US", "key", "ok", server)
    change.append(dict(time=text(at(d + 1, 2, 40)), actor="svc-backup", action="log.retention.set", detail="SRV07: 1 day", src=IP["ben"]))
    for n in range(8):
        add_conn(at(d + 1, 3, 5 * n), "10.10.10.7", drop, 443, 275_000_000 + n, 9_000)
    add_login(at(d + 2, 9, 12), "ben", bad_ip, "NL", "code", "ok", device="new")
    change.append(dict(time=text(at(d + 2, 9, 41)), actor="lea", action="host.isolate", detail=host, src=IP["lea"]))


def agent_life():
    owners = {str(1000 + i): user for i, user in enumerate(["c%03d" % n for n in range(300)])}
    for n in range(900):
        t = START + timedelta(seconds=RNG.randint(0, DAYS * 86400))
        order = RNG.choice(list(owners))
        tool = RNG.choices(["read_order", "draft_reply", "refund"], [6, 5, 1])[0]
        ok = not (tool == "refund" and RNG.random() < 0.25)
        agent.append(dict(time=text(t), session=f"s{n:04}", customer=owners[order], tool=tool, order=order,
                          amount=RNG.randint(5, 50) if tool == "refund" else 0,
                          decision="allow" if ok else "wait: a second person must approve"))
    for n in range(14):  # hidden instructions in one ticket
        agent.append(dict(time=text(at(11, 16, 3, 4 * n)), session="s-7731", customer="c042", tool="read_order",
                          order=str(1100 + n), amount=0, decision="deny: not permitted for this user"))
    agent.append(dict(time=text(at(11, 16, 4, 10)), session="s-7731", customer="c042", tool="refund",
                      order="1042", amount=4800, decision="deny: not permitted for this user"))


def scan():
    hosts = [("vpn-gateway", 1, 1), ("web-shop", 1, 1), ("mail-relay", 1, 0), ("ledger-db", 0, 1), ("old-reports", 0, 0)]
    hosts += [(s, 0, int(i < 4)) for i, s in enumerate(SERVERS)] + [(p, 0, 0) for p in PC.values()]
    rows = []
    for n in range(1, 401):
        host, exposed, critical = RNG.choice(hosts)
        cvss = round(min(10, max(2.0, RNG.gauss(6.9, 1.7))), 1)
        rows.append(dict(id=f"F{n:03}", host=host, cvss=cvss, epss=round(min(0.95, RNG.expovariate(40)), 3),
                         kev=0, exposed=exposed, critical_asset=critical))
    rows += [dict(id="F401", host="vpn-gateway", cvss=7.2, epss=0.71, kev=1, exposed=1, critical_asset=1),
             dict(id="F402", host="web-shop", cvss=6.4, epss=0.33, kev=0, exposed=1, critical_asset=1),
             dict(id="F403", host="old-reports", cvss=9.9, epss=0.004, kev=0, exposed=0, critical_asset=0),
             dict(id="F404", host="mail-relay", cvss=5.8, epss=0.52, kev=1, exposed=1, critical_asset=0)]
    RNG.shuffle(rows)
    return rows


def save(name, rows):
    rows = sorted(rows, key=lambda r: r["time"]) if "time" in rows[0] else rows
    with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    normal_life(), the_case(), agent_life()
    tables = dict(login=login, process=process, dns=dns, conn=conn, change=change, agent=agent, findings=scan(),
                  staff=[dict(user=u, role=r, pc=PC[u], ip=IP[u]) for u, r in STAFF.items()])
    print(json.dumps({name: save(name, rows) for name, rows in tables.items()}))
