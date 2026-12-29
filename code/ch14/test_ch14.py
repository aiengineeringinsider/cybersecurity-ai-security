import json, pathlib
from policy_check import check
def one(**k): return {"Statement": [{"Effect": "Allow", **k}]}
def test_example():
    p = json.loads(pathlib.Path(__file__).with_name("deploy-role.json").read_text())
    assert check(p) == ["statement 2: iam:PassRole on all resources can raise rights"]
def test_public(): assert "internet" in check(one(Principal="*", Action="s3:GetObject", Resource="x"))[0]
def test_public_with_condition(): assert check(one(Principal="*", Action="s3:GetObject", Resource="x", Condition={"a": 1})) == []
def test_star(): assert check(one(Action="*", Resource="*")) == ["statement 1: all actions are permitted"]
def test_deny_ignored(): assert check({"Statement": {"Effect": "Deny", "Action": "*", "Resource": "*"}}) == []
def test_pattern_and_case():
    for action in ("iam:Pass*", "IAM:passrole", "iam:PassRole"): assert "PassRole" in check(one(Action=action, Resource="*"))[0]
