"""A machine's rules report at its size limit, for the load cases (slice 385, D5)."""

from __future__ import annotations

from collections.abc import Sequence

from amoeba.operations.rules_document import (
    RULES_DOCUMENT_MAX_BYTES,
    CheckoutRules,
    RulesDocument,
    RulesFile,
)

COMMIT = "4f0c21e" + "0" * 33
CHANGED = "2026-12-12T10:00:00+01:00"


def _bytes(document: RulesDocument) -> int:
    return len(document.model_dump_json().encode("utf-8"))


def _document(checkout_ids: Sequence[int], paths: Sequence[str]) -> RulesDocument:
    """``paths`` dealt out over the checkouts in turn."""
    return RulesDocument(
        checkouts=tuple(
            CheckoutRules(
                checkout_id=checkout_id,
                target="main",
                commit=COMMIT,
                files=tuple(
                    RulesFile(path=path, chars=23_378, changed_at=CHANGED)
                    for path in paths[place :: len(checkout_ids)]
                ),
            )
            for place, checkout_id in enumerate(checkout_ids)
        )
    )


def full_rules_document(checkout_ids: Sequence[int]) -> RulesDocument:
    """A report of ``checkout_ids`` of exactly ``RULES_DOCUMENT_MAX_BYTES``: as many
    files of ordinary names as fit, and one longer name for what is left."""
    first = [f"rules/{number:05d}.md" for number in range(len(checkout_ids))]
    empty = _bytes(_document(checkout_ids, first))
    one_more = (
        _bytes(_document(checkout_ids, [*first, "rules/99999.md"])) - empty
    )  # with its separator
    more, left = divmod(RULES_DOCUMENT_MAX_BYTES - empty, one_more)
    paths = [f"rules/{number:05d}.md" for number in range(len(first) + more)]
    paths[-1] = "x" * left + paths[-1]
    document = _document(checkout_ids, paths)
    assert _bytes(document) == RULES_DOCUMENT_MAX_BYTES
    return document
