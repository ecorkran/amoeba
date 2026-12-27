"""The document a machine reports its rules files in (slice 385, D4, D5)."""

from __future__ import annotations

import json
from typing import Any

import pytest
from pydantic import ValidationError

from amoeba.operations.rules_document import (
    RULES_DOCUMENT_MAX_BYTES,
    TOO_LARGE_REASON,
    CheckoutRules,
    RulesDocument,
    RulesFile,
    build_rules_document,
    parse_stored_rules,
)

CHANGED = "2026-12-12T10:00:00+01:00"
COMMIT = "4f0c21e" + "0" * 33


def _file(path: str = "CLAUDE.md", **changes: Any) -> dict[str, Any]:
    return {"path": path, "chars": 10, "changed_at": CHANGED, **changes}


def _checkout(checkout_id: int = 1, **changes: Any) -> dict[str, Any]:
    return {
        "checkout_id": checkout_id,
        "target": "main",
        "commit": COMMIT,
        "files": [_file()],
        "problem": None,
        **changes,
    }


def _listed(checkout_id: int, files: int) -> CheckoutRules:
    return CheckoutRules(
        checkout_id=checkout_id,
        target="main",
        commit=COMMIT,
        files=tuple(
            RulesFile(path=f"rules/{number:04d}.md", chars=1, changed_at=CHANGED)
            for number in range(files)
        ),
    )


def _bytes(document: RulesDocument) -> int:
    return len(document.model_dump_json().encode("utf-8"))


def test_a_good_document_is_read_back_as_it_was_written() -> None:
    document = RulesDocument.model_validate({"checkouts": [_checkout()]})

    assert parse_stored_rules(document.model_dump_json()) == document


@pytest.mark.parametrize(
    "checkout",
    [
        _checkout(files=[_file(changed_at="2026-12-12T10:00:00")]),
        _checkout(files=[_file(changed_at="last week")]),
        _checkout(files=[_file(text="# Rules")]),
        _checkout(files=[_file(chars=-1)]),
        _checkout(branch="main"),
        _checkout(problem="it failed", commit=None),
        _checkout(problem="it failed", files=[]),
        _checkout(commit=None),
        _checkout(target=None),
    ],
    ids=[
        "no offset",
        "no time",
        "unknown field of a file",
        "negative size",
        "unknown field",
        "problem with files",
        "problem with a commit",
        "no commit and no problem",
        "no target and no problem",
    ],
)
def test_a_document_of_another_shape_is_refused(checkout: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        RulesDocument.model_validate({"checkouts": [checkout]})


def test_the_limit_is_exact() -> None:
    empty = _bytes(RulesDocument.model_validate({"checkouts": [_checkout()]}))
    room = RULES_DOCUMENT_MAX_BYTES - empty + len("CLAUDE.md")

    at_the_limit = RulesDocument.model_validate(
        {"checkouts": [_checkout(files=[_file("x" * room)])]}
    )

    assert _bytes(at_the_limit) == RULES_DOCUMENT_MAX_BYTES
    with pytest.raises(ValidationError, match="over 524288 bytes"):
        RulesDocument.model_validate(
            {"checkouts": [_checkout(files=[_file("x" * (room + 1))])]}
        )


def test_a_checkout_that_does_not_fit_leaves_room_for_the_later_ones() -> None:
    first, second, third = _listed(1, 3), _listed(2, 200), _listed(3, 3)
    limit = 4000

    built = build_rules_document([first, second, third], max_bytes=limit)

    assert built.checkouts[0] == first
    assert built.checkouts[1] == CheckoutRules(
        checkout_id=2, target="main", commit=None, problem=TOO_LARGE_REASON
    )
    assert built.checkouts[2] == third
    assert _bytes(built) <= limit


def test_everything_that_fits_exactly_is_kept_and_one_byte_less_is_not() -> None:
    whole = RulesDocument(checkouts=(_listed(1, 20), _listed(2, 20)))
    exact = _bytes(whole)

    assert build_rules_document(whole.checkouts, max_bytes=exact) == whole

    cut = build_rules_document(whole.checkouts, max_bytes=exact - 1)
    assert [item.problem for item in cut.checkouts] == [None, TOO_LARGE_REASON]


@pytest.mark.parametrize(
    ("text", "names"),
    [
        ("not json, a secret", "the document"),
        ('{"checkouts": 3}', "checkouts"),
        (
            json.dumps({"checkouts": [_checkout(files=[_file(chars="a secret")])]}),
            "checkouts.0.files.0.chars",
        ),
        (
            json.dumps({"checkouts": [_checkout(files=[_file(changed_at="secret")])]}),
            "checkouts.0.files.0.changed_at",
        ),
    ],
)
def test_a_stored_text_that_cannot_be_read_gives_the_field_and_no_value(
    text: str, names: str
) -> None:
    reason = parse_stored_rules(text)

    assert isinstance(reason, str)
    assert f"cannot be read: {names}: " in reason
    assert "secret" not in reason
