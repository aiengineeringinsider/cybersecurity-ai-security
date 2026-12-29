"""Estimate yearly loss as a range. Inputs are expert ranges, not measurements."""

import math
import random
import statistics

Z90 = 1.645  # a 90% interval covers the mean plus or minus 1.645 deviations


def simulate(per_year, low, high, years=100_000, seed=7):
    """per_year: expected events. low, high: 90% range for the loss of one event."""
    rng = random.Random(seed)
    mu = (math.log(low) + math.log(high)) / 2
    sigma = (math.log(high) - math.log(low)) / (2 * Z90)
    totals = []
    for _ in range(years):
        events, clock = 0, rng.expovariate(per_year)
        while clock < 1:
            events, clock = events + 1, clock + rng.expovariate(per_year)
        totals.append(sum(rng.lognormvariate(mu, sigma) for _ in range(events)))
    return sorted(totals)


def summary(totals, limit):
    return {
        "mean": statistics.fmean(totals),
        "p95": totals[int(0.95 * len(totals))],
        "chance_over_limit": sum(t > limit for t in totals) / len(totals),
    }


if __name__ == "__main__":
    before = summary(simulate(0.30, 50_000, 900_000), 250_000)
    after = summary(simulate(0.08, 50_000, 900_000), 250_000)
    for name, row in (("today", before), ("with passkeys", after)):
        print(
            f"{name:14} mean ${row['mean']:>9,.0f}  1 year in 20: ${row['p95']:>9,.0f}"
            f"  over $250,000: {row['chance_over_limit']:.1%}"
        )
