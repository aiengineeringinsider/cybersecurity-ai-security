"""The k most active addresses in a rolling time window."""
from collections import Counter, deque


class TopSources:
    def __init__(self, window_seconds=300):
        self.window = window_seconds
        self.events = deque()   # (time, address), oldest first
        self.counts = Counter()

    def add(self, now, address):
        self.events.append((now, address))
        self.counts[address] += 1
        while self.events and self.events[0][0] <= now - self.window:
            _, old = self.events.popleft()
            self.counts[old] -= 1
            if self.counts[old] == 0:
                del self.counts[old]  # memory follows the window, not the day

    def top(self, k):
        return self.counts.most_common(k)
