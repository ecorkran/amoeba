"""The join code, its key and its proofs (slice 270, D1 and D2)."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from amoeba.wire import join_code
from amoeba.wire.join_code import (
    CODE_ALPHABET,
    JoinRequest,
    JoinResult,
    client_proof,
    derive_key,
    format_code,
    hub_proof,
    new_code,
    normalize_code,
    proofs_match,
)

FIXTURES = Path(__file__).parent.parent / "fixtures" / "join"
CERTIFICATE_PEM = (FIXTURES / "hub_certificate.pem").read_text()
OTHER_CERTIFICATE_PEM = (FIXTURES / "other_certificate.pem").read_text()
NONCE = bytes(range(32))
GOOD_HEX = "ab" * 32


def test_the_constants_are_pinned() -> None:
    # A change to any of these is a door version change (slice 270, D2).
    assert CODE_ALPHABET == "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
    assert join_code.CODE_LENGTH == 8
    assert join_code.CODE_GROUP == 4
    assert join_code.SCRYPT_N == 2**17
    assert join_code.SCRYPT_R == 8
    assert join_code.SCRYPT_P == 1
    assert join_code.SCRYPT_MAXMEM == 256 * 1024 * 1024
    assert join_code.KEY_BYTES == 32
    assert join_code.NONCE_BYTES == 32
    assert join_code.INVITE_WRONG_TRIES_MAX == 5
    assert join_code.SALT_PREFIX == b"amoeba-join-1"
    assert join_code.CLIENT_LABEL == b"client"
    assert join_code.HUB_LABEL == b"hub"


def test_a_fixed_input_gives_the_written_key_and_proofs() -> None:
    key = derive_key("K7QM3XRT", "desktop", CERTIFICATE_PEM)
    assert key.hex() == (
        "ca0677920ac706364aa48a32963c096a0c9256a8e8598b66a30c15ab8ae20816"
    )
    assert client_proof(key, NONCE).hex() == (
        "ea5bdba587d8862e7cdb09a73d75f8865f54faa67ebe71e3383e86b993cff768"
    )
    assert hub_proof(key, NONCE).hex() == (
        "4806a7f28c77f27839b8bca8cf3afc6bedd4163fe77ce338f138e184e743ff20"
    )


@pytest.mark.parametrize(
    "typed",
    ["k7qm3xrt", "K7QM 3XRT", "K7QM-3XRT", "K7QM3XRT", " k7qm-3xrt "],
)
def test_a_typed_code_is_read_the_same(typed: str) -> None:
    assert normalize_code(typed) == "K7QM3XRT"


def test_look_alike_characters_are_read_as_digits() -> None:
    assert normalize_code("OIL0OIL1") == "01100111"


@pytest.mark.parametrize("typed", ["K7QM3XR", "K7QM3XRTA", "K7QU3XRT", "K7QM!XRT", ""])
def test_a_code_of_the_wrong_shape_is_refused(typed: str) -> None:
    with pytest.raises(ValueError, match="8 letters and digits"):
        normalize_code(typed)


def test_a_new_code_is_eight_alphabet_characters() -> None:
    code = new_code()
    assert len(code) == 8
    assert all(c in CODE_ALPHABET for c in code)


def test_a_formatted_code_reads_back() -> None:
    code = new_code()
    assert format_code(code) == f"{code[:4]}-{code[4:]}"
    assert normalize_code(format_code(code)) == code


def test_the_two_proofs_differ_for_one_key_and_nonce() -> None:
    key = b"k" * 32
    assert client_proof(key, NONCE) != hub_proof(key, NONCE)
    assert proofs_match(client_proof(key, NONCE), client_proof(key, NONCE))
    assert not proofs_match(client_proof(key, NONCE), hub_proof(key, NONCE))


def test_another_certificate_gives_another_key() -> None:
    assert derive_key("K7QM3XRT", "desktop", CERTIFICATE_PEM) != derive_key(
        "K7QM3XRT", "desktop", OTHER_CERTIFICATE_PEM
    )


def test_another_machine_gives_another_key() -> None:
    assert derive_key("K7QM3XRT", "desktop", CERTIFICATE_PEM) != derive_key(
        "K7QM3XRT", "laptop", CERTIFICATE_PEM
    )


@pytest.mark.parametrize(
    "fields",
    [
        {"machine": "Bad Name", "nonce": GOOD_HEX, "proof": GOOD_HEX},
        {"machine": "desktop", "nonce": GOOD_HEX[:-1], "proof": GOOD_HEX},
        {"machine": "desktop", "nonce": GOOD_HEX, "proof": GOOD_HEX.upper()},
        {"machine": "desktop", "nonce": GOOD_HEX, "proof": "zz" * 32},
        {"machine": "desktop", "nonce": f"x{GOOD_HEX}z", "proof": GOOD_HEX},
        {"machine": "desktop", "nonce": GOOD_HEX, "proof": f"{GOOD_HEX}\n"},
        {"machine": "desktop", "nonce": GOOD_HEX, "proof": GOOD_HEX, "extra": "x"},
    ],
)
def test_a_bad_request_is_refused(fields: dict[str, str]) -> None:
    with pytest.raises(ValidationError):
        JoinRequest.model_validate(fields)


def test_a_good_request_and_result_parse() -> None:
    request = JoinRequest.model_validate(
        {"machine": "desktop", "nonce": GOOD_HEX, "proof": GOOD_HEX}
    )
    assert request.machine == "desktop"
    assert JoinResult(token="t", hub_proof=GOOD_HEX).token == "t"
    with pytest.raises(ValidationError):
        JoinResult.model_validate({"token": "t", "hub_proof": "no"})
    with pytest.raises(ValidationError):
        JoinResult.model_validate({"token": "t", "hub_proof": f"{GOOD_HEX}0"})
