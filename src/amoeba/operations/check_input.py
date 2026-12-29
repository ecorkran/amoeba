"""What the check of a decision is shown (slice 323, D2). Pure: the hook reads the files
and the transcript, the replay reads what was known then, and both pass in what they
read."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

#: The most characters of rules the check is shown. Above it none is, and none grants.
MAIN_RULES_MAX_CHARS: Final = 60_000


@dataclass(frozen=True)
class RuleFile:
    """A rules file as committed."""

    #: From the repo's root.
    path: str
    text: str
    #: ``text`` without the passages that a file before it has too.
    shown: str


@dataclass(frozen=True)
class MainRules:
    """The rules files of a session's directory as committed on the main branch. Only
    these can grant anything."""

    files: tuple[RuleFile, ...] = ()
    #: The branch as a person writes it, and the commit that was read; both null when
    #: there is no file.
    branch: str | None = None
    commit: str | None = None
    #: Why there is no file, in words; null when there is one.
    why_none: str | None = None

    @classmethod
    def none(cls, why: str) -> MainRules:
        return cls(why_none=why)
