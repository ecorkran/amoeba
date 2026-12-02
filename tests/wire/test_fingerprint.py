"""The certificate fingerprint (slice 260, D3)."""

from __future__ import annotations

import hashlib
import ssl

from amoeba.wire.fingerprint import fingerprint, normalize_fingerprint

PRINT = "ab12" * 16


def test_a_fingerprint_with_colons_and_upper_case_is_normalized() -> None:
    typed = ":".join(PRINT[i : i + 2].upper() for i in range(0, len(PRINT), 2))

    assert normalize_fingerprint(typed) == PRINT


def test_the_fingerprint_is_the_sha256_of_the_der_bytes() -> None:
    der = b"\x30\x03\x02\x01\x01"
    pem = ssl.DER_cert_to_PEM_cert(der)

    assert fingerprint(der) == hashlib.sha256(der).hexdigest()
    assert fingerprint(pem) == hashlib.sha256(der).hexdigest()
