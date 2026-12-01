"""Which commands the start gate counts as starting new work (slice 268, D2)."""

from __future__ import annotations

import pytest

from amoeba.operations.start_gate import is_start_command

STARTS = (
    "sq run p56 264",
    "uv run sq run p56 264",
    "cd x && sq run p56 264",
    'bash -c "sq run p56 264"',
    "$(sq run p56 264)",
    "echo `sq run x`",
    "/path/to/sq run p56 264",
    # The shell drops these quotes and backslashes and runs ``sq``.
    "\\sq run p56 264",
    "s\\q run p56 264",
    's""q run p56 264',
    '"s"q run p56 264',
    "sq run x # --help",
    'git commit -m "# fix" && sq run x',
    "git commit -m fix#12 && sq run x",
    # A '#' inside a quote opened mid-word is no comment.
    'git log --grep="see # 12" && sq run x',
    'echo "say \\"hi # there\\"" && sq run x',
    "sq review code 268",
    # A continued line is one command to the shell.
    "sq \\\nrun p56 264",
    "# note \\\nsq run x",
    "sq run x || echo --help",
    "sq run x & echo --help",
    "(sq run x); ls --help",
    "sq run x\nls --help",
    'echo "sq run x"',
    "cf build",
    'echo "unclosed && sq run x',
)

FREE = (
    "sq run --resume id",
    "sq run --resume=id",
    "sq run -r id",
    "sq run --resume id --producer-only",
    "sq run --resume id \\\n  --producer-only",
    # A resume is never a start, whatever comes with it.
    'sq run --resume id --instructions "x"',
    "sq run --resume id --instructions=x",
    'sq run --resume id \\\n  --instructions "x"',
    "sq run --resume id --item 3",
    "sq run --resume id --decision retry",
    "sq run --resume id --flagged",
    "sq run --resume id --from design",
    "sq run --resume id --replay",
    "sq run --resume id 2>&1 --item 3",
    'sq run --resume id --instructions "x" 2>&1 | tail -5',
    "sq run --resume id 2>&1 | tee log",
    "(cd x && sq run --resume id); ls",
    "sq run --status latest",
    "sq run --dry-run p56 264",
    "sq run --validate p56",
    "sq run --explain p56 264",
    "sq run --help",
    "sq review list",
    "sq review --help",
    "cf build --help",
    "cf build -h",
    "cf status",
    "ls",
    "ls # sq run x",
    "echo fix#12",
    "",
)


@pytest.mark.parametrize("command", STARTS)
def test_a_command_that_starts_work_is_a_start(command: str) -> None:
    assert is_start_command(command)


@pytest.mark.parametrize("command", FREE)
def test_a_command_that_starts_nothing_is_free(command: str) -> None:
    assert not is_start_command(command)
