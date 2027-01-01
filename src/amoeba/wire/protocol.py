"""The call and reply shapes of the door (slice 260, D6, D9, D10, D11).

Everything the client and the hub must agree on beyond the times: the served
operation names, the refusal codes and their HTTP statuses, the headers, the reply
bodies, and the advice a client gives when a writing call's outcome is unknown.
The served names are plain strings; a test asserts each is an ``OperationName``
value, because this package imports nothing from the rest of ``amoeba``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError

#: The operations the door serves, in one place. Later slices add names here.
SERVED_OPERATIONS: Final[tuple[str, ...]] = (
    "decisions",
    "mark_read",
    "dismiss",
    "retract",
    "standing",
    "withdraw",
    "add",
    "rm",
    "list",
    "status",
    "inbox",
    "reply",
    "cancel",
    "changes",
    "report_release",
    "send",
    "answer",
    "said",
    "session",
    "needs_you",
    "activity",
    "carry_stop",
)
#: Served operations that write, so their results are kept for a repeated call (D9).
#: ``inbox``, ``changes``, ``list``, ``session``, ``needs_you`` and ``activity`` read.
#: ``status`` writes only the message expiry and the run report, and ``said`` only
#: deletes expired records; those are safe to write twice, so neither keeps a result
#: (261 D12, 271 D4).
WRITING_CALLS: Final[frozenset[str]] = frozenset(
    {
        "mark_read",
        "dismiss",
        "retract",
        "standing",
        "withdraw",
        "add",
        "rm",
        "reply",
        "cancel",
        "report_release",
        "send",
        "answer",
        "carry_stop",
    }
)
#: The steps (262 D3, D4): the hub side of each store transaction a client-run
#: command makes. Not operations a person calls, so apart from the served list. A test
#: asserts they equal the names in ``operations.steps.models.STEP_MODELS``.
STEP_CALLS: Final[tuple[str, ...]] = (
    "pause_begin",
    "pause_sources",
    "question_insert",
    "question_hold",
    "question_claim_held",
    "question_replace_claim",
    "question_wait",
    "question_settle",
    "resume_claim",
    "resume_read",
    "resume_record",
    "claim_work",
    "open_runs",
    "wake_read",
    "wake_set_pid",
    "wake_finish",
    "session_tick",
    "session_end",
    "session_report",
    "machine_report",
    "rules_to_read",
    "machine_rules",
    "said_record",
    "case_open",
    "case_settle",
    "case_decline",
    "mandate_terms",
    "mandate_give",
    "mandate_look",
    "mandate_next",
    "view_code",
    "view_sign_out_all",
)
#: The steps whose result is kept for a repeated call: the writing rows of
#: ``STEP_MODELS``.
WRITING_STEPS: Final[frozenset[str]] = frozenset(
    {
        "pause_begin",
        "question_insert",
        "question_hold",
        "question_claim_held",
        "question_replace_claim",
        "question_wait",
        "question_settle",
        "resume_claim",
        "resume_record",
        "claim_work",
        "wake_set_pid",
        "wake_finish",
        "mandate_give",
    }
)
#: The door's own call: a token check that returns the machine's name. Not an operation.
HELLO_CALL: Final = "hello"
#: The key of ``hello``'s result document.
HELLO_MACHINE_KEY: Final = "machine"
#: Its key for the hub's program version (265 D4); an added key, so the door version
#: does not change.
HELLO_VERSION_KEY: Final = "hub_version"

#: The request body key holding the operation's document.
DOCUMENT_KEY: Final = "document"
#: The body keys beside it for values only the client can read (261 D5): the caller's
#: project (or, for ``add``, its checkout) and the machine's runs. A call that does not
#: need one sends none and the hub ignores one it is sent.
HERE_BODY_KEY: Final = "here"
RUNS_BODY_KEY: Final = "runs"
#: ``answer``'s door as the client states it (262 D7), and ``send``'s calling machine's
#: logs directory, under which a claimed wake's logs go (262 D8).
VIA_BODY_KEY: Final = "via"
LOGS_DIR_BODY_KEY: Final = "logs_dir"
#: The id of the session whose ``amoeba-mcp`` calls ``inbox`` or ``reply``, as the
#: server gives it (386 D3): never a field of the request, and absent for a command.
SESSION_BODY_KEY: Final = "session"
#: A body over this, or with no valid length, is refused before it is read.
MAX_CALL_BYTES: Final = 1024 * 1024

HEADER_AUTHORIZATION: Final = "Authorization"
HEADER_DOOR_VERSION: Final = "Amoeba-Door-Version"
HEADER_CLIENT_VERSION: Final = "Amoeba-Client-Version"
HEADER_CALL_ID: Final = "Amoeba-Call-Id"
#: The four a session's tick and exit carry (263 D6): the one part of a call the hub
#: reads before it checks the door version, so a refused tick still leaves a row.
HEADER_SESSION_ID: Final = "Amoeba-Session-Id"
HEADER_SESSION_PROJECT: Final = "Amoeba-Session-Project"
HEADER_SESSION_CLIENT: Final = "Amoeba-Session-Client"
HEADER_SESSION_DIRECTORY: Final = "Amoeba-Session-Directory"
BEARER_PREFIX: Final = "Bearer "
#: The URL path of a call is ``CALL_PATH_PREFIX + <name>``.
CALL_PATH_PREFIX: Final = "/call/"

#: Adoption's two hub calls (264 D2). Neither is an operation or a step. The first is a
#: call like ``hello`` (token needed, no result kept); the second has its own route,
#: whose body is the store copy, with the copy's SHA-256 and its record tables' row
#: counts (a JSON object) as headers.
ADOPT_BEGIN_CALL: Final = "adopt_begin"
ADOPT_UPLOAD_PATH: Final = "/adopt/store"
#: The join exchange (270): the one route that takes no token.
JOIN_PATH: Final = "/join"
#: The browser page (380): its files, its sign-in exchange and its reads. A read is
#: ``VIEW_CALL_PATH_PREFIX + <name>``, a different route from a machine's call.
VIEW_PATH: Final = "/view/"
VIEW_ASSETS_PATH_PREFIX: Final = "/view/assets/"
VIEW_SIGN_IN_PATH: Final = "/view/sign-in"
VIEW_CALL_PATH_PREFIX: Final = "/view/call/"
#: The hub's clock, on every reply to a page read: the page works every age out from it.
HEADER_HUB_TIME: Final = "Amoeba-Hub-Time"
#: The cookie's name is this stem and the port the page was served on.
VIEW_COOKIE_STEM: Final = "amoeba_view_"
#: The cookie's ``Path``: never sent to the machine door.
VIEW_COOKIE_PATH: Final = "/view"
HEADER_STORE_SHA256: Final = "Amoeba-Store-Sha256"
HEADER_ROW_COUNTS: Final = "Amoeba-Row-Counts"
#: The keys and values of the two replies' result documents.
ADOPT_OUTCOME_KEY: Final = "outcome"
ADOPT_OUTCOME_READY: Final = "ready"
ADOPT_OUTCOME_LOADED: Final = "loaded"
ADOPT_CONFIG_KEY: Final = "config"
ADOPT_COUNTS_KEY: Final = "counts"


class AdoptConfig(StrEnum):
    """What `adopt_begin` did with the hub's ``config.yaml`` (264 D2)."""

    WRITTEN = "written"
    SAME = "same"
    REPLACED = "replaced"


