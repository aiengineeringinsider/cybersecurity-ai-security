"""Find dangerous statements in AWS IAM and bucket policies (JSON)."""

import json
import sys
from fnmatch import fnmatchcase

POWERFUL = {
    "iam:PassRole",
    "iam:CreateAccessKey",
    "iam:AttachUserPolicy",
    "iam:PutUserPolicy",
    "iam:UpdateAssumeRolePolicy",
    "sts:AssumeRole",
}


def as_list(value):
    return value if isinstance(value, list) else [value]


def check(policy):
    problems = []
    for i, s in enumerate(as_list(policy["Statement"]), 1):
        if s.get("Effect") != "Allow":
            continue
        actions, resources = as_list(s.get("Action", [])), as_list(
            s.get("Resource", [])
        )
        principal = s.get("Principal")
        if principal in ("*", {"AWS": "*"}) and not s.get("Condition"):
            problems.append(f"statement {i}: anyone on the internet is permitted")
        if "*" in actions:
            problems.append(f"statement {i}: all actions are permitted")
        elif any(a.endswith(":*") for a in actions) and "*" in resources:
            problems.append(f"statement {i}: full service access on all resources")
        # IAM ignores upper and lower case, and permits patterns such as iam:Pass*
        risky = sorted(p for p in POWERFUL if any(fnmatchcase(p.lower(), a.lower()) for a in actions if ":" in a and not a.endswith(":*")))
        if risky and "*" in resources:
            problems.append(
                f"statement {i}: {', '.join(risky)} on all resources can raise rights"
            )
        if "NotAction" in s:
            problems.append(
                f"statement {i}: NotAction permits every action that is not listed"
            )
    return problems


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as handle:
        found = check(json.load(handle))
    print("\n".join(found) or "No dangerous statement found.")
    sys.exit(1 if found else 0)
