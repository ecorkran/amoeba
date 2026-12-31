"""An installed ``amoeba`` for tests of the replay, and the documents it prints.

``install_amoeba`` writes ``<bin>/amoeba``, which answers by its arguments and writes
each call down. The documents have the keys of the real ones: ``list`` as installed
0.9.0 printed it on 2026-12-28, whose shape is this checkout's too, and cases as this
checkout's models print them, since no installed release had any then.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

from amoeba.operations.activity_models import (
    ActivityEvent,
    ActivityKind,
    ActivityLineView,
    ActivityOutcome,
    ActivityRecord,
    ActivityResult,
)
from amoeba.operations.case_models import CaseView
from amoeba.store.case_values import CaseEntryPoint, CaseNeeds, CaseReason, CaseState

_WHEN: Final = datetime(2026, 12, 1, 8, tzinfo=UTC)

_PROGRAM: Final = """#!{python}
import json, sys, time
asked = " ".join(sys.argv[1:])
with open({calls!r}, "a") as file:
    file.write(asked + "\\n")
with open({answers!r}) as file:
    answer = json.load(file).get(asked)
if answer is None:
    sys.exit("no answer of the test's for: " + asked)
time.sleep(answer["sleep"])
sys.stdout.write(answer["output"])
sys.stderr.write(answer["stderr"])
sys.exit(answer["exit_code"])
"""

LIST_STANDING: Final = "list standing --all -j"
LIST_MEMBERS: Final = "list members -j"
LIST_CASES: Final = "activity --kind case -j"


def older_cases(position: str) -> str:
    return f"{LIST_CASES} --before {position}"


def show_case(number: int) -> str:
    return f"activity case:{number} -j"


@dataclass(frozen=True)
class Answer:
    output: str = ""
    exit_code: int = 0
    stderr: str = ""
    sleep: float = 0


@dataclass(frozen=True)
class AmoebaStub:
    bin: Path

    @property
    def _calls(self) -> Path:
        return self.bin / "amoeba-calls.log"

    @property
    def calls(self) -> list[str]:
        return self._calls.read_text().splitlines() if self._calls.exists() else []

    def write(self) -> None:
        program = self.bin / "amoeba"
        program.write_text(
            _PROGRAM.format(
                python=sys.executable,
                calls=str(self._calls),
                answers=str(self.bin / "amoeba-answers.json"),
            )
        )
        program.chmod(0o755)

    def answer(self, answers: Mapping[str, Answer]) -> None:
        text = json.dumps({asked: asdict(answer) for asked, answer in answers.items()})
        (self.bin / "amoeba-answers.json").write_text(text)


def install_amoeba(
    directory: Path, answers: Mapping[str, Answer] | None = None
) -> AmoebaStub:
    """The program in ``directory``, which is to be ``UV_TOOL_BIN_DIR``."""
    directory.mkdir(parents=True, exist_ok=True)
    stub = AmoebaStub(directory)
    stub.write()
    stub.answer({**nothing_known(), **(answers or {})})
    return stub


def nothing_known() -> dict[str, Answer]:
    """The answers of a 0.9.0 with no standing answer and no member."""
    return {
        LIST_STANDING: standing_list(),
        LIST_MEMBERS: member_list(),
        LIST_CASES: no_such_kind(),
    }


def _document(value: object, exit_code: int = 0) -> Answer:
    return Answer(json.dumps(value, indent=2), exit_code)


def no_such_kind() -> Answer:
    """0.9.0's refusal of the kind ``case``."""
    return _document(
        {
            "outcome": "rejected",
            "rejection": "malformed",
            "problems": [
                "kind: Input should be 'request', 'note', 'question', 'amoeba_answer', "
                "'pm_answer', 'standing', 'release', 'wake', 'report', 'said' or "
                "'message'"
            ],
            "notice": None,
            "lines": [],
            "next": None,
            "marker": None,
            "unread_count": None,
            "read_through": None,
            "record": None,
        },
        exit_code=1,
    )


