"""What the judge may say is already done, and which look-ups can show it (slice 322,
D7). A judge that only claims it is not believed: the question then goes to the user.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from enum import StrEnum
from types import MappingProxyType
from typing import Final

from amoeba.look_ups.models import LookUp, LookUpName


class Done(StrEnum):
    """What a closing message can ask about that may already be done."""

    RELEASE = "release"
    MERGE = "merge"
    PUSH = "push"
    ISSUE = "issue"
    RUN = "run"
    WORK = "work"


#: The look-ups that can show each.
SHOWN_BY: Final[Mapping[Done, frozenset[LookUpName]]] = MappingProxyType(
    {
        Done.RELEASE: frozenset(
            {LookUpName.GIT_TAGS, LookUpName.GITHUB_RELEASES, LookUpName.PUBLISHED}
        ),
        Done.MERGE: frozenset(
            {LookUpName.GIT_BRANCHES, LookUpName.GIT_COMMIT, LookUpName.PULL_REQUEST}
        ),
        Done.PUSH: frozenset({LookUpName.REMOTE_REFS}),
        Done.ISSUE: frozenset({LookUpName.ISSUE}),
        Done.RUN: frozenset({LookUpName.RUNS, LookUpName.CI_RUNS}),
        Done.WORK: frozenset(
            {
                LookUpName.GIT_HISTORY,
                LookUpName.GIT_COMMIT,
                LookUpName.READ_FILE,
                LookUpName.PLAN,
                LookUpName.RUNS,
            }
        ),
    }
)

#: Opens the judge's words when no look-up shows what it says is done.
NOT_SHOWN: Final = "Not shown by a look-up: "


def read_done(value: object) -> Done | None:
    """What a reply names as done; ``None`` when that is nothing of the list."""
    if not isinstance(value, str):
        return None
    try:
        return Done(value.strip().lower())
    except ValueError:
        return None


def is_shown(done: Done | None, cited: Iterable[LookUp]) -> bool:
    """Whether one of the look-ups the verdict cites is known and can show ``done``."""
    return done is not None and any(
        look_up.known and look_up.name in SHOWN_BY[done] for look_up in cited
    )
