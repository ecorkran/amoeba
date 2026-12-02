"""The certificate fingerprint (slice 260, D3)."""

from __future__ import annotations

import hashlib
import ssl

from amoeba.wire.fingerprint import fingerprint


def test_the_fingerprint_is_the_sha256_of_the_der_bytes() -> None:
    der = b"\x30\x03\x02\x01\x01"
    pem = ssl.DER_cert_to_PEM_cert(der)

    assert fingerprint(der) == hashlib.sha256(der).hexdigest()
    assert fingerprint(pem) == hashlib.sha256(der).hexdigest()
