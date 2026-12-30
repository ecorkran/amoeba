"""What the ``stand-in`` hook's tests share: a session's hook input on a machine with a
config and a store, a model that answers as told, a run whose report child is never
started, and the cases the hook left."""

from __future__ import annotations

import io
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
import yaml
from cf_fixtures import OUTSIDE_ANY_PROJECT, fake_cf_run
from operations.check_support import check_reply
from ps_fakes import fake_ps
from transcript_entries import TEXT, pm_prompt, stand_in_feedback, transcript_lines
from user_configs import example_config_text

from amoeba.cli import stand_in_command
from amoeba.cli.stand_in_command import run_stand_in
from amoeba.config.home import config_path, state_layout
from amoeba.look_ups.models import LookUp, LookUpSources
from amoeba.operations.local_store import open_state_store
from amoeba.operations.stand_in import Judgement, Verdict, reason_for
from amoeba.operations.stand_in_quotes import OWN_JUDGMENT_QUOTE
from amoeba.operations.stand_in_reply import CallResult, ModelReply
from amoeba.store.case_values import BasisKind
from amoeba.store.cases import Case, case_from_row
from amoeba.store.sql_cases import CASE_COLUMNS
from amoeba.store.standing import give_standing
from amoeba.store.vocabulary import StandingReach
from amoeba.upstream.context_forge.cli_call import CfRun
from cli.report_turn_support import SpawnedReports

SESSION = "3f2a9c1e-0000-4000-8000-000000000001"
ASKED = pm_prompt("Implement the slice.", "p1")
SETTLES = Judgement(Verdict.SETTLED, "Run it.")
HANDOFF = "Want me to run the task review too?"
#: ``cf`` in a directory that is no project's.
NO_PROJECT = fake_cf_run(OUTSIDE_ANY_PROJECT)
COST_USD = 0.02
SECONDS = 7.5
#: The same of each check, and of a whole decision that took one.
CHECK_COST_USD = 0.01
CHECK_SECONDS = 2.5
DECISION_COST_USD = COST_USD + CHECK_COST_USD
DECISION_SECONDS = SECONDS + CHECK_SECONDS


def configure(**changed: object) -> None:
    """Write the config contract's example as this machine's config, with changes."""
    document = {**yaml.safe_load(example_config_text()), **changed}
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(yaml.safe_dump(document), encoding="utf-8")


def session_input(tmp_path: Path, *entries: dict[str, Any]) -> dict[str, Any]:
    """The hook's input for a session whose transcript holds ``entries``, on a machine
    that has a config."""
    if not config_path().exists():
        configure()
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("\n".join(transcript_lines(*entries)), encoding="utf-8")
    return {
        "session_id": SESSION,
        "cwd": str(tmp_path),
        "transcript_path": str(transcript),
    }


def asked(tmp_path: Path) -> dict[str, Any]:
    """The hook's input for a session where the PM asked for work."""
    return session_input(tmp_path, ASKED, TEXT)


def run_stop(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    hook_input: dict[str, Any] | str,
    spawner: SpawnedReports | None = None,
    cf_run: CfRun = NO_PROJECT,
) -> tuple[int, str, str]:
    text = hook_input if isinstance(hook_input, str) else json.dumps(hook_input)
    monkeypatch.setattr("sys.stdin", io.StringIO(text))
    code = run_stand_in(
        spawner=spawner or SpawnedReports(), ps_runner=fake_ps(), cf_run=cf_run
    )
    captured = capsys.readouterr()
    return code, captured.out, captured.err


@dataclass
class FakeModel:
    """What the model was asked: each prompt, model name, sources and limits."""

    prompts: list[str] = field(default_factory=lambda: list[str]())
    models: list[str] = field(default_factory=lambda: list[str]())
    limits: list[float] = field(default_factory=lambda: list[float]())
    sources: list[LookUpSources] = field(default_factory=lambda: list[LookUpSources]())
    costs: list[float] = field(default_factory=lambda: list[float]())


