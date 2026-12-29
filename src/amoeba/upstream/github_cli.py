"""The one place Amoeba starts ``gh``: a few read-only questions about one repo on
``github.com`` (slice 322, D4).

``gh`` runs with the user's sign-in, asks nothing, and is always told the repo, so that
``GH_REPO`` and ``GH_HOST`` change nothing. It gets a number or a branch's name and no
other word of a caller's. Why it failed is one of :class:`GhProblem`: what it printed
can hold anything, so none of it is passed on.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Final

from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    Field,
    TypeAdapter,
    ValidationError,
)

from amoeba.upstream.context_forge.cli_call import CfRun, reads_as_option

GH_EXECUTABLE: Final = "gh"
GITHUB_HOST: Final = "github.com"
#: How many releases are asked for at most.
RELEASES_ASKED: Final = 100

#: No question, no notice and no colour, whatever the user's shell has set.
_ENVIRONMENT: Final = {
    "GH_PROMPT_DISABLED": "1",
    "GH_NO_UPDATE_NOTIFIER": "1",
    "NO_COLOR": "1",
}
_NOT_PASSED_ON: Final = frozenset(
    {"GH_REPO", "GH_HOST", "GH_FORCE_TTY", "GH_DEBUG", "CLICOLOR_FORCE"}
)

#: ``gh`` exits with this when it needs a sign-in.
_NO_SIGN_IN: Final = 4
#: In stderr when a sign-in is refused.
_REFUSED: Final = "HTTP 401"
#: In stderr when the repo has nothing of that number. A repo that cannot be seen is
#: "Could not resolve to a Repository", which is another matter.
_NO_SUCH_NUMBER: Final = (
    "Could not resolve to a PullRequest",
    "Could not resolve to an issue or pull request",
)


class GhProblem(StrEnum):
    """Why ``gh`` did not answer, in fixed words."""

    MISSING = "`gh` is not installed on this machine"
    NOT_SIGNED_IN = "`gh` is not signed in to GitHub, or its sign-in has expired"
    TOO_LONG = "GitHub did not answer in time"
    NOT_READ = "GitHub could not be read"


@dataclass(frozen=True)
class NoSuchNumber:
    """The repo has no pull request or issue of that number."""


class _Document(BaseModel):
    """What ``gh`` printed. An error quotes no input."""

    model_config = ConfigDict(frozen=True, hide_input_in_errors=True)


class Check(_Document):
    """A check of a pull request: a run of GitHub's, or a status that another service
    set, which has only a ``state``."""

    result: Annotated[
        str | None, Field(validation_alias=AliasChoices("conclusion", "state"))
    ] = None


class PullRequest(_Document):
    number: int
    title: str
    state: str
    is_draft: Annotated[bool, Field(alias="isDraft")]
    head: Annotated[str, Field(alias="headRefName")]
    base: Annotated[str, Field(alias="baseRefName")]
    merged_at: Annotated[str | None, Field(alias="mergedAt")] = None
    #: These three are asked for only when it is asked for by its number.
    mergeable: str | None = None
    review: Annotated[str | None, Field(alias="reviewDecision")] = None
    checks: Annotated[tuple[Check, ...] | None, Field(alias="statusCheckRollup")] = None


class Label(_Document):
    name: str


class Issue(_Document):
    """An issue, or a pull request, which ``gh`` shows in the same way."""

    number: int
    title: str
    state: str
    reason: Annotated[str | None, Field(alias="stateReason")] = None
    closed_at: Annotated[str | None, Field(alias="closedAt")] = None
    labels: tuple[Label, ...]
    url: str
    body: str

    @property
    def is_pull_request(self) -> bool:
        return "/pull/" in self.url


class CiRun(_Document):
    number: Annotated[int, Field(alias="databaseId")]
    workflow: Annotated[str, Field(alias="workflowName")]
    branch: Annotated[str, Field(alias="headBranch")]
    commit: Annotated[str, Field(alias="headSha")]
    status: str
    conclusion: str
    created_at: Annotated[str, Field(alias="createdAt")]


class Release(_Document):
    tag: Annotated[str, Field(alias="tagName")]
    published_at: Annotated[str | None, Field(alias="publishedAt")] = None
    is_draft: Annotated[bool, Field(alias="isDraft")]
    is_prerelease: Annotated[bool, Field(alias="isPrerelease")]


_PULL_REQUEST: Final = TypeAdapter(PullRequest)
_PULL_REQUESTS: Final = TypeAdapter(tuple[PullRequest, ...])
_ISSUE: Final = TypeAdapter(Issue)
_RUNS: Final = TypeAdapter(tuple[CiRun, ...])
_RELEASES: Final = TypeAdapter(tuple[Release, ...])

_LISTED_FIELDS: Final = "number,title,state,isDraft,headRefName,baseRefName,mergedAt"
_PULL_REQUEST_FIELDS: Final = (
    f"{_LISTED_FIELDS},mergeable,reviewDecision,statusCheckRollup"
)
_ISSUE_FIELDS: Final = "number,title,state,stateReason,closedAt,labels,url,body"
_RUN_FIELDS: Final = (
    "databaseId,workflowName,headBranch,headSha,status,conclusion,createdAt"
)
_RELEASE_FIELDS: Final = "tagName,publishedAt,isDraft,isPrerelease"


@dataclass(frozen=True)
class GitHubRepo:
    """One repo on ``github.com``, and how it is asked."""

    owner: str
    name: str
    run: CfRun
    timeout_seconds: float

    def pull_request(self, number: int) -> PullRequest | NoSuchNumber | GhProblem:
        return self._ask(
            _PULL_REQUEST, "pr", "view", str(number), "--json", _PULL_REQUEST_FIELDS
        )

    def pull_requests(self, count: int) -> tuple[PullRequest, ...] | GhProblem:
        """The newest ones, whatever their state."""
        return _listed(
            self._ask(
                _PULL_REQUESTS,
                "pr",
                "list",
                "--state=all",
                f"--limit={count}",
                "--json",
                _LISTED_FIELDS,
            )
        )

    def issue(self, number: int) -> Issue | NoSuchNumber | GhProblem:
        return self._ask(_ISSUE, "issue", "view", str(number), "--json", _ISSUE_FIELDS)

    def runs(self, count: int, branch: str | None) -> tuple[CiRun, ...] | GhProblem:
        """The newest runs, of all branches or of one."""
        if branch is not None and reads_as_option(branch):
            raise ValueError(f"not a branch name: {branch!r}")
        of_branch = () if branch is None else (f"--branch={branch}",)
        return _listed(
            self._ask(
                _RUNS,
                "run",
                "list",
                f"--limit={count}",
                *of_branch,
                "--json",
                _RUN_FIELDS,
            )
        )

    def releases(self) -> tuple[Release, ...] | GhProblem:
        """The newest ones, at most :data:`RELEASES_ASKED`."""
        return _listed(
            self._ask(
                _RELEASES,
                "release",
                "list",
                f"--limit={RELEASES_ASKED}",
                "--json",
                _RELEASE_FIELDS,
            )
        )

    def _ask[Answer](
        self, shape: TypeAdapter[Answer], *args: str
    ) -> Answer | NoSuchNumber | GhProblem:
        kept = {k: v for k, v in os.environ.items() if k not in _NOT_PASSED_ON}
        try:
            done = self.run(
                [
                    GH_EXECUTABLE,
                    *args,
                    f"--repo={GITHUB_HOST}/{self.owner}/{self.name}",
                ],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                encoding="utf-8",
                timeout=self.timeout_seconds,
                check=False,
                env={**kept, **_ENVIRONMENT},
            )
        except subprocess.TimeoutExpired:
            return GhProblem.TOO_LONG
        except FileNotFoundError:
            return GhProblem.MISSING
        except (OSError, UnicodeDecodeError):
            # Not a program that runs, or output that is no text: neither is a fault
            # here, and there is nothing to tell of it but that GitHub was not read.
            return GhProblem.NOT_READ
        if done.returncode != 0:
            return _why(done)
        try:
            return shape.validate_json(done.stdout)
        except ValidationError:
            return GhProblem.NOT_READ  # another shape than the one that was asked for


def _why(done: subprocess.CompletedProcess[str]) -> NoSuchNumber | GhProblem:
    if any(words in done.stderr for words in _NO_SUCH_NUMBER):
        return NoSuchNumber()
    if done.returncode == _NO_SIGN_IN or _REFUSED in done.stderr:
        return GhProblem.NOT_SIGNED_IN
    return GhProblem.NOT_READ


def _listed[Answer](answer: Answer | NoSuchNumber | GhProblem) -> Answer | GhProblem:
    """The answer to a question that names no number."""
    return GhProblem.NOT_READ if isinstance(answer, NoSuchNumber) else answer
