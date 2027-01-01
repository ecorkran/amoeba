"""The guarded actions and what authorizes each (slice 321, D5; 323, D4)."""

from __future__ import annotations

import pytest

from amoeba.operations.guarded_actions import (
    AUTHORITY_OF,
    AUTHORIZED_BY,
    BY_REPLY,
    DESCRIPTIONS,
    Authority,
    GrantKind,
    GuardedAction,
    can_grant,
    is_authorized,
)

WORDS_OR_RULE = ("push", "merge", "update_installed", "delete")
WORDS_ONLY = ("start_work", "release", "send_outside", "spend")
NOTHING = ("destroy", "his_alone")
BY_A_MANDATE = ("start_work", "merge")


def test_every_action_has_a_description_and_a_rule() -> None:
    assert set(DESCRIPTIONS) == set(AUTHORIZED_BY) == set(GuardedAction)
    assert all(DESCRIPTIONS.values())
    assert {*WORDS_OR_RULE, *WORDS_ONLY, *NOTHING} == set(GuardedAction)


@pytest.mark.parametrize(
    ("actions", "words", "rule"),
    [
        (WORDS_OR_RULE, True, True),
        (WORDS_ONLY, True, False),
        (NOTHING, False, False),
    ],
)
def test_what_authorizes_each_action(
    actions: tuple[str, ...], words: bool, rule: bool
) -> None:
    for action in map(GuardedAction, actions):
        assert is_authorized(action, Authority.WORDS) is words
        assert is_authorized(action, Authority.RULE) is rule
        assert not is_authorized(action, Authority.NOTHING)
        on_the_plan = action.value in BY_A_MANDATE
        assert is_authorized(action, Authority.MANDATE) is on_the_plan


def test_two_descriptions_say_where_their_line_is() -> None:
    assert "other than the merge that ends a slice" in DESCRIPTIONS[GuardedAction.MERGE]
    assert "publishing" in DESCRIPTIONS[GuardedAction.RELEASE]


def test_every_kind_of_grant_is_an_authority() -> None:
    assert set(AUTHORITY_OF) == set(GrantKind)
    assert Authority.NOTHING not in AUTHORITY_OF.values()


def test_what_each_kind_grants() -> None:
    def granted(kind: GrantKind) -> set[str]:
        return {action for action in GuardedAction if can_grant(kind, action)}

    assert granted(GrantKind.RULE) == set(WORDS_OR_RULE)
    assert granted(GrantKind.STANDING) == {*WORDS_OR_RULE, *WORDS_ONLY}
    assert granted(GrantKind.SAID) == {*WORDS_OR_RULE, *WORDS_ONLY}
    assert granted(GrantKind.MANDATE) == set(BY_A_MANDATE)


@pytest.mark.parametrize("action", NOTHING)
def test_no_kind_grants_what_only_an_answer_to_the_case_allows(action: str) -> None:
    assert not any(can_grant(kind, GuardedAction(action)) for kind in GrantKind)


def test_an_answer_to_the_question_allows_what_nothing_beforehand_does() -> None:
    assert set(NOTHING) == BY_REPLY
