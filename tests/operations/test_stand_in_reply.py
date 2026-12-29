"""The judge's reply as Claude Code prints it: a real one, and what is no reply."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from amoeba.look_ups.models import (
    KEPT_ANSWER_MAX_CHARS,
    LOOK_UPS_MAX,
    NO_MORE,
    LookUp,
    LookUpName,
    tool_name,
)
from amoeba.operations.stand_in import Judgement, Verdict, VerdictError
from amoeba.operations.stand_in_reply import (
    CallResult,
    ModelReply,
    at_cost_limit,
    cost_in,
    failure_words,
    look_ups_in,
    read_reply,
    read_result,
    tools_in,
)

RECORDED = Path(__file__).parents[1] / "fixtures" / "claude"
PRINTED = (RECORDED / "print_result.json").read_text(encoding="utf-8")
#: Two look-ups asked together, and a reply.
LOOKED_UP = (RECORDED / "look_ups.jsonl").read_text(encoding="utf-8")
#: Killed with one look-up answered and one under way.
KILLED = (RECORDED / "killed.jsonl").read_text(encoding="utf-8")
#: Stopped at its cost limit before either look-up was answered.
AT_COST_LIMIT = (RECORDED / "cost_limit.jsonl").read_text(encoding="utf-8")
#: The look-ups' server could not start.
NO_SERVER = (RECORDED / "no_server.jsonl").read_text(encoding="utf-8")


def _printed(*without: str, **changed: object) -> str:
    """The real object with fields changed or left out."""
    document: dict[str, Any] = json.loads(PRINTED)
    kept = {key: value for key, value in document.items() if key not in without}
    return json.dumps({**kept, **changed})


def test_a_real_reply_gives_the_verdict_the_cost_and_the_time() -> None:
    document = json.loads(PRINTED)

    assert read_reply(PRINTED) == ModelReply(
        Judgement(Verdict.SETTLED, "Run the review.", standing=4),
        cost_usd=document["total_cost_usd"],
        seconds=document["duration_ms"] / 1000,
    )


def test_a_reply_with_no_cost_or_time_is_read_without_them() -> None:
    reply = read_reply(_printed("total_cost_usd", "duration_ms"))

    assert reply.judgement.verdict is Verdict.SETTLED
    assert (reply.cost_usd, reply.seconds) == (None, None)


@pytest.mark.parametrize(
    ("output", "why"),
    [
        (_printed(is_error=True, result="You've hit your limit"), "hit your limit"),
        (_printed("result"), "no result object"),
        ('{"verdict": "settled", "text": "Run it."}', "no result object"),
        ("Execution error", "no result object"),
        ("[]", "no result object"),
        ("", "no result object"),
        (_printed(result="I would run it."), "no JSON object in the reply"),
    ],
)
def test_what_is_no_reply_is_a_failed_call(output: str, why: str) -> None:
    with pytest.raises(VerdictError, match=why):
        read_reply(output)


def test_any_text_is_a_result_though_it_is_no_verdict() -> None:
    printed = _printed(result="I would run it.", total_cost_usd=0.5, duration_ms=2500)

    assert read_result(printed) == CallResult("I would run it.", 0.5, 2.5)


def test_the_cost_is_read_when_there_is_one() -> None:
    assert cost_in(_printed("result", total_cost_usd=0.5)) == 0.5
    assert cost_in(_printed("total_cost_usd")) is None
    assert cost_in("Execution error") is None


def test_a_failed_calls_words_come_from_the_object_or_else_from_stderr() -> None:
    printed = _printed(is_error=True, result="You've hit your limit")

    assert failure_words(printed, "a warning") == "You've hit your limit"
    assert failure_words("", "no such model\n") == "no such model"


# --- the lines of a call with look-ups --------------------------------------------


def test_the_result_is_the_last_of_several_lines() -> None:
    last = json.loads(LOOKED_UP.splitlines()[-1])

    assert read_result(LOOKED_UP) == CallResult(
        last["result"], last["total_cost_usd"], last["duration_ms"] / 1000
    )
    assert not at_cost_limit(LOOKED_UP)


def test_what_follows_the_result_is_passed_over() -> None:
    """As printed with ``CLAUDE_CODE_EMIT_SESSION_STATE_EVENTS``, which is set in a
    session that an SDK program started, and so in its hooks (2.1.357, 2026-12-28)."""
    after = (
        '{"type":"system","subtype":"session_state_changed","state":"idle",'
        '"uuid":"a2ed1461-aa17-4370-ac79-4a70acdfd262","session_id":'
        '"7de34fa5-7efb-43fc-96b3-cd7fe3d4f2c0",'
        '"written_at":"2026-12-29T03:08:50.501Z"}'
    )

    assert read_result(f"{LOOKED_UP.rstrip()}\n{after}\n") == read_result(LOOKED_UP)


def test_a_call_at_its_cost_limit_names_its_cost_and_the_limit() -> None:
    assert at_cost_limit(AT_COST_LIMIT)
    assert cost_in(AT_COST_LIMIT) == 0.0056384
    assert failure_words(AT_COST_LIMIT, "") == "Reached maximum budget ($0.0001)"
    with pytest.raises(VerdictError, match="Reached maximum budget"):
        read_result(AT_COST_LIMIT)


def test_a_call_of_several_lines_that_failed_says_why() -> None:
    before, _, _ = LOOKED_UP.strip().rpartition("\n")
    failed = f"{before}\n{_printed(is_error=True, result='You hit your limit')}\n"

    assert failure_words(failed, "a warning") == "You hit your limit"
    assert cost_in(failed) == json.loads(PRINTED)["total_cost_usd"]
    assert not at_cost_limit(failed)


def test_a_killed_call_has_no_result() -> None:
    assert cost_in(KILLED) is None
    assert failure_words(KILLED, "killed") == "killed"
    assert not at_cost_limit(KILLED)
    with pytest.raises(VerdictError, match="no result object"):
        read_result(KILLED)


def test_the_tools_are_those_of_the_first_line() -> None:
    assert tools_in(LOOKED_UP) == {tool_name(name) for name in LookUpName}
    assert tools_in(NO_SERVER) == frozenset()
    assert tools_in(PRINTED) is None
    assert tools_in("") is None


# --- the look-ups -----------------------------------------------------------------

TAGS = LookUp(
    number=1,
    name=LookUpName.GIT_TAGS,
    arguments={"version": "0.9.1"},
    known=True,
    fact="the repo has no tag",
    answer="The repo has no tag.",
    cut=False,
    seconds=0.02,
)


def unfinished(number: int, name: LookUpName, answer: str = "", **given: Any) -> LookUp:
    return LookUp(
        number=number,
        name=name,
        arguments=given,
        known=False,
        fact="",
        answer=answer,
        cut=False,
        seconds=None,
    )


def test_each_look_up_is_read_with_its_answer() -> None:
    read_file = LookUp(
        number=2,
        name=LookUpName.READ_FILE,
        arguments={"path": "pyproject.toml"},
        known=True,
        fact="pyproject.toml has 3 lines",
        answer="pyproject.toml has 3 lines.\n"
        '1\t[project]\n2\tname = "demo"\n3\tversion = "0.9.1"',
        cut=False,
        seconds=0.02,
    )

    assert look_ups_in(LOOKED_UP) == (TAGS, read_file)
    assert look_ups_in(NO_SERVER) == ()
    assert look_ups_in(PRINTED) == ()


@pytest.mark.parametrize(
    "after", ["", '{"type":"user","message":{"role":"user","content":[{"tool_use_id"']
)
def test_a_look_up_under_way_at_the_kill_is_unknown(after: str) -> None:
    assert look_ups_in(KILLED + after) == (
        TAGS.model_copy(update={"seconds": 0.03}),
        unfinished(2, LookUpName.PUBLISHED, version="0.9.1"),
    )


def test_those_the_cost_limit_stopped_are_unknown() -> None:
    assert look_ups_in(AT_COST_LIMIT) == (
        unfinished(1, LookUpName.GIT_TAGS, version="0.9.1"),
        unfinished(2, LookUpName.READ_FILE, path="pyproject.toml"),
    )


def asked(key: int, name: str = "git_branches", **given: Any) -> str:
    """The line of a tool call."""
    call = {"type": "tool_use", "id": f"t{key}", "name": tool_name(name)}
    return json.dumps(
        {"type": "assistant", "message": {"content": [{**call, "input": given}]}}
    )


def answered(key: int, content: object) -> str:
    """The line of its result."""
    result = {"type": "tool_result", "tool_use_id": f"t{key}", "content": content}
    return json.dumps({"type": "user", "message": {"content": [result]}})


def answer_of(number: int, text: str = "yes") -> str:
    header = {"look_up": number, "known": True, "cut": False, "seconds": 1, "fact": "f"}
    return f"{json.dumps(header)}\n{text}"


def test_a_result_is_a_text_or_a_list_of_parts() -> None:
    parts = [{"type": "text", "text": answer_of(2)}, {"type": "image", "data": "x"}]
    output = "\n".join(
        [asked(1), asked(2), answered(2, parts), answered(1, answer_of(1))]
    )

    assert [(one.number, one.answer) for one in look_ups_in(output)] == [
        (1, "yes"),
        (2, "yes"),
    ]


def test_the_one_that_hung_has_the_number_that_no_answer_has() -> None:
    output = "\n".join([asked(1), asked(2, "issue"), answered(2, answer_of(2))])

    assert [(one.number, one.name, one.known) for one in look_ups_in(output)] == [
        (1, LookUpName.GIT_BRANCHES, False),
        (2, LookUpName.ISSUE, True),
    ]


def test_past_the_last_look_up_the_refused_ones_are_left_out() -> None:
    lines: list[str] = []
    for key in range(1, LOOK_UPS_MAX + 4):
        refused = key > LOOK_UPS_MAX
        lines += [asked(key), answered(key, NO_MORE if refused else answer_of(key))]

    assert [one.number for one in look_ups_in("\n".join(lines))] == list(
        range(1, LOOK_UPS_MAX + 1)
    )


def test_calls_past_the_last_number_are_left_out_though_none_was_answered() -> None:
    output = "\n".join(asked(key) for key in range(1, LOOK_UPS_MAX + 4))

    assert len(look_ups_in(output)) == LOOK_UPS_MAX


def test_what_claude_code_says_for_the_server_is_no_answer() -> None:
    output = "\n".join([asked(1), answered(1, "MCP error -32000: Connection closed")])

    assert look_ups_in(output) == (
        unfinished(1, LookUpName.GIT_BRANCHES, "MCP error -32000: Connection closed"),
    )


def test_a_tool_that_is_no_look_up_is_none() -> None:
    output = "\n".join([asked(1, "bash"), answered(1, "done")])

    assert look_ups_in(output) == ()


def test_what_a_case_keeps_is_bounded() -> None:
    output = "\n".join(
        [
            asked(1, "search_files", text="x" * 50_000, directory=["a"] * 50_000),
            answered(1, answer_of(1, "y" * 8_000)),
        ]
    )

    (kept,) = look_ups_in(output)

    assert kept.answer == "y" * KEPT_ANSWER_MAX_CHARS
    assert kept.cut
    assert kept.arguments == {"text": "x" * 1_000, "directory": "…"}
