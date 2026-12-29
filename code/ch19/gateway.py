"""A tool gateway for agents. The policy is normal code, outside the model."""

import hashlib
import json
import time
from dataclasses import dataclass


@dataclass
class Tool:
    risk: str  # "read", "undoable", or "final"
    limit_per_hour: int
    check: object  # function(user, args) -> True if permitted


@dataclass
class Session:
    user: str
    expires: float


def call_id(user, name, args):
    """One value for exactly this call. If one character changes, the value changes."""
    text = json.dumps([user, name, args], sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()


class Gateway:
    def __init__(self, tools, approvers, clock=time.time):
        self.tools, self.approvers, self.clock = tools, set(approvers), clock
        self.calls, self.approvals, self.log, self.stopped = {}, {}, [], False

    def approve(self, person, user, name, args, minutes=10):
        """The approval page calls this after its own login. The agent has no way to call it."""
        if person not in self.approvers or person == user:
            raise PermissionError(f"{person} cannot approve this call")
        key = call_id(user, name, args)
        self.approvals[key] = (person, self.clock() + 60 * minutes)

    def request(self, session, name, args):
        try:
            decision = self._decide(session, name, args)
        except Exception as error:  # a broken request is refused and recorded
            decision = f"deny: bad request ({type(error).__name__})"
        self.log.append((self.clock(), session.user, name, repr(args), decision))
        if decision == "allow":
            self.calls.setdefault((session.user, name), []).append(self.clock())
        return decision

    def _decide(self, session, name, args):
        now = self.clock()
        if self.stopped:
            return "deny: stop switch"
        if now >= session.expires:
            return "deny: session expired"
        tool = self.tools.get(name)
        if tool is None:
            return "deny: unknown tool"
        if not tool.check(session.user, args):
            return "deny: not permitted for this user"
        # the count belongs to the user, so a new session does not reset it
        recent = [t for t in self.calls.get((session.user, name), []) if now - t < 3600]
        if len(recent) >= tool.limit_per_hour:
            return "deny: limit reached"
        if tool.risk == "final":
            person, valid_until = self.approvals.pop(
                call_id(session.user, name, args), (None, 0)
            )
            if now >= valid_until:
                return "wait: a second person must approve"
        return "allow"


ORDERS = {"1001": "ana", "1002": "ben"}


def own_order(user, args):
    return ORDERS.get(args["order"]) == user


def small_refund(user, args):
    amount = args["amount"]
    return own_order(user, args) and type(amount) is int and 0 < amount <= 50


TOOLS = {
    "read_order": Tool("read", 60, own_order),
    "refund": Tool("final", 1, small_refund),
}
if __name__ == "__main__":
    gate = Gateway(TOOLS, approvers={"lea"})
    ana, refund = Session("ana", time.time() + 600), {"order": "1001", "amount": 20}
    steps = [
        ("read_order", {"order": "1001"}),
        ("read_order", {"order": "1002"}),  # another customer
        ("refund", {"order": "1001", "amount": 5000}),
        ("refund", {"order": "1001"}),  # the amount is missing
        ("refund", refund),
        "approve",
        ("refund", refund),
        ("refund", refund),
        ("send_mail", {"to": "x@evil.example"}),
    ]
    for step in steps:
        if step == "approve":
            gate.approve("lea", "ana", "refund", refund)
            print("-- lea approves exactly this refund")
        else:
            print(f"{step[0]:11} {str(step[1]):34} {gate.request(ana, *step)}")
