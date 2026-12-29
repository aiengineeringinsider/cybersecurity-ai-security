"""Check Kubernetes manifests for the settings that matter most."""

import sys

import yaml


def check(documents):
    docs = [d for d in documents if d]
    problems = []
    for d in docs:
        if d["kind"] not in ("Deployment", "StatefulSet", "DaemonSet"):
            continue
        name, pod = d["metadata"]["name"], d["spec"]["template"]["spec"]
        for flag in ("hostNetwork", "hostPID", "hostIPC"):
            if pod.get(flag):
                problems.append(f"{name}: {flag} shares the node with the pod")
        if any("hostPath" in v for v in pod.get("volumes", [])):
            problems.append(f"{name}: hostPath opens the disk of the node")
        if pod.get("automountServiceAccountToken") is not False:
            problems.append(f"{name}: an API token is mounted")
        for c in pod["containers"]:
            s = c.get("securityContext", {})
            if s.get("privileged"):
                problems.append(
                    f"{name}/{c['name']}: privileged is almost the same as root on the node"
                )
            if s.get("allowPrivilegeEscalation") is not False:
                problems.append(
                    f"{name}/{c['name']}: privilege escalation is permitted"
                )
            if not (
                s.get("runAsNonRoot")
                or pod.get("securityContext", {}).get("runAsNonRoot")
            ):
                problems.append(f"{name}/{c['name']}: can run as root")
            if "@sha256:" not in c["image"]:
                problems.append(f"{name}/{c['name']}: image has no digest")
    if not any(d["kind"] == "NetworkPolicy" for d in docs):
        problems.append("no NetworkPolicy, so each pod can reach each pod")
    return problems


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as handle:
        found = check(yaml.safe_load_all(handle))
    print("\n".join(found) or "All checks passed.")
    sys.exit(1 if found else 0)