class AdoptBeginDocument(BaseModel):
    """The document of ``adopt_begin``: the laptop's schema version and config text."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    schema_version: int
    config: str


class RefusalCode(StrEnum):
    """Why the hub did not run an operation (D6)."""

    BAD_TOKEN = "bad_token"
    DOOR_VERSION = "door_version"
    MALFORMED_CALL = "malformed_call"
    NOT_SERVED = "not_served"
    CALL_ID_REUSED = "call_id_reused"
    HUB_ERROR = "hub_error"
    HUB_FAULT = "hub_fault"
    #: Adoption (264 D2): the hub holds records; it is on another schema; the copy
    #: that arrived is not the one that was sent.
    HUB_NOT_EMPTY = "hub_not_empty"
    SCHEMA_DIFFERS = "schema_differs"
    COPY_DAMAGED = "copy_damaged"
    #: The join exchange (270 D4): one code for every cause, so a caller without the
    #: code learns nothing, not even whether the machine exists.
    JOIN_REFUSED = "join_refused"
    #: The browser page's routes (380 D3, D6): only ``/view/`` sends them, so no
    #: client sees a new code.
    SIGNED_OUT = "signed_out"
    SIGN_IN_REFUSED = "sign_in_refused"
    WRONG_ORIGIN = "wrong_origin"
    #: The page's ``answer`` or ``dismiss`` names a question that does not wait on the
    #: PM (383 D4).
    NOT_WAITING = "not_waiting"


#: The HTTP status each refusal travels with. The client goes by the body, not this.
REFUSAL_STATUS: Final[dict[RefusalCode, int]] = {
    RefusalCode.HUB_NOT_EMPTY: 409,
    RefusalCode.SCHEMA_DIFFERS: 409,
    RefusalCode.COPY_DAMAGED: 422,
    RefusalCode.JOIN_REFUSED: 403,
    RefusalCode.SIGNED_OUT: 401,
    RefusalCode.SIGN_IN_REFUSED: 403,
    RefusalCode.WRONG_ORIGIN: 403,
    RefusalCode.NOT_WAITING: 409,
    RefusalCode.BAD_TOKEN: 401,
    RefusalCode.DOOR_VERSION: 426,
    RefusalCode.MALFORMED_CALL: 400,
    RefusalCode.NOT_SERVED: 404,
    RefusalCode.CALL_ID_REUSED: 409,
    RefusalCode.HUB_ERROR: 500,
    RefusalCode.HUB_FAULT: 500,
}
#: The status of a done reply.
DONE_STATUS: Final = 200

OUTCOME_DONE: Final = "done"
OUTCOME_REFUSED: Final = "refused"

#: Keys a done reply's result document carries beside the result (262 D10): whether
#: the calling machine has work waiting, or why the hub could not tell. The client takes
#: them out before it rebuilds the result.
WORK_REPLY_KEY: Final = "work"
WORK_PROBLEM_REPLY_KEY: Final = "work_problem"


class DoneReply(BaseModel):
    """The hub ran the operation; ``result`` is its result document."""

    model_config = ConfigDict(frozen=True)

    outcome: Literal["done"]
    result: dict[str, object]


class RefusedReply(BaseModel):
    """The hub did not run the operation."""

    model_config = ConfigDict(frozen=True)

    outcome: Literal["refused"]
    code: RefusalCode
    message: str


Reply = DoneReply | RefusedReply
_REPLY_ADAPTER: Final[TypeAdapter[Reply]] = TypeAdapter(
    Reply  # pyright: ignore[reportArgumentType]
)


def done_reply(result: dict[str, object]) -> bytes:
    """A done reply body."""
    return (
        DoneReply(outcome=OUTCOME_DONE, result=result).model_dump_json().encode("utf-8")
    )


def refused_reply(code: RefusalCode, message: str) -> bytes:
    """A refused reply body."""
    return (
        RefusedReply(outcome=OUTCOME_REFUSED, code=code, message=message)
        .model_dump_json()
        .encode("utf-8")
    )


def parse_reply(body: bytes) -> Reply | None:
    """The reply a body holds, or ``None`` when it is not a reply (D6).

    Anything that is not a done or refused reply counts as no reply: the status is
    never read, so a proxy's error page cannot be taken for an answer.
    """
    try:
        return _REPLY_ADAPTER.validate_json(body)
    except ValidationError:
        return None


#: What to tell the caller when a writing call's outcome is unknown, per operation
#: (D10). Running the call again is itself the read: each answers ``unchanged`` when
#: the store is already in the state it asks for.
_OPERATION_ADVICE: Final[dict[str, str]] = {
    "mark_read": "Run it again; `unchanged` means the marker is already there.",
    "retract": "Run it again; `unchanged` means the answer is already retracted.",
    "dismiss": (
        "Run it again; `unchanged` means the question is already closed, and the "
        "result says how: `closed_reason`, or `case.closed` for a case."
    ),
    "standing": (
        "Run it again with the same text; `unchanged` with an id means that "
        "standing answer exists."
    ),
    "withdraw": "Run it again; `unchanged` means it is already withdrawn.",
    "send": (
        "Run `amoeba inbox` or `amoeba status` and look for the request before "
        "sending again."
    ),
    "reply": (
        "Run `amoeba inbox` or `amoeba status` and look for the request before "
        "replying again."
    ),
    "cancel": (
        "Run `amoeba inbox` or `amoeba status` and look for the request before "
        "cancelling again."
    ),
    "add": "Run `amoeba list members` and look for the member and its checkout.",
    "rm": "Run `amoeba list members` and look for the member and its checkout.",
    "report_release": (
        "Run it again. A report that was applied answers `unchanged` and a "
        "withdrawal that was applied is rejected because nothing is stored; "
        "neither writes. A correction that was applied is applied again with the "
        "same text."
    ),
    "answer": (
        "Run `amoeba status` and look at the question before answering again. A case "
        "that was answered is no longer in `amoeba needs-you`, and a second answer to "
        "it is refused."
    ),
    "carry_stop": "Run it again; `unchanged` means the mandate has ended.",
}
#: The one advice for every writing step (262 D11): the command stopped there, and the
#: store says what happens next.
STEP_ADVICE: Final = (
    "The command stopped at this step; the next call from this machine starts the "
    "work again from what the store holds."
)
UNKNOWN_ADVICE: Final[dict[str, str]] = {
    **_OPERATION_ADVICE,
    **dict.fromkeys(WRITING_STEPS, STEP_ADVICE),
}

#: A machine's name (D3): lower-case letters and digits, with ``.``, ``_`` and ``-``.
MACHINE_NAME_PATTERN: Final = r"[a-z0-9][a-z0-9._-]*"
MACHINE_NAME_MAX_LENGTH: Final = 64
_MACHINE_NAME: Final = re.compile(MACHINE_NAME_PATTERN)


def is_machine_name(text: str) -> bool:
    """Whether ``text`` is a valid machine name."""
    return (
        len(text) <= MACHINE_NAME_MAX_LENGTH
        and _MACHINE_NAME.fullmatch(text) is not None
    )


#: A header value a client supplies and the hub stores or shows (the call id and the
#: client version): letters and digits with ``.``, ``_``, ``+``, ``~`` and ``-``,
#: no space or control character, so it is safe in a store, a log line and a terminal.
HEADER_VALUE_PATTERN: Final = r"[A-Za-z0-9][A-Za-z0-9._+~-]*"
HEADER_VALUE_MAX_LENGTH: Final = 64
_HEADER_VALUE: Final = re.compile(HEADER_VALUE_PATTERN)


def is_header_value(text: str) -> bool:
    """Whether ``text`` is an acceptable call id or client version."""
    return (
        len(text) <= HEADER_VALUE_MAX_LENGTH
        and _HEADER_VALUE.fullmatch(text) is not None
    )


#: A session id: ``uuid4().hex`` (263 D2, D6).
SESSION_ID_CHARS: Final = 32
SESSION_ID_PATTERN: Final = rf"[0-9a-f]{{{SESSION_ID_CHARS}}}"
_SESSION_ID: Final = re.compile(SESSION_ID_PATTERN)


def is_session_id(text: str) -> bool:
    """Whether ``text`` has the shape of a session id."""
    return _SESSION_ID.fullmatch(text) is not None


#: A ``clientInfo.name`` the sessions list may show (241 D6); the hub checks the same
#: shape on the session header.
CLIENT_NAME_PATTERN: Final = re.compile(r"[A-Za-z0-9._ -]{1,64}")
#: Most entries a tick's reply lists, and a channel event names; the rest are counted
#: (241 D4, 263 D2).
CHANNEL_EVENT_MAX_ENTRIES: Final = 10


#: The door version a client states: a non-negative integer of at most four digits.
#: A value of another shape is never stored (263 D6).
DOOR_VERSION_PATTERN: Final = r"[0-9]{1,4}"
_DOOR_VERSION: Final = re.compile(DOOR_VERSION_PATTERN)
#: The longest decoded session directory the hub stores.
SESSION_DIRECTORY_MAX_LENGTH: Final = 4096


#: What a machine on another door version than the hub's runs, and how it is told so
#: (one text for ``machines``, ``status`` and a refused call).
UPGRADE_COMMAND: Final = "uv tool install --upgrade amoeba-ai"
AHEAD_OF_THE_HUB: Final = "ahead of the hub"
#: The advice when the hub is the older side; one wording for a refused call, the
#: machines table and ``HUB_OLDER_MESSAGE``.
UPGRADE_THE_HUB: Final = "The hub is the one to upgrade"
#: What ``list sessions`` adds to a hub's rejection of the subject: only a hub older
#: than this machine rejects it (380 D7).
HUB_OLDER_MESSAGE: Final = (
    f"The hub is older than this machine and does not know this request. "
    f"{UPGRADE_THE_HUB}: {UPGRADE_COMMAND}"
)


def is_session_directory(text: str) -> bool:
    """Whether a decoded session directory is storable: not empty, not over-long, and
    free of control characters. The tick's header path and its request share it."""
    return (
        bool(text)
        and len(text) <= SESSION_DIRECTORY_MAX_LENGTH
        and all(char.isprintable() for char in text)
    )


def parse_door_version(text: str | None) -> int | None:
    """The door version ``text`` states, or ``None`` when it has no such shape."""
    if text is None or _DOOR_VERSION.fullmatch(text) is None:
        return None
    return int(text)


@dataclass(frozen=True)
class SessionIdentity:
    """Who a session's tick and exit call are for (263 D6): sent as the four session
    headers so the hub can leave a row even when it refuses the call's door version."""

    session_id: str
    #: The directory's Context Forge project id; ``None`` for a non-project.
    project_id: str | None
    client: str
    directory: str
