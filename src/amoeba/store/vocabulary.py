"""The store's closed vocabularies; a test pins each schema ``CHECK`` list to them.

``AnsweredBy`` lives in ``answer_values``; the rest are here.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from enum import StrEnum
from typing import Final


class ConsumedMode(StrEnum):
    """Which of a provider's reports a consumer sees."""

    FROM_SOURCE = "from_source"
    FROM_RELEASE = "from_release"


class RulesFrom(StrEnum):
    """Where a member's rules come from (229 D7)."""

    #: The member's own ``rules_paths`` entries; an empty list means no rules.
    NAMED = "named"
    #: The config's ``default_rules_paths``, read at answering time.
    CONFIG_DEFAULT = "config_default"


class QuestionState(StrEnum):
    """Where a claimed question stands."""

    CLAIMED = "claimed"
    ANSWERED = "answered"
    WAITING_ON_PM = "waiting_on_pm"
    #: Ended without an answer to deliver (228 D3); ``answer`` reopens it.
    CLOSED = "closed"
    #: Held on a request this repo sent (242 D2); ends when the request ends.
    WAITING_ON_REQUEST = "waiting_on_request"


class ClosedReason(StrEnum):
    """Why a question was closed."""

    #: The PM, or an agent for the PM, ran ``dismiss``.
    DISMISSED = "dismissed"
    #: The run left that pause, or finished, so nobody can answer it.
    RUN_MOVED_ON = "run_moved_on"
    #: Squadron no longer knows the run.
    RUN_GONE = "run_gone"
    #: The machine the run was on was removed (262 D13); nothing there can resume it.
    MACHINE_REMOVED = "machine_removed"


class ClosedMarkReason(StrEnum):
    """Why a store holds the closed mark and takes no writes (264 D4, D6)."""

    #: `adopt` or `join` handed the store to a hub; `leave` puts the machine back.
    HANDED_OVER = "handed_over"
    #: A hub is loading an adoption into this store; the call is run again.
    LOADING = "loading"


class Door(StrEnum):
    """Which interface carried a call: the command line, the MCP server (226 D11) or
    the page (383 D5).

    Recorded beside each PM answer. Defined here, where ``answers.via`` is pinned,
    and re-exported by ``operations.names`` for the doors.
    """

    CLI = "cli"
    MCP = "mcp"
    #: A signed-in browser: set by the hub's page handler, never sent by a machine.
    PAGE = "page"


#: The doors a machine may say its call came through. ``page`` is not one: a record that
#: says it came from a sign-in (383 D5).
MACHINE_DOORS: Final = frozenset({Door.CLI, Door.MCP})


class ResumeOutcome(StrEnum):
    """What happened when an answer was handed back to the paused run."""

    RESUMED = "resumed"
    REFUSED = "refused"
    NOT_DELIVERED = "not_delivered"


class MessageKind(StrEnum):
    """What a ``messages`` row is (240 D1)."""

    REQUEST = "request"
    #: A one-way message with no state, written by ``send`` and ``report_release``.
    NOTE = "note"
    #: From the user to one session, written by the page alone (386 D1). Its row is a
    #: ``UserMessage``; a ``Message`` is always a request or a note.
    USER = "user"
    #: From Amoeba to one session, about a case (324 D7). It has no sender and no
    #: state, and its row is a ``SessionNotice``.
    NOTICE = "notice"


class NoticeEvent(StrEnum):
    """What a notice tells its session of a case (324 D7)."""

    #: The user did not answer in time, and the case is closed.
    AGED = "aged"
    #: An answer was given from a terminal or over MCP.
    ANSWERED = "answered"


class RequestState(StrEnum):
    """Where a request stands (240 D4)."""

    OPEN = "open"
    ACCEPTED = "accepted"
    DONE = "done"
    DECLINED = "declined"
    CANCELLED = "cancelled"
    EXPIRED = "expired"

    @classmethod
    def terminal(cls) -> frozenset[RequestState]:
        """The states a request never leaves; the sweep prunes only these."""
        return frozenset({cls.DONE, cls.DECLINED, cls.CANCELLED, cls.EXPIRED})


class UserMessageState(StrEnum):
    """Where a message of the user's stands (386, State Management)."""

    OPEN = "open"
    #: Its session answered with ``reply``.
    ANSWERED = "answered"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    #: Its session ended before it answered; the user sends it again or drops it.
    UNDELIVERED = "undelivered"

    @classmethod
    def final(cls) -> frozenset[UserMessageState]:
        """The states a message never leaves; the sweep prunes only these."""
        return frozenset({cls.ANSWERED, cls.CANCELLED, cls.EXPIRED})

    @classmethod
    def ended(cls) -> frozenset[UserMessageState]:
        """Every state but open."""
        return frozenset(cls) - {cls.OPEN}


class SaidSource(StrEnum):
    """Where recorded words were typed (386 D5)."""

    #: In a session, read from its transcript.
    SESSION = "session"
    #: On Amoeba's page, to one session.
    PAGE = "page"


