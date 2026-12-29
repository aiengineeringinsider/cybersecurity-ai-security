import pytest
from gateway import TOOLS, Gateway, Session
R = {"order": "1001", "amount": 20}
class Clock:
    now = 50
    def __call__(self): return self.now
def setup(expires=10_000):
    clock = Clock(); return Gateway(TOOLS, {"lea", "ana"}, clock), Session("ana", expires), clock
def test_own_only():
    g, s, _ = setup(); assert "not permitted" in g.request(s, "read_order", {"order": "1002"})
def test_needs_approval_and_uses_it_once():
    g, s, _ = setup(); assert g.request(s, "refund", R).startswith("wait")
    g.approve("lea", "ana", "refund", R); assert g.request(s, "refund", R) == "allow"
def test_invented_or_own_approver():
    g, s, _ = setup()
    for person in ("anyone", "ana"):
        with pytest.raises(PermissionError): g.approve(person, "ana", "refund", R)
def test_approval_is_for_the_exact_call():
    g, s, _ = setup(); g.approve("lea", "ana", "refund", R)
    assert g.request(s, "refund", {**R, "amount": 21}).startswith("wait")
def test_approval_ends():
    g, s, c = setup(); g.approve("lea", "ana", "refund", R); c.now += 601
    assert g.request(s, "refund", R).startswith("wait")
def test_new_session_does_not_reset_the_limit():
    g, s, _ = setup(); g.approve("lea", "ana", "refund", R); assert g.request(s, "refund", R) == "allow"
    g.approve("lea", "ana", "refund", R); assert "limit" in g.request(Session("ana", 10_000), "refund", R)
@pytest.mark.parametrize("bad", [{}, {"order": "1001"}, {"order": ["1001"], "amount": 5}, None, {"order": "1001", "amount": object()}])
def test_broken_requests_are_refused_and_logged(bad):
    g, s, _ = setup(); assert g.request(s, "refund", bad).startswith("deny"); assert len(g.log) == 1
@pytest.mark.parametrize("amount", [0, -5, 51, 5000, "20", True, float("nan"), 1.5])
def test_strange_amounts(amount):
    g, s, _ = setup(); assert g.request(s, "refund", {**R, "amount": amount}).startswith("deny")
def test_expired():
    g, s, _ = setup(10); assert "expired" in g.request(s, "read_order", {"order": "1001"})
def test_stop():
    g, s, _ = setup(); g.stopped = True; assert "stop" in g.request(s, "read_order", {"order": "1001"})
