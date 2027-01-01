"""Everything the judge's prompt is built from, for one hand-off (slice 321, D3). Pure.

The hook makes a ``JudgeInput`` at the end of a turn, and the replay makes one for a
past turn. Both read the files and records themselves and pass in what they read, so
the same facts give the same prompt.
"""

from __future__ import annotations

from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict

from amoeba.operations.pm_requests import (
    agent_words_before_last_request,
    recent_pm_messages,
)
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.operations.stand_in import PM_REQUESTS_SHOWN, StandingAnswer
from amoeba.operations.stand_in_prompt import ShownRepo
from amoeba.operations.stand_in_said import SessionSaid, session_said
from amoeba.operations.steps.models_said import PageWordsView
from amoeba.operations.turn_decisions import turn_decisions


class JudgeInput(BaseModel):
    """What the judge is told of one hand-off, and the records it may cite."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    cwd: str
    #: The agent's closing message.
    message: str
    #: The user's last messages, oldest first, and the number of each one's record.
    requests: tuple[str, ...]
    said_numbers: tuple[int | None, ...]
    #: What the agent said just before the last of them.
    answered: str | None
    #: The section of the session's dialog answers.
    dialogs: str
    #: Every record whose number the prompt shows.
    said_shown: tuple[SaidRecordView, ...]
    standing: tuple[StandingAnswer, ...]
    rules: str
    memory: str
    #: The stand-in's earlier decisions in the turn, oldest first.
    decided: tuple[str, ...]
    #: What it may look at, the session's own first. An entry of the replay from before
    #: slice 322 has none.
    repos: tuple[ShownRepo, ...] = ()
    #: Null for a session that carries on with nothing, and in an entry of the replay.
    mandate: ShownMandate | None = None

    @property
    def said(self) -> SessionSaid:
        """The records as ``choose_quote`` takes them."""
        shown = {record.id: record for record in self.said_shown}
        return SessionSaid(self.said_numbers, self.dialogs, shown)


def judge_input(  # noqa: PLR0913 - what was known, each from its own source
    newest_first: Sequence[str],
    message: str,
    cwd: str,
    *,
    standing: Sequence[StandingAnswer],
    said: Sequence[SaidRecordView],
    rules: str,
    memory: str,
    repos: Sequence[ShownRepo],
    page_words: Sequence[PageWordsView] = (),
    mandate: ShownMandate | None = None,
) -> JudgeInput:
    """The input for a turn that ends on ``message``. ``newest_first`` are the
    transcript's lines, and ``said`` the session's newest records, newest first. Of
    ``page_words``, which the user wrote on Amoeba's page, the answers are shown: a
    message there allows nothing, and the check alone looks for a stop."""
    messages = recent_pm_messages(newest_first, PM_REQUESTS_SHOWN)
    records = session_said(said, messages, newest_first, page_words)
    return JudgeInput(
        cwd=cwd,
        message=message,
        requests=tuple(shown.words for shown in messages),
        said_numbers=records.numbers,
        answered=agent_words_before_last_request(newest_first),
        dialogs=records.dialogs,
        said_shown=tuple(records.shown.values()),
        standing=tuple(standing),
        rules=rules,
        memory=memory,
        decided=turn_decisions(newest_first).texts,
        repos=tuple(repos),
        mandate=mandate,
    )
