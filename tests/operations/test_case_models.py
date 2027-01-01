"""What a case shows is named as its kind needs, or refused (slice 323, D7)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from amoeba.operations.case_models import BasisView, GrantView, OrderView
from amoeba.store.case_values import BasisKind

MARKED = "a word of theirs"
NUMBERED = {
    BasisKind.STANDING,
    BasisKind.SAID,
    BasisKind.LOOK_UP,
    BasisKind.MANDATE,
}


def _basis(kind: BasisKind, number: int | None, path: str | None) -> BasisView:
    given = datetime(2026, 12, 29, tzinfo=UTC)
    return BasisView(
        kind=kind, number=number, given_at=given, text=MARKED, question=None, path=path
    )


@pytest.mark.parametrize("kind", BasisKind)
def test_a_basis_has_the_name_its_kind_needs(kind: BasisKind) -> None:
    number = 1 if kind in NUMBERED else None
    path = "CLAUDE.md" if kind is BasisKind.RULE else None

    assert _basis(kind, number, path).kind is kind
    for wrong in [
        (None if number else 1, path),
        (number, None if path else "CLAUDE.md"),
    ]:
        with pytest.raises(ValidationError) as refused:
            _basis(kind, *wrong)
        assert MARKED not in str(refused.value)


def test_a_grant_with_no_name_is_refused() -> None:
    with pytest.raises(ValidationError, match="number is null exactly for"):
        GrantView(
            kind=BasisKind.SAID, number=None, path=None, commit=None, words=MARKED
        )


def test_an_order_has_a_grant_or_says_why_not() -> None:
    with pytest.raises(ValidationError, match="either a grant or why"):
        OrderView(
            action="push",
            on="main",
            amount_usd=None,
            limit_usd=None,
            grant=None,
            missing=None,
        )
