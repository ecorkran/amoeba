"""What the judge of a hand-off may look at (slice 322, D3): the repos and the standing
answers that the case's terms name, as this machine has them."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import LookUpRepo, LookUpSources, StandingText
from amoeba.operations.here import git_root
from amoeba.operations.stand_in import StandingAnswer
from amoeba.operations.stand_in_prompt import ShownRepo, standing_left_out
from amoeba.operations.steps.models_cases import CaseRepo
from amoeba.upstream.registry_read import NPM_ADDRESS, PYPI_ADDRESS

#: The most of one standing answer that the look-ups' server is given: more than one
#: answer of a look-up may hold.
_STANDING_MAX_CHARS: Final = 2_500
#: The most of them all, as JSON. They go in one environment variable, for which Linux
#: allows 128 KB; the rest is for the repos.
_STANDING_MAX_BYTES: Final = 100_000


def repos_here(repos: Sequence[CaseRepo], directory: Path) -> tuple[LookUpRepo, ...]:
    """The repos of the terms, the asking member's first. That one is read where the
    session is, which may be a worktree; the others at their checkouts."""
    places = [repo.path for repo in repos]
    root = git_root(directory)
    if places and root is not None:
        places[0] = str(root)
    return tuple(
        LookUpRepo(
            name=repo.member, project_id=repo.project_id, path=place, place=place
        )
        for repo, place in zip(repos, places, strict=True)
    )


def shown_repos(repos: Sequence[LookUpRepo]) -> tuple[ShownRepo, ...]:
    """The same repos as the prompt lists them."""
    return tuple(ShownRepo(repo.name, repo.path) for repo in repos)


def sources_for(
    repos: tuple[LookUpRepo, ...], standing: tuple[StandingAnswer, ...]
) -> LookUpSources:
    """What the judge's look-ups may look at: ``repos``, and those of ``standing`` that
    its prompt has no room for."""
    return LookUpSources(
        repos=repos,
        standing=_standing_texts(standing_left_out(standing)),
        pypi=PYPI_ADDRESS,
        npm=NPM_ADDRESS,
    )


def _standing_texts(answers: tuple[StandingAnswer, ...]) -> tuple[StandingText, ...]:
    """Every one of ``answers``, the longest cut until all of them fit together."""
    most = _STANDING_MAX_CHARS
    while True:
        texts = tuple(
            StandingText(
                number=answer.number,
                text=answer.text[:most],
                cut=len(answer.text) > most,
            )
            for answer in answers
        )
        size = sum(len(text.model_dump_json().encode()) + 1 for text in texts)
        if size <= _STANDING_MAX_BYTES or not most:
            return texts
        most //= 2
