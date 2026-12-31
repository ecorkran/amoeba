"""The request and result of ``needs_you``: everything that waits on the PM (383, D1).

An entry is worked out when it is asked for and stored nowhere. ``status`` holds the
same entries and the same waiting work for its scope (D3).
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from amoeba.look_ups.models import LookUpName
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.mandate_models import MandateStepView
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.user_message_models import UserMessageView, Writing
from amoeba.store.answer_values import DeclineReason
from amoeba.store.case_values import CaseReason


class NeedsYouKind(StrEnum):
    """Why an entry waits on the PM."""

    #: A question an agent left at the end of its turn, which was not settled (324).
    CASE = "case"
    #: A paused run's.
    QUESTION = "question"
    SESSION = "session"
    #: The user's own message, whose session ended before it answered (386, D6).
    UNDELIVERED_MESSAGE = "undelivered_message"
    REFUSED_RESUME = "refused_resume"
    PAUSED_RUN = "paused_run"


class NeedsYouPart(StrEnum):
    """What the PM has to do about an entry, in the order the parts are listed (324,
    D1)."""

    #: Make a choice, or say something that only they know.
    DECIDE = "decide"
    #: Say yes to a release that is ready.
    RELEASE = "release"
    #: Do something themselves.
    BY_HAND = "by_hand"
    #: Nothing: a session waits and asked nothing.
    NO_QUESTION = "no_question"


class Stalls(StrEnum):
    """What stands still until an entry is cleared, in the order within a part."""

    #: A pipeline run.
    RUN = "run"
    #: An initiative that a session carries on with (325).
    MANDATE = "mandate"
    #: A live session that waits.
    SESSION = "session"
    NONE = "none"


class NeedsYouRequest(FrozenModel):
    """``needs_you`` takes no arguments."""


class NeedsYouRun(FrozenModel):
    """The run of an entry. What does not apply to the entry's kind is null."""

    run_id: str
    #: The pause, as Squadron wrote it: with ``run_id`` the key for ``answer`` and
    #: ``dismiss``. Null for a paused run whose listing gave no time.
    paused_at: str | None
    #: The run's checkout, on the entry's machine.
    directory: str | None
    slice_label: str | None = None
    #: Why the question waits, for a question and a refused resume.
    waiting_reason: DeclineReason | None = None
    waiting_detail: str | None = None
    #: A refused resume: the answer that was not taken, and why.
    answer: str | None = None
    resume_detail: str | None = None
    #: A paused run: its pipeline, and Squadron's own word for the checkpoint.
    pipeline: str | None = None
    checkpoint_kind: str | None = None
    #: A paused run: what Amoeba could not read or find of it.
    problem: str | None = None


class NeedsYouSession(FrozenModel):
    """The session of an entry; with the entry's machine, the window to answer in."""

    session_id: str
    client: str
    directory: str


class LookedAtView(FrozenModel):
    """One thing the judge of a case looked up. Its answer, which others may have
    written, is only in the case's own record."""

    name: LookUpName
    #: False when it could not be told.
    known: bool
    #: One line that code wrote; empty when there is none.
    fact: str


class NeedsYouMandate(FrozenModel):
    """The mandate that waits for a case (325, D7)."""

    #: Its number.
    mandate: int
    initiative: int
    #: The step claimed last; null before the first.
    step: MandateStepView | None
    #: As of the last look at the plan; null before the first.
    steps_left: int | None


class NeedsYouCase(FrozenModel):
    """The case of an entry: what Amoeba makes of the question."""

    #: Its number.
    case: int
    reason: CaseReason
    #: Whether no model gave a verdict on it, or its decision could not be checked.
    not_judged: bool
    #: The judge's text when it left the case to the PM; for any other reason what
    #: failed, or the agent's message when it declined. Null when there is none.
    why: str | None
    #: Null when Amoeba has none.
    recommendation: str | None
    #: Whether the recommendation can be taken whole, in one press.
    can_take: bool
    #: In the order they were asked.
    looked_at: tuple[LookedAtView, ...]
    #: Whether the session would be told of an answer given now.
    writing: Writing
    #: The session that asked; null when none is running.
    session: NeedsYouSession | None
    #: The mandate that goes on once the case is answered; null when none waits for it.
    mandate: NeedsYouMandate | None = None


class NeedsYouEntry(FrozenModel):
    """One thing that waits on the PM."""

    kind: NeedsYouKind
    part: NeedsYouPart
    stalls: Stalls
    #: Null for a run whose listing gave no time. A paused run's is its machine's clock.
    since: datetime | None
    #: Null for a run no member could be found for.
    member: MemberName | None
    #: Every program the member is in, sorted.
    programs: tuple[str, ...]
    #: Null for a question whose machine was removed.
    machine: str | None
    #: The question, the session's line, or why the run stopped: another agent's text,
    #: or for a case the judge's wording of what the agent asked.
    #: Null when there is none, and for a message, whose words are the user's own.
    text: str | None
    #: What clears it from a terminal, ready to copy. Empty for a session, which is
    #: answered in its own window.
    commands: tuple[str, ...]
    #: The machine the commands must run on; null when any joined one will do.
    run_on: str | None
    #: Null for a case, a session and a message.
    run: NeedsYouRun | None = None
    #: Null for anything else.
    session: NeedsYouSession | None = None
    #: The user's undelivered message, whole; null for anything else.
    message: UserMessageView | None = None
    #: Null for anything else.
    case: NeedsYouCase | None = None


class WaitingWorkKind(StrEnum):
    """What a machine will do at its next call."""

    #: Hand an answer back to its run.
    ANSWER = "answer"
    #: Take a question up again whose answering stopped part-way.
    QUESTION = "question"


class WaitingWork(FrozenModel):
    """Work for a machine's next call. Not an entry: the PM has nothing to decide."""

    run_id: str
    paused_at: str
    member: MemberName
    kind: WaitingWorkKind
    #: When the answer, or the question, was recorded.
    since: datetime
    #: What ends the wait without the machine, from any joined machine.
    commands: tuple[str, ...]


class NeedsYouMachine(FrozenModel):
    """A machine that can call, and how fresh what the list says of it is."""

    name: str
    last_called_at: datetime | None
    #: Null when it never reported its runs.
    runs_reported_at: datetime | None
    #: Why its last report gave no runs, or cannot be read.
    runs_problem: str | None
    waiting_work: tuple[WaitingWork, ...]


class NeedsYouOutcome(StrEnum):
    LISTED = "listed"
    REJECTED = "rejected"


class NeedsYouPeriod(FrozenModel):
    """What became of the cases that opened in one period of 24 hours (324, D8)."""

    since: datetime
    until: datetime
    #: Became the PM's, those that asked nothing left out.
    reached: int
    #: Of these, answered on the page with "Do this".
    took_recommendation: int
    #: Settled without the PM, and still so.
    settled: int


class NeedsYouResult(FrozenModel):
    """Everything that waits on the PM, on every machine."""

    outcome: NeedsYouOutcome
    rejection: RejectCode | None = None
    problems: tuple[str, ...] = ()
    #: Beside any entry: its text was written by an agent.
    notice: str | None = None
    #: By part, then by what they stall, then oldest first.
    entries: tuple[NeedsYouEntry, ...] = ()
    #: Every machine that can call, by name.
    machines: tuple[NeedsYouMachine, ...] = ()
    #: The last seven periods, the newest first and ending now.
    measure: tuple[NeedsYouPeriod, ...] = ()
