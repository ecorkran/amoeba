"""``label`` and ``show``, with a program in place of Claude Code (slice 321, D6)."""

from __future__ import annotations

import json
import os
import shutil
import signal
import sys
import time
from pathlib import Path
from typing import Any

import pytest
from claude_stub import ClaudeStub, Rule, install_claude, printed
from git_repo import make_repo
from live_environment import process_environment
from process_containment import contained_popen

from replay import git_calls
from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import open_set
from replay.kept import read_label, read_sample, write_entry
from replay.past_repo import repo_then
from replay.records import (
    Entry,
    EntryState,
    Label,
    LeftOut,
    RepoThen,
    SampleGroup,
)
from replay.sample import sample_ids

from .invented import AT, entry, judge_input, label_reply, the_set

pytestmark = pytest.mark.usefixtures("bare_home")

type Printed = pytest.CaptureFixture[str]


@pytest.fixture
def claude(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ClaudeStub:
    return install_claude(tmp_path / "stub", monkeypatch, _says())


def _says(when: str = "", *, cost: float = 0.25, **changed: Any) -> Rule:
    """The label model's reply to a prompt that holds ``when``."""
    reply = label_reply().model_dump(mode="json")
    text = json.dumps({**reply, **changed})
    return Rule(printed(result=text, total_cost_usd=cost), when=when)


UNREADABLE = Rule(printed(result="I cannot say.", total_cost_usd=0.25))
USAGE_LIMIT = Rule(
    printed(result="Usage limit reached", is_error=True, total_cost_usd=0),
    exit_code=1,
)


def _add(*entries: Entry) -> None:
    with open_set() as files:
        for each in entries:
            write_entry(files, each)


def _named(number: int, **changed: Any) -> Entry:
    """Entry ``e<number>``, whose closing message is its own."""
    message = f"Message {number} of these. Shall I push?"
    return entry(f"e{number}", known=judge_input(message=message), **changed)


def _label(max_cost: float = 100) -> int:
    return main(["label", "--max-cost", str(max_cost)])


def _kept(entry_id: str) -> Label:
    found = read_label(the_set(), entry_id, pytest.fail)
    assert found is not None
    return found


def test_an_entry_is_labelled_in_its_past_repo(
    claude: ClaudeStub, tmp_path: Path
) -> None:
    checkout = make_repo(tmp_path / "repo")
    repo = repo_then(checkout, AT.replace(year=2030))
    assert isinstance(repo, RepoThen)
    _add(entry("e1", repo=repo), entry("e2"))

    assert _label() == EXIT_DONE

    in_repo, in_none = sorted(claude.calls, key=lambda call: -len(call.files))
    assert ".git" in in_repo.files and in_none.files == []
    for call in claude.calls:
        assert Path(call.directory).parent == the_set().work
        assert not Path(call.directory).exists()
        assert call.option("--model") == "opus"
        assert call.option("--tools") == "Read,Grep,Glob"
        assert float(call.option("--max-budget-usd") or 0) == 2
        assert {"--restricted", "--safe-mode"} <= set(call.arguments)
        assert call.child == "1"
    assert _kept("e1").reply == label_reply()
    assert _kept("e1").cost_usd == 0.25


def test_what_a_label_says_decides_whether_the_entry_is_counted(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer(
        [
            _says(
                "Message 1 ",
                reply_settles=False,
                settled=None,
                rests_on=None,
                decision=None,
            ),
            _says("Message 2 ", rests_on="elsewhere"),
            _says("Message 3 ", settled=False, rests_on="elsewhere"),
            _says(),
        ]
    )
    _add(*(_named(number) for number in range(1, 5)))

    assert _label() == EXIT_DONE

    out = capsys.readouterr().out
    assert "labelled: 4, on average $0.25; spent: $1.00\n" in out
    for line in (
        "to be labelled: 0",
        "usable: 1",
        "left out: 3",
        "  needs_other_facts: 2",
        "  reply_says_nothing: 1",
        "  settled: 1 of 35",
        "  the user's: 0 of 35",
    ):
        assert f"{line}\n" in out, line
    assert "Message" not in out
    assert len(claude.calls) == 4

    claude.forget()
    assert _label() == EXIT_DONE
    assert claude.calls == []


def test_a_reply_that_cannot_be_read_three_times_leaves_the_entry_out(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([UNREADABLE])
    _add(entry("e1"))

    for failures in (1, 2):
        assert _label() == EXIT_DONE
        assert (_kept("e1").failures, _kept("e1").left_out) == (failures, None)
        assert "to be labelled: 1\n" in capsys.readouterr().out
    _label()

    assert _kept("e1").left_out is LeftOut.LABEL_FAILED
    assert "  label_failed: 1\n" in capsys.readouterr().out
    claude.forget()
    _label()
    assert claude.calls == []


def test_a_right_reply_after_a_failure_is_the_label(claude: ClaudeStub) -> None:
    claude.answer([UNREADABLE])
    _add(entry("e1"))
    _label()
    claude.answer([_says()])

    _label()

    assert (_kept("e1").failures, _kept("e1").reply) == (0, label_reply())


def test_a_label_that_cannot_be_read_is_made_again(
    claude: ClaudeStub, capsys: Printed
) -> None:
    _add(entry("e1"))
    _label()
    the_set().label("e1").write_text('{"model": "op')
    claude.forget()
    capsys.readouterr()

    assert main(["build"]) == EXIT_DONE
    assert "its label cannot be read: e1" in capsys.readouterr().out
    assert _label() == EXIT_DONE

    assert len(claude.calls) == 1
    assert _kept("e1").reply == label_reply()
    assert "its label cannot be read: e1" in capsys.readouterr().out


def test_a_commit_that_is_gone_leaves_the_entry_out(
    claude: ClaudeStub, tmp_path: Path, capsys: Printed
) -> None:
    checkout = make_repo(tmp_path / "repo")
    repo = repo_then(checkout, AT.replace(year=2030))
    assert isinstance(repo, RepoThen)
    _add(entry("e1", repo=repo))
    shutil.rmtree(checkout)

    assert _label() == EXIT_DONE

    assert _kept("e1").left_out is LeftOut.REPO_GONE
    assert "  repo_gone: 1\n" in capsys.readouterr().out
    assert claude.calls == []


def test_git_that_fails_is_a_failed_call(
    claude: ClaudeStub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = repo_then(make_repo(tmp_path / "repo"), AT.replace(year=2030))
    assert isinstance(repo, RepoThen)
    _add(entry("e1", repo=repo))
    monkeypatch.setattr(git_calls, "GIT_SECONDS", 0.0001)

    assert _label() == EXIT_DONE

    assert (_kept("e1").failures, _kept("e1").reply) == (1, None)
    assert claude.calls == []
    assert not the_set().work.exists()


def test_a_usage_limit_stops_the_command_and_counts_against_no_entry(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([USAGE_LIMIT])
    _add(*(_named(number) for number in range(30)))

    assert _label(50) == EXIT_STOPPED

    stopped = capsys.readouterr()
    assert "after 5 failed calls in a row" in stopped.err
    assert "Usage limit reached" in stopped.err
    assert "entries left: 30" in stopped.err
    assert "uv run python -m replay label --max-cost 50\n" in stopped.err
    assert len(claude.calls) < 30
    assert the_set().label_ids() == []


def test_a_label_that_stops_at_its_cost_begins_the_sample(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([_says(cost=1.0)])
    _add(*(_named(number) for number in range(10, 30)))

    assert _label(6) == EXIT_STOPPED

    stopped = capsys.readouterr()
    assert "stopped at its cost limit; entries left: 15" in stopped.err
    assert "spent: $5.00" in stopped.out
    assert "  settled: 5 of 35\n" in stopped.out
    first = read_sample(the_set())
    assert first is not None
    assert sample_ids(first) == [f"e{number}" for number in range(10, 15)]

    assert _label() == EXIT_DONE
    whole = read_sample(the_set())
    assert whole is not None
    assert sample_ids(whole) == [f"e{number}" for number in range(10, 30)]


def test_labels_made_with_faulty_instructions_are_made_again(
    claude: ClaudeStub,
) -> None:
    _add(_named(1), _named(2))
    _label()
    claude.answer([_says(settled=False, rests_on=None)])
    claude.forget()

    assert main(["clear", "--labels", "--yes"]) == EXIT_DONE
    assert _label() == EXIT_DONE

    assert len(claude.calls) == 2
    sample = read_sample(the_set())
    assert sample is not None
    assert sample.groups[SampleGroup.HIS] == ("e1", "e2")
    assert sample.groups[SampleGroup.SETTLED] == ()


def test_a_label_that_is_killed_keeps_what_it_has(claude: ClaudeStub) -> None:
    slow = _says("Message 2 ")
    claude.answer([Rule(slow.output, when=slow.when, sleep=60), _says()])
    _add(_named(1), _named(2), _named(3))

    with contained_popen(
        [sys.executable, "-m", "replay", "label", "--max-cost", "100"],
        env=process_environment(
            os.environ,
            **{name: os.environ[name] for name in ("AMOEBA_HOME", "UV_TOOL_BIN_DIR")},
        ),
    ) as running:
        deadline = time.monotonic() + 30
        while the_set().label_ids() != ["e1", "e3"]:
            assert time.monotonic() < deadline
            time.sleep(0.05)
        running.send_signal(signal.SIGKILL)
        running.wait(timeout=10)
    assert the_set().sample.exists() is False

    claude.answer([_says()])
    claude.forget()
    assert _label() == EXIT_DONE

    assert len(claude.calls) == 1
    assert the_set().label_ids() == ["e1", "e2", "e3"]
    assert not the_set().work.exists()


def test_show_prints_an_entry_and_its_label(
    claude: ClaudeStub, capsys: Printed
) -> None:
    _add(entry("e1"), _named(2))
    _label()
    capsys.readouterr()

    assert main(["show", "e1"]) == EXIT_DONE

    out = capsys.readouterr().out
    assert out.startswith("entry e1: usable\n")
    for text in (
        "The review passed. Shall I push?",
        "Yes, push it.",
        "The judge had said so.",
        '"decision": "Push it."',
    ):
        assert text in out
    assert "Message 2" not in out


def test_show_prints_an_entry_that_is_left_out(capsys: Printed) -> None:
    _add(
        entry(
            "e1",
            state=EntryState.LEFT_OUT,
            left_out=LeftOut.NO_TRANSCRIPT,
            known=None,
            said=None,
            replies=None,
        )
    )

    assert main(["show", "e1"]) == EXIT_DONE

    out = capsys.readouterr().out
    assert out.startswith("entry e1: left out, no_transcript\n")
    assert "The review passed. Shall I push?" in out


def test_show_of_an_unknown_id_fails(capsys: Printed) -> None:
    assert main(["show", "e9"]) == EXIT_STOPPED
    assert "there is no entry 'e9'" in capsys.readouterr().err


@pytest.mark.parametrize("amount", ["0", "-1", "nan", "inf", "much"])
def test_a_cost_limit_is_an_amount(amount: str) -> None:
    with pytest.raises(SystemExit) as raised:
        main(["label", "--max-cost", amount])
    assert raised.value.code == 2
