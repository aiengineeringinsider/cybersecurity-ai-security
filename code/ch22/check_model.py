"""Reject a threat model that has a ranked threat without a control, owner, or test."""

import sys

import yaml


def review(model, top=10):
    ranked = sorted(
        model["threats"], key=lambda t: t["likelihood"] * t["impact"], reverse=True
    )
    problems = []
    for threat in ranked[:top]:
        for field in ("control", "owner", "test"):
            if not threat.get(field):
                problems.append(f"{threat['id']}: no {field}")
    crossings = {f["id"] for f in model["flows"] if f["from_zone"] != f["to_zone"]}
    covered = {t["flow"] for t in model["threats"]}
    problems += [
        f"{flow}: crosses a boundary, but has no threat"
        for flow in sorted(crossings - covered)
    ]
    return problems


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as handle:
        found = review(yaml.safe_load(handle))
    print("\n".join(found) or "The threat model is complete.")
    sys.exit(1 if found else 0)
