"""What the tests of the look-ups share: sources and a repo to look at."""

from __future__ import annotations

import http.server
import json
import os
import sys
import threading
from collections.abc import Generator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from amoeba.look_ups.models import LookUpRepo, LookUpSources, NotKnown, NotValid

#: Nothing answers here: a test that asks a registry starts one of its own.
NO_REGISTRY = "http://127.0.0.1:9"


def repo_at(place: Path | None, name: str = "amoeba") -> LookUpRepo:
    path = str(place) if place else None
    return LookUpRepo(
        name=name, project_id="p1" if place else None, path=path, place=path
    )


def sources_of(
    *repos: LookUpRepo,
    live: bool = True,
    not_known: tuple[str, ...] = (),
    registry: str = NO_REGISTRY,
) -> LookUpSources:
    return LookUpSources(
        repos=repos, live=live, not_known=not_known, pypi=registry, npm=registry
    )


def why_unknown(caught: pytest.ExceptionInfo[NotKnown]) -> str:
    assert not isinstance(caught.value, NotValid)
    return caught.value.why


# --- programs ---------------------------------------------------------------------

#: Writes down how it was called, then answers as the first row whose words are all in
#: its arguments: [words, exit code, stdout, stderr, seconds to wait].
_PROGRAM = """#!{python}
import json, os, sys, time
with open({calls!r}, "a") as calls:
    call = {{"args": sys.argv[1:], "env": dict(os.environ), "pid": os.getpid()}}
    call["parent"] = os.getppid()
    print(json.dumps(call), file=calls)
for words, code, out, err, wait in json.load(open({answers!r})):
    if all(word in sys.argv for word in words):
        time.sleep(wait)
        sys.stdout.write(out)
        sys.stderr.write(err)
        sys.exit(code)
sys.exit("no answer for " + " ".join(sys.argv[1:]))
"""


@dataclass(frozen=True)
class Answer:
    """What a program of a test prints for arguments that have all of ``words``."""

    words: tuple[str, ...]
    out: str = ""
    err: str = ""
    code: int = 0
    wait: float = 0.0


@dataclass(frozen=True)
class Program:
    """A program of a test, first on ``PATH``."""

    calls_file: Path

    @property
    def calls(self) -> list[dict[str, object]]:
        """Each call: its ``args``, its ``env``, its ``pid`` and its ``parent``'s."""
        if not self.calls_file.exists():
            return []
        return [json.loads(line) for line in self.calls_file.read_text().splitlines()]


def put_on_path(
    monkeypatch: pytest.MonkeyPatch, directory: Path, name: str, *answers: Answer
) -> Program:
    """A program ``name`` that gives ``answers``, before all others on ``PATH``."""
    programs = directory / "programs"
    programs.mkdir(exist_ok=True)
    calls, given = programs / f"{name}.calls", programs / f"{name}.answers"
    rows = [(a.words, a.code, a.out, a.err, a.wait) for a in answers]
    given.write_text(json.dumps(rows))
    program = programs / name
    program.write_text(
        _PROGRAM.format(python=sys.executable, calls=str(calls), answers=str(given))
    )
    program.chmod(0o755)
    if str(programs) not in os.environ["PATH"].split(os.pathsep):
        monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")
    return Program(calls)


# --- a registry -------------------------------------------------------------------


@dataclass
class RegistryServer:
    """A registry of a test: what it was asked, and where it is."""

    address: str
    #: The path and headers of each request.
    asked: list[tuple[str, dict[str, str]]] = field(
        default_factory=list[tuple[str, dict[str, str]]]
    )


@contextmanager
def registry_server(
    replies: Mapping[str, tuple[int, bytes]],
) -> Generator[RegistryServer]:
    """Serves ``replies`` by path, each a status and a body, on this machine; any other
    path is 404."""

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            running.asked.append((self.path, dict(self.headers)))
            status, body = replies.get(self.path, (404, b'{"message": "Not Found"}'))
            self.send_response(status)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            """Nothing on the test's stderr."""

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    running = RegistryServer(f"http://127.0.0.1:{server.server_address[1]}")
    thread = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
    thread.start()
    try:
        yield running
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
