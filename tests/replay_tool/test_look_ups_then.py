"""A judge of the past that looks things up (slice 322, D9): its ``claude`` starts the
real look-ups' server and asks it."""

from __future__ import annotations

import os
import shutil
from collections.abc import Callable, Mapping
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from claude_stub import Rule, install_claude, judged
from git_repo import commit_file, git, make_repo
from look_ups.support import put_on_path
from looking_claude import Script, write_looking_claude
from store.case_support import look_up

from amoeba.look_ups.models import LookUp, LookUpName
from amoeba.operations.case_models import LookUpView
from amoeba.operations.stand_in import Verdict
from replay import past_repo
from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import open_set
from replay.git_calls import GitFailed
from replay.kept import read_results, read_run, write_entry, write_label, write_run
from replay.look_ups_then import open_sources
from replay.records import Entry, HandOffRecord, RepoThen, RunResult, Source

from .invented import AT, entry, judge_input, label, said, the_set

type Asks = tuple[str, Mapping[str, object]]
type Judge = Callable[..., None]
type Printed = pytest.CaptureFixture[str]

MODELS = ["--model", "sonnet", "--check-model", "sonnet"]
JUDGE = [*MODELS, "--seconds", "60", "--judge-cost", "0.5"]
RUN = ["run", "--all", *JUDGE, "--max-cost", "100"]
MEMBERS = (said(1, "Build the parser.").model_copy(update={"project_id": "p1"}),)
#: Those that would ask today's world.
OF_TODAY: tuple[Asks, ...] = (
    ("remote_refs", {"name": "main"}),
    ("pull_request", {"number": 1}),
    ("issue", {"number": 1}),
    ("ci_runs", {}),
    ("github_releases", {}),
    ("published", {"version": "0.9.0"}),
    ("plan", {}),
    ("runs", {}),
    ("amoeba_record", {"what": "releases"}),
)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A repo with a tag and a file from the day before ``AT``, and one of each from
    the day after."""
    root = make_repo(tmp_path / "parser")
    for days, name in ((-1, "v0.8.0"), (1, "v0.9.0")):
        when = (AT + timedelta(days=days)).isoformat()
        commit_file(root, f"{name}.txt", name, f"Add {name}", date=when)
        dates = {"GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when}
        git(root, "tag", "-a", name, "-m", name, env=dates)
    return root


@pytest.fixture
def judge(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Judge:
    """Puts a ``claude`` on ``PATH`` that makes some look-ups and leaves the question
    to the user."""

    def install(*asks: Asks) -> None:
        verdict = {"verdict": "for_pm", "text": "Only they can say."}
        programs = write_looking_claude(
            tmp_path / "claude", tmp_path / "asked", Script(asks, verdict)
        )
        monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")

    return install


def _then(repo: Path) -> RepoThen:
    """The repo as it stood at ``AT``: its first commit and that one's tag."""
    commit = git(repo, "rev-parse", "v0.8.0^{commit}").stdout.strip()
    tag = git(repo, "rev-parse", "v0.8.0").stdout.strip()
    return RepoThen(
        checkout=str(repo),
        git_directory=str(repo / ".git"),
        commit=commit,
        refs={"refs/heads/main": commit, "refs/tags/v0.8.0": tag},
        main_ref="refs/heads/main",
        recent_commits=(),
        unknown=("A branch or tag deleted since then is not known.",),
    )


def _entry(checkout: Path, /, **changed: Any) -> Entry:
    known = judge_input(cwd=str(checkout))
    then = _then(checkout)
    fields = {"known": known, "said": MEMBERS, "repo": then, **changed}
    return entry("e1", **fields)


def _of_case(*look_ups: LookUp, **fields: Any) -> HandOffRecord:
    """The record of a case that holds these look-ups, as the program printed them."""
    held = [
        LookUpView.model_validate(one.model_dump()).model_dump(mode="json")
        for one in look_ups
    ]
    of_log = entry("e1").record
    return of_log.model_copy(
        update={"source": Source.CASE, "fields": {"look_ups": held, **fields}}
    )


