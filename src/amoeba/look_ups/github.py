"""The look-ups on the repo that ``origin`` names on GitHub (slice 322, D2, D4).

What others wrote there (titles, texts, labels) is in the answer's text and never in its
``fact``.
"""

from __future__ import annotations

import subprocess
from collections import Counter
from pathlib import Path
from typing import Final

from amoeba.look_ups import programs
from amoeba.look_ups.models import Found, LookUpRepo, LookUpSources, NotKnown
from amoeba.look_ups.programs import checkout, origin_address, require_live
from amoeba.look_ups.refs import SHORT_CHARS, read_refs
from amoeba.look_ups.words import near_versions, same_version, some_of
from amoeba.operations.origin import reduce_origin
from amoeba.upstream.github_cli import (
    GITHUB_HOST,
    RELEASES_ASKED,
    Check,
    CiRun,
    GhProblem,
    GitHubRepo,
    NoSuchNumber,
    PullRequest,
    Release,
)
from amoeba.upstream.main_branch import HEADS, ORIGIN

#: How many are given when none is named.
_NEWEST: Final = 10
_NAMES: Final = 5
#: The words in which GitHub gives a state, in lower case.
_MERGED: Final = "merged"
_COMPLETED: Final = "completed"
_SUCCESS: Final = "success"
_PASSED_OVER: Final = frozenset({"skipped", "neutral"})
_STILL_GOING: Final = frozenset({"", "pending", "expected"})


def _repo(sources: LookUpSources, repo: LookUpRepo | None) -> tuple[Path, GitHubRepo]:
    """The checkout and the GitHub repo that its ``origin`` names.

    Raises:
        NotKnown: It names none on ``github.com``.
    """
    require_live(sources)
    root = checkout(repo)
    reduced = reduce_origin(origin_address(root))
    host, *path = (reduced or "").split("/")
    if host != GITHUB_HOST or len(path) != 2:
        raise NotKnown(f"`origin` is no repo on {GITHUB_HOST}")
    seconds = programs.PROGRAM_SECONDS
    return root, GitHubRepo(path[0], path[1], subprocess.run, seconds)


def _known[Answer](answer: Answer | GhProblem) -> Answer:
    if isinstance(answer, GhProblem):
        raise NotKnown(answer.value)
    return answer


def _day(moment: str | None) -> str:
    """The date in a time as GitHub writes it."""
    return (moment or "").partition("T")[0] or "an unknown date"


# --- pull requests ----------------------------------------------------------------


def pull_request(
    sources: LookUpSources, repo: LookUpRepo | None, *, number: int | None = None
) -> Found:
    """A pull request's state, title, branches, merge and checks, or the newest ones."""
    _, github = _repo(sources, repo)
    if number is None:
        listed = _known(github.pull_requests(_NEWEST))
        if not listed:
            return Found("The repo has no pull request.", "it has no pull request")
        lines = [f"{_pull_request_state(one)}: {one.title}" for one in listed]
        states = Counter(one.state.lower() for one in listed)
        fact = f"of the newest pull requests: {_tally(states)}"
        return Found("\n".join(lines), fact)
    answer = _known(github.pull_request(number))
    if isinstance(answer, NoSuchNumber):
        return Found(f"There is no pull request #{number}.", "there is no such one")
    fact = _pull_request_state(answer)
    lines = [f"{fact}.", f"Its title: {answer.title}"]
    if answer.merged_at is None and answer.mergeable:
        lines.append(f"Whether it can be merged: {answer.mergeable.lower()}.")
    if answer.review:
        lines.append(f"Its review: {answer.review.lower().replace('_', ' ')}.")
    checks = f"checks: {_tally(_results(answer.checks or ()))}"
    lines.append(f"Its {checks}.")
    return Found("\n".join(lines), f"{fact}; {checks}")


def _pull_request_state(one: PullRequest) -> str:
    state = one.state.lower()
    if state == _MERGED:
        return f"#{one.number} was merged into {one.base} on {_day(one.merged_at)}"
    draft = ", a draft" if one.is_draft else ""
    return f"#{one.number} is {state}{draft}, from {one.head} into {one.base}"


def _results(checks: tuple[Check, ...]) -> Counter[str]:
    results: Counter[str] = Counter()
    for check in checks:
        result = (check.result or "").lower()
        if result in _STILL_GOING:
            results["not finished"] += 1
        elif result in _PASSED_OVER:
            results["skipped"] += 1
        else:
            results["passed" if result == _SUCCESS else result.replace("_", " ")] += 1
    return results


