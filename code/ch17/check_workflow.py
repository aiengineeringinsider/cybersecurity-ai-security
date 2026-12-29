"""Find risky settings in GitHub Actions workflow files."""

import re
import sys
from pathlib import Path

import yaml

FULL_HASH = re.compile(r"@[0-9a-f]{40}$")
USER_TEXT = re.compile(
    r"\$\{\{\s*github\.(event\.\S*(title|body|ref|label)|head_ref)"
)


def check(text):
    flow = yaml.safe_load(text)
    problems = []
    triggers = flow.get(True, flow.get("on", {}))  # YAML 1.1 reads "on" as True
    if "pull_request_target" in triggers:
        problems.append("pull_request_target gives secrets to code from strangers")
    if "permissions" not in flow:
        problems.append("no top-level permissions, so the token can be too strong")
    for name, job in flow.get("jobs", {}).items():
        for step in job.get("steps", []):
            uses = step.get("uses", "")
            if uses and not uses.startswith("./") and not FULL_HASH.search(uses):
                problems.append(
                    f"{name}: {uses} is not pinned to a full commit hash"
                )
            if USER_TEXT.search(step.get("run", "")):
                problems.append(
                    f"{name}: text from a user goes into a shell command"
                )
    return problems


if __name__ == "__main__":
    bad = 0
    for path in map(Path, sys.argv[1:]):
        for problem in check(path.read_text()):
            print(f"{path.name}: {problem}")
            bad += 1
    sys.exit(1 if bad else 0)