def _add(given: Entry) -> None:
    with open_set() as files:
        write_entry(files, given)
        write_label(files, given.id, label())


def _result() -> RunResult:
    """The newest result of the only run."""
    [run_id] = the_set().run_ids()
    return read_results(the_set(), run_id)[-1]


def _run(given: Entry) -> RunResult:
    _add(given)
    assert main(RUN) == EXIT_DONE
    assert not the_set().work.exists()
    return _result()


# --- the past repo -----------------------------------------------------------------


def test_what_came_after_the_hand_off_is_not_found(judge: Judge, repo: Path) -> None:
    judge(
        ("git_tags", {"version": "0.9.0"}),
        ("git_tags", {"version": "0.8.0"}),
        ("list_files", {}),
        ("git_branches", {}),
    )

    result = _run(_entry(repo))

    assert (result.verdict, result.failure) == (Verdict.FOR_PM, None)
    later, earlier, files, branches = result.look_ups
    assert later.known
    assert not later.fact.startswith("v0.9.0")
    assert earlier.fact.startswith("v0.8.0")
    assert "v0.8.0.txt" in files.answer
    assert "v0.9.0.txt" not in files.answer
    for one in (later, earlier, branches):
        assert "A branch or tag deleted since then is not known." in one.answer
        assert "Which branch was checked out then is not known." in one.answer
    for one in result.look_ups:
        assert str(the_set().root) not in one.answer  # where the past repo is


