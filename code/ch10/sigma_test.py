"""Run a small subset of Sigma on test events, so that each rule has unit tests."""

import re

import yaml


def field_match(event, key, wanted):
    name, _, how = key.partition("|")
    value = str(event.get(name, "")).lower()
    options = [
        str(w).lower() for w in (wanted if isinstance(wanted, list) else [wanted])
    ]
    test = {
        "": lambda w: value == w,
        "contains": lambda w: w in value,
        "endswith": value.endswith,
        "startswith": value.startswith,
    }[how]
    return any(test(w) for w in options)


def matches(rule, event):
    detection = dict(rule["detection"])
    condition = detection.pop("condition")
    truth = {
        name: all(field_match(event, k, v) for k, v in block.items())
        for name, block in detection.items()
    }
    words = re.findall(r"[()]|\w+", condition)
    for word in words:
        if word not in truth and word not in ("and", "or", "not", "(", ")"):
            raise ValueError(f"unknown word in condition: {word}")
    return bool(
        eval(" ".join(str(truth.get(w, w)) for w in words))
    )  # only True, False, and, or, not


def load(path):
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle)
