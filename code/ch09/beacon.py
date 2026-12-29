"""Find regular connections (possible beacons) in Zeek conn.log records."""

import random
import statistics
from collections import defaultdict


def find_beacons(records, min_count=20, max_spread=0.15):
    """records: (time, source, destination, bytes). Spread = deviation / median gap."""
    flows = defaultdict(list)
    for when, source, destination, size in records:
        flows[source, destination].append((when, size))
    results = []
    for (source, destination), events in flows.items():
        if len(events) < min_count:
            continue
        times = sorted(t for t, _ in events)
        gaps = [b - a for a, b in zip(times, times[1:])]
        middle = statistics.median(gaps)
        if middle < 5:  # normal page loads come in bursts
            continue
        spread = statistics.median(abs(g - middle) for g in gaps) / middle
        sizes = {size for _, size in events}
        if spread <= max_spread:
            results.append(
                (round(spread, 3), source, destination, round(middle), len(sizes))
            )
    return sorted(results)


def sample(seed=3):
    rng, rows = random.Random(seed), []
    for i in range(60):  # every 300 s, with a small random part
        rows.append(
            (i * 300 + rng.uniform(-20, 20), "10.10.20.22", "203.0.113.9", 512)
        )
    clock = 0.0
    for _ in range(200):  # a person who browses
        clock += rng.expovariate(1 / 90)
        rows.append(
            (clock, "10.10.20.21", "198.51.100.7", rng.randint(400, 90_000))
        )
    for i in range(30):  # a normal time service
        rows.append((i * 1024, "10.10.20.21", "10.10.20.10", 90))
    return rows


if __name__ == "__main__":
    print("spread  source        destination    gap(s)  sizes")
    for spread, source, destination, gap, sizes in find_beacons(sample()):
        print(f"{spread:<7} {source:13} {destination:14} {gap:<7} {sizes}")
