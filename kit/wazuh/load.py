"""Load the shop detection into Wazuh 5.0 and test it. Needs: pip install pyyaml requests

python3 load.py https://SIEM01:9200 root-ca.pem     (asks for the password of 'admin')
"""
import getpass
import json
import pathlib
import sys
import time

import requests
import yaml

HERE = pathlib.Path(__file__).parent
CONTENT = "/_plugins/_content_manager/"
LINES = {"tidewell: login failed user=ana src=10.10.40.10": 1,
         "tidewell: login ok user=ana src=10.10.20.21": 0}


class Wazuh:
    def __init__(self, url, ca, password):
        self.url, self.web = url.rstrip("/"), requests.Session()
        self.web.auth, self.web.verify, self.web.trust_env = ("admin", password), ca, False

    def call(self, method, path, body=None):
        answer = self.web.request(method, self.url + path, json=body, timeout=60)
        data = answer.json()
        if answer.status_code >= 300:
            raise SystemExit(f"{method} {path}: {data}")
        return data


def monitor(m, minutes):
    window = {"range": {"@timestamp": {"gte": "{{period_end}}||-%dm" % minutes,
                                       "lte": "{{period_end}}", "format": "epoch_millis"}}}
    group = {"composite": {"sources": [{"key": {"terms": {"field": m["group_by"]}}}]}}
    path = {"failures": "_count"}
    if m["count"]:
        group["aggs"] = {"different": {"cardinality": {"field": m["count"]}}}
        path = {"users": "different"}
    query = {"size": 0, "aggregations": {"groups": group}, "query": {"bool": {"filter": [
        {"term": {"event.action": "authentication-failure"}},
        {"term": {"wazuh.integration.name": "tidewell-shop"}}, window]}}}
    trigger = {"name": m["name"], "severity": "2", "actions": [], "condition": {
        "buckets_path": path, "parent_bucket_path": "groups",
        "script": {"source": m["condition"], "lang": "painless"}}}
    return {"type": "monitor", "monitor_type": "bucket_level_monitor", "name": m["name"],
            "enabled": True, "schedule": {"period": {"interval": 1, "unit": "MINUTES"}},
            "inputs": [{"search": {"query": query,
                                   "indices": ["wazuh-findings-v5-applications*"]}}],
            "triggers": [{"bucket_level_trigger": trigger}]}


def monitors():
    rows = json.loads((HERE / "monitors.json").read_text())
    return [monitor(m, minutes) for m, minutes in zip(rows, (5, 60))]


def move(w, space, root=None):
    """Move all changes from draft to test, or from test to custom."""
    if root:
        found = w.call("GET", "/wazuh-threatintel-policies/_search?q=space.name:draft")
        policy = found["hits"]["hits"][0]["_source"]["document"]
        policy.pop("id")
        policy["root_decoder"] = policy["root_decoder"] or root
        policy["metadata"]["description"] = f"Changed at {time.time():.0f}"
        w.call("PUT", CONTENT + "policy/draft", {"resource": policy})
    changes = w.call("GET", f"{CONTENT}promote?space={space}")["changes"]
    w.call("POST", CONTENT + "promote", {"space": space, "changes": changes})


def matched(w, shop, line):
    for _ in range(10):
        result = w.call("POST", CONTENT + "logtest", {
            "integration": shop, "space": "test", "queue": 1, "event": line,
            "location": "/var/log/shop.log", "trace_level": "NONE"})["message"]
        if result["detection"]["status"] == "success":
            return result["detection"]["rules_matched"]
        # A new server reloads its content once and drops the test space. Send it again.
        time.sleep(15)
        move(w, "draft", root=True)
    raise SystemExit(f"The server cannot test the line: {result}")


def wait_until_ready(w):
    """A new server needs some minutes to install its own content."""
    for _ in range(40):
        drafts = w.call("GET", "/wazuh-threatintel-policies/_count?ignore_unavailable=true&q=space.name:draft")
        rules = w.call("GET", "/wazuh-threatintel-rules/_count?ignore_unavailable=true&q=space.name:standard")
        if drafts["count"] and rules["count"]:
            return
        time.sleep(10)
    raise SystemExit("The server has no content yet. Read its log.")


def main(url, ca):
    w = Wazuh(url, ca, getpass.getpass("Password of admin: "))
    wait_until_ready(w)
    # 1. Create the integration, the decoder, and the rule in the draft space.
    about = {"title": "tidewell-shop", "description": "Shop application", "author": "Tidewell"}
    shop = w.call("POST", CONTENT + "integrations", {"resource": {
        "metadata": about, "enabled": True, "category": "applications"}})["message"]
    ids = {}
    for kind in ("decoder", "rule"):
        resource = yaml.safe_load((HERE / f"{kind}.yml").read_text())
        body = {"integration": shop, "resource": resource}
        ids[kind] = w.call("POST", f"{CONTENT}{kind}s", body)["message"]
    # 2. The draft policy needs a first decoder. Without it, step 3 fails.
    move(w, "draft", root=ids["decoder"])
    # 3. Send example lines through the test space.
    for line, expected in LINES.items():
        got = matched(w, shop, line)
        print("ok  " if got == expected else "FAIL", got, "rule matched:", line)
        if got != expected:
            raise SystemExit("Repair the content before you continue.")
    # 4. Move it to the custom space, which handles live events, and add the monitors.
    move(w, "test")
    for m in monitors():
        w.call("POST", "/_plugins/_alerting/monitors", m)
    print("Live. Now add the integration to a detector in the dashboard.")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