def test_nothing_of_today_is_asked(
    judge: Judge, repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git(repo, "remote", "add", "origin", "https://github.com/cli/cli.git")
    (repo / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "1"\n')
    programs = [put_on_path(monkeypatch, tmp_path, name) for name in ("gh", "cf", "sq")]
    judge(*OF_TODAY)

    result = _run(_entry(repo))

    assert [one.name.value for one in result.look_ups] == [name for name, _ in OF_TODAY]
    for one in result.look_ups:
        assert not one.known
        assert "cannot be looked up as it stood then" in one.answer
    assert [program.calls for program in programs] == [[], [], []]


@pytest.mark.parametrize(
    "changed",
    [
        pytest.param({"said": (said(1, "Build it."),)}, id="no member's directory"),
        pytest.param({"repo": None}, id="no repo"),
    ],
)
def test_an_entry_of_no_member_or_no_repo_has_nothing_to_look_at(
    judge: Judge, repo: Path, changed: dict[str, Any]
) -> None:
    judge(("git_tags", {}))

    [tags] = _run(_entry(repo, **changed)).look_ups

    assert not tags.known
    assert "this session is in no repo that Amoeba knows" in tags.answer


def test_the_sources_name_the_repo_and_show_its_own_path(repo: Path) -> None:
    named = _of_case(member={"id": "p1", "name": "the-parser"})
    with open_set() as files:
        with open_sources(files, _entry(repo)) as sources:
            [one] = sources.repos
            assert (one.name, one.path) == ("parser", str(repo))
            assert one.place is not None
            place = Path(one.place)
            assert place.is_relative_to(files.work)
            assert not sources.live
        assert not place.exists()
        with open_sources(files, _entry(repo, record=named)) as sources:
            assert [one.name for one in sources.repos] == ["the-parser"]


def test_a_commit_that_is_gone_fails_the_judgement_and_is_tried_again(
    judge: Judge, repo: Path, capsys: Printed
) -> None:
    judge(("git_tags", {}))
    objects, away = repo / ".git" / "objects", repo / "away"
    given = _entry(repo)
    shutil.move(objects, away)
    objects.mkdir()

    result = _run(given)

    assert result.failure == "judging: the repo no longer has the commit of then"
    assert (result.verdict, result.cost_usd, result.look_ups) == (None, 0, ())
    assert "failed: 1\n" in capsys.readouterr().out

    objects.rmdir()
    shutil.move(away, objects)
    [run_id] = the_set().run_ids()
    assert main(["run", "--continue", run_id, "--max-cost", "9"]) == EXIT_DONE
    assert (_result().failure, len(_result().look_ups)) == (None, 1)


def test_repos_that_are_gone_do_not_stop_a_run(judge: Judge, repo: Path) -> None:
    judge()
    gone = _entry(repo).model_copy(
        update={
            "repo": _then(repo).model_copy(update={"git_directory": "/no/such/.git"})
        }
    )
    with open_set() as files:
        for number in range(6):
            name = f"e{number}"
            write_entry(files, gone.model_copy(update={"id": name}))
            write_label(files, name, label())
        write_entry(files, _entry(repo).model_copy(update={"id": "e9"}))
        write_label(files, "e9", label())

    assert main(RUN) == EXIT_DONE

    [run_id] = the_set().run_ids()
    failed = {run.entry: run.failure for run in read_results(the_set(), run_id)}
    assert len(failed) == 7
    assert failed["e9"] is None


def test_git_that_fails_fails_the_judgement(
    judge: Judge, repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fails(*_: object, **__: object) -> str:
        raise GitFailed("git init exited 3: broken")

    judge()
    given = _entry(repo)
    monkeypatch.setattr(past_repo, "git", fails)

    result = _run(given)

    assert result.failure == "judging: git init exited 3: broken"
    assert result.cost_usd == 0


# --- what the case holds -----------------------------------------------------------


def test_a_look_up_of_the_case_is_answered_from_it(judge: Judge, repo: Path) -> None:
    published = look_up().model_copy(
        update={
            "name": LookUpName.PUBLISHED,
            "arguments": {"version": "0.9.0"},
            "fact": "parser 0.9.0 is on PyPI",
            "answer": "parser 0.9.0, 2026-12-14",
        }
    )
    judge(("published", {"version": "0.9.0"}), ("published", {"version": "0.8.0"}))

    held, other = _run(_entry(repo, record=_of_case(published))).look_ups

    assert (held.known, held.fact, held.answer) == (
        True,
        published.fact,
        published.answer,
    )
    assert not other.known


def test_a_look_up_of_a_case_that_cannot_be_read_is_passed_over(repo: Path) -> None:
    long = look_up().model_dump(mode="json") | {"answer": "x" * 2_500}
    unknown = look_up().model_dump(mode="json") | {"name": "weather"}
    record = _of_case()
    record.fields["look_ups"] = [unknown, "text", long]

    with open_set() as files, open_sources(files, _entry(repo, record=record)) as then:
        [read] = then.recorded

    assert (len(read.answer), read.cut) == (2_000, True)


# --- a run -------------------------------------------------------------------------


def test_show_prints_the_look_ups_of_a_result(
    judge: Judge, repo: Path, capsys: Printed
) -> None:
    judge(("git_tags", {"version": "0.8.0"}))
    _run(_entry(repo))
    capsys.readouterr()

    assert main(["show", "e1"]) == EXIT_DONE

    out = capsys.readouterr().out
    assert '"name": "git_tags"' in out
    assert '"fact": "v0.8.0' in out
    assert '"done": null' in out


def test_the_prompt_names_the_repo_of_then(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    said_so = '{"verdict": "for_pm", "text": "Theirs."}'
    claude = install_claude(
        tmp_path / "stub", monkeypatch, Rule(judged(result=said_so))
    )

    _run(_entry(repo))

    [call] = claude.calls
    assert f"- parser: {repo}\n" in call.prompt


def test_a_run_from_before_is_printed_and_does_not_go_on(
    judge: Judge, repo: Path, capsys: Printed
) -> None:
    judge()
    _add(_entry(repo))
    assert main(RUN) == EXIT_DONE
    [run_id] = the_set().run_ids()
    before = read_run(the_set(), run_id).model_copy(update={"judge_cost_usd": None})
    with open_set() as files:
        write_run(files, before)
    capsys.readouterr()
    go_on = ["run", "--continue", run_id, "--max-cost", "9"]

    assert main(go_on) == EXIT_DONE  # it is finished, so nothing is asked
    assert "needless question: 1\n" in capsys.readouterr().out

    the_set().results(run_id).unlink()
    assert main(go_on) == EXIT_STOPPED
    assert f"`clear --run {run_id} --yes`" in capsys.readouterr().err