@dataclass
class FakeCheck:
    """What the calls with no tools were asked: each prompt, model name and limits."""

    prompts: list[str] = field(default_factory=lambda: list[str]())
    models: list[str] = field(default_factory=lambda: list[str]())
    limits: list[float] = field(default_factory=lambda: list[float]())
    costs: list[float] = field(default_factory=lambda: list[float]())


def stub_check(monkeypatch: pytest.MonkeyPatch, *replies: str | Exception) -> FakeCheck:
    """A check that gives each of ``replies`` in turn and the last one from then on, or
    fails as told; with none it finds nothing guarded in any decision."""
    asked_of = FakeCheck()
    left = list(replies or [check_reply()])

    def fake(
        prompt: str, model: str, seconds: float, *, max_cost_usd: float
    ) -> CallResult:
        asked_of.prompts.append(prompt)
        asked_of.models.append(model)
        asked_of.limits.append(seconds)
        asked_of.costs.append(max_cost_usd)
        reply = left.pop(0) if len(left) > 1 else left[0]
        if isinstance(reply, Exception):
            raise reply
        return CallResult(reply, CHECK_COST_USD, CHECK_SECONDS)

    monkeypatch.setattr(stand_in_command, "ask_plain", fake)
    return asked_of


def stub_model(
    monkeypatch: pytest.MonkeyPatch,
    judgement: Judgement | Exception,
    *look_ups: LookUp,
) -> FakeModel:
    """A model that gives ``judgement`` after ``look_ups``, or fails as told, and a
    check that finds nothing guarded in it; ``stub_check`` after this gives another."""
    stub_check(monkeypatch)
    asked_of = FakeModel()

    def fake(
        prompt: str,
        model: str,
        seconds: float,
        *,
        sources: LookUpSources,
        max_cost_usd: float,
    ) -> ModelReply:
        asked_of.prompts.append(prompt)
        asked_of.models.append(model)
        asked_of.limits.append(seconds)
        asked_of.sources.append(sources)
        asked_of.costs.append(max_cost_usd)
        if isinstance(judgement, Exception):
            raise judgement
        return ModelReply(judgement, COST_USD, SECONDS, look_ups)

    monkeypatch.setattr(stand_in_command, "ask_model", fake)
    return asked_of


def cases() -> list[Case]:
    """Every case in this machine's own store, as a read now gives it, oldest first."""
    with open_state_store(state_layout()) as store, store.read() as transaction:
        rows = transaction.execute(
            f"SELECT {CASE_COLUMNS} FROM cases ORDER BY case_id"  # noqa: S608
        ).fetchall()
        return [case_from_row(row, datetime.now(UTC)) for row in rows]


def basis_kinds() -> list[BasisKind]:
    """What the first case rests on, by kind."""
    return [basis.kind for basis in cases()[0].based_on]


def give_standing_answer(
    text: str, reach: StandingReach = StandingReach.ALL, program: str | None = None
) -> int:
    """A standing answer in this machine's own store; its number."""
    with open_state_store(state_layout()) as store, store.write() as transaction:
        number, _new = give_standing(
            transaction, text, reach, program, None, datetime.now(UTC)
        )
    return number


type Stop = Callable[..., tuple[int, str, str]]


def sent_back(tmp_path: Path, *since: dict[str, Any], case: int) -> dict[str, Any]:
    """A turn that case ``case`` sent back, and what the agent did ``since``."""
    entries = (ASKED, TEXT, stand_in_feedback("Run it.", case), *since)
    return {**session_input(tmp_path, *entries), "stop_hook_active": True}


def own_reason(text: str, case: int) -> str:
    """The reason for a decision that rests on nothing but Amoeba's own judgment."""
    return reason_for(f"{text}{OWN_JUDGMENT_QUOTE}", case)


def reason_in(out: str) -> str:
    """The reason of the ``block`` the hook printed."""
    return json.loads(out)["reason"]
