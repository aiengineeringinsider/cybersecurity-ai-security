"""Compare the staff list with real accounts. Find access that should not exist."""

from datetime import date


def review(staff, accounts, today, idle_days=60):
    """staff: {email: role}. accounts: dicts with email, role, mfa, last_login, kind."""
    findings = []
    for a in accounts:
        who = a["email"]
        if a["kind"] == "service":
            if not a.get("owner") or a["owner"] not in staff:
                findings.append((who, "service account without a current owner"))
            continue
        if who not in staff:
            findings.append((who, "account of a person who left"))
            continue
        if a["role"] != staff[who]:
            findings.append((who, f"role is {a['role']}, should be {staff[who]}"))
        if a["mfa"] not in ("passkey", "fido2"):
            findings.append((who, f"login method {a['mfa']} can be phished"))
        if (today - a["last_login"]).days > idle_days:
            findings.append((who, "no login for more than %d days" % idle_days))
    return findings


if __name__ == "__main__":
    staff = {"ana@tidewell.example": "support", "ben@tidewell.example": "finance"}
    accounts = [
        dict(
            email="ana@tidewell.example",
            role="admin",
            mfa="passkey",
            kind="human",
            last_login=date(2026, 12, 20),
        ),
        dict(
            email="ben@tidewell.example",
            role="finance",
            mfa="sms",
            kind="human",
            last_login=date(2026, 12, 21),
        ),
        dict(
            email="old@tidewell.example",
            role="admin",
            mfa="totp",
            kind="human",
            last_login=date(2026, 6, 1),
        ),
        dict(
            email="backup-job",
            role="backup",
            mfa="none",
            kind="service",
            owner="old@tidewell.example",
            last_login=date(2026, 12, 28),
        ),
    ]
    for account, problem in review(staff, accounts, date(2026, 12, 28)):
        print(f"{account:22} {problem}")
