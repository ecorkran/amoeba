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
#: answer of a look-up may hold, so a longer text is still said to be cut. They go in an
#: environment variable, whose length Linux limits.
_STANDING_MAX_CHARS: Final = 2_500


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
        standing=tuple(
            StandingText(number=answer.number, text=answer.text[:_STANDING_MAX_CHARS])
            for answer in standing_left_out(standing)
        ),
        pypi=PYPI_ADDRESS,
        npm=NPM_ADDRESS,
    )
