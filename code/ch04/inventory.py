"""Turn a list of keys and certificates into a post-quantum migration order."""

from datetime import date

BROKEN_BY_QUANTUM = ("RSA", "ECDSA", "ECDH", "X25519", "ED25519", "DH")
QUANTUM_YEAR = 2035  # a planning date, not a prediction


def needs_change(item):
    parts = item["algorithm"].upper().replace("-", " ").split()
    if any("MLKEM" in p or "MLDSA" in p for p in parts):
        return False
    return any(p.startswith(BROKEN_BY_QUANTUM) for p in parts)


def urgency(item, today):
    """Data that must stay secret after the planning date is at risk now, if it can be recorded."""
    secret_until = today.year + item["secret_years"]
    if item["use"] == "key exchange" and secret_until > QUANTUM_YEAR:
        return "1 now: recorded data can be read later"
    if (
        item["use"] == "signature"
        and item["life_years"] + today.year > QUANTUM_YEAR
    ):
        return "2 next: the signature must stay valid for a long time"
    return "3 planned: change it in the normal cycle"


def plan(items, today):
    return sorted((urgency(i, today), i["name"]) for i in items if needs_change(i))


ITEMS = [
    dict(
        name="shop web TLS",
        algorithm="X25519",
        use="key exchange",
        secret_years=1,
        life_years=0,
    ),
    dict(
        name="health record API",
        algorithm="X25519",
        use="key exchange",
        secret_years=25,
        life_years=0,
    ),
    dict(
        name="VPN",
        algorithm="ECDH P-256",
        use="key exchange",
        secret_years=10,
        life_years=0,
    ),
    dict(
        name="device firmware key",
        algorithm="RSA-3072",
        use="signature",
        secret_years=0,
        life_years=15,
    ),
    dict(
        name="new admin portal",
        algorithm="X25519MLKEM768",
        use="key exchange",
        secret_years=10,
        life_years=0,
    ),
]
if __name__ == "__main__":
    for when, name in plan(ITEMS, date(2026, 12, 28)):
        print(f"{name:20} {when}")
