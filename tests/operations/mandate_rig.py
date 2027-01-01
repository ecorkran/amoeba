"""Mandates given and carried through their steps, as the hub runs them, for tests
(slice 325)."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Final

from store.user_message_support import beat, write_message

from amoeba.operations.mandate_models import CarryOnRejection, MandateView
from amoeba.operations.mandate_outcomes import Reading
from amoeba.operations.mandate_plan import PlanReport, PlanRun
from amoeba.operations.steps.models_mandates import (
    CarriedMandate,
    MandateGiveReply,
    MandateLookReply,
    MandateNextReply,
    MandateTermsReply,
    NextOutcome,
    StepToDo,
)
from amoeba.store.machines import acting_machine_name
from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_steps import MandateStep, steps_of
from amoeba.store.mandates import get_mandate
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import get_session
from amoeba.store.vocabulary import ReportSource, SessionState
from operations.case_steps_support import CONVERSATION, KEEP_DAYS, CaseRig
from operations.mandate_looks import PLAN, with_runs
from operations.message_support import RECIPIENT

SESSION: Final = "a" * 32
HE_SAID: Final = "carry on with 100, each slice end to end"


def give_document(*said: int, **changed: Any) -> dict[str, Any]:
    """A mandate for initiative 100, each slice end to end, as ``mandate_terms`` takes
    it. ``parts`` changes some of its parts."""
    parts = {"initiative": 100, "order": "slices", **changed.pop("parts", {})}
    here = {"project_id": RECIPIENT}
    return {"here": here, "said": list(said), "parts": parts, **changed}


class MandateRig(CaseRig):
    """The rig of the cases with a live session in the conversation."""

    def beat(
        self,
        session: str = SESSION,
        conversation: str | None = CONVERSATION,
        member: str = RECIPIENT,
    ) -> None:
        """The session is seen now, and is in the conversation."""
        with self.store.write() as transaction:
            beat(transaction, session, member_id=member, now=self.now)
            if conversation is None:
                return
            row = get_session(transaction, session)
            assert row is not None
            add_report(
                transaction,
                row,
                state=SessionState.WAITING,
                line=None,
                source=ReportSource.HOOK,
                hook_order=1,
                conversation_id=conversation,
                now=self.now,
            )

    def write_on_page(self, text: str, session: str = SESSION) -> int:
        """The user's message to the session; the number of its record."""
        with self.store.write() as transaction:
            write_message(
                transaction,
                text,
                session_id=session,
                member_id=RECIPIENT,
                machine=acting_machine_name(transaction),
                now=self.now,
                ttl=KEEP_DAYS,
            )
            row = transaction.execute("SELECT MAX(id) FROM said_records").fetchone()
        return int(row[0])

    def terms(self, *said: int, **changed: Any) -> MandateTermsReply:
        reply = self.run("mandate_terms", give_document(*said, **changed))
        assert isinstance(reply, MandateTermsReply)
        return reply

    def give(self, *said: int, **changed: Any) -> MandateGiveReply:
        document = give_document(*said, **{"steps_left": 6, "via": "mcp", **changed})
        reply = self.run("mandate_give", document)
        assert isinstance(reply, MandateGiveReply)
        return reply

    def given(self, *said: int, **changed: Any) -> MandateView:
        """A mandate that was not there before, given with a new record unless the
        numbers are said."""
        numbers = said or (self.say(f"order-{self.count_mandates()}", HE_SAID),)
        reply = self.give(*numbers, **changed)
        assert reply.mandate is not None, reply.refused
        assert not reply.unchanged
        return reply.mandate

    def refusals(self, *said: int, **changed: Any) -> CarryOnRejection:
        """Why there can be no such mandate. Both steps say the same, and write
        nothing."""
        before = self.count_mandates()
        terms, give = self.terms(*said, **changed), self.give(*said, **changed)
        assert terms.refused is not None
        assert terms.refused == give.refused
        assert self.count_mandates() == before
        return terms.refused.rejection

    def look(self, conversation: str = CONVERSATION) -> CarriedMandate | None:
        reply = self.run("mandate_look", {"conversation": conversation})
        assert isinstance(reply, MandateLookReply)
        return reply.carried

    def next_document(
        self, plan: PlanReport = PLAN, looked: CarriedMandate | None = None
    ) -> dict[str, Any]:
        """What the hook sends when the user wrote nothing after the look, which is the
        one given or one made now. Words written on the page before it are read."""
        looked = looked or self.look()
        assert looked is not None
        page = max(
            (each.record.id for each in looked.page_words),
            default=looked.read.page_said,
        )
        return {
            "conversation": CONVERSATION,
            "mandate": looked.mandate.mandate,
            "plan": plan.model_dump(mode="json"),
            "reading": None,
            "read": {"entry": looked.read.entry, "page_said": page},
            "wrote_after": False,
            "agent_said": None,
        }

    def next(
        self,
        plan: PlanReport = PLAN,
        *,
        runs: Iterable[PlanRun] = (),
        reading: Reading | None = None,
        looked: CarriedMandate | None = None,
        **changed: Any,
    ) -> MandateNextReply:
        """What happens next."""
        document = self.next_document(with_runs(plan, *runs), looked)
        if reading is not None:
            document["reading"] = reading.model_dump(mode="json")
        reply = self.run("mandate_next", document | changed)
        assert isinstance(reply, MandateNextReply)
        return reply

    def step(self, plan: PlanReport = PLAN, **changed: Any) -> StepToDo:
        """The step that is given now."""
        reply = self.next(plan, **changed)
        assert reply.outcome is NextOutcome.STEP, reply
        assert reply.step is not None
        return reply.step

    def mandate(self, number: int = 1) -> Mandate:
        with self.store.read() as transaction:
            found = get_mandate(transaction, number)
        assert found is not None
        return found

    def steps(self, number: int = 1) -> tuple[MandateStep, ...]:
        with self.store.read() as transaction:
            return steps_of(transaction, number)

    def count_mandates(self) -> int:
        with self.store.read() as transaction:
            row = transaction.execute("SELECT COUNT(*) FROM mandates").fetchone()
        return int(row[0])
