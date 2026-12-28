"""The answering run's program passages for a member in several programs (slice 267,
D6): each program's member list and concept, through ``pause_sources`` and
``gather``."""

from __future__ import annotations

from pathlib import Path

from amoeba.answering.passages import Passage
from amoeba.committed_files.source_files import SourcesProblem, SourcesProblemKind
from amoeba.operations.pause_context import PauseContext
from amoeba.store.answer_values import PassageKind
from operations.gather_rig import GatherRig, gather_rig
from operations.program_rig import (
    ASKING_MEMBER,
    CONCEPT_MEMBER,
    CONCEPT_PATH,
    PROGRAM_ID,
    build_concept_repo,
)

#: Sorts after ``PROGRAM_ID``, so the rig's own program is read first.
SECOND = "zeta"
SECOND_HOLDER = "zeta-concept-holder"
#: Longer than the asker's committed files, so a limit just under two of these holds
#: one concept beside those files and not two.
BIG_CONCEPT = "## What it is\n" + "x" * 50_000 + "\n"


def _passages(rig: GatherRig, kind: PassageKind) -> list[Passage]:
    context = rig.gather({})
    assert isinstance(context, PauseContext)
    return [p for p in context.passages.passages if p.kind is kind]


def _second_concept(rig: GatherRig, tmp_path: Path, text: str) -> None:
    repo = tmp_path / "second-concept-repo"
    build_concept_repo(repo, text=text)
    rig.join(
        SECOND,
        concept_member=SECOND_HOLDER,
        concept_path=CONCEPT_PATH,
        concept_repo=repo,
    )


def test_a_member_of_two_programs_is_given_both_member_lists_and_concepts(
    tmp_path: Path,
) -> None:
    with gather_rig(tmp_path) as rig:
        _second_concept(rig, tmp_path, "## Zeta\nZeta serves the tools.\n")
        context = rig.gather({})

    assert isinstance(context, PauseContext)
    text = context.passages_markdown
    assert text.index(f"Program: {PROGRAM_ID}") < text.index(f"Program: {SECOND}")
    holders = {
        p.member
        for p in context.passages.passages
        if p.kind is PassageKind.PROGRAM_CONCEPT
    }
    assert holders == {CONCEPT_MEMBER, SECOND_HOLDER}
    assert f"- {ASKING_MEMBER} (this question comes from this project)" in text


def test_the_same_concept_in_two_programs_is_read_once(tmp_path: Path) -> None:
    with gather_rig(tmp_path) as rig:
        alone = _passages(rig, PassageKind.PROGRAM_CONCEPT)
        rig.join(SECOND, concept_member=CONCEPT_MEMBER, concept_path=CONCEPT_PATH)
        rig.run.calls.clear()
        shared = _passages(rig, PassageKind.PROGRAM_CONCEPT)
        shows = [call for call in rig.run.git_calls if call[-1].endswith(CONCEPT_PATH)]
        lists = _passages(rig, PassageKind.PROGRAM_MEMBERS)

    assert [p.text for p in shared] == [p.text for p in alone]
    assert len([call for call in shows if "show" in call]) == 1
    assert len(lists) == 2


def test_a_second_concept_is_allowed_only_what_the_first_left(tmp_path: Path) -> None:
    with gather_rig(tmp_path) as rig:
        build_concept_repo(tmp_path / "big-first", text=BIG_CONCEPT)
        with rig.store.write() as transaction:
            transaction.execute(
                "UPDATE checkouts SET path = ? WHERE member_id = ?",
                (str(tmp_path / "big-first"), CONCEPT_MEMBER),
            )
        limit = 2 * len(BIG_CONCEPT) - 1
        one = rig.gather({}, max_chars=limit)
        _second_concept(rig, tmp_path, BIG_CONCEPT)
        two = rig.gather({}, max_chars=limit)

    assert isinstance(one, PauseContext)
    assert isinstance(two, SourcesProblem)
    assert two.kind is SourcesProblemKind.TOO_LARGE
    assert two.detail.startswith(f"program {SECOND}: concept member {SECOND_HOLDER}: ")
    remaining = int(two.detail.split("; ")[1].split(" ")[0])
    # Less than a concept, though the committed files alone leave more than one.
    assert 0 < remaining < len(BIG_CONCEPT)


def test_a_second_programs_missing_concept_checkout_names_the_program(
    tmp_path: Path,
) -> None:
    with gather_rig(tmp_path) as rig:
        rig.join(SECOND, concept_member=SECOND_HOLDER, concept_path=CONCEPT_PATH)
        result = rig.gather({})

    assert isinstance(result, SourcesProblem)
    assert result.kind is SourcesProblemKind.MISSING
    assert result.detail == (
        f"program {SECOND}: concept member {SECOND_HOLDER} "
        "has no checkout on this machine"
    )
