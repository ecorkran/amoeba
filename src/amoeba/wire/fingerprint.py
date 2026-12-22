"""The fingerprint a client pins the hub's certificate by (slice 260, D3)."""

from __future__ import annotations

import hashlib
import ssl


def fingerprint(pem_or_der: str | bytes) -> str:
    """SHA-256 of the certificate's DER bytes, as lower-case hex.

    Text is read as a PEM certificate, bytes as DER, so the same certificate has
    the same fingerprint whichever form it is held in.
    """
    der = (
        ssl.PEM_cert_to_DER_cert(pem_or_der)
        if isinstance(pem_or_der, str)
        else pem_or_der
    )
    return hashlib.sha256(der).hexdigest()


def fingerprint_pairs(pem_or_der: str | bytes) -> str:
    """The same fingerprint as certificate viewers show it: upper-case hex pairs
    joined by colons (380 D10)."""
    digest = fingerprint(pem_or_der).upper()
    return ":".join(digest[index : index + 2] for index in range(0, len(digest), 2))
