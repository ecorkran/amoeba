"""What Amoeba recommends for a case, and when it can be taken (slice 324, D3, D4)."""

from __future__ import annotations

import pytest

from amoeba.operations.case_recommendation import (
    CASE_ANSWER_MAX_CHARS,
    TAKEN_OPENING,
    recommendation_of,
    taken_words,
)
from amoeba.store.case_values import CaseReason

DECISION = "Release 0.9.0."
RECOMMENDED = "Use the new layout."
#: The reasons with which the decision itself is recommended.
DECIDED = {
    CaseReason.DECLINED,
    CaseReason.NO_GRANT,
    CaseReason.UNCLEAR,
    CaseReason.CHECK_FAILED,
}
#: The reasons with which the case holds a recommendation of its own.
RECOMMENDED_BY_THE_CASE = {
    CaseReason.LEFT_TO_PM,
    CaseReason.MANDATE_HELD,
    CaseReason.MANDATE_ENDED,
}


@pytest.mark.parametrize("reason", list(CaseReason))
def test_each_reason_has_its_recommendation(reason: CaseReason) -> None:
    expected = DECISION if reason in DECIDED else None
    if reason in RECOMMENDED_BY_THE_CASE:
        expected = RECOMMENDED

    found = recommendation_of(reason, decision=DECISION, recommendation=RECOMMENDED)

    assert found == expected
    assert recommendation_of(reason, decision=None, recommendation=None) is None


def test_a_recommendation_is_taken_whole_or_not_at_all() -> None:
    longest = "x" * (CASE_ANSWER_MAX_CHARS - len(TAKEN_OPENING))

    assert CASE_ANSWER_MAX_CHARS == 4_000
    assert taken_words(longest) == f"{TAKEN_OPENING}{longest}"
    assert taken_words(f"{longest}x") is None
