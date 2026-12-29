"""What the look-ups' server answers: cut, not known, and known already (slice 322, D1,
D5)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from git_repo import commit_file, make_repo

from amoeba.look_ups.models import (
    FACT_MAX_CHARS,
    LookUp,
    LookUpName,
    StandingText,
)
from amoeba.look_ups.table import ANSWER_MAX_CHARS, FILE_ANSWER_MAX_CHARS
from look_ups.served import Judge, Reply, judged, server_with
from look_ups.support import put_on_path, repo_at, sources_of

SECRET = "kumquat"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = make_repo(tmp_path / "repo")
    many = "".join(f"needle {number} {'x' * 40}\n" for number in range(1, 501))
    commit_file(root, "many.txt", many, "Add many lines")
    commit_file(root, "a.txt", "one\ntwo\n", "Add a")
    return root


@pytest.fixture
def errors(tmp_path: Path) -> Path:
    return tmp_path / "stderr"


# --- the answer -------------------------------------------------------------------


def test_a_cut_search_says_to_narrow_it(repo: Path, errors: Path) -> None:
    reply = judged(
        sources_of(repo_at(repo)),
        errors,
        lambda judge: judge.ask("search_files", text="needle"),
    )

    assert reply.header is not None
    assert reply.header.known
    assert reply.header.cut
    assert reply.header.fact == "500 lines in 1 file hold it"
    assert FILE_ANSWER_MAX_CHARS - 200 < len(reply.text) <= FILE_ANSWER_MAX_CHARS
    *lines, last = reply.text.split("\n")
    assert all(line.endswith("x" * 40) for line in lines[1:])
    assert (
        last == "(More lines hold it. Search for a longer text, or in one directory.)"
    )


def test_a_cut_file_goes_on_from_the_line_it_names(repo: Path, errors: Path) -> None:
    async def ask(judge: Judge) -> tuple[Reply, Reply]:
        first = await judge.ask("read_file", path="many.txt")
        following = int(first.text.rsplit(" ", 1)[1].removesuffix(".)"))
        return first, await judge.ask("read_file", path="many.txt", line=following)

    first, second = judged(sources_of(repo_at(repo)), errors, ask)

    assert first.header is not None and first.header.cut
    last_given = int(first.text.split("\n")[-2].partition("\t")[0])
    assert second.text.split("\n")[1].startswith(
        f"{last_given + 1}\tneedle {last_given + 1} "
    )


def test_one_very_long_line_is_cut_inside_it(errors: Path) -> None:
    long = StandingText(number=4, text="y" * 5_000)
    sources = sources_of().model_copy(update={"standing": (long,)})

    reply = judged(
        sources,
        errors,
        lambda judge: judge.ask("amoeba_record", what="standing", number=4),
    )

    assert reply.header is not None and reply.header.cut
    assert ANSWER_MAX_CHARS - 200 < len(reply.text) <= ANSWER_MAX_CHARS
    assert reply.text.endswith("y…\n(There is more, which is not given.)")


def test_a_header_is_one_line_whatever_the_fact_holds(errors: Path) -> None:
    odd = server_with(
        "def odd(sources, repo):\n"
        "    fact = 'a\\n{\\u2028\\x85\\udce9' + 'z' * 400\n"
        "    return Found('text\\udce9', fact)\n"
        "row = table.LOOK_UP_TOOLS[LookUpName.GIT_BRANCHES]\n"
        "table.LOOK_UP_TOOLS[LookUpName.GIT_BRANCHES] = "
        "dataclasses.replace(row, function=odd)"
    )

    reply = judged(
        sources_of(), errors, lambda judge: judge.ask("git_branches"), server=odd
    )

    assert reply.header is not None
    assert reply.text == "text?"
    assert reply.header.fact.startswith("a { ?zzz")
    assert len(reply.header.fact) == FACT_MAX_CHARS
    assert len(reply.header.fact.splitlines()) == 1


# --- what is not known ------------------------------------------------------------


def test_a_look_up_past_its_limit_is_unknown(errors: Path) -> None:
    hangs = server_with(
        "def hangs(sources, repo):\n"
        "    time.sleep(30)\n"
        "row = table.LOOK_UP_TOOLS[LookUpName.GIT_BRANCHES]\n"
        "table.LOOK_UP_TOOLS[LookUpName.GIT_BRANCHES] = "
        "dataclasses.replace(row, function=hangs, seconds=0.5)"
    )

    reply = judged(
        sources_of(), errors, lambda judge: judge.ask("git_branches"), server=hangs
    )

    assert reply.header is not None
    assert not reply.header.known
    assert reply.header.seconds == 0.5
    assert reply.text == "UNKNOWN: it took over 0.5 seconds. This does not mean no."


def test_a_failure_nobody_expected_shows_its_type_alone(errors: Path) -> None:
    fails = server_with(
        "def fails(sources, repo):\n"
        f"    raise KeyError({SECRET!r})\n"
        "row = table.LOOK_UP_TOOLS[LookUpName.GIT_BRANCHES]\n"
        "table.LOOK_UP_TOOLS[LookUpName.GIT_BRANCHES] = "
        "dataclasses.replace(row, function=fails)"
    )

    async def ask(judge: Judge) -> tuple[Reply, Reply]:
        return await judge.ask("git_branches"), await judge.ask("list_files")

    reply, after = judged(sources_of(), errors, ask, server=fails)

    assert reply.header is not None and not reply.header.known
    assert reply.text == (
        "UNKNOWN: the look-up failed (KeyError). This does not mean no."
    )
    assert after.number == 2
    said = errors.read_text()
    assert said.startswith("look-up git_branches failed: KeyError at ")
    assert SECRET not in said


@pytest.mark.parametrize(
    ("place", "why"),
    [
        (None, "there is no checkout of amoeba on this machine"),
        ("gone", "the checkout of amoeba on this machine is gone"),
    ],
)
def test_a_member_whose_checkout_is_not_here(
    place: str | None, why: str, tmp_path: Path, errors: Path
) -> None:
    asked = repo_at(tmp_path / place if place else None)

    reply = judged(sources_of(asked), errors, lambda judge: judge.ask("git_branches"))

    assert reply.header is not None and not reply.header.known
    assert reply.text == f"UNKNOWN: {why}. This does not mean no."


@pytest.mark.parametrize(
    ("name", "arguments", "why"),
    [
        ("read_file", {"path": "a", "repo": SECRET}, "`repo` is one of: one, two"),
        ("read_file", {}, "`path`: Field required"),
        ("issue", {"number": SECRET}, "`number`: Input should be a valid integer"),
        ("git_tags", {"branch": SECRET}, "`branch`: Extra inputs are not permitted"),
    ],
)
def test_an_argument_that_is_wrong_is_answered_with_what_is_wrong(
    name: str, arguments: dict[str, Any], why: str, errors: Path
) -> None:
    sources = sources_of(repo_at(None, "one"), repo_at(None, "two"))

    reply = judged(sources, errors, lambda judge: judge.ask(name, **arguments))

    assert reply.header is not None
    assert (reply.number, reply.header.known) == (1, False)
    assert reply.text.startswith(f"NOT LOOKED UP: {why}")
    assert SECRET not in reply.text


# --- what is known already --------------------------------------------------------


def look_up(seconds: float | None = 1.5, **arguments: Any) -> LookUp:
    return LookUp(
        number=7,
        name=LookUpName.READ_FILE,
        arguments=arguments,
        known=True,
        fact="as it was",
        answer="as it was then",
        cut=True,
        seconds=seconds,
    )


def test_a_recorded_look_up_runs_nothing(
    repo: Path, tmp_path: Path, errors: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git = put_on_path(monkeypatch, tmp_path, "git")
    sources = sources_of(repo_at(repo)).model_copy(
        update={"recorded": (look_up(path="a.txt", line=None),)}
    )

    async def ask(judge: Judge) -> tuple[Reply, Reply]:
        same = await judge.ask("read_file", path="a.txt", repo="amoeba")
        assert git.calls == []
        return same, await judge.ask("read_file", path="a.txt", line=2)

    same, other = judged(sources, errors, ask)

    assert same.header is not None
    assert same.header.model_dump(exclude={"seconds"}) == {
        "look_up": 1,
        "known": True,
        "cut": True,
        "fact": "as it was",
    }
    assert same.text == "as it was then"
    assert git.calls != []
    assert other.header is not None and not other.header.known


def test_a_recorded_look_up_that_did_not_finish_is_made(
    repo: Path, errors: Path
) -> None:
    sources = sources_of(repo_at(repo)).model_copy(
        update={"recorded": (look_up(None, path="a.txt"),)}
    )

    reply = judged(sources, errors, lambda judge: judge.ask("read_file", path="a.txt"))

    assert reply.text == "a.txt has 2 lines.\n1\tone\n2\ttwo"
