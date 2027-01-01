"""What Amoeba recommends for a case, and whether it can be taken in one press (slice
324, D3, D4). Pure."""

from __future__ import annotations

from typing import Final

from amoeba.operations.message_models import MAX_BODY_LENGTH
from amoeba.store.case_values import (
    MANDATE_REASONS,
    WITHHELD_REASONS,
    CaseReason,
)

#: The longest answer to a case: as long as a message to the session, which carries it.
CASE_ANSWER_MAX_CHARS: Final = MAX_BODY_LENGTH
#: Opens the words of an answer that takes the recommendation, so that every reader of
#: them sees that Amoeba worded the rest.
TAKEN_OPENING: Final = "Do what Amoeba recommends: "

#: The reasons with which the judge's decision is what Amoeba recommends.
_DECIDED: Final = WITHHELD_REASONS | {CaseReason.DECLINED}
#: The reasons with which the case holds a recommendation of its own.
_RECOMMENDED: Final = MANDATE_REASONS | {CaseReason.LEFT_TO_PM}


def recommendation_of(
    reason: CaseReason, *, decision: str | None, recommendation: str | None
) -> str | None:
    """The recommendation of a case that is the user's for ``reason``: its decision when
    that was withheld or declined, what the judge recommended when it left the case to
    them, what code wrote for a mandate, and none for a case that was not judged."""
    if reason in _DECIDED:
        return decision
    return recommendation if reason in _RECOMMENDED else None


def taken_words(recommendation: str) -> str | None:
    """The user's words when they take ``recommendation``, whole; ``None`` when they are
    longer than an answer may be, since one is never cut."""
    words = f"{TAKEN_OPENING}{recommendation}"
    return words if len(words) <= CASE_ANSWER_MAX_CHARS else None
