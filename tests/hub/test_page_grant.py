"""What the user's answer on Amoeba's page allows, across two machines (slice 324, D6).

The session that asks is on ``beta`` and runs its real hook, with a fixture ``claude``
as the judge and the check. The user answers on ``alpha``, on the page or elsewhere."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
import uuid
from collections.abc import Callable, Iterator, Mapping
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Final

import anyio
import pytest
from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub
from looking_claude import CHECK_PROMPT_FILE
from process_containment import contained_popen
from pydantic import BaseModel
from session_turns import KEPT_IN, Session
from transcript_entries import pm_prompt

from amoeba.client.call import call
from amoeba.client.client_file import load_client_file
from amoeba.operations.grants import MISSING_TEXTS, Missing
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.here_document import HereCaller
from amoeba.operations.steps.models_report import SessionReportRequest
from amoeba.operations.steps.models_session import SessionTickRequest
from amoeba.store.case_values import CaseReason, CaseState
from amoeba.store.vocabulary import SessionState
from amoeba.wire.protocol import SessionIdentity
from amoeba.wire.times import TICK_TIMES
from hub.view_joined_support import page_post, sign_in_with

SCRIPT: Final = Path(__file__).parents[1] / "stand_in_turn.py"
MEMBER: Final = "beta-project"
SESSION_ID: Final = "b2" * 16
CLIENT: Final = "claude-code"
#: The process both the session's server and its hooks were started by.
CLIENT_PROCESS: Final = 4_242
#: One turn's end, with every call of the fixture ``claude``.
TURN_SECONDS: Final = 60.0

RELEASE: Final = "Release 0.9.0."
DESTROY: Final = "Delete the store of version 1."


class Asking:
    """The session on ``beta`` that asks, and the user on ``alpha``."""

    def __init__(self, hub: FixtureHub) -> None:
        self._hub = hub
        self.alpha, self._beta = hub.clients[FIRST], hub.clients[SECOND]
        self._repo = self._beta.clone("shared", None, MEMBER)
        added = self._beta.run_in(self._repo, "add", "--program", "pair")
        assert added.code == 0, added.err
        kept = self._repo / KEPT_IN
        kept.mkdir()
        self._session = Session("asks", kept)
        begun = datetime.now(UTC) - timedelta(hours=1)
        self._session.add(pm_prompt("Design slice 9.", "p1", begun))
        self._hook_order = 0
        viewed = self.alpha.run("view", "--no-open")
        assert viewed.code == 0, viewed.err
        self._address, self._cookie = sign_in_with(hub, viewed.out)

    # --- the agent ------------------------------------------------------------

    def asks(self, recommends: str) -> int:
        """It hands the user a question, which the judge leaves to them; the case."""
        self._ends(
            *("--reply", "for_pm", "--needs", "decision"),
            *("--question", "Shall I go on?", "--recommend", recommends),
        )
        case = self._newest_case()
        assert case["state"] == CaseState.FOR_PM
        return int(case["case_id"])

    def is_told(
        self, decision: str, action: GuardedAction, source: str, *options: str
    ) -> bool:
        """It asks again and Amoeba decides ``decision``, which orders ``action`` with
        the words of ``source``: whether the agent is given the decision."""
        printed = self._ends(
            *("--reply", "settled", "--text", decision),
            *("--order", f"{action}:{source}:{decision}", *options),
        )
        told = '"block"' in printed
        assert self._newest_case()["state"] == (
            CaseState.SETTLED if told else CaseState.FOR_PM
        )
        return told

    def why_withheld(self) -> str:
        case = self._newest_case()
        assert case["reason"] == CaseReason.NO_GRANT
        return str(case["detail"])

    def check_was_shown(self) -> str:
        """The prompt of the last check."""
        path = self._session.kept / "bin" / CHECK_PROMPT_FILE
        return path.read_text(encoding="utf-8")

    def _ends(self, *options: str) -> str:
        """A turn of its own that it worked in, ended with a question."""
        child = contained_popen(
            [
                *(sys.executable, str(SCRIPT), "end", "asks", "Shall I go on?"),
                *("--worked", *options),
            ],
            cwd=self._repo,
            env=self._hub.env_for(self._beta.home),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        out, err = child.communicate(timeout=TURN_SECONDS)
        assert (child.returncode, "exit 0" in out) == (0, True), out + err
        return out

    def _newest_case(self) -> dict[str, Any]:
        (case,) = self._rows(
            "SELECT case_id, state, reason, detail FROM cases "
            "ORDER BY case_id DESC LIMIT 1"
        )
        return case

    def _rows(self, query: str) -> list[dict[str, Any]]:
        """From the serving hub's store file."""
        with closing(sqlite3.connect(self._hub.layout.store_path, timeout=10)) as raw:
            raw.row_factory = sqlite3.Row
            return [dict(row) for row in raw.execute(query)]

    def is_live(self) -> None:
        """Its server ticks, and its hook reports from the conversation."""
        here = HereCaller(project_id=MEMBER)
        self._hook_order += 1
        self._through_the_door(
            "session_tick",
            SessionTickRequest(
                here=here,
                session_id=SESSION_ID,
                client=CLIENT,
                directory=str(self._repo),
                client_version="1.2.3",
                last_seen=None,
                push_confirmed=False,
                client_process=CLIENT_PROCESS,
            ),
        )
        self._through_the_door(
            "session_report",
            SessionReportRequest(
                session_id=None,
                client_process=CLIENT_PROCESS,
                state=SessionState.WAITING,
                line="Shall I go on?",
                hook_order=self._hook_order,
                here=here,
                conversation=self._session.id,
            ),
        )

    def _through_the_door(self, step: str, request: BaseModel) -> None:
        cert = self._beta.home / "pinned-hub-cert.pem"
        call(
            load_client_file(self._beta.home / "client.yaml", cert),
            cert,
            step,
            request.model_dump(mode="json"),
            TICK_TIMES,
            identity=SessionIdentity(SESSION_ID, MEMBER, CLIENT, str(self._repo)),
        )

    # --- the user -------------------------------------------------------------

    def answered_on_page(self, case: int, text: str | None = None) -> int:
        """The case answered on the page, with its recommendation when there is no
        ``text``; the number of the user's words."""
        given = {"recommended": True} if text is None else {"text": text}
        # The page also gets what waits for the answer, beside its result.
        result = self._posts("answer", {"case": case, **given})["result"]
        assert result["outcome"] == "recorded", result
        return int(result["case"]["said"])

    def writes_on_page(self, text: str) -> None:
        document = {"session": SESSION_ID, "text": text, "key": str(uuid.uuid4())}
        result = self._posts("write_to_session", document)
        assert result["outcome"] == "sent", result

    def _posts(self, name: str, document: Mapping[str, object]) -> dict[str, Any]:
        status, _, reply = page_post(
            self._hub,
            self._address,
            f"/view/call/{name}",
            {"document": dict(document)},
            self._cookie,
        )
        assert status == 200, reply
        return dict(reply["result"])

    def has_words_on_record(self) -> bool:
        return bool(self._rows("SELECT id FROM said_records"))


