"""``amoeba join`` and ``amoeba adopt``: the usage errors and the code prompt (slice
270, D5). Every usage error is exit 2 and is found before the wiring is called."""

from __future__ import annotations

import io
import sys
from collections.abc import Callable

import pytest

from amoeba.cli import adopt_command, join_command
from amoeba.cli.exit_codes import EXIT_USAGE
from amoeba.cli.main import main
from amoeba.wire.join_code import normalize_code

CODE = "K7QM-3XRT"
ADDRESS = "hub.example:8443"


class _Terminal(io.StringIO):
    """A stdin that is a terminal."""

    def isatty(self) -> bool:
        return True


class _Pipe(io.StringIO):
    """A stdin that is not a terminal."""

    def isatty(self) -> bool:
        return False


@pytest.fixture
def wiring_calls(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Stand-ins for the wiring: each records its call and returns what the command
    cannot print, so a usage error that slipped through shows up as a call."""
    calls: list[str] = []

    def fail(name: str) -> Callable[..., object]:
        def called(*_args: object, **_kwargs: object) -> object:
            calls.append(name)
            raise AssertionError(f"{name} was called")

        return called

    monkeypatch.setattr(join_command, "join", fail("join"))
    monkeypatch.setattr(join_command, "join_address", fail("join_address"))
    monkeypatch.setattr(adopt_command, "adopt", fail("adopt"))
    return calls


def _usage_error(capsys: pytest.CaptureFixture[str], *argv: str) -> str:
    with pytest.raises(SystemExit) as raised:
        main(list(argv))
    assert raised.value.code == EXIT_USAGE
    return capsys.readouterr().err


@pytest.mark.parametrize(
    ("argv", "mentions"),
    [
        (["join"], "--address"),
        (["join", ADDRESS, "--address", "other:1", "--id", "desktop"], "not both"),
        (["join", ADDRESS, "--code", CODE], "--id"),
        (["join", ADDRESS, "--id", "Not A Name", "--code", CODE], "--id"),
        (["join", ADDRESS, "--id", "desktop", "--code", "short"], "--code"),
        (["join", "--address", "other:1", "--set-aside-local"], "--set-aside-local"),
        (["join", "--address", "other:1", "--id", "desktop"], "--id"),
        (["join", "--address", "other:1", "--code", CODE], "--code"),
        (["adopt", ADDRESS, "--code", CODE], "--id"),
        (["adopt", ADDRESS, "--id", "Not A Name", "--code", CODE], "--id"),
        (["adopt", ADDRESS, "--id", "desktop", "--code", "short"], "--code"),
    ],
)
def test_each_usage_error_exits_2_before_the_wiring_is_called(
    argv: list[str],
    mentions: str,
    wiring_calls: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    error = _usage_error(capsys, *argv)

    assert mentions in error
    assert wiring_calls == []


@pytest.mark.parametrize("command", ["join", "adopt"])
def test_no_code_and_no_terminal_is_a_usage_error_naming_the_option(
    command: str,
    monkeypatch: pytest.MonkeyPatch,
    wiring_calls: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "stdin", _Pipe(f"{CODE}\n"))

    error = _usage_error(capsys, command, ADDRESS, "--id", "desktop")

    assert "--code" in error
    assert wiring_calls == []


@pytest.mark.parametrize("command", ["join", "adopt"])
def test_the_prompt_goes_to_stderr_and_reads_one_line(
    command: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    read: list[str] = []

    def stand_in(
        _address: str, _machine: str, read_code: Callable[[], str], **_: object
    ) -> object:
        read.append(read_code())
        raise SystemExit(0)

    monkeypatch.setattr(sys, "stdin", _Terminal("k7qm 3xrt\nnot read\n"))
    monkeypatch.setattr(
        join_command if command == "join" else adopt_command,
        command,
        stand_in,
    )

    with pytest.raises(SystemExit):
        main([command, ADDRESS, "--id", "desktop"])

    captured = capsys.readouterr()
    assert read == [normalize_code(CODE)]
    assert captured.err == "code: "
    assert captured.out == ""


@pytest.mark.parametrize("typed", ["", "nope\n"], ids=["end_of_input", "bad_shape"])
def test_end_of_input_and_a_bad_typed_code_are_usage_errors_naming_the_option(
    typed: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def ask(
        _address: str, _machine: str, read_code: Callable[[], str], **_: object
    ) -> object:
        read_code()
        raise AssertionError("a code was read")

    monkeypatch.setattr(sys, "stdin", _Terminal(typed))
    monkeypatch.setattr(join_command, "join", ask)

    error = _usage_error(capsys, "join", ADDRESS, "--id", "desktop")

    assert "--code" in error
    assert "Traceback" not in error
