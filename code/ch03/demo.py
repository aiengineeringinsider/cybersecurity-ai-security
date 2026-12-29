"""Three failures of good ciphers, and the safe version of each."""

import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def ecb_repeats(plaintext: bytes) -> int:
    """Count repeated blocks after ECB encryption. Safe modes give zero."""
    enc = Cipher(algorithms.AES(os.urandom(32)), modes.ECB()).encryptor()
    data = enc.update(plaintext) + enc.finalize()
    blocks = [data[i : i + 16] for i in range(0, len(data), 16)]
    return len(blocks) - len(set(blocks))


def nonce_reuse_leak(first: bytes, second: bytes) -> bytes:
    """Two messages, one key, one nonce: XOR of the ciphertexts is XOR of the texts."""
    key, nonce = os.urandom(32), os.urandom(16)

    def run(message):
        enc = Cipher(algorithms.AES(key), modes.CTR(nonce)).encryptor()
        return enc.update(message) + enc.finalize()

    return bytes(a ^ b for a, b in zip(run(first), run(second)))


def seal(key: bytes, message: bytes, context: bytes) -> bytes:
    nonce = os.urandom(12)  # a new nonce for each message
    return nonce + AESGCM(key).encrypt(nonce, message, context)


def unseal(key: bytes, box: bytes, context: bytes) -> bytes:
    return AESGCM(key).decrypt(box[:12], box[12:], context)


if __name__ == "__main__":
    print("ECB repeated blocks:", ecb_repeats(b"SAME SIXTEEN BYT" * 8))
    a, b = b"pay 100 to Ana  ", b"pay 900 to Ben  "
    print(
        "Known text a reveals b:",
        bytes(x ^ y for x, y in zip(nonce_reuse_leak(a, b), a)),
    )
    key = AESGCM.generate_key(256)
    box = bytearray(seal(key, b"balance=100", b"account-7"))
    box[14] ^= 1  # change one bit on the way
    try:
        unseal(key, bytes(box), b"account-7")
    except InvalidTag:
        print("GCM rejected the changed message")
