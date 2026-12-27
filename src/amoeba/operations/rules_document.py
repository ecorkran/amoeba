"""The rules files a machine reads, as the document that travels (slice 385, D4, D5).

The machine reads each of its checkouts' rules files (``operations.rules_gather``) and
sends their paths, sizes and dates. There is no field for a file's text, so none can
leave the machine. The hub stores the document as it arrived and checks it again when
it is read. Everything here is plain data: this module imports nothing from
``upstream``, so the hub reaches it without reaching the code that runs ``cf`` or
``git``.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Annotated, Final, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    ValidationError,
    field_validator,
    model_validator,
)

#: Under the door's 1 MiB body limit (260), leaving room for the rest of the body.
RULES_DOCUMENT_MAX_BYTES: Final = 512 * 1024
#: What a checkout whose files do not fit says in place of them.
TOO_LARGE_REASON: Final = (
    "its list of rules files does not fit in this machine's report, which holds at "
    f"most {RULES_DOCUMENT_MAX_BYTES} bytes"
)
#: What stands between two array elements.
_SEPARATOR: Final = ","


class _Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class RulesFile(_Frozen):
    """One rules file at the commit it was read at."""

    path: str
    #: The length of its whole text, in characters.
    chars: Annotated[StrictInt, Field(ge=0)]
    #: ``git``'s date of the last commit that changed it, ISO 8601 with an offset. Text,
    #: because it is not the hub's clock: it is shown and never compared.
    changed_at: str

    @field_validator("changed_at")
    @classmethod
    def _is_a_time_with_an_offset(cls, value: str) -> str:
        try:
            changed_at = datetime.fromisoformat(value)
        except ValueError:
            # Its message quotes the value; a refusal of this document quotes none.
            raise ValueError("changed_at is not an ISO 8601 time") from None
        if changed_at.tzinfo is None:
            raise ValueError("changed_at has no offset")
        return value


class CheckoutRules(_Frozen):
    """What was read in one checkout: its files, or why there is no list."""

    checkout_id: StrictInt
    #: The branch read; ``None`` when it could not be read either.
    target: str | None
    commit: str | None
    files: tuple[RulesFile, ...] = ()
    problem: str | None = None

    @model_validator(mode="after")
    def _files_or_a_problem(self) -> Self:
        if self.problem is None:
            if self.target is None or self.commit is None:
                raise ValueError("target and commit are missing, and no problem is set")
        elif self.commit is not None or self.files:
            raise ValueError("a checkout with a problem has no commit and no files")
        return self


class RulesDocument(_Frozen):
    """One machine's report: every checkout it was asked to read."""

    checkouts: tuple[CheckoutRules, ...] = ()

    @model_validator(mode="after")
    def _fits(self) -> Self:
        if _encoded_bytes(self) > RULES_DOCUMENT_MAX_BYTES:
            raise ValueError(f"the document is over {RULES_DOCUMENT_MAX_BYTES} bytes")
        return self


class RulesCheckout(_Frozen):
    """One checkout a machine is asked to read, with its member's rules entries."""

    checkout_id: StrictInt
    path: str
    cf_project_id: str
    entries: tuple[str, ...]
    #: Whether an entry that matches nothing is skipped (the config's default entries).
    optional: bool


def _encoded_bytes(item: BaseModel) -> int:
    return len(item.model_dump_json().encode("utf-8"))


def build_rules_document(
    checkouts: Sequence[CheckoutRules], max_bytes: int = RULES_DOCUMENT_MAX_BYTES
) -> RulesDocument:
    """The document holding every checkout, with as many file lists as fit.

    Room is kept first for each checkout with the too-large reason, so none is left
    out. Then each in order gets what was read there while that fits; one that does not
    keeps the reason, and a later, smaller one may still fit.
    """
    without_files = [_too_large(checkout) for checkout in checkouts]
    room = max_bytes - _encoded_bytes(RulesDocument())
    room -= sum(_encoded_bytes(item) for item in without_files)
    room -= len(_SEPARATOR) * max(len(without_files) - 1, 0)
    kept: list[CheckoutRules] = []
    for checkout, short in zip(checkouts, without_files, strict=True):
        more = _encoded_bytes(checkout) - _encoded_bytes(short)
        if more > room:
            kept.append(short)
            continue
        kept.append(checkout)
        room -= more
    return RulesDocument(checkouts=tuple(kept))


def _too_large(checkout: CheckoutRules) -> CheckoutRules:
    return CheckoutRules(
        checkout_id=checkout.checkout_id,
        target=checkout.target,
        commit=None,
        problem=TOO_LARGE_REASON,
    )


def parse_stored_rules(text: str) -> RulesDocument | str:
    """The stored document, or why it cannot be read: the fields, never a value."""
    try:
        return RulesDocument.model_validate_json(text)
    except ValidationError as error:
        # Expected of a document another version wrote: shown, never repaired.
        parts = [
            f"{'.'.join(str(step) for step in problem['loc']) or 'the document'}: "
            f"{problem['type']}"
            for problem in error.errors(include_input=False)
        ]
        return f"this machine's stored rules report cannot be read: {'; '.join(parts)}"