class DeliveryEvent(StrEnum):
    """What a delivery tells its member: a send, or the state a request reached."""

    SENT = "sent"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    DONE = "done"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class WakeOutcome(StrEnum):
    """How a wake ended (244 D3); a row that has not ended has none."""

    #: The command ran and exited; the exit code is data (``wakes.exit_code``).
    EXITED = "exited"
    #: The command ran past the wake's deadline and its process group was stopped.
    TIMED_OUT = "timed_out"
    #: The command could not be started: no path, a bad command, a missing script.
    START_FAILED = "start_failed"
    #: The wrapper hit an unexpected error after the command started.
    WRAPPER_FAILED = "wrapper_failed"
    #: The machine the wake was claimed for was removed (262 D13).
    MACHINE_REMOVED = "machine_removed"


class StandingReach(StrEnum):
    """Which members a standing answer reaches (230 D1)."""

    #: Every member.
    ALL = "all"
    #: Every member of one program.
    PROGRAM = "program"
    #: One member.
    MEMBER = "member"


class SessionState(StrEnum):
    """What a session says it is doing (381 D5)."""

    WORKING = "working"
    #: It handed something to a person, or asks for a permission.
    WAITING = "waiting"
    IDLE = "idle"


class ReportSource(StrEnum):
    """Who wrote a session's report (381 D1)."""

    #: The session's agent, with ``report_state``.
    AGENT = "agent"
    #: A hook of the session's client.
    HOOK = "hook"


class ActivityKind(StrEnum):
    """What the activity list is filtered by (384 D1)."""

    REQUEST = "request"
    NOTE = "note"
    QUESTION = "question"
    AMOEBA_ANSWER = "amoeba_answer"
    PM_ANSWER = "pm_answer"
    STANDING = "standing"
    RELEASE = "release"
    WAKE = "wake"
    REPORT = "report"
    SAID = "said"
    #: What the user wrote to a session on the page (386 D7).
    MESSAGE = "message"
    #: A question an agent handed to the user, which Amoeba judged or left (320 D7).
    CASE = "case"


class ActivityEvent(StrEnum):
    """What a line of the activity list says happened (384 D1).

    The order here is the order of lines with the same time (384 D2), and a position
    held by a caller depends on it: a new event goes last.
    """

    REQUEST_SENT = "request_sent"
    REQUEST_ENDED = "request_ended"
    NOTE_SENT = "note_sent"
    QUESTION_ASKED = "question_asked"
    QUESTION_CLOSED = "question_closed"
    AMOEBA_ANSWERED = "amoeba_answered"
    PM_ANSWERED = "pm_answered"
    STANDING_GIVEN = "standing_given"
    RELEASE_REPORTED = "release_reported"
    #: Given a version after it was reported.
    RELEASE_VERSIONED = "release_versioned"
    WAKE_STARTED = "wake_started"
    SESSION_REPORTED = "session_reported"
    USER_SAID = "user_said"
    MESSAGE_SENT = "message_sent"
    MESSAGE_ENDED = "message_ended"
    CASE_OPENED = "case_opened"
    CASE_CLOSED = "case_closed"


#: The kind each event is listed under.
KIND_OF_EVENT: Final[Mapping[ActivityEvent, ActivityKind]] = {
    ActivityEvent.REQUEST_SENT: ActivityKind.REQUEST,
    ActivityEvent.REQUEST_ENDED: ActivityKind.REQUEST,
    ActivityEvent.NOTE_SENT: ActivityKind.NOTE,
    ActivityEvent.QUESTION_ASKED: ActivityKind.QUESTION,
    ActivityEvent.QUESTION_CLOSED: ActivityKind.QUESTION,
    ActivityEvent.AMOEBA_ANSWERED: ActivityKind.AMOEBA_ANSWER,
    ActivityEvent.PM_ANSWERED: ActivityKind.PM_ANSWER,
    ActivityEvent.STANDING_GIVEN: ActivityKind.STANDING,
    ActivityEvent.RELEASE_REPORTED: ActivityKind.RELEASE,
    ActivityEvent.RELEASE_VERSIONED: ActivityKind.RELEASE,
    ActivityEvent.WAKE_STARTED: ActivityKind.WAKE,
    ActivityEvent.SESSION_REPORTED: ActivityKind.REPORT,
    ActivityEvent.USER_SAID: ActivityKind.SAID,
    ActivityEvent.MESSAGE_SENT: ActivityKind.MESSAGE,
    ActivityEvent.MESSAGE_ENDED: ActivityKind.MESSAGE,
    ActivityEvent.CASE_OPENED: ActivityKind.CASE,
    ActivityEvent.CASE_CLOSED: ActivityKind.CASE,
}


#: The reason ``rm`` writes on what a removed member leaves: its cancelled requests
#: (240 D10) and its withdrawn member-reach standing answers (230 D8).
MEMBER_REMOVED_REASON = "member_removed"


#: A member's name (261 D1): excludes the ``:`` that ``--pair`` and ``--concept`` split
#: on, and every Context Forge id matches it.
MEMBER_NAME_PATTERN: Final = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
MEMBER_NAME_MAX_LENGTH: Final = 64


def is_member_name(candidate: str) -> bool:
    """Whether ``candidate`` may be a member's name."""
    return (
        len(candidate) <= MEMBER_NAME_MAX_LENGTH
        and MEMBER_NAME_PATTERN.fullmatch(candidate) is not None
    )
