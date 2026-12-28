"""What the files of the replay set hold, written and read back (slice 321)."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel, ValidationError

from amoeba.operations.stand_in import Verdict
from replay.commands import main
from replay.errors import ReplayError
from replay.files import SetFiles, open_set
from replay.kept import (
    append_result,
    read_entry,
    read_label,
    read_results,
    read_run,
    read_sample,
    write_entry,
    write_label,
    write_run,
    write_sample,
)
from replay.records import (
    EntryState,
    GradeReply,
    Label,
    LabelReply,
    LeftOut,
    RunInfo,
    RunResult,
    Sample,
    SampleGroup,
    standing_of,
)

from .invented import action, entry, judge_input, label, label_reply, repo_then

RUN = RunInfo(
    id="r1",
    sample=True,
    baseline=True,
    model="sonnet",
    seconds=90,
    prompts_hash="abc",
    entries={"e1": 3},
    unlabelled=4,
)


def _no_word(entry_id: str) -> None:
    raise AssertionError(f"the label of {entry_id} was not read")


def test_each_model_is_read_back_as_it_was_written() -> None:
    # Half a character, as a transcript line that was cut has it.
    whole = entry(
        known=judge_input(message="Shall I? \ud83d"),
        repo=repo_then(Path("/repo"), "c1"),
        main_rules="Main's rule.",
        files_unknown=("/repo/CLAUDE.md",),
    )
    sample = Sample(groups={SampleGroup.HIS: ("e1",)})
    result = RunResult(
        entry="e1",
        number=2,
        verdict=Verdict.SETTLED,
        text="Push it.",
        grade=GradeReply(orders=(action("push", "words"),), agrees=True),
        cost_usd=0.03,
        seconds=4,
    )
    with open_set() as files:
        write_entry(files, whole)
        write_label(files, "e1", label(action("push", "words")))
        write_sample(files, sample)
        write_run(files, RUN)
        append_result(files, "r1", result)
        append_result(files, "r1", RunResult(entry="e1", number=3, failure="late"))

        assert read_entry(files, "e1") == whole
        assert read_label(files, "e1", _no_word) == label(action("push", "words"))
        assert read_sample(files) == sample
        assert read_run(files, "r1") == RUN
        assert [found.number for found in read_results(files, "r1")] == [2, 3]
        assert read_results(files, "r1")[0] == result


def test_a_cut_last_result_is_not_there_and_the_next_one_is_whole() -> None:
    with open_set() as files:
        write_run(files, RUN)
        for number in (1, 2):
            append_result(files, "r1", RunResult(entry="e1", number=number))
        path = files.results("r1")
        path.write_bytes(path.read_bytes()[:-9])

        assert [found.number for found in read_results(files, "r1")] == [1]
        append_result(files, "r1", RunResult(entry="e1", number=2))
        assert [found.number for found in read_results(files, "r1")] == [1, 2]


type _File = tuple[Callable[[SetFiles], Path], Callable[[SetFiles], BaseModel | None]]


def _entry_file(files: SetFiles) -> Path:
    return files.entry("e1")


def _run_file(files: SetFiles) -> Path:
    return files.run_info("r1")


def _sample_file(files: SetFiles) -> Path:
    return files.sample


def _read_entry(files: SetFiles) -> BaseModel:
    return read_entry(files, "e1")


def _read_run(files: SetFiles) -> BaseModel:
    return read_run(files, "r1")


FILES: dict[str, _File] = {
    "entry": (_entry_file, _read_entry),
    "sample": (_sample_file, read_sample),
    "run": (_run_file, _read_run),
}


@pytest.mark.parametrize("kind", FILES)
@pytest.mark.parametrize("held", ["{", '{"secret words": 1}'])
def test_a_file_that_cannot_be_read_is_named_and_clear_still_works(
    kind: str, held: str
) -> None:
    path_of, read = FILES[kind]
    with open_set() as files:
        path = path_of(files)
        files.write(path, held.encode())
        with pytest.raises(ReplayError) as raised:
            read(files)
        assert str(path) in str(raised.value)
        assert "secret" not in str(raised.value)

    assert main(["clear", "--yes"]) == 0
    assert not files.root.exists()


def test_a_label_that_cannot_be_read_is_not_there_and_the_caller_is_told() -> None:
    told: list[str] = []
    with open_set() as files:
        assert read_label(files, "e1", _no_word) is None
        files.write(files.label("e1"), b"{")
        assert read_label(files, "e1", told.append) is None

    assert told == ["e1"]


def test_an_entrys_state_is_its_own_until_its_label_says_more() -> None:
    to_label = entry()
    failed = Label(model="opus", failures=2)

    assert standing_of(to_label, None) == (EntryState.TO_LABEL, None)
    assert standing_of(to_label, failed) == (EntryState.TO_LABEL, None)
    assert standing_of(to_label, label()) == (EntryState.USABLE, None)
    assert standing_of(
        to_label, label(left_out=LeftOut.REPLY_SAYS_NOTHING, reply=None)
    ) == (EntryState.LEFT_OUT, LeftOut.REPLY_SAYS_NOTHING)
    gone = entry(state=EntryState.LEFT_OUT, left_out=LeftOut.DIRECTORY_GONE)
    assert standing_of(gone, None) == (EntryState.LEFT_OUT, LeftOut.DIRECTORY_GONE)
    assert standing_of(entry(state=EntryState.WAITING), None)[0] is EntryState.WAITING


def test_a_state_and_its_parts_agree() -> None:
    wrongs: tuple[dict[str, Any], ...] = (
        {"state": EntryState.USABLE},
        {"state": EntryState.LEFT_OUT},
        {"left_out": LeftOut.REPO_GONE},
        {"known": None},
        {"said": None},
    )
    for wrong in wrongs:
        with pytest.raises(ValidationError):
            entry(**wrong)


def test_a_label_reply_that_settles_is_whole() -> None:
    nothing = LabelReply(
        reply_settles=False, settled=None, rests_on=None, decision=None, actions=()
    )
    assert not nothing.reply_settles
    for missing in ("settled", "rests_on", "decision"):
        with pytest.raises(ValidationError):
            label_reply(**{missing: None})
    assert label_reply(settled=False, rests_on=None).rests_on is None
