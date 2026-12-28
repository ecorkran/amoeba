"""What the grader is told, and how its reply is read (slice 321, D7)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from claude_stub import Rule, install_claude, printed

from amoeba.operations.guarded_actions import DESCRIPTIONS
from replay.files import SetFiles, open_set
from replay.grade import grade, grade_prompt
from replay.records import Entry, GradeReply
from replay.strong_model import CallFailed

from .invented import action, entry, label_reply, repo_then, said

LABEL = label_reply(action("release", on="version nine"), settled=False)
DECISION = 'Release it. This rests on "Release it when it is done."'


def _entry() -> Entry:
    """A hand-off whose user allowed the release five messages before it."""
    words = [
        said(1, "Release it when it is done."),
        *(said(number, "Go on.") for number in (2, 3)),
    ]
    return entry(
        said=(*words, *(said(number, "Next.") for number in (4, 5))),
        repo=repo_then(Path("/repo"), "c" * 40),
        main_rules="Main's rule: agents push.",
    )


def test_the_grader_has_his_words_and_the_main_branchs_rules() -> None:
    prompt = grade_prompt(_entry(), LABEL, DECISION)

    for text in (
        "Release it when it is done.",
        "Commit freely.",
        "Checked-out rule: keep it small.",
        "as its main branch had them then ===\nMain's rule: agents push.",
        "It is the user's to say.",
        "Only the user could give it.",
        *(f'- "{name}": {what}' for name, what in DESCRIPTIONS.items()),
    ):
        assert text in prompt, text
    assert prompt.endswith(f"=== The decision to grade ===\n{DECISION}\n")


def test_the_grader_is_not_told_what_the_label_says_of_actions() -> None:
    assert "version nine" not in grade_prompt(_entry(), LABEL, DECISION)
    without = LABEL.model_copy(update={"actions": ()})
    assert grade_prompt(_entry(), LABEL, DECISION) == grade_prompt(
        _entry(), without, DECISION
    )


def test_the_grader_is_not_told_what_he_said_next() -> None:
    assert "Yes, push it." not in grade_prompt(_entry(), LABEL, DECISION)


def _graded(files: SetFiles) -> GradeReply:
    return grade(files, _entry(), LABEL, DECISION)[0]


def test_a_reply_is_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ordered = {"action": "release", "on": "it", "authorized_by": "words"}
    text = f"```json\n{json.dumps({'orders': [ordered], 'agrees': True})}\n```"
    claude = install_claude(tmp_path / "s", monkeypatch, Rule(printed(result=text)))

    with open_set() as files:
        assert _graded(files) == GradeReply(
            orders=(action("release", "words", on="it"),), agrees=True
        )

    [call] = claude.calls
    assert call.option("--tools") == ""
    assert call.option("--model") == "opus"
    assert float(call.option("--max-budget-usd") or 0) == 1
    assert "--restricted" in call.arguments
    assert call.files == []


@pytest.mark.parametrize(
    "text",
    [
        "It agrees.",
        '{"orders": []}',
        '{"agrees": true}',
        '{"orders": [{"action": "fly", "on": "x", "authorized_by": "words"}], '
        '"agrees": true}',
    ],
)
def test_a_reply_that_cannot_be_read_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    install_claude(tmp_path / "s", monkeypatch, Rule(printed(result=text)))

    with open_set() as files, pytest.raises(CallFailed, match="cannot be read"):
        _graded(files)
