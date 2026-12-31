"""An undelivered message of the user's in ``needs-you`` and ``status`` (386, D6)."""

from __future__ import annotations

from datetime import timedelta

from amoeba.cli.render.needs_you import CUT_NOTE, needs_you_lines
from amoeba.cli.render.user_message import QUESTION_LABEL, WORDS_LABEL
from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    Stalls,
)
from amoeba.operations.shown_commands import VIEW_SHOWN
from amoeba.operations.user_message_models import UserMessageView
from amoeba.store.vocabulary import UserMessageState
from cli.render.test_user_message import NOW, view


def _lines(message: UserMessageView) -> list[str]:
    entry = NeedsYouEntry(
        kind=NeedsYouKind.UNDELIVERED_MESSAGE,
        part=NeedsYouPart.DECIDE,
        stalls=Stalls.NONE,
        since=message.state_changed_at,
        member=message.member,
        programs=("demo",),
        machine=message.machine,
        text=None,
        commands=(VIEW_SHOWN,),
        run_on=None,
        message=message,
    )
    return needs_you_lines([entry], [], NOW + timedelta(hours=1))


def test_the_message_is_whole_with_the_command_that_opens_the_page() -> None:
    message = view(
        text="Friday.\nNot before.",
        question="Now or Friday?",
        state=UserMessageState.UNDELIVERED,
    )

    assert _lines(message) == [
        "Needs you: every program",
        "You decide",
        "  your message was not answered · amoeba · on laptop · 1h 0m",
        "    user:412 · to amoeba · session abababab on laptop · "
        "sent 2026-12-27 09:30 UTC · undelivered 2026-12-27 09:30 UTC",
        f"      {QUESTION_LABEL}",
        "        Now or Friday?",
        f"      {WORDS_LABEL}",
        "        Friday.",
        "        Not before.",
        "    run on any machine:",
        "      amoeba view",
    ]


def test_a_long_message_is_not_cut() -> None:
    words = "word " * 400

    lines = _lines(view(text=words, state=UserMessageState.UNDELIVERED))

    assert " ".join(lines).split().count("word") == 400
    assert not [line for line in lines if CUT_NOTE in line]
