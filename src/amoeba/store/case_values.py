"""The closed vocabularies of a case: a question the stand-in was asked to judge
(slice 320). A leaf module; ``031_mandates.sql`` holds the same values as ``CHECK``
lists.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Final


class CaseEntryPoint(StrEnum):
    """Where a question reached the stand-in."""

    #: The end of an agent's turn, which handed something to the user.
    TURN_END = "turn_end"
    #: A mandate that was held or that ended (slice 325). No agent asked anything.
    MANDATE = "mandate"


class CaseState(StrEnum):
    """Where a case stands."""

    #: A model is judging it, until ``judge_by``.
    JUDGING = "judging"
    #: Amoeba decided it.
    SETTLED = "settled"
    #: It waits for the user, until ``closes_at``.
    FOR_PM = "for_pm"
    #: Its wait ended; final.
    CLOSED = "closed"


class CaseReason(StrEnum):
    """Why a case is the user's."""

    #: The judge left it to them.
    LEFT_TO_PM = "left_to_pm"
    #: The agent did not act on the decision.
    DECLINED = "declined"
    #: The model call failed, ran out of time, or gave no reply that could be read.
    MODEL_FAILED = "model_failed"
    #: The judgement never came back.
    NO_REPLY = "no_reply"
    #: The turn was already sent back as often as it may be.
    TURN_LIMIT = "turn_limit"
    #: A hook sent the turn back, and the transcript shows no decision of Amoeba's.
    OTHER_HOOK = "other_hook"
    #: ``cf`` failed, so which standing answers apply is not known.
    MEMBER_UNKNOWN = "member_unknown"
    #: Decisions are switched off on the hub.
    DECISIONS_STOPPED = "decisions_stopped"
    #: The decision orders a guarded action that nothing of the user's allows (323).
    NO_GRANT = "no_grant"
    #: The check could not tell what the decision orders.
    UNCLEAR = "unclear"
    #: The check failed, ran out of time or money, or gave no reply that could be read.
    CHECK_FAILED = "check_failed"
    #: Carrying on with an initiative stopped, and goes on once the user says so (325).
    MANDATE_HELD = "mandate_held"
    #: Carrying on ended because nobody answered in time.
    MANDATE_ENDED = "mandate_ended"


#: The reasons of a case with no verdict, or whose decision could not be checked: it is
#: shown as not judged.
NOT_JUDGED_REASONS: Final = frozenset(
    {
        CaseReason.MODEL_FAILED,
        CaseReason.NO_REPLY,
        CaseReason.TURN_LIMIT,
        CaseReason.OTHER_HOOK,
        CaseReason.MEMBER_UNKNOWN,
        CaseReason.DECISIONS_STOPPED,
        CaseReason.CHECK_FAILED,
    }
)

#: The reasons of a case that Amoeba opened itself about a mandate: no judge saw it.
MANDATE_REASONS: Final = frozenset({CaseReason.MANDATE_HELD, CaseReason.MANDATE_ENDED})

#: The reasons of a decision that was withheld: the case has it as what Amoeba
#: recommends.
WITHHELD_REASONS: Final = frozenset(
    {CaseReason.NO_GRANT, CaseReason.UNCLEAR, CaseReason.CHECK_FAILED}
)


class CaseClosedReason(StrEnum):
    """How a case that waited for the user ended."""

    #: They wrote in that conversation.
    HE_WROTE = "he_wrote"
    #: ``closes_at`` passed.
    AGED = "aged"
    #: They answered the case itself (slice 324).
    ANSWERED = "answered"
    #: They dismissed it.
    DISMISSED = "dismissed"
    #: What it asked about is over, with no word of theirs (slice 325).
    MOVED_ON = "moved_on"


class CaseNeeds(StrEnum):
    """What a question that the judge left to the user needs of them (slice 324)."""

    #: A choice that is theirs.
    DECISION = "decision"
    #: Only a yes to a release that is ready.
    RELEASE = "release"
    #: Something only they can do themselves, such as a login.
    BY_HAND = "by_hand"
    #: Nothing: the message asks nothing that waits on them.
    NOTHING = "nothing"


class BasisKind(StrEnum):
    """What a decision rests on."""

    STANDING = "standing"
    #: A record of the user's words.
    SAID = "said"
    #: Something the judge looked up (slice 322).
    LOOK_UP = "look_up"
    #: A rules file: one the judge named, or a committed rule that allows an order
    #: (slice 323). It is no record and has a path instead of a number.
    RULE = "rule"
    #: Amoeba's own engineering judgment, when nothing else is there (slice 323).
    JUDGMENT = "judgment"
    #: The user's instruction to carry on with an initiative, by its number (325).
    MANDATE = "mandate"
