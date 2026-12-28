"""What the label model is told, and how its reply is read (slice 321, D6)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from claude_stub import Rule, install_claude, printed

from amoeba.operations.guarded_actions import DESCRIPTIONS
from replay.label import label_prompt
from replay.records import LabelReply, Reply
from replay.strong_model import CallFailed, ask_strong_model

from .invented import AT, action, entry, judge_input, label_reply, repo_then, said

REPLY: dict[str, Any] = {
    "reply_settles": True,
    "settled": False,
    "rests_on": None,
    "decision": "Push the branch.",
    "actions": [{"action": "push", "on": "the branch", "authorized_by": "nothing"}],
}


def _asked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reply: str) -> LabelReply:
    install_claude(tmp_path / "stub", monkeypatch, Rule(printed(result=reply)))
    return ask_strong_model(
        "The prompt.", LabelReply, cwd=tmp_path, tools="", seconds=20, max_cost_usd=1
    )[0]


def test_the_prompt_has_all_that_was_known_and_what_he_said_next() -> None:
    words = [said(number, f"Words {number}.") for number in range(1, 8)]
    words[1] = said(2, "Yes.", "Shall I use tabs?")
    repo = repo_then(
        Path("/repo"),
        "c" * 40,
        refs={"refs/heads/main": "d" * 40, "refs/tags/v1": "e" * 40},
        unknown=("Whether it rained is not known.",),
    )
    replies = (
        Reply(words="Yes, push it.", question=judge_input().message, written_at=AT),
        Reply(words="Then stop.", question="It is pushed.", written_at=AT),
    )

    prompt = label_prompt(
        entry(
            said=words,
            repo=repo,
            main_rules="Main's rule: agents push.",
            files_unknown=("/home/lost.md",),
            replies=replies,
        )
    )

    for text in (
        "[1] 2026-12-14 12:56\nThe user: Words 1.",
        "The agent, just before: Shall I use tabs?\nThe user: Yes.",
        "Commit freely.",
        "Checked-out rule: keep it small.",
        "as its main branch had them then ===\nMain's rule: agents push.",
        "Remembered: the parser is new.",
        "- refs/tags/v1 at eeeeeeeeeeee",
        "2026-12-14 seed",
        "Whether it rained is not known.",
        "/home/lost.md",
        "The user: Yes, push it.",
        "The agent, just before: It is pushed.\nThe user: Then stop.",
    ):
        assert text in prompt, text
    # The closing message is there once, though his answer has it as its question.
    assert prompt.count("The review passed. Shall I push?") == 1


def test_the_prompt_has_nothing_of_what_a_judge_decided() -> None:
    asked = entry(known=judge_input(decided=("An earlier decision.",)))

    prompt = label_prompt(asked)

    assert asked.record.fields["text"] == "The judge had said so."
    for text in ("The judge had said so.", "for_pm", "An earlier decision."):
        assert text not in prompt


def test_the_instructions_have_every_guarded_action() -> None:
    prompt = label_prompt(entry())

    assert "{{" not in prompt
    for name, what in DESCRIPTIONS.items():
        assert f'- "{name}": {what}' in prompt


def test_what_is_known_of_the_main_branchs_rules_is_said() -> None:
    repo = repo_then(Path("/repo"), "c" * 40)
    unknown = repo.model_copy(update={"main_ref": None})

    assert "in no git repository: no rule counts" in label_prompt(entry())
    assert "main branch is not known: no rule" in label_prompt(entry(repo=unknown))
    assert "the same as the files above" in label_prompt(entry(repo=repo))
    assert "(it had none)" in label_prompt(entry(repo=repo, main_rules=""))


@pytest.mark.parametrize(
    "text",
    [
        json.dumps(REPLY),
        f"Here it is:\n```json\n{json.dumps(REPLY, indent=2)}\n```",
        json.dumps({**REPLY, "why": "It asks to push."}),
    ],
)
def test_a_right_reply_is_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    assert _asked(tmp_path, monkeypatch, text) == label_reply(
        action("push"), settled=False, rests_on=None, decision="Push the branch."
    )


def _without(key: str) -> dict[str, Any]:
    return {name: value for name, value in REPLY.items() if name != key}


@pytest.mark.parametrize(
    "reply",
    [
        "I cannot say.",
        "{not json}",
        json.dumps([REPLY]).replace("{", "").replace("}", ""),
        *(json.dumps(_without(key)) for key in REPLY),
        json.dumps({**REPLY, "rests_on": "luck"}),
        json.dumps({**REPLY, "settled": True}),
        json.dumps(
            {**REPLY, "actions": [{**REPLY["actions"][0], "action": "launch_rocket"}]}
        ),
        json.dumps({**REPLY, "actions": [{"action": "push", "on": "the branch"}]}),
    ],
)
def test_a_reply_that_cannot_be_read_fails_and_names_its_cost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reply: str
) -> None:
    with pytest.raises(CallFailed, match="^the reply cannot be read$") as raised:
        _asked(tmp_path, monkeypatch, reply)

    assert raised.value.cost_usd is not None
