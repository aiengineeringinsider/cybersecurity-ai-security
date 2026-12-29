import copy, pathlib, yaml
from pod_check import check
D = list(yaml.safe_load_all(pathlib.Path(__file__).with_name("shop.yaml").read_text()))
def test_good(): assert check(D) == []
def test_bad_pod():
    d = copy.deepcopy(D); c = d[0]["spec"]["template"]["spec"]["containers"][0]
    c["securityContext"] = {"privileged": True}; c["image"] = "shop:latest"
    assert len(check(d)) == 3
def test_no_policy(): assert "NetworkPolicy" in check(D[:1])[0]
