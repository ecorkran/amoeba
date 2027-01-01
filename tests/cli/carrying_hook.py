"""A session that carries on, whose turns end through the ``stand-in`` hook, for tests
(slice 325): its transcript, the checkout with the plan, the stubs of ``cf``, ``sq`` and
``claude`` on ``PATH``, and the machine's own store."""

from __future__ import annotations

import json
import shlex
import subprocess
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

import pytest
from cf_stub import PROJECT_ENV
from fake_sq import ARGV_RECORD_FILE
from looking_claude import READ_PROMPT_FILE, Script, write_looking_claude
from operations.carry_rig import CarryRig
from operations.case_steps_support import CONVERSATION
from operations.mandate_rig import HE_SAID
from operations.message_support import RECIPIENT, seed_message_members
from session_turns import told_to_run
from store_open import open_local_store
from transcript_entries import (
    TEXT,
    TOOL_USE,
    agent_said,
    hook_feedback,
    pm_prompt,
    write_transcript,
)
from user_configs import example_config_text

from amoeba.config.home import config_path, store_path
from amoeba.operations.mandate_models import MandateView
from amoeba.store.mandate_steps import MandateStep
from amoeba.store.store import Store
from cli.report_turn_support import SpawnedReports
from cli.stand_in_support import reason_in, run_stop

GO_ON: Final = "go_on"
HOLD: Final = "hold"
NEITHER: Final = "neither"
#: Ends a turn and hands nothing over.
DONE: Final = "The run has ended."


@dataclass(frozen=True)
class Ended:
    """What the hook gave at the end of a turn."""

    code: int
    out: str
    err: str

    @property
    def reason(self) -> str:
        """What the agent is told; the hook sent the turn back."""
        assert (self.code, self.err) == (0, ""), self
        return reason_in(self.out)

    @property
    def is_silent(self) -> bool:
        return (self.code, self.out, self.err) == (0, "", "")


class CarryingHook(CarryRig):
    """The session: he asks, it works, and its turns end."""

    def __init__(
        self,
        store: Store,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        super().__init__(store, tmp_path, monkeypatch)
        self.now = datetime.now(UTC)
        self.beat()
        with store.write() as transaction:
            transaction.execute(
                "UPDATE checkouts SET path = ? WHERE member_id = ?",
                (str(self.plan.repo), RECIPIENT),
            )
        self._monkeypatch = monkeypatch
        self._capsys = capsys
        #: Not the checkout: the session may have gone somewhere else.
        self.elsewhere = tmp_path / "elsewhere"
        self.elsewhere.mkdir()
        self.transcript = tmp_path / "session.jsonl"
        self.entries: list[dict[str, Any]] = []
        self.sent_back = False
        self.reports = SpawnedReports()
        self.model_is(Script())

    # --- the models ---------------------------------------------------------------

    def model_is(self, script: Script) -> None:
        write_looking_claude(self._programs, self._asked, script)

    def reads_as(self, says: str, words: str | None = None) -> None:
        """What the model reads in his words from now on, ``words`` copied or all."""
        self.model_is(Script(reads={"says": says, "words": words}))

    @property
    def read_prompt(self) -> str:
        return (self._programs / READ_PROMPT_FILE).read_text(encoding="utf-8")

    # --- the session --------------------------------------------------------------

    def types(self, text: str, *, recorded: bool = True) -> str:
        """He types, and the record is made as ``record-said`` makes it; the entry."""
        entry = f"typed-{len(self.entries)}"
        self.now = datetime.now(UTC)
        if recorded:
            self.say(entry, text)
        self.write(pm_prompt(text, entry, datetime.now(UTC)))
        self.sent_back = False
        return entry

    def write(self, *entries: dict[str, Any]) -> None:
        self.entries.extend(entries)
        write_transcript(self.transcript, *self.entries)

    def works(self, text: str | None = None) -> None:
        """The agent uses a tool, and says something."""
        if text is None:
            self.write(TOOL_USE, TEXT)
        else:
            entry = f"agent-{len(self.entries)}"
            self.write(TOOL_USE, agent_said(text, entry, datetime.now(UTC)))

    def carries(self, **changed: Any) -> MandateView:
        """He orders it, and the mandate is given."""
        entry = self.types(HE_SAID, recorded=False)
        number = self.say(entry, HE_SAID)
        self.works()
        return self.given(number, **changed)

    @property
    def hook_input(self) -> dict[str, Any]:
        return {
            "session_id": CONVERSATION,
            "cwd": str(self.elsewhere),
            "transcript_path": str(self.transcript),
            "stop_hook_active": self.sent_back,
        }

    def ends(self, message: str = DONE) -> Ended:
        """The turn ends; what the hook prints goes into the transcript."""
        document = {**self.hook_input, "last_assistant_message": message}
        ended = Ended(
            *run_stop(
                self._monkeypatch,
                self._capsys,
                document,
                self.reports,
                subprocess.run,
            )
        )
        if ended.out:
            self.write(hook_feedback(ended.reason))
            self.sent_back = True
        return ended

    # --- what came of it ----------------------------------------------------------

    @property
    def claimed(self) -> MandateStep:
        """The step claimed last."""
        return self.steps()[-1]

    def pasted(self, reason: str) -> list[str]:
        """The step's command run by a shell as the session is told it; what ``sq``
        was given."""
        line = told_to_run(reason)
        subprocess.run(line, shell=True, check=True)  # noqa: S602 - what is tested
        lines = (self._programs / ARGV_RECORD_FILE).read_text().splitlines()
        given = json.loads(lines[-1])
        assert line.endswith(f" && {shlex.join(['sq', *given])}")
        return given

    def runs(self, status: str = "running", *, kind: str | None = None) -> None:
        """The claimed step's run is there, and the only one."""
        step = self.claimed
        run = self.plan.run(step.run_id, status=status, slice=str(step.slice))
        self.plan.list_runs({**run, "checkpoint": kind and {"kind": kind}})


def hook_at_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Iterator[CarryingHook]:
    """The session on the store of ``AMOEBA_HOME``, at the time it is."""
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(example_config_text(), encoding="utf-8")
    monkeypatch.setenv(PROJECT_ENV, RECIPIENT)
    with open_local_store(store_path()) as store:
        with store.write() as transaction:
            seed_message_members(transaction)
        yield CarryingHook(store, tmp_path, monkeypatch, capsys)