@pytest.fixture
def asking(tmp_path: Path) -> Iterator[Asking]:
    with two_machine_hub(tmp_path) as hub:
        yield Asking(hub)


def test_an_answer_on_the_page_allows_one_release_and_not_a_second(
    asking: Asking,
) -> None:
    source = f"said {asking.answered_on_page(asking.asks(RELEASE))}"

    assert asking.is_told(RELEASE, GuardedAction.RELEASE, source)
    assert not asking.is_told(RELEASE, GuardedAction.RELEASE, source)

    assert f"{source} already carried a release, in case 2" in asking.why_withheld()


def test_an_answer_about_destroying_data_holds_for_the_next_case(
    asking: Asking,
) -> None:
    source = f"said {asking.answered_on_page(asking.asks(DESTROY))}"

    assert asking.is_told(DESTROY, GuardedAction.DESTROY, source)


def test_an_answer_about_destroying_data_holds_for_the_next_case_only(
    asking: Asking,
) -> None:
    source = f"said {asking.answered_on_page(asking.asks(DESTROY))}"
    asking.asks("Use layout A.")

    assert not asking.is_told(DESTROY, GuardedAction.DESTROY, source)

    assert MISSING_TEXTS[Missing.NOT_ENOUGH] in asking.why_withheld()


def test_a_dont_on_the_sessions_page_withholds_what_an_answer_allowed(
    asking: Asking,
) -> None:
    asking.is_live()
    source = f"said {asking.answered_on_page(asking.asks(RELEASE))}"
    asking.is_live()
    dont = "No, don't release it. Wait."
    asking.writes_on_page(dont)

    # The first is the message of the user's that is in the session itself.
    stopped = ("--stopped", "message 2")
    assert not asking.is_told(RELEASE, GuardedAction.RELEASE, source, *stopped)

    assert MISSING_TEXTS[Missing.STOPPED] in asking.why_withheld()
    _, _, after = asking.check_was_shown().partition("message 2")
    assert dont in after.partition("said ")[0]


def _from_a_terminal(asking: Asking, case: int) -> dict[str, Any]:
    done = asking.alpha.run("answer", f"case:{case}", "--text", RELEASE, "-j")
    assert done.code == 0, done.err
    return json.loads(done.out)


def _over_mcp(asking: Asking, case: int) -> dict[str, Any]:
    repo = asking.alpha.clone("other", None, "alpha-project")

    async def scenario() -> dict[str, Any]:
        async with asking.alpha.mcp(repo) as run:
            words = {"case": case, "text": RELEASE}
            result = await run.session.call_tool("answer", words)
            assert result.structured_content is not None, result
            return result.structured_content

    # The browser tests, when they run with these, hold an event loop on this thread.
    with ThreadPoolExecutor(max_workers=1) as thread:
        return thread.submit(anyio.run, scenario).result()


@pytest.mark.parametrize("answers", [_from_a_terminal, _over_mcp])
def test_the_same_words_from_elsewhere_allow_none(
    asking: Asking, answers: Callable[[Asking, int], dict[str, Any]]
) -> None:
    result = answers(asking, asking.asks(RELEASE))

    assert result["outcome"] == "recorded", result
    assert result["case"]["said"] is None
    assert not asking.has_words_on_record()
    # A check that names a record all the same has named no source.
    assert not asking.is_told(RELEASE, GuardedAction.RELEASE, "said 1")
    assert MISSING_TEXTS[Missing.NO_SOURCE] in asking.why_withheld()
