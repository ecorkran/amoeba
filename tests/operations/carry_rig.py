"""``carry_on`` on a machine with a store of its own, a checkout with a plan and a
``claude`` that reads as a script says, for tests (slice 325)."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable, Iterator, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

import pytest
from cf_stub import PROJECT_ENV
from looking_claude import GIVE_PROMPT_FILE, Script, write_looking_claude
from store_open import open_local_store
from user_configs import example_config_text

from amoeba.config.home import config_path, store_path
from amoeba.operations.carry_on import CarryEdges, carry_on
from amoeba.operations.mandate_models import CarryOnRejection, CarryOnResult
from amoeba.operations.steps.dispatch import StepEdges
from amoeba.operations.store_steps import LocalSteps, Steps
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from operations.mandate_rig import MandateRig
from operations.message_support import RECIPIENT, seed_message_members
from operations.plan_rig import INITIATIVE, PlanRig

#: What the model reads when he orders it and nothing more.
ORDERS_IT: Final[Mapping[str, object]] = {
    "orders_it": True,
    "order": None,
    "extent": None,
    "stops": [],
}
#: The same with the order named, in all of the words.
SLICES: Final[Mapping[str, object]] = {
    **ORDERS_IT,
    "order": {"is": "slices", "words": None},
}


def order_read(order: str, words: str) -> dict[str, object]:
    return {**ORDERS_IT, "order": {"is": order, "words": words}}


def extent_read(words: str, **named: object) -> dict[str, object]:
    whole = {"through": None, "first_slice": None, "last_slice": None, "words": words}
    return {**SLICES, "extent": {**whole, **named}}


def stop_read(
    words: str, slice_number: int | None, phase: str | None = None
) -> dict[str, object]:
    return {
        **SLICES,
        "stops": [{"words": words, "slice": slice_number, "phase": phase}],
    }


class CarryRig(MandateRig):
    """The rig of the mandates with the slices 100 to 102, of which nothing is
    written, and a model that finds the order in his words."""

    def __init__(
        self, store: Store, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        super().__init__(store)
        self.beat()
        self.plan = PlanRig(tmp_path, monkeypatch)
        for number in (100, 101, 102):
            self.plan.slice(number)
        self._programs = tmp_path / "bin"
        self._asked = tmp_path / "asked.txt"
        self.reads(SLICES)

    def reads(self, orders: Mapping[str, object] | None) -> None:
        """What the model reads in his words from now on; null when it fails."""
        write_looking_claude(self._programs, self._asked, Script(orders=orders))

    @property
    def times_asked(self) -> int:
        return len(self._asked.read_text().splitlines()) if self._asked.exists() else 0

    @property
    def prompt(self) -> str:
        """What the model was asked last."""
        return (self._programs / GIVE_PROMPT_FILE).read_text(encoding="utf-8")

    def local_steps(self) -> Steps:
        edges = StepEdges(lambda: self.now, lambda: self.config)
        return LocalSteps(self.store, edges)

    def carry_on(
        self,
        *said: int,
        steps: Steps | None = None,
        run: Callable[..., subprocess.CompletedProcess[str]] | None = None,
        project: str | None = RECIPIENT,
        clock: Callable[[], float] = lambda: 0.0,
        **changed: Any,
    ) -> CarryOnResult:
        """The operation from the checkout; each slice end to end unless ``changed``."""
        document = {
            "initiative": INITIATIVE,
            "said": list(said),
            "order": "slices",
            **changed,
        }
        edges = CarryEdges(
            cf_run=run or cf_in(project), git_run=subprocess.run, clock=clock
        )
        return carry_on(
            steps or self.local_steps(), document, self.plan.repo, edges, Door.MCP
        )

    def rejects(self, *said: int, **changed: Any) -> CarryOnResult:
        """The rejection, with nothing written."""
        before = self.count_mandates()
        result = self.carry_on(*said, **changed)
        assert result.rejection is not None, result
        assert (result.mandate, result.next) == (None, None)
        assert result.problems
        assert self.count_mandates() == before
        return result

    def rejection(self, *said: int, **changed: Any) -> CarryOnRejection | None:
        return self.rejects(*said, **changed).rejection


def rig_at_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[CarryRig]:
    """The rig on the store of ``AMOEBA_HOME``, at the time it is, with the checkout as
    the working directory: for calls through a door."""
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(example_config_text(), encoding="utf-8")
    monkeypatch.setenv(PROJECT_ENV, RECIPIENT)
    with open_local_store(store_path()) as store:
        with store.write() as transaction:
            seed_message_members(transaction)
        rig = CarryRig(store, tmp_path, monkeypatch)
        rig.now = datetime.now(UTC)
        rig.beat()
        monkeypatch.chdir(rig.plan.repo)
        yield rig


def cf_in(
    project: str | None,
    run: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> Callable[..., subprocess.CompletedProcess[str]]:
    """The stub ``cf``, which knows no projects, in one with this id, or in none."""
    if project is None:
        document = {"error": True, "code": "PROJECT_NOT_FOUND", "message": "No project"}
    else:
        document = {"id": project, "name": "demo", "projectPath": "/demo"}

    def answer(argv: Sequence[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        if argv[1:2] == ["get"]:
            return subprocess.CompletedProcess(argv, 0, json.dumps(document), "")
        return run(argv, **kwargs)

    return answer