def _tally(counts: Counter[str]) -> str:
    return ", ".join(f"{count} {what}" for what, count in counts.items()) or "none"


# --- issues -----------------------------------------------------------------------


def issue(sources: LookUpSources, repo: LookUpRepo | None, *, number: int) -> Found:
    """An issue's state, title, labels and text."""
    _, github = _repo(sources, repo)
    answer = _known(github.issue(number))
    if isinstance(answer, NoSuchNumber):
        return Found(f"There is no issue #{number}.", "there is no such issue")
    state = answer.state.lower()
    if answer.is_pull_request:
        fact = f"#{number} is a pull request and no issue; it is {state}"
    elif answer.closed_at:
        why = (answer.reason or "").lower().replace("_", " ")
        fact = f"#{number} was closed{why and f' as {why}'} on {_day(answer.closed_at)}"
    else:
        fact = f"#{number} is {state}"
    labels = ", ".join(label.name for label in answer.labels) or "none"
    lines = [f"{fact}.", f"Its title: {answer.title}", f"Its labels: {labels}"]
    return Found("\n".join([*lines, "Its text:", answer.body.strip()]), fact)


# --- runs -------------------------------------------------------------------------


def ci_runs(
    sources: LookUpSources, repo: LookUpRepo | None, *, branch: str | None = None
) -> Found:
    """The newest runs of GitHub's checks, with their results."""
    root, github = _repo(sources, repo)
    if branch is not None:
        branch = _branch_here(root, branch)
    runs = _known(github.runs(_NEWEST, branch))
    where = f" of {branch}" if branch else ""
    if not runs:
        return Found(f"There is no run{where}.", f"there is no run{where}")
    fact = (
        f"the newest run{where}, {runs[0].number}, {_run_state(runs[0])} on "
        f"{_run_place(runs[0])}"
    )
    lines = [
        f"{run.number} {run.workflow}: {_run_state(run)}, {_run_place(run)}"
        for run in runs
    ]
    return Found("\n".join(lines), fact)


def _branch_here(root: Path, asked: str) -> str:
    """The branch's own name, when the checkout has it: only then is it sent."""
    name = asked.strip().removeprefix("origin/")
    refs = {ref.full for ref in read_refs(root).refs}
    if refs.isdisjoint({f"{HEADS}{name}", f"{ORIGIN}{name}"}):
        raise NotKnown(
            "this checkout has no branch of that name, so GitHub was not asked"
        )
    return name


def _run_state(run: CiRun) -> str:
    if run.status != _COMPLETED:
        return f"is {run.status.replace('_', ' ')}"
    return f"ended with {run.conclusion.replace('_', ' ')}"


def _run_place(run: CiRun) -> str:
    return f"{run.branch} at {run.commit[:SHORT_CHARS]}, {_day(run.created_at)}"


# --- releases ---------------------------------------------------------------------


def github_releases(
    sources: LookUpSources, repo: LookUpRepo | None, *, version: str | None = None
) -> Found:
    """Whether GitHub has a release of a version, or the newest ones."""
    _, github = _repo(sources, repo)
    releases = _known(github.releases())
    if not releases:
        return Found("The repo has no release on GitHub.", "it has no release")
    newest = _release_line(releases[0])
    if version is None:
        lines = [_release_line(release) for release in releases[:_NEWEST]]
        return Found("\n".join(lines), f"the newest is {newest}")
    named = [_release_line(one) for one in releases if same_version(one.tag, version)]
    if named:
        return Found("\n".join(named), "; ".join(named))
    among = (
        f" among the newest {RELEASES_ASKED}" if len(releases) == RELEASES_ASKED else ""
    )
    text = f"GitHub has no release of {version}{among}; the newest is {newest}."
    near = near_versions([one.tag for one in releases], version)
    if near:
        text += f" Near it, and not the same: {some_of(near, _NAMES)}."
    return Found(text, f"no release of it{among}; the newest is {newest}")


def _release_line(release: Release) -> str:
    if release.is_draft:
        return f"{release.tag}, a draft that is not released"
    kind = "pre-released" if release.is_prerelease else "released"
    return f"{release.tag}, {kind} {_day(release.published_at)}"
