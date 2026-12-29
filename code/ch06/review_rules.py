"""Review firewall rules: too wide, no reason, or hidden by an earlier rule."""

from ipaddress import ip_network


def covers(first, second):
    """True if every packet of the second rule already matches the first rule."""

    def inside(a, b):
        return ip_network(b).subnet_of(ip_network(a))

    port = first["port"] in ("any", second["port"])
    return (
        inside(first["src"], second["src"])
        and inside(first["dst"], second["dst"])
        and port
    )


def review(rules):
    findings = []
    for i, rule in enumerate(rules):
        wide = [k for k in ("src", "dst") if ip_network(rule[k]).prefixlen == 0]
        if rule["action"] == "allow" and (wide or rule["port"] == "any"):
            findings.append(
                (
                    rule["id"],
                    "allows "
                    + ", ".join(wide + ["any port"] * (rule["port"] == "any")),
                )
            )
        if not rule.get("reason"):
            findings.append((rule["id"], "has no reason"))
        for earlier in rules[:i]:
            if covers(earlier, rule):
                findings.append(
                    (rule["id"], f"never matches, because {earlier['id']} is first")
                )
                break
    if rules[-1]["action"] != "deny" or not covers(
        rules[-1], dict(src="0.0.0.0/0", dst="0.0.0.0/0", port="any")
    ):
        findings.append(("end", "no final rule that denies all"))
    return findings


RULES = [
    dict(
        id="R1",
        src="10.10.20.0/24",
        dst="10.10.30.10/32",
        port=443,
        action="allow",
        reason="staff use the shop",
    ),
    dict(
        id="R2",
        src="10.10.0.0/16",
        dst="10.10.10.10/32",
        port="any",
        action="allow",
        reason="logs to the SIEM",
    ),
    dict(
        id="R3",
        src="10.10.40.0/24",
        dst="10.10.10.10/32",
        port=1514,
        action="deny",
        reason="attack zone",
    ),
    dict(
        id="R4",
        src="0.0.0.0/0",
        dst="0.0.0.0/0",
        port="any",
        action="deny",
        reason="default",
    ),
]
if __name__ == "__main__":
    for rule, problem in review(RULES):
        print(rule, problem)
