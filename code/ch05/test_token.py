import time, types
import jwt, pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from token_check import TokenChecker
KEY, OTHER = (rsa.generate_private_key(public_exponent=65537, key_size=2048) for _ in range(2))
KEYS = types.SimpleNamespace(get_signing_key_from_jwt=lambda t: types.SimpleNamespace(key=KEY.public_key()))
CHECK = TokenChecker("https://id.example/realms/tidewell", "shop", KEYS)
def token(key=KEY, alg="RS256", **change):
    now = int(time.time())
    base = dict(iss=CHECK.issuer, aud="shop", sub="1", iat=now, exp=now + 300, realm_access={"roles": ["finance"]})
    return jwt.encode({**base, **change}, key, algorithm=alg)
def test_good(): assert CHECK.has_role(token(), "finance") and not CHECK.has_role(token(), "admin")
@pytest.mark.parametrize("bad", [token(aud="other-app"), token(exp=int(time.time()) - 60), token(iss="https://evil.example"), token(OTHER)])
def test_bad(bad): assert not CHECK.has_role(bad, "finance")
def test_changed_payload():
    head, _, sign = token().split("."); body = token(realm_access={"roles": ["admin"]}).split(".")[1]
    assert not CHECK.has_role(f"{head}.{body}.{sign}", "admin")
def test_no_signature(): assert not CHECK.has_role(token(None, "none"), "finance")
def test_no_end_time():
    t = jwt.encode({"iss": CHECK.issuer, "aud": "shop", "sub": "1", "iat": 1, "realm_access": {"roles": ["finance"]}}, KEY, algorithm="RS256")
    assert not CHECK.has_role(t, "finance")