def standing_list(*rows: dict[str, Any]) -> Answer:
    return _document({"standing": list(rows)})


def standing_row(number: int, text: str, **changed: object) -> dict[str, Any]:
    return {
        "standing_id": number,
        "reach": "all",
        "program": None,
        "member": None,
        "member_name": None,
        "given_at": "2026-12-01T08:00:00.767253Z",
        "text": text,
        "withdrawn_at": None,
        "withdraw_reason": None,
        **changed,
    }


def member_list(*rows: dict[str, Any]) -> Answer:
    return _document({"members": list(rows)})


def member_row(
    project_id: str, *checkouts: tuple[str, Path], programs: Sequence[str] = ()
) -> dict[str, Any]:
    """A member; each checkout is its machine and path."""
    return {
        "project_id": project_id,
        "name": f"name of {project_id}",
        "path": None,
        "in_context_forge": False,
        "programs": list(programs),
        "rules_from": "config_default",
        "rules_paths": ["CLAUDE.md"],
        "authorize_allow": [],
        "authorize_deny": [],
        "wake_command": None,
        "depends_on": [],
        "origin": None,
        "checkouts": [
            {
                "machine": machine,
                "path": str(path),
                "cf_project_id": project_id,
                "wake_command": None,
            }
            for machine, path in checkouts
        ],
    }


def case_view(number: int, **changed: Any) -> CaseView:
    """A case the judge left to the user."""
    fields: dict[str, Any] = {
        "case": number,
        "entry_point": CaseEntryPoint.TURN_END,
        "member": None,
        "programs": (),
        "machine": "local",
        "directory": "/repo",
        "conversation": "s1",
        "opened_at": _WHEN,
        "asked": "Build the parser.",
        "message": "Shall I push?",
        "message_cut": False,
        "state": CaseState.FOR_PM,
        "reason": CaseReason.LEFT_TO_PM,
        "not_judged": False,
        "detail": None,
        "decision": "No rule covers it.",
        "needs": CaseNeeds.DECISION,
        "question": "Shall it be pushed?",
        "recommendation": None,
        "decision_no": 1,
        "decided_at": _WHEN,
        "based_on": (),
        "look_ups": (),
        "orders": (),
        "model": "sonnet",
        "check_model": "sonnet",
        "cost_usd": 0.03,
        "seconds": 9.5,
        "closed": None,
    }
    return CaseView(**{**fields, **changed})


def _case_line(view: CaseView) -> ActivityLineView:
    return ActivityLineView(
        event=ActivityEvent.CASE_OPENED,
        kind=ActivityKind.CASE,
        id=str(view.case),
        at=view.opened_at,
        member=view.member,
        to=None,
        to_program=None,
        programs=view.programs,
        machine=view.machine,
        session=view.conversation,
        text=view.message,
        about=None,
        text_cut=False,
        state=view.state,
        detail=None,
    )


def case_answers(*views: CaseView, page: int = 50) -> dict[str, Answer]:
    """The answers of an amoeba that has these cases, ``page`` lines at a time, in the
    order given."""
    answers: dict[str, Answer] = {}
    asked = LIST_CASES
    for start in range(0, max(len(views), 1), page):
        end = start + page
        position = f"position-{end}" if end < len(views) else None
        listed = ActivityResult(
            outcome=ActivityOutcome.LISTED,
            lines=tuple(map(_case_line, views[start:end])),
            next=position,
        )
        answers[asked] = Answer(listed.model_dump_json(indent=2))
        asked = older_cases(position or "")
    for view in views:
        shown = ActivityResult(
            outcome=ActivityOutcome.SHOWN,
            record=ActivityRecord(
                kind=ActivityKind.CASE,
                id=str(view.case),
                member=view.member,
                machine=view.machine,
                session=view.conversation,
                case=view,
            ),
        )
        answers[show_case(view.case)] = Answer(shown.model_dump_json(indent=2))
    return answers
