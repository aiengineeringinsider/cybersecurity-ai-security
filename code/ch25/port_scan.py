"""Find a source that touches many different ports or hosts in a short time."""
from collections import defaultdict


def scanners(records, window=60, limit=20):
    """records: (time, source, target, port), sorted by time."""
    recent, found = defaultdict(list), {}
    for time, source, target, port in records:
        kept = [r for r in recent[source] if r[0] > time - window]
        kept.append((time, target, port))
        recent[source] = kept
        different = len({(t, p) for _, t, p in kept})
        if different >= limit:
            found[source] = max(found.get(source, 0), different)
    return found
