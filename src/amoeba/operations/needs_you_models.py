"""The request and result of ``needs_you``: everything that waits on the PM (383, D1).

An entry is worked out when it is asked for and stored nowhere. ``status`` holds the
same entries and the same waiting work for its scope (D3).
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from amoeba.operations.decisions_models import MemberName
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.user_message_models import UserMessageView
from amoeba.store.answer_values import DeclineReason


class NeedsYouKind(StrEnum):
    """Why an entry waits on the PM, in the order the kinds are listed. A sentence
    clears the first two."""

    QUESTION = "question"
    SESSION = "session"
    #: The user's own message, whose session ended before it answered (386, D6).
    UNDELIVERED_MESSAGE = "undelivered_message"
    REFUSED_RESUME = "refused_resume"
    PAUSED_RUN = "paused_run"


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


class NeedsYouEntry(FrozenModel):
    """One thing that waits on the PM."""

    kind: NeedsYouKind
    #: Null for a run whose listing gave no time. A paused run's is its machine's clock.
    since: datetime | None
    #: Null for a run no member could be found for.
    member: MemberName | None
    #: Every program the member is in, sorted.
    programs: tuple[str, ...]
    #: Null for a question whose machine was removed.
    machine: str | None
    #: The question, the session's line, or why the run stopped: another agent's text.
    #: Null when there is none, and for a message, whose words are the user's own.
    text: str | None
    #: What clears it from a terminal, ready to copy. Empty for a session, which is
    #: answered in its own window.
    commands: tuple[str, ...]
    #: The machine the commands must run on; null when any joined one will do.
    run_on: str | None
    #: Null for a session and a message.
    run: NeedsYouRun | None = None
    #: Null for anything else.
    session: NeedsYouSession | None = None
    #: The user's undelivered message, whole; null for anything else.
    message: UserMessageView | None = None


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


class NeedsYouResult(FrozenModel):
    """Everything that waits on the PM, on every machine."""

    outcome: NeedsYouOutcome
    rejection: RejectCode | None = None
    problems: tuple[str, ...] = ()
    #: Beside any entry: its text was written by an agent.
    notice: str | None = None
    #: By kind, then oldest first.
    entries: tuple[NeedsYouEntry, ...] = ()
    #: Every machine that can call, by name.
    machines: tuple[NeedsYouMachine, ...] = ()
