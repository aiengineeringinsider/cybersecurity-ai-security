"""Keep a chain of custody: hash evidence, link the entries, and find changes."""

import hashlib
import json
from datetime import datetime, timezone


def file_hash(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def entry_hash(entry):
    body = {k: v for k, v in entry.items() if k != "link"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def add(log, person, action, path, when=None):
    entry = {
        "when": (when or datetime.now(timezone.utc)).isoformat(),
        "person": person,
        "action": action,
        "file": str(path),
        "sha256": file_hash(path),
        "previous": log[-1]["link"] if log else "start",
    }
    entry["link"] = entry_hash(entry)
    log.append(entry)
    return entry


def verify(log):
    problems, previous, first = [], "start", {}
    for number, entry in enumerate(log, 1):
        if entry["previous"] != previous or entry["link"] != entry_hash(entry):
            problems.append(f"entry {number}: the log was changed")
        original = first.setdefault(entry["file"], entry["sha256"])
        if entry["sha256"] != original:
            problems.append(f"entry {number}: {entry['file']} is not the original")
        previous = entry["link"]
    return problems
