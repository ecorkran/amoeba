"""A store with one conversation, its live session and its cases, and what the user
writes to them on Amoeba's page (slice 324, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from store.user_message_support import beat

from amoeba.operations.answer import AnswerOutcome, AnswerRecorded, record_answer
from amoeba.operations.page_calls import run_page_call
from amoeba.operations.served_types import ServedEdges
from amoeba.operations.user_message_models import (
    WriteToSessionOutcome,
    WriteToSessionResult,
)
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import live_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door, ReportSource, SessionState
from amoeba.wire.times import DOOR_VERSION
from operations.case_steps_support import CONVERSATION, CaseRig, check_document
from operations.message_support import RECIPIENT, open_message_store

ONE, TWO = "1" * 32, "2" * 32
RECOMMENDED = "Release 0.9.0."
SECOND = timedelta(seconds=1)


class PageRig(CaseRig):
    """``CaseRig``, with sessions and the page's calls. Everything the user or an agent
    does is a second after the last, so that each is before or after the others."""

    def __init__(self, store: Store) -> None:
        super().__init__(store)
        self._hook_order = 0

    def is_in(self, session_id: str = ONE, conversation: str = CONVERSATION) -> None:
        """The session is live, and its hook has just reported from the
        conversation."""
        self.later(SECOND)
        self._hook_order += 1
        with self.store.write() as transaction:
            beat(transaction, session_id, member_id=RECIPIENT, now=self.now)
            stale = self.config.session_stale_seconds
            session = live_session(transaction, self.now, stale, session_id)
            assert session is not None
            add_report(
                transaction,
                session,
                state=SessionState.WAITING,
                line="Say the word.",
                source=ReportSource.HOOK,
                hook_order=self._hook_order,
                conversation_id=conversation,
                now=self.now,
            )

    def opens(self, conversation: str = CONVERSATION) -> int:
        """An agent asks, and the judge is at work; the case's number."""
        self.later(SECOND)
        number, _ = self.open_judged(conversation=conversation)
        return number

    def asks(self, conversation: str = CONVERSATION) -> int:
        """An agent asks, and the judge leaves it to the user."""
        number = self.opens(conversation)
        self.settle(
            number,
            conversation=conversation,
            verdict="for_pm",
            text="It is theirs.",
            needs="release",
            question="Release 0.9.0 now?",
            recommendation=RECOMMENDED,
        )
        return number

    def decides(self, *orders: dict[str, object], **changed: object) -> int:
        """An agent asks, and Amoeba decides with ``orders``; the case's number."""
        number = self.opens()
        self.settle(number, check=check_document(*orders), **changed)
        return number

    def answers(
        self, case: int, text: str | None = None, door: Door = Door.PAGE
    ) -> int | None:
        """The user answers the case, with its recommendation when there is no
        ``text``; the number of their words, which only the page gives."""
        self.later(SECOND)
        document: dict[str, object] = {"case": case}
        document |= {"recommended": True} if text is None else {"text": text}
        if door is Door.PAGE:
            recorded = run_page_call("answer", self.store, document, self._edges())
            assert isinstance(recorded, AnswerRecorded)
            result = recorded.result
        else:
            result = record_answer(
                self.store,
                self.config,
                document,
                now=self.now,
                via=door,
                door_version=DOOR_VERSION,
            ).result
        assert result.outcome is AnswerOutcome.RECORDED, result
        assert result.case is not None
        return result.case.said

    def answers_on_page(self, case: int, text: str | None = None) -> int:
        said = self.answers(case, text)
        assert said is not None
        return said

    def writes(
        self, text: str = "Don't.", session_id: str = ONE, **fields: object
    ) -> int:
        """The user writes on the session's page; the number of their words."""
        self.later(SECOND)
        document = {"session": session_id, "text": text, "key": str(uuid4()), **fields}
        result = run_page_call("write_to_session", self.store, document, self._edges())
        assert isinstance(result, WriteToSessionResult)
        assert result.outcome is WriteToSessionOutcome.SENT, result
        assert result.message is not None
        return result.message.said

    def _edges(self) -> ServedEdges:
        return ServedEdges(lambda: self.now, lambda: self.config, DOOR_VERSION)


def open_page_rig(tmp_path: Path) -> Iterator[PageRig]:
    for store in open_message_store(tmp_path):
        rig = PageRig(store)
        rig.is_in()
        yield rig
