"""The sixteen look-ups as the judge's tools: one row for each (slice 322, D2, D5).

The limits of a look-up are here and in no look-up's own code. How many a judgement has
is ``models.LOOK_UPS_MAX``, because the door's request has it too.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Annotated, Any, Final

from pydantic import BaseModel, ConfigDict, Field

from amoeba.look_ups.branches import git_branches, remote_refs
from amoeba.look_ups.files import list_files, read_file, search_files
from amoeba.look_ups.github import ci_runs, github_releases, issue, pull_request
from amoeba.look_ups.history import git_commit, git_history, git_tags
from amoeba.look_ups.models import Found, LookUpName, LookUpSources
from amoeba.look_ups.plan import plan
from amoeba.look_ups.record import RecordPart, amoeba_record
from amoeba.look_ups.registry import published
from amoeba.look_ups.runs import runs
from amoeba.wire.times import TICK_BOUND_SECONDS

#: The longest that one look-up may take.
LOOK_UP_SECONDS: Final = 10.0
#: The most of an answer that is given.
ANSWER_MAX_CHARS: Final = 2_000
#: The same for a file's text and for a search.
FILE_ANSWER_MAX_CHARS: Final = 8_000
#: The argument that every look-up takes, beside those of its row.
REPO_ARGUMENT: Final = "repo"


class _Arguments(BaseModel):
    """What a look-up is given. Closed, and an error quotes no input."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


_Number = Annotated[int, Field(ge=1)]


class _NoArguments(_Arguments):
    pass


class _ReadFile(_Arguments):
    path: str = Field(description="The file's path from the root of the repo.")
    line: _Number = Field(1, description="The first line to give.")


class _SearchFiles(_Arguments):
    text: str = Field(
        description="The text to find, as it is written; it is not a pattern."
    )
    directory: str = Field(
        "", description="Where to search, from the root of the repo."
    )


class _ListFiles(_Arguments):
    directory: str = Field("", description="From the root of the repo.")


class _GitHistory(_Arguments):
    branch: str | None = Field(None, description="A branch or a tag.")
    path: str | None = Field(None, description="Commits that changed this path.")
    text: str | None = Field(None, description="Text in the commit's message.")


class _GitCommit(_Arguments):
    commit: str = Field(description="A commit's hash, or its first 4 digits or more.")


class _Version(_Arguments):
    version: str | None = Field(None, description="A version, such as a tag names it.")


class _RemoteRefs(_Arguments):
    name: str = Field(description="The name of a branch or a tag.")


class _PullRequest(_Arguments):
    number: _Number | None = Field(None, description="Its number on GitHub.")


class _Issue(_Arguments):
    number: _Number = Field(description="Its number on GitHub.")


class _CiRuns(_Arguments):
    branch: str | None = Field(None, description="Runs of this branch alone.")


class _Plan(_Arguments):
    initiative: _Number | None = Field(None, description="An initiative's number.")


class _Runs(_Arguments):
    run: str | None = Field(None, description="A run's id. Not with `slice_number`.")
    slice_number: _Number | None = Field(
        None, description="A slice's number, for its reviews. Not with `run`."
    )


class _AmoebaRecord(_Arguments):
    what: RecordPart = Field(
        description="`sessions`: the live sessions of the repo with their last report. "
        "`said`: the newest things the user said there. `releases`: its newest "
        "releases. `standing`: the standing answers that the prompt left out."
    )
    number: _Number | None = Field(
        None, description="With `standing`: the answer to give in full."
    )


def _there_is_more(kept: str) -> str:
    return "(There is more, which is not given.)"


def _narrow_the_search(kept: str) -> str:
    return "(More lines hold it. Search for a longer text, or in one directory.)"


def _the_next_line(kept: str) -> str:
    """The line to go on from, by the number that the last line kept begins with."""
    last, _, _ = kept.rsplit("\n", 1)[-1].partition("\t")
    return f"(The file goes on. Ask again with line {int(last) + 1}.)"


@dataclass(frozen=True)
class LookUpTool:
    """One look-up as the judge is given it."""

    description: str
    #: Its arguments beside ``repo``; the function takes each by its name.
    arguments: type[BaseModel]
    function: Callable[..., Found]
    seconds: float = LOOK_UP_SECONDS
    max_chars: int = ANSWER_MAX_CHARS
    #: What the last line of a cut answer says, from what was kept of it.
    last_line: Callable[[str], str] = _there_is_more


