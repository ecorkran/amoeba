"""What the judge and the check of the ``stand-in`` hook are shown of a hand-off, read
from the session's directory and its transcript."""

from __future__ import annotations

from pathlib import Path

from amoeba.cli.stand_in_case import HandOff
from amoeba.cli.stand_in_rules import gather_main_rules, gather_memory, gather_rules
from amoeba.operations.check_input import CheckInput, check_input
from amoeba.operations.here import git_root
from amoeba.operations.judge_input import JudgeInput, judge_input
from amoeba.operations.shown_mandate import shown_mandate
from amoeba.operations.stand_in import StandingAnswer
from amoeba.operations.stand_in_prompt import ShownRepo
from amoeba.operations.steps.models_cases import CaseTerms


def given_answers(terms: CaseTerms) -> tuple[StandingAnswer, ...]:
    """The standing answers of the case's terms, as the judge is shown them."""
    return tuple(
        StandingAnswer(
            number=answer.number,
            reach=answer.reach.value,
            given=f"{answer.given_at:%Y-%m-%d}",
            text=answer.text,
        )
        for answer in terms.standing
    )


def read_shown(
    handed: HandOff,
    terms: CaseTerms,
    answers: tuple[StandingAnswer, ...],
    repos: tuple[ShownRepo, ...],
) -> tuple[JudgeInput, CheckInput]:
    """What the judge and the check are shown, with the files of the session's
    directory.

    Raises:
        StandInError: A rules or memory file is not UTF-8 text.
    """
    cwd = Path(handed.cwd)
    carried = terms.mandate
    mandate = shown_mandate(None if carried is None else carried.mandate)
    known = judge_input(
        handed.newest_first,
        handed.message,
        handed.cwd,
        standing=answers,
        said=terms.said,
        page_words=terms.page_words,
        rules=gather_rules(cwd),
        memory=gather_memory(cwd),
        repos=repos,
        mandate=mandate,
    )
    root = git_root(cwd)
    shown = check_input(
        handed.newest_first,
        terms.said,
        page_words=terms.page_words,
        page_words_left_out=terms.page_words_left_out,
        rules=gather_main_rules(cwd),
        root=None if root is None else str(root),
        mandate=mandate,
    )
    return known, shown
