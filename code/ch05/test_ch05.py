from datetime import date
from access_review import review

T = date(2026, 12, 28)
S = {"a": "support"}
OK = dict(email="a", role="support", mfa="passkey", kind="human", last_login=T)


def test_clean():
    assert review(S, [OK], T) == []


def test_leaver():
    assert review({}, [OK], T) == [("a", "account of a person who left")]


def test_role_and_mfa():
    assert len(review(S, [{**OK, "role": "admin", "mfa": "sms"}], T)) == 2


def test_service_owner():
    assert (
        review(S, [dict(email="j", kind="service", owner="gone")], T)[0][0] == "j"
    )


def test_idle():
    assert (
        "no login" in review(S, [{**OK, "last_login": date(2026, 1, 1)}], T)[0][1]
    )