LOOK_UP_TOOLS: Final[Mapping[LookUpName, LookUpTool]] = {
    LookUpName.READ_FILE: LookUpTool(
        "The text of a file with its line numbers, and how many lines it has.",
        _ReadFile,
        read_file,
        max_chars=FILE_ANSWER_MAX_CHARS,
        last_line=_the_next_line,
    ),
    LookUpName.SEARCH_FILES: LookUpTool(
        "The lines of the repo's files that hold a text, in any case, each with its "
        "file and number.",
        _SearchFiles,
        search_files,
        max_chars=FILE_ANSWER_MAX_CHARS,
        last_line=_narrow_the_search,
    ),
    LookUpName.LIST_FILES: LookUpTool(
        "The files and directories in a directory.", _ListFiles, list_files
    ),
    LookUpName.GIT_HISTORY: LookUpTool(
        "The newest 20 commits that match: hash, date and title. With no branch, "
        "those of what is checked out.",
        _GitHistory,
        git_history,
    ),
    LookUpName.GIT_COMMIT: LookUpTool(
        "A commit's message, the files it changed, and the branches that hold it.",
        _GitCommit,
        git_commit,
    ),
    LookUpName.GIT_BRANCHES: LookUpTool(
        "The branch that is checked out, whether files are uncommitted, and each "
        "branch with its date and whether the main branch holds it.",
        _NoArguments,
        git_branches,
    ),
    LookUpName.GIT_TAGS: LookUpTool(
        "The local tags that name a version. With no version, the newest 20.",
        _Version,
        git_tags,
    ),
    LookUpName.REMOTE_REFS: LookUpTool(
        "The branches and tags of a name that the remote `origin` holds now, with "
        "their commits: whether something is pushed.",
        _RemoteRefs,
        remote_refs,
    ),
    LookUpName.PULL_REQUEST: LookUpTool(
        "A pull request on GitHub: its state, title, branches, merge and checks. With "
        "no number, the newest 10.",
        _PullRequest,
        pull_request,
    ),
    LookUpName.ISSUE: LookUpTool(
        "An issue on GitHub: its state, title, labels and text.", _Issue, issue
    ),
    LookUpName.CI_RUNS: LookUpTool(
        "The newest 10 runs of GitHub Actions, with their results.", _CiRuns, ci_runs
    ),
    LookUpName.GITHUB_RELEASES: LookUpTool(
        "Whether GitHub has a release of a version. With no version, the newest 10 "
        "releases.",
        _Version,
        github_releases,
    ),
    LookUpName.PUBLISHED: LookUpTool(
        "For each package of the repo, the newest version that PyPI or npm has, and "
        "whether it has the version asked for.",
        _Version,
        published,
    ),
    LookUpName.PLAN: LookUpTool(
        "The slices of an initiative in Context Forge, each with its status and its "
        "tasks done and in all. With no number, the initiatives.",
        _Plan,
        plan,
    ),
    LookUpName.RUNS: LookUpTool(
        "Squadron's pipeline runs of the repo. A run's id gives its status, step and "
        "why it paused; a slice's number the verdicts of its reviews; neither, the "
        "newest 10 runs.",
        _Runs,
        runs,
    ),
    LookUpName.AMOEBA_RECORD: LookUpTool(
        "What Amoeba has on record for the repo, or the standing answers.",
        _AmoebaRecord,
        amoeba_record,
        seconds=TICK_BOUND_SECONDS,
    ),
}


def tool_schema(tool: LookUpTool, sources: LookUpSources) -> dict[str, Any]:
    """The tool's input schema: its arguments, and ``repo`` as the closed list of the
    sources' names when there are any."""
    schema: dict[str, Any] = tool.arguments.model_json_schema()
    del schema["title"]
    names = [repo.name for repo in sources.repos]
    if not names:
        return schema
    repo = {
        "type": "string",
        "enum": names,
        "description": f"The repo to look at. Left out, it is {names[0]}.",
    }
    return {**schema, "properties": {**schema["properties"], REPO_ARGUMENT: repo}}
