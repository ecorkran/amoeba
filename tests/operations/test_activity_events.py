"""What a line of every event holds, field by field (slice 384, API Contracts)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store.activity_messages import GONE_SESSION, LIVE_SESSION
from store.activity_support import seed_every_event
from store.activity_world import (
    ALPHA,
    BETA,
    BOTH,
    DESKTOP,
    GONE,
    HEIR,
    LOCAL,
    OLD,
    ONE,
    REUSED_NAME,
    TWO,
)

from amoeba.operations.activity_models import ActivityLineView
from amoeba.operations.decisions_models import MemberName
from amoeba.store.store import Store
from amoeba.store.vocabulary import (
    KIND_OF_EVENT,
    ActivityEvent,
)
from operations.activity_rig import empty_store, listed

EVENT = ActivityEvent
ASKED = "Which one should I take?"
M_BOTH = MemberName(id=BOTH, name="both")
M_ONE = MemberName(id=ONE, name="one")
M_TWO = MemberName(id=TWO, name="two")
M_GONE = MemberName(id=GONE, name=REUSED_NAME)
M_HEIR = MemberName(id=HEIR, name=REUSED_NAME)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with empty_store(tmp_path) as opened:
        yield opened


#: The fields a line of ``seed_every_event`` has besides its event, id and time; one it
#: does not name is null, or empty for ``programs``. Read ten days after it was written.
FIELDS: dict[tuple[ActivityEvent, str], dict[str, object]] = {
    (EVENT.REQUEST_SENT, "ask-1"): {
        "member": M_BOTH,
        "to": M_TWO,
        "programs": (ALPHA, BETA),
        "text": "A subject",
        "state": "done",
    },
    (EVENT.REQUEST_SENT, "ask-2"): {
        "member": M_ONE,
        "to": M_GONE,
        "programs": (ALPHA,),
        "text": "A subject",
        "state": "expired",
    },
    (EVENT.REQUEST_ENDED, "ask-1"): {
        "member": M_BOTH,
        "to": M_TWO,
        "programs": (ALPHA, BETA),
        "text": "result of ask-1",
        "about": "A subject",
        "state": "done",
    },
    (EVENT.NOTE_SENT, "note-1"): {
        "member": M_ONE,
        "to": M_BOTH,
        "programs": (ALPHA, BETA),
        "text": "note note-1",
    },
    (EVENT.NOTE_SENT, "release:4f0c"): {
        "member": M_BOTH,
        "to_program": ALPHA,
        "programs": (ALPHA, BETA),
        "text": "note release:4f0c",
    },
    (EVENT.QUESTION_ASKED, "run-3@2026-12-20T10:00:00+00:00"): {
        "member": M_BOTH,
        "programs": (ALPHA, BETA),
        "text": "What is the file length limit?",
        "state": "closed",
    },
    (EVENT.QUESTION_CLOSED, "run-3@2026-12-20T10:00:00+00:00"): {
        "member": M_BOTH,
        "programs": (ALPHA, BETA),
        "text": "Not needed",
        "about": "What is the file length limit?",
        "state": "closed",
        "detail": "dismissed",
    },
    (EVENT.AMOEBA_ANSWERED, "1"): {
        "member": M_ONE,
        "programs": (ALPHA,),
        "text": "Amoeba's answer to run-1",
        "about": "What is the file length limit?",
        "state": "resumed",
    },
    (EVENT.PM_ANSWERED, "2"): {
        "member": M_TWO,
        "programs": (BETA,),
        "text": "the PM's answer to run-2",
        "about": "What is the file length limit?",
        "state": "not_handed_back",
    },
    (EVENT.STANDING_GIVEN, "1"): {
        "text": "Prefer the smaller change",
        "state": "active",
    },
    (EVENT.STANDING_GIVEN, "2"): {
        "to_program": ALPHA,
        "programs": (ALPHA,),
        "text": "Use tabs",
        "state": "active",
    },
    (EVENT.STANDING_GIVEN, "3"): {
        "to": M_GONE,
        "programs": (ALPHA,),
        "text": "Keep the flag",
        "state": "active",
    },
    (EVENT.RELEASE_REPORTED, "1"): {
        "member": M_GONE,
        "programs": (ALPHA,),
        "text": "change 1",
        "state": "versioned",
        "detail": "v1",
    },
    (EVENT.RELEASE_VERSIONED, "2"): {
        "member": M_ONE,
        "programs": (ALPHA,),
        "text": "change 2",
        "state": "versioned",
        "detail": "v2",
    },
    (EVENT.WAKE_STARTED, "wake-1"): {
        "member": M_BOTH,
        "programs": (ALPHA, BETA),
        "machine": DESKTOP,
        "state": "exited",
        "detail": "exit code 0",
    },
    (EVENT.WAKE_STARTED, "wake-2"): {
        "member": M_TWO,
        "programs": (BETA,),
        "state": "machine_removed",
        "detail": "its machine old was removed",
    },
    (EVENT.SESSION_REPORTED, "1"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "session": "s-1",
        "text": "line of s-1",
        "state": "working",
    },
    (EVENT.SESSION_REPORTED, "2"): {
        "member": M_HEIR,
        "programs": (BETA,),
        "machine": OLD,
        "session": "s-2",
        "text": "line of s-2",
        "state": "working",
    },
    (EVENT.USER_SAID, "1"): {
        "member": M_ONE,
        "programs": (ALPHA,),
        "machine": LOCAL,
        "session": "s-1",
        "text": "Yes, go on",
        "about": "Shall I go on?",
    },
    (EVENT.USER_SAID, "4"): {
        "machine": OLD,
        "session": "s-1",
        "text": "Yes, go on",
        "about": "Shall I go on?",
    },
    (EVENT.MESSAGE_SENT, "user:5"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "session": LIVE_SESSION,
        "text": "open",
        "about": "now or Friday?",
        "state": "open",
    },
    # Nothing has recorded that its session is gone.
    (EVENT.MESSAGE_SENT, "user:6"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "session": GONE_SESSION,
        "text": "left",
        "about": "now or Friday?",
        "state": "undelivered",
    },
    (EVENT.MESSAGE_SENT, "user:7"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "session": LIVE_SESSION,
        "text": "answered",
        "state": "answered",
    },
    (EVENT.MESSAGE_ENDED, "user:7"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "session": LIVE_SESSION,
        "text": "Will do.",
        "about": "answered",
        "state": "answered",
    },
    (EVENT.MESSAGE_SENT, "user:8"): {
        "member": M_BOTH,
        "programs": (ALPHA, BETA),
        "machine": LOCAL,
        "session": LIVE_SESSION,
        "text": "cancelled",
        "about": "now or Friday?",
        "state": "cancelled",
        "detail": "no longer needed",
    },
    (EVENT.MESSAGE_ENDED, "user:8"): {
        "member": M_BOTH,
        "programs": (ALPHA, BETA),
        "machine": LOCAL,
        "session": LIVE_SESSION,
        "about": "cancelled",
        "state": "cancelled",
        "detail": "no longer needed",
    },
    (EVENT.MESSAGE_ENDED, "user:9"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "session": LIVE_SESSION,
        "about": "expired",
        "state": "expired",
    },
    (EVENT.MESSAGE_ENDED, "user:10"): {
        "member": M_HEIR,
        "programs": (BETA,),
        "machine": OLD,
        "session": GONE_SESSION,
        "about": "undelivered",
        "state": "undelivered",
    },
    (EVENT.CASE_OPENED, "1"): {
        "member": M_ONE,
        "programs": (ALPHA,),
        "machine": LOCAL,
        "about": ASKED,
        "state": "judging",
    },
    # The session whose report names the case's conversation.
    (EVENT.CASE_OPENED, "2"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "session": "s-1",
        "text": "Use the second.",
        "about": ASKED,
        "state": "settled",
    },
    (EVENT.CASE_OPENED, "3"): {
        "member": M_BOTH,
        "programs": (ALPHA, BETA),
        "machine": LOCAL,
        "text": "Only the PM can say.",
        "about": ASKED,
        "state": "for_pm",
        "detail": "left_to_pm",
    },
    # Its judgement never came back, and nothing has recorded that.
    (EVENT.CASE_OPENED, "4"): {
        "machine": DESKTOP,
        "about": ASKED,
        "state": "for_pm",
        "detail": "no_reply",
    },
    (EVENT.CASE_OPENED, "5"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "text": "Take the first.",
        "about": ASKED,
        "state": "for_pm",
        "detail": "declined",
    },
    (EVENT.CASE_OPENED, "6"): {
        "member": M_HEIR,
        "programs": (BETA,),
        "machine": OLD,
        "about": ASKED,
        "state": "closed",
        "detail": "left_to_pm",
    },
    (EVENT.CASE_CLOSED, "6"): {
        "member": M_HEIR,
        "programs": (BETA,),
        "machine": OLD,
        "text": "Take the second.",
        "about": ASKED,
        "state": "closed",
        "detail": "he_wrote",
    },
    # With no text of the judge's, what failed.
    (EVENT.CASE_OPENED, "7"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "text": "the call ran out of time",
        "about": ASKED,
        "state": "closed",
        "detail": "model_failed",
    },
    (EVENT.CASE_CLOSED, "7"): {
        "member": M_TWO,
        "programs": (BETA,),
        "machine": DESKTOP,
        "about": ASKED,
        "state": "closed",
        "detail": "aged",
    },
}
SHARED = set(ActivityLineView.model_fields) - {"event", "kind", "id", "at"}


def test_each_line_holds_what_its_event_says(store: Store) -> None:
    lines = seed_every_event(store)
    result = listed(store)

    assert [line.event for line in result.lines] == [line.event for line in lines]
    assert {event for event, _ in FIELDS} == set(ActivityEvent)
    found = {(line.event, line.id): line for line in result.lines}
    for (event, record_id), fields in FIELDS.items():
        line = found[(event, record_id)]
        given: dict[str, object] = {name: None for name in SHARED}
        given |= {"programs": (), "text_cut": False} | fields
        assert {name: getattr(line, name) for name in SHARED} == given, line
        assert line.kind is KIND_OF_EVENT[event]
