"""Count failed requests per address from a web log. Bad lines are counted, not hidden."""
import re
from collections import Counter

LINE = re.compile(r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<request>[^"]*)" (?P<status>\d{3}) ')


def failed_by_address(lines, codes=("401", "403")):
    failed, unreadable = Counter(), 0
    for line in lines:          # one line at a time, so the file can be large
        match = LINE.match(line)
        if not match:
            unreadable += 1
        elif match["status"] in codes:
            failed[match["ip"]] += 1
    return failed, unreadable
