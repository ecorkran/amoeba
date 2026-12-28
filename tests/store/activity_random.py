"""Records of every kind at random times, for the activity tests (slice 384)."""

from __future__ import annotations

import random
from collections.abc import Iterable
from datetime import datetime, timedelta
from itertools import count
from typing import Final

from amoeba.store.case_values import CaseState
from amoeba.store.releases import add_version
from amoeba.store.store import Store
from amoeba.store.vocabulary import (
    ActivityEvent,
    RequestState,
    UserMessageState,
)
from store.activity_cases import add_case
from store.activity_expected import ExpectedLine, line
from store.activity_messages import message_to
from store.activity_rows import (
    WakeTimes,
    amoeba_answers,
    as_key,
    ask,
    commit_of,
    dismiss,
    end_request,
    give,
    key_of,
    note,
    pm_answers,
    report_release,
    report_session,
    say,
    send,
    start_wake,
)
from store.activity_support import BOTH_PROGRAMS, EVERYONE
from store.activity_world import (
    ALPHA,
    BETA,
    DESKTOP,
    LOCAL,
    MEMBER_AT,
    PROGRAMS_OF,
    write_on,
)
from store.user_message_support import end_message

HOUR: Final = timedelta(hours=1)


class RandomRows:
    """Writes one record of a random kind at a time, from a fixed seed.

    Times are drawn from a few slots of each span, so many rows share one, and half the
    slots have microseconds.
    """

    #: How many different times one call uses.
    SLOTS: Final = 12

    def __init__(self, store: Store, seed: int) -> None:
        self._store = store
        self._random = random.Random(seed)  # noqa: S311 - test data, not a secret
        self._numbers = count(1)
        self._prefix = f"seed{seed}"
        #: How each question ends, in turn: seven, so it is out of step with the kinds.
        self._endings = ("open", "amoeba", "pm", "closed", "amoeba", "pm", "closed")

    def add(
        self, number: int, start: datetime, span: timedelta = HOUR
    ) -> list[ExpectedLine]:
        """``number`` records with times in ``span`` from ``start``; their lines, in
        the order written."""
        slots = [
            start
            + timedelta(seconds=self._random.randrange(1, int(span.total_seconds())))
            + timedelta(microseconds=self._random.choice([0, 500000, 123456]))
            for _ in range(self.SLOTS)
        ]
        writers = (
            self._request,
            self._note,
            self._question,
            self._standing,
            self._release,
            self._wake,
            self._report,
            self._said,
            self._message,
            self._case,
        )
        lines: list[ExpectedLine] = []
        for index in range(number):
            first, second = sorted(self._random.sample(slots, 2))
            # Each kind in turn, so a few rows already have every kind.
            lines += writers[index % len(writers)](next(self._numbers), first, second)
        return lines

    def _member(self) -> str:
        return self._random.choice(sorted(PROGRAMS_OF))

    def _request(
        self, number: int, first: datetime, second: datetime
    ) -> list[ExpectedLine]:
        message_id = f"{self._prefix}-ask-{number}"
        members = {self._member(), self._member()}
        sender, recipient = min(members), max(members)
        programs = _programs_of(members)
        lines = [line(ActivityEvent.REQUEST_SENT, message_id, first, members, programs)]
        with self._store.write() as transaction:
            send(transaction, message_id, sender, recipient, first)
            if self._random.random() < 0.7:
                state = self._random.choice(sorted(RequestState.terminal()))
                end_request(transaction, message_id, second, state)
                lines.append(
                    line(
                        ActivityEvent.REQUEST_ENDED,
                        message_id,
                        second,
                        members,
                        programs,
                    )
                )
        return lines

    def _note(self, number: int, first: datetime, _: datetime) -> list[ExpectedLine]:
        message_id = f"{self._prefix}-note-{number}"
        sender, member = self._member(), self._member()
        program = self._random.choice([None, ALPHA, BETA])
        others = self._random.sample(sorted(PROGRAMS_OF), 2)
        delivered = [member] if program is None else others
        with self._store.write() as transaction:
            note(
                transaction,
                message_id,
                sender,
                first,
                member=member if program is None else None,
                program=program,
                delivered=delivered,
            )
        members = {sender, *delivered}
        programs = _programs_of(members)
        if program is not None:
            programs.add(program)
        return [line(ActivityEvent.NOTE_SENT, message_id, first, members, programs)]

    def _question(
        self, number: int, first: datetime, second: datetime
    ) -> list[ExpectedLine]:
        key, member = key_of(f"{self._prefix}-{number}"), self._member()
        programs = PROGRAMS_OF[member]
        asked = line(
            ActivityEvent.QUESTION_ASKED, as_key(key), first, [member], programs
        )
        with self._store.write() as transaction:
            ask(transaction, key, member, first)
            match self._endings[number % len(self._endings)]:
                case "amoeba":
                    seq = amoeba_answers(transaction, key, second)
                    return [
                        line(
                            ActivityEvent.AMOEBA_ANSWERED,
                            seq,
                            second,
                            [member],
                            programs,
                        )
                    ]
                case "pm":
                    seq = pm_answers(transaction, key, second)
                    return [
                        asked,
                        line(
                            ActivityEvent.PM_ANSWERED, seq, second, [member], programs
                        ),
                    ]
                case "closed":
                    dismiss(transaction, key, second)
                    return [
                        asked,
                        line(
                            ActivityEvent.QUESTION_CLOSED,
                            as_key(key),
                            second,
                            [member],
                            programs,
                        ),
                    ]
                case _:
                    return [asked]

    def _standing(
        self, number: int, first: datetime, _: datetime
    ) -> list[ExpectedLine]:
        ruling = f"{self._prefix} ruling {number}"
        event = ActivityEvent.STANDING_GIVEN
        with self._store.write() as transaction:
            match self._random.choice(["all", "program", "member"]):
                case "all":
                    given = give(transaction, ruling, first)
                    return [line(event, given, first, EVERYONE, BOTH_PROGRAMS)]
                case "program":
                    program = self._random.choice([ALPHA, BETA])
                    given = give(transaction, ruling, first, program=program)
                    reached = {m for m, held in PROGRAMS_OF.items() if program in held}
                    return [line(event, given, first, reached, [program])]
                case _:
                    member = self._member()
                    given = give(transaction, ruling, first, member=member)
                    return [line(event, given, first, [member], PROGRAMS_OF[member])]

    def _release(
        self, number: int, first: datetime, second: datetime
    ) -> list[ExpectedLine]:
        member = self._member()
        programs = PROGRAMS_OF[member]
        commit_number = self._random.getrandbits(100)
        with self._store.write() as transaction:
            seq = report_release(transaction, member, commit_number, first)
            lines = [
                line(ActivityEvent.RELEASE_REPORTED, seq, first, [member], programs)
            ]
            if self._random.random() < 0.5 and second > first:
                add_version(
                    transaction,
                    member,
                    commit_of(commit_number),
                    f"v{number}",
                    "changed",
                    ("cli",),
                    second,
                )
                lines.append(
                    line(
                        ActivityEvent.RELEASE_VERSIONED,
                        seq,
                        second,
                        [member],
                        programs,
                    )
                )
        return lines

    def _wake(
        self, number: int, first: datetime, second: datetime
    ) -> list[ExpectedLine]:
        member, machine = self._member(), self._random.choice([LOCAL, DESKTOP])
        wake_id = f"{self._prefix}-wake-{number}"
        with write_on(self._store, machine) as transaction:
            start_wake(transaction, wake_id, member, WakeTimes(first, second))
        return [
            line(
                ActivityEvent.WAKE_STARTED,
                wake_id,
                first,
                [member],
                PROGRAMS_OF[member],
                machine,
            )
        ]

    def _report(self, number: int, first: datetime, _: datetime) -> list[ExpectedLine]:
        member, machine = self._member(), self._random.choice([LOCAL, DESKTOP])
        with write_on(self._store, machine) as transaction:
            report = report_session(
                transaction, f"{self._prefix}-session-{number}", member, first
            )
        return [
            line(
                ActivityEvent.SESSION_REPORTED,
                report,
                first,
                [member],
                PROGRAMS_OF[member],
                machine,
            )
        ]

    def _said(self, number: int, first: datetime, _: datetime) -> list[ExpectedLine]:
        machine = self._random.choice([LOCAL, DESKTOP])
        member = MEMBER_AT[machine]
        with write_on(self._store, machine) as transaction:
            said = say(transaction, f"{self._prefix}-entry-{number}", first)
        return [
            line(
                ActivityEvent.USER_SAID,
                said,
                first,
                [member],
                PROGRAMS_OF[member],
                machine,
            )
        ]

    def _message(
        self, number: int, first: datetime, second: datetime
    ) -> list[ExpectedLine]:
        member, machine = self._member(), self._random.choice([LOCAL, DESKTOP])
        programs = PROGRAMS_OF[member]
        sent, ended = ActivityEvent.MESSAGE_SENT, ActivityEvent.MESSAGE_ENDED
        with self._store.write() as transaction:
            words = f"{self._prefix} words {number}"
            key = message_to(transaction, words, first, member=member, machine=machine)
            lines = [line(sent, key, first, [member], programs, machine)]
            if self._random.random() < 0.7:
                state = self._random.choice(sorted(UserMessageState.ended()))
                end_message(transaction, key, state, second)
                lines.append(line(ended, key, second, [member], programs, machine))
        return lines

    def _case(
        self, _number: int, first: datetime, second: datetime
    ) -> list[ExpectedLine]:
        member, machine = self._member(), self._random.choice([LOCAL, DESKTOP])
        programs = PROGRAMS_OF[member]
        closes = self._random.random() < 0.7
        with self._store.write() as transaction:
            key = add_case(
                transaction,
                CaseState.CLOSED if closes else CaseState.FOR_PM,
                first,
                member=member,
                machine=machine,
                changed_at=second if closes else first,
            )
        opened = line(
            ActivityEvent.CASE_OPENED, key, first, [member], programs, machine
        )
        if not closes:
            return [opened]
        return [
            opened,
            line(ActivityEvent.CASE_CLOSED, key, second, [member], programs, machine),
        ]


def _programs_of(members: Iterable[str]) -> set[str]:
    return {program for member in members for program in PROGRAMS_OF[member]}
