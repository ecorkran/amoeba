"""The look-ups on the files of a checkout (slice 322, D2, D3). Which files may be read
is decided in ``readable``."""

from __future__ import annotations

import posixpath
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import (
    Found,
    LookUpRepo,
    LookUpSources,
    NotKnown,
    NotValid,
)
from amoeba.look_ups.programs import checkout, git_result
from amoeba.look_ups.readable import MAY_NOT_BE_READ, Files, path_in
from amoeba.look_ups.words import counted
from amoeba.upstream.git_read import search_args

#: The largest file that is read.
FILE_MAX_BYTES: Final = 1_000_000
#: The most of one line that is given, so that an answer always holds a whole line and
#: a cut one can go on from the next.
LINE_MAX_CHARS: Final = 1_000
#: How much of a long line is given before the text that was searched for.
_BEFORE_A_HIT: Final = 100
#: How many files of the same name are named when a path is not there.
_ELSEWHERE_MAX: Final = 5

#: ``git grep`` exits with this when no line holds the text.
_NO_HIT: Final = 1


def read_file(
    sources: LookUpSources, repo: LookUpRepo | None, *, path: str, line: int = 1
) -> Found:
    """The text of a file from ``line`` on, each line with its number."""
    root = checkout(repo)
    name = path_in(repo, root, path)
    files = Files(root)
    place = files.real_place(name)
    if place is None:
        return _no_file(files, name)
    lines = _text(place).split("\n")
    if lines[-1] == "":
        lines.pop()
    size = f"{name} has {counted(len(lines), 'line')}"
    if line > max(len(lines), 1):
        return Found(f"{size}, so there is no line {line}.", size)
    given = [_shortened(text) for text in lines[line - 1 :]]
    numbered = (f"{number}\t{text}" for number, (text, _) in enumerate(given, line))
    return Found(
        "\n".join([f"{size}.", *numbered]), size, cut=any(cut for _, cut in given)
    )


def _no_file(files: Files, name: str) -> Found:
    if not name or files.under(name) not in ([], [name]):
        raise NotValid("that is a directory; list_files gives what is in it")
    in_other_case = name.casefold() in {other.casefold() for other in files.names}
    if name in files.names or not (in_other_case or files.is_missing(name)):
        raise NotKnown(MAY_NOT_BE_READ)
    last = posixpath.basename(name).casefold()
    same = [
        other
        for other in sorted(files.names)
        if posixpath.basename(other).casefold() == last
    ]
    text = f"There is no file {name}."
    if same:
        text += f" Files of that name: {', '.join(same[:_ELSEWHERE_MAX])}."
    return Found(text, "there is no such file")


def _text(place: Path) -> str:
    """The file's text.

    Raises:
        NotKnown: It is too large, is not text, or cannot be read.
    """
    try:
        if place.stat().st_size > FILE_MAX_BYTES:
            raise NotKnown("the file is over 1 MB")
        text = place.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise NotKnown("the file is not text") from None
    except OSError:
        raise NotKnown("the file could not be read") from None
    if "\0" in text:
        raise NotKnown("the file is not text")
    return text


def _shortened(line: str, start: int = 0) -> tuple[str, bool]:
    """The line from ``start``, no longer than is given of one, and whether that is
    less than the whole."""
    line = line.removesuffix("\r")
    given = line[start : start + LINE_MAX_CHARS]
    if given == line:
        return line, False
    before = "…" if start else ""
    after = "…" if start + LINE_MAX_CHARS < len(line) else ""
    return f"{before}{given}{after} (of {len(line)} characters)", True


def search_files(
    sources: LookUpSources,
    repo: LookUpRepo | None,
    *,
    text: str,
    directory: str = "",
) -> Found:
    """The lines that hold ``text`` as it is written, in any case."""
    if not text or "\n" in text or "\0" in text:
        raise NotValid("the text to search for is a part of one line")
    root = checkout(repo)
    files = Files(root)
    where = path_in(repo, root, directory)
    if not files.require(where):
        return Found(f"There is no directory {where}.", "there is no such directory")
    answer = git_result(root, search_args(text, where))
    if answer.exit_code not in (0, _NO_HIT):
        raise NotKnown("git could not search the files")
    may_be_read: dict[str, bool] = {}
    shown: list[str] = []
    cut = False
    for hit in answer.stdout.split("\n"):
        name, _, rest = hit.partition("\0")
        number, _, line = rest.partition("\0")
        if not number:
            continue
        if name not in may_be_read:
            may_be_read[name] = files.real_place(name) is not None
        if may_be_read[name]:
            given, shorter = _shortened(line, _start(line, text))
            shown.append(f"{name}:{number}: {given}")
            cut = cut or shorter
    if not shown:
        return Found(
            "No line of the files that may be read holds it.", "no line has it"
        )
    in_files = counted(sum(may_be_read.values()), "file")
    fact = f"{counted(len(shown), 'line')} in {in_files} hold it"
    return Found("\n".join([f"{fact}:", *shown]), fact, cut=cut)


def _start(line: str, text: str) -> int:
    """Where to begin a long line, so that what was searched for is in what is given."""
    if len(line) <= LINE_MAX_CHARS:
        return 0
    return max(line.casefold().find(text.casefold()) - _BEFORE_A_HIT, 0)


def list_files(
    sources: LookUpSources, repo: LookUpRepo | None, *, directory: str = ""
) -> Found:
    """The files and directories in ``directory``, without what is below them."""
    root = checkout(repo)
    files = Files(root)
    where = path_in(repo, root, directory)
    if not files.require(where):
        return Found(f"There is no directory {where}.", "there is no such directory")
    if where in files.names:
        raise NotValid("that is a file; read_file gives its text")
    start = len(where) + 1 if where else 0
    below: dict[str, int] = {}
    own: list[str] = []
    for name in files.under(where):
        first, _, rest = name[start:].partition("/")
        if rest:
            below[first] = below.get(first, 0) + 1
        elif files.real_place(name) is not None:
            own.append(first)
    shown = where or "the root"
    fact = (
        f"{shown} has {counted(len(own), 'file')} and "
        f"{counted(len(below), 'directory', 'directories')}"
    )
    lines = [f"{name}/ ({counted(count, 'file')})" for name, count in below.items()]
    return Found("\n".join([f"{fact}:", *lines, *own]), fact)
