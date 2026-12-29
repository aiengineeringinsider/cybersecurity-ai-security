import pytest
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from demo import ecb_repeats, nonce_reuse_leak, seal, unseal

K = AESGCM.generate_key(256)


def test_ecb():
    assert ecb_repeats(b"A" * 160) == 9


def test_reuse():
    assert nonce_reuse_leak(b"abcd", b"wxyz") == bytes(
        x ^ y for x, y in zip(b"abcd", b"wxyz")
    )


def test_round_trip():
    assert unseal(K, seal(K, b"m", b"c"), b"c") == b"m"


def test_context():
    with pytest.raises(InvalidTag):
        unseal(K, seal(K, b"m", b"c"), b"other")
