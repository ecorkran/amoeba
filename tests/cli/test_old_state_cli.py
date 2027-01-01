"""Every command refuses a machine whose only store is a pre-228 one (slice 266, D2).

``HOME`` is a throwaway directory with ``AMOEBA_HOME`` unset, so the old store is
``<HOME>/.config/amoeba/amoeba.sqlite3`` and the state home
``<HOME>/.local/state/amoeba``.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from store.relocate_support import seed_store
from user_configs import example_config_text

from amoeba.cli import main as cli
from amoeba.config.home import HOME_VARIABLE
from amoeba.operations.local_store import LAST_RELEASE_THAT_MOVES_STATE
from amoeba.operations.names import OperationName
from amoeba.operations.resume_run import RESUME_RUN_COMMAND
from amoeba.operations.wake_run import WAKE_RUN_COMMAND
from amoeba.operations.work_start import REPORT_MACHINE_COMMAND

#: Stands for the request file in ``add``'s line; the test writes one.
REQUEST_FILE = "<request file>"
#: One command line for every operation: a new operation with none fails here.
OPERATION_ARGUMENTS: dict[OperationName, list[str]] = {
    OperationName.ADD: ["--file", REQUEST_FILE],
    OperationName.RM: ["some-member"],
    OperationName.LIST: [],
    OperationName.HANDLE_PAUSE: ["run-1"],
    OperationName.ANSWER: ["run-1", "--text", "yes"],
    OperationName.STATUS: [],
    OperationName.DECISIONS: [],
    OperationName.MARK_READ: ["--through", "0"],
    OperationName.DISMISS: ["run-1", "--reason", "done"],
    OperationName.RETRACT: ["1", "--reason", "wrong"],
    OperationName.STANDING: ["--text", "yes"],
    OperationName.WITHDRAW: ["1", "--reason", "wrong"],
    OperationName.REPORT_RELEASE: ["--commit", "0" * 40, "--changed", "released"],
    OperationName.CHANGES: ["--since", "2026-11-01T00:00:00Z"],
    OperationName.SEND: ["--to", "other", "--subject", "please", "--body", "do it"],
    OperationName.INBOX: [],
    OperationName.REPLY: ["1", "accept"],
    OperationName.CANCEL: ["1", "--reason", "not needed"],
    OperationName.SAID: [],
    OperationName.SESSION: ["0" * 32],
    OperationName.NEEDS_YOU: [],
    OperationName.ACTIVITY: [],
    OperationName.CARRY_ON: ["320", "--said", "1"],
    OperationName.CARRY_STOP: ["1"],
}
#: The internal commands, which open the store and are no operation.
INTERNAL_LINES = {
    WAKE_RUN_COMMAND: [WAKE_RUN_COMMAND, "wake-1"],
    RESUME_RUN_COMMAND: [RESUME_RUN_COMMAND, "1", "claim-1"],
    REPORT_MACHINE_COMMAND: [REPORT_MACHINE_COMMAND, "claim-1"],
}


@pytest.fixture
def old_store(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, installed_build: None
) -> Path:
    """A throwaway ``HOME`` whose only store is the pre-228 one."""
    monkeypatch.delenv(HOME_VARIABLE)
    monkeypatch.setenv("HOME", str(tmp_path))
    old_home = tmp_path / ".config" / "amoeba"
    store = seed_store(old_home)
    (old_home / "config.yaml").write_text(example_config_text(), encoding="utf-8")
    return store


def _state_files(home: Path) -> list[Path]:
    state_home = home / ".local" / "state" / "amoeba"
    return sorted(path for path in state_home.rglob("*") if path.is_file())


def _assert_refused(
    exit_code: int, stderr: str, old_store: Path, before: bytes
) -> None:
    assert exit_code == cli.EXIT_ERROR, stderr
    assert str(old_store) in stderr
    assert LAST_RELEASE_THAT_MOVES_STATE in stderr
    assert old_store.read_bytes() == before


@pytest.mark.parametrize("command", [*OperationName, *INTERNAL_LINES])
def test_every_command_refuses_an_old_store_and_makes_none(
    old_store: Path,
    tmp_path: Path,
    command: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    request = tmp_path / "request.yaml"
    request.write_text("program: trial\n", encoding="utf-8")
    if isinstance(command, OperationName):
        arguments = OPERATION_ARGUMENTS[command]
        line = [command.cli_name, *arguments]
    else:
        line = INTERNAL_LINES[command]
    argv = [str(request) if word == REQUEST_FILE else word for word in line]
    before = old_store.read_bytes()

    exit_code = cli.main(argv)

    _assert_refused(exit_code, capsys.readouterr().err, old_store, before)
    written = _state_files(tmp_path)
    if command is OperationName.HANDLE_PAUSE:
        # The calls log records every call, and is all that is written.
        calls = tmp_path / ".local" / "state" / "amoeba" / "logs" / "calls"
        assert written
        assert all(path.parent == calls for path in written)
    else:
        assert written == []


def test_with_the_variable_set_no_old_store_is_looked_for(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, installed_build: None
) -> None:
    home = tmp_path / "amoeba-home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv(HOME_VARIABLE, str(home))
    old_store = seed_store(tmp_path / ".config" / "amoeba")
    (home / "config.yaml").write_text(example_config_text(), encoding="utf-8")
    before = old_store.read_bytes()

    assert cli.main([OperationName.LIST.cli_name]) == cli.EXIT_OK

    assert (home / "amoeba.sqlite3").exists()
    assert old_store.read_bytes() == before


def test_init_refuses_and_leaves_an_incomplete_config_as_it_is(
    old_store: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config = old_store.with_name("config.yaml")
    complete = config.read_text(encoding="utf-8")
    incomplete = "".join(
        line
        for line in complete.splitlines(keepends=True)
        if not line.startswith("resume_wait_seconds:")
    )
    assert incomplete != complete
    config.write_text(incomplete, encoding="utf-8")
    before = old_store.read_bytes()

    exit_code = cli.main(["init"])

    _assert_refused(exit_code, capsys.readouterr().err, old_store, before)
    assert config.read_text(encoding="utf-8") == incomplete
    assert _state_files(tmp_path) == []
    assert not (tmp_path / ".claude").exists()
