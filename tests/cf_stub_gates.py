"""The stub ``cf``'s ``config get`` (slice 128, D5) and its gates (slice 325, D4).

``cf_stub.py`` renders ``gate_commands_script()`` into the stub, so the stub answers
``cf config get <key> --json`` from the JSON file ``CF_STUB_CONFIG`` (key to string
value); a key it does not hold answers the empty string, as CF does for an unset key.

``CF_STUB_CONFIG_MODE`` bends that command (``GateMode``). Every call is logged by the
stub, as before.

``cf build --phase N --slice STEM --json`` and ``cf validate design FILE --json`` answer
in the shapes recorded in ``tests/fixtures/cf/gate``, from the plan's directory: the
build is refused with the text of ``gate-N-STEM.txt`` when there is that file, and the
design leaves open the decisions of ``pending-STEM.json``, an array of headings.
``refuse_gate``, ``open_gate`` and ``leave_open`` write them.
"""

from __future__ import annotations

import json
import textwrap
from collections.abc import Mapping, Sequence
from enum import StrEnum
from pathlib import Path

CONFIG_ENV = "CF_STUB_CONFIG"
CONFIG_MODE_ENV = "CF_STUB_CONFIG_MODE"


class GateMode(StrEnum):
    """How ``config get`` misbehaves; absent means it answers."""

    #: Exit 1 with a message on stderr.
    FAIL = "fail"
    #: Sleep far past any timeout a test sets.
    SLEEP = "sleep"
    #: Exit 0 printing text that is not JSON.
    NOT_JSON = "not_json"
    #: A JSON object with no ``value``.
    NO_VALUE = "no_value"


_SCRIPT = textwrap.dedent(
    """\
    if arguments[:2] == ["config", "get"]:
        import json

        gate_mode = os.environ.get({config_mode_env!r})
        if gate_mode == {fail!r}:
            print("stub cf: " + arguments[0] + " failed", file=sys.stderr)
            sys.exit(1)
        if gate_mode == {sleep!r}:
            time.sleep(600)
        if gate_mode == {not_json!r}:
            print("this is not json")
            sys.exit(0)
        key = arguments[2]
        values = dict()
        config_path = os.environ.get({config_env!r})
        if config_path:
            with open(config_path, encoding="utf-8") as handle:
                values = json.load(handle)
        document = dict(key=key)
        if gate_mode != {no_value!r}:
            document["value"] = values.get(key, "")
            document["source"] = "project" if key in values else "default"
            document["description"] = "stub config key"
        print(json.dumps(document, indent=2))
        sys.exit(0)

    def beside_the_plan(name):
        # The text of a file of the plan's directory, or None.
        directory = os.environ.get({plan_env!r})
        path = os.path.join(directory, name) if directory else ""
        return open(path, encoding="utf-8").read() if os.path.exists(path) else None

    if arguments[:1] == ["build"] and mode == {good!r}:
        import json

        phase = arguments[arguments.index("--phase") + 1]
        stem = arguments[arguments.index("--slice") + 1]
        print("Building context for demo...", file=sys.stderr)
        refusal = beside_the_plan("gate-" + phase + "-" + stem + ".txt")
        if refusal is None:
            print(json.dumps(dict(project="demo", phase=phase, context="…"), indent=2))
            sys.exit(0)
        blocked = dict(error=True, code="REVIEW_GATE_BLOCKED", message=refusal)
        print(json.dumps(blocked), file=sys.stderr)
        sys.exit(1)
    if arguments[:2] == ["validate", "design"] and mode == {good!r}:
        import json

        path = arguments[2]
        stem = os.path.basename(path)[:-3]
        headings = json.loads(beside_the_plan("pending-" + stem + ".json") or "[]")
        pending = [dict(heading=text, line=1) for text in headings]
        checked = dict(path=path, missing=[], pending=pending)
        checked["pass"] = not pending
        print(json.dumps(dict(files=[checked]), indent=2))
        sys.exit(1 if pending else 0)
    """
)


def gate_commands_script(plan_env: str, good: str) -> str:
    """The stub code for these commands, ready to embed. ``plan_env`` names the variable
    that holds the plan's directory, and ``good`` is the mode in which they answer."""
    return _SCRIPT.format(
        config_mode_env=CONFIG_MODE_ENV,
        config_env=CONFIG_ENV,
        fail=GateMode.FAIL.value,
        sleep=GateMode.SLEEP.value,
        not_json=GateMode.NOT_JSON.value,
        no_value=GateMode.NO_VALUE.value,
        plan_env=plan_env,
        good=good,
    )


def refuse_gate(plan_dir: Path, phase: int, stem: str, message: str) -> None:
    """Make ``cf build`` refuse ``phase`` of the slice whose file stem is ``stem``."""
    _gate_file(plan_dir, phase, stem).write_text(message, encoding="utf-8")


def open_gate(plan_dir: Path, phase: int, stem: str) -> None:
    """Undo :func:`refuse_gate`."""
    _gate_file(plan_dir, phase, stem).unlink()


def _gate_file(plan_dir: Path, phase: int, stem: str) -> Path:
    return plan_dir / f"gate-{phase}-{stem}.txt"


def leave_open(plan_dir: Path, stem: str, headings: Sequence[str]) -> None:
    """Make the design with the file stem ``stem`` leave these decisions open."""
    text = json.dumps(list(headings))
    (plan_dir / f"pending-{stem}.json").write_text(text, encoding="utf-8")


def write_config_values(path: Path, values: Mapping[str, str]) -> Path:
    """Write the ``CONFIG_ENV`` file: the value each config key answers."""
    path.write_text(json.dumps(dict(values)), encoding="utf-8")
    return path
