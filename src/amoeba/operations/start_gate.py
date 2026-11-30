"""Which shell commands start new work (slice 268, D2).

The start gate refuses these while a turn is continuing on the stand-in's answer. The
list is fixed here. It errs toward refusing: ``echo "sq run x"`` counts as a start.
Standard library only, because the gate runs before every shell command.
"""

from __future__ import annotations

import re
import shlex
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final

#: The characters split off as words of their own: separators and redirections.
PUNCTUATION: Final = "();<>|&`"
SEPARATOR_CHARACTERS: Final = frozenset(";&|()`")
REDIRECTION: Final = re.compile(r"&>>?|[<>]+[&|]?")
COMMENT_MARK: Final = "#"
QUOTES: Final = ("'", '"')
ESCAPE: Final = "\\"
CONTINUED_LINE: Final = "\\\n"
FLAG_VALUE_MARK: Final = "="
#: Deletes what the shell removes from a word: ``\sq`` and ``s""q`` both run ``sq``.
WITHOUT_QUOTING: Final = str.maketrans("", "", "".join((*QUOTES, ESCAPE)))


@dataclass(frozen=True)
class _StartRule:
    """One command pair that starts work unless the words after it say it does not."""

    program: str
    subcommand: str
    free_flags: frozenset[str]
    #: Flags that pick new or redone work: a start even beside a free flag.
    forcing_flags: frozenset[str] = frozenset()
    #: A next word that makes the command free.
    free_next_word: str | None = None


START_RULES: Final = (
    _StartRule(
        "sq",
        "run",
        free_flags=frozenset(
            {
                "--resume",
                "-r",
                "--status",
                "--dry-run",
                "--validate",
                "--explain",
                "--help",
            }
        ),
        forcing_flags=frozenset(
            {
                "--instructions",
                "--decision",
                "--item",
                "--flagged",
                "--from",
                "--replay",
            }
        ),
    ),
    _StartRule("sq", "review", free_flags=frozenset({"--help"}), free_next_word="list"),
    _StartRule("cf", "build", free_flags=frozenset({"--help", "-h"})),
)


def _split(line: str) -> list[str]:
    """``line`` as shell words, quotes kept; by whitespace if the quoting is broken."""
    lexer = shlex.shlex(line, posix=False, punctuation_chars=PUNCTUATION)
    lexer.whitespace_split = True  # else ``fix#12`` splits at the ``#``
    lexer.commenters = ""
    try:
        return list(lexer)
    except ValueError:  # an unclosed quote: still look for a start in what is there
        return line.split()


def _open_quote(word: str, quote: str | None) -> str | None:
    """The quote still open after ``word``, given the one open before it."""
    escaped = False
    for character in word:
        if escaped:
            escaped = False
        elif character == ESCAPE and quote != "'":
            escaped = True
        elif quote is None and character in QUOTES:
            quote = character
        elif character == quote:
            quote = None
    return quote


def _without_comment(words: list[str]) -> list[str]:
    """The words before a comment: a ``#`` word outside quotes. A quote opened inside
    a word (``--grep="see # 12"``) leaves its later words quoted."""
    quote: str | None = None
    for position, word in enumerate(words):
        if quote is None and word.startswith(COMMENT_MARK):
            return words[:position]
        quote = _open_quote(word, quote)
    return words


def _unquoted(word: str) -> str:
    if len(word) > 1 and word.startswith(QUOTES) and word.endswith(word[0]):
        return word[1:-1]
    return word


def _line_words(line: str) -> list[str]:
    """The line's words without comment or quotes; a quoted command line is split."""
    words: list[str] = []
    for word in map(_unquoted, _without_comment(_split(line))):
        if any(character.isspace() for character in word):
            words.extend(map(_unquoted, _split(word)))  # ``bash -c "sq run x"``
        else:
            words.append(word)
    return words


def _ends_command(word: str) -> bool:
    """Whether ``word`` is a separator. A run of punctuation arrives as one word
    (``);``), and a redirection (``>&``, ``&>``) ends nothing."""
    if not set(word) <= set(PUNCTUATION):
        return False
    return bool(set(REDIRECTION.sub("", word)) & SEPARATOR_CHARACTERS)


def _arguments(words: Sequence[str]) -> list[str]:
    """The words up to the next separator."""
    arguments: list[str] = []
    for word in words:
        if _ends_command(word):
            break
        arguments.append(word)
    return arguments


def _starts_work(rule: _StartRule, arguments: list[str]) -> bool:
    flags = {argument.split(FLAG_VALUE_MARK, 1)[0] for argument in arguments}
    if flags & rule.forcing_flags:
        return True
    if flags & rule.free_flags:
        return False
    return rule.free_next_word is None or arguments[:1] != [rule.free_next_word]


def _line_starts_work(words: list[str]) -> bool:
    for position, word in enumerate(words):
        program = PurePosixPath(word).name
        subcommand = words[position + 1 : position + 2]
        for rule in START_RULES:
            if program != rule.program or subcommand != [rule.subcommand]:
                continue
            if _starts_work(rule, _arguments(words[position + 2 :])):
                return True
    return False


def is_start_command(command: str) -> bool:
    """Whether any line of ``command`` starts new work.

    A command with continued lines is read both ways, line by line and with each
    ``\\`` line end joined, so a flag on a continued line counts and a comment ending
    in ``\\`` hides nothing. The joined reading is also read with every quote and
    backslash removed, so a program word written ``s\\q`` or ``s""q`` counts.
    """
    joined = command.replace(CONTINUED_LINE, " ")
    readings = (command, joined, joined.translate(WITHOUT_QUOTING))
    return any(
        _line_starts_work(_line_words(line))
        for reading in dict.fromkeys(readings)
        for line in reading.split("\n")
    )
