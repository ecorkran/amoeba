"""A ``claude`` program for tests, which answers by rule and writes down its calls.

``install_claude`` writes it into a directory that the test puts on ``PATH``. Each call
leaves one file with its arguments, directory, prompt and stand-in mark. The first rule
whose words are in the prompt answers it, by a real printed object with fields changed.
"""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Final

import pytest

_PRINTED: Final = Path(__file__).parent / "fixtures" / "claude" / "print_result.json"

_PROGRAM: Final = """#!{python}
import json, os, sys, time, uuid
here = {here!r}
prompt = sys.stdin.read()
call = {{
    "arguments": sys.argv[1:],
    "directory": os.getcwd(),
    "files": sorted(os.listdir(".")),
    "prompt": prompt,
    "child": os.environ.get("AMOEBA_STAND_IN_CHILD"),
}}
name = f"{{time.time_ns():020d}}-{{uuid.uuid4().hex}}.json"
with open(os.path.join(here, "calls", name), "w") as file:
    json.dump(call, file)
with open(os.path.join(here, "rules.json")) as file:
    rules = json.load(file)
rule = next((rule for rule in rules if rule["when"] in prompt), None)
if rule is None:
    sys.exit("no rule of the test's answers this prompt")
time.sleep(rule["sleep"])
sys.stdout.buffer.write(rule["output"].encode("latin-1"))
sys.stdout.flush()
sys.stderr.write(rule["stderr"])
sys.exit(rule["exit_code"])
"""


def printed(*without: str, **changed: object) -> str:
    """The object a real ``claude -p`` printed, with fields changed or left out."""
    document: dict[str, Any] = json.loads(_PRINTED.read_text(encoding="utf-8"))
    kept = {key: value for key, value in document.items() if key not in without}
    return json.dumps({**kept, **changed})


@dataclass(frozen=True)
class Rule:
    """What a prompt that holds ``when`` gets. ``output`` is written byte for
    character, so it can hold what is not UTF-8."""

    output: str
    when: str = ""
    exit_code: int = 0
    stderr: str = ""
    sleep: float = 0


@dataclass(frozen=True)
class Call:
    arguments: list[str]
    directory: str
    #: The names in its directory when it ran.
    files: list[str]
    prompt: str
    child: str | None

    def option(self, name: str) -> str | None:
        """The value after ``name``; ``None`` when it was not given."""
        if name not in self.arguments:
            return None
        return self.arguments[self.arguments.index(name) + 1]


class ClaudeStub:
    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def answer(self, rules: Sequence[Rule]) -> None:
        """Answer by ``rules`` from now on."""
        written = self._directory / "rules.json.new"
        written.write_text(json.dumps([asdict(rule) for rule in rules]))
        written.rename(self._directory / "rules.json")

    @property
    def calls(self) -> list[Call]:
        """The calls so far, in the order they began."""
        return [
            Call(**json.loads(path.read_text()))
            for path in sorted((self._directory / "calls").iterdir())
        ]

    def forget(self) -> None:
        """Drop the calls so far."""
        for path in (self._directory / "calls").iterdir():
            path.unlink()


def install_claude(
    directory: Path, monkeypatch: pytest.MonkeyPatch, *rules: Rule
) -> ClaudeStub:
    """Put the stub first on ``PATH``. ``directory`` is made for it."""
    (directory / "calls").mkdir(parents=True)
    (directory / "bin").mkdir()
    program = directory / "bin" / "claude"
    program.write_text(_PROGRAM.format(python=sys.executable, here=str(directory)))
    program.chmod(0o755)
    monkeypatch.setenv("PATH", f"{directory / 'bin'}{os.pathsep}{os.environ['PATH']}")
    stub = ClaudeStub(directory)
    stub.answer(rules)
    return stub
