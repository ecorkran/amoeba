"""The user-level config file (slice 222, D5): models, cost cap, answer limit,
and everything answers may be barred from authorizing.

No key has a default in code. A missing key, an unknown key and a bad value each
fail, and ``load_user_config`` reports every problem in one pass, naming the file
and the key. The suggested values, the default ``authorize_items`` list among them,
live in ``starter_config.yaml`` (``amoeba.config.starter``), which ``amoeba init``
writes and ``docs/config-contract.md`` shows as its example.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Annotated, Final, cast

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictFloat,
    StrictInt,
    StrictStr,
    StringConstraints,
    ValidationError,
    field_validator,
    model_validator,
)

from amoeba.config.setting_types import JudgeRuntime, ModelAlias, RulesPath
from amoeba.store.vocabulary import ConsumedMode

#: How the user config is named in a missing-file message, and the default ``kind``.
USER_CONFIG_KIND: Final = "config"
#: The command a missing user config points at. It writes a complete starter config.
INIT_HINT: Final = "amoeba init"
HUB_INIT_HINT: Final = "amoeba hub init"
#: The longest a request may stay open: ten years, in hours. Stated in the contract.
MAX_REQUEST_OPEN_TTL_HOURS: Final = 24 * 365 * 10
#: ``session_stale_seconds`` is at least this many heartbeats, so one missed beat
#: does not read as a session gone (slice 241, D7).
STALE_HEARTBEATS_MIN: Final = 2
#: The longest a record of the user's words is kept: ten years, in days (slice 271,
#: D11). Bounded so the time a record expires is always one the store can hold.
MAX_SAID_KEEP_DAYS: Final = 3650
#: The longest a browser sign-in lasts: one year, in hours (slice 380, D9).
MAX_VIEW_SIGN_IN_HOURS: Final = 24 * 365
#: How old a session's ``working`` report may be before it reads as silent: a minute
#: to a week, in seconds (slice 381, D8).
MIN_SESSION_SILENT_SECONDS: Final = 60
MAX_SESSION_SILENT_SECONDS: Final = 60 * 60 * 24 * 7
#: How often a machine's Squadron runs are reported to the hub (slice 383, D6): three
#: minutes to a day, in seconds. The lowest is above the longest one report can take,
#: which ``tests/operations/test_report_bound.py`` works out.
MACHINE_REPORT_SECONDS_MIN: Final = 180
MACHINE_REPORT_SECONDS_MAX: Final = 60 * 60 * 24
#: How long a judgement may hold an agent's turn open, in seconds (slice 320, D8).
#: ``tests/cli/test_stand_in_case.py`` holds that the longest leaves room, in the time
#: Claude Code gives the hook, for the two calls to the hub around it.
#: With less, the check's part would leave the judge no time (slice 323, D3).
MIN_JUDGE_TURN_SECONDS: Final = 30
MAX_JUDGE_TURN_SECONDS: Final = 90
#: The longest a case waits for the user, and the longest one is kept: ten years, in
#: days (slice 320, D8). Bounded as ``MAX_SAID_KEEP_DAYS`` is.
MAX_CASE_DAYS: Final = 3650

#: A stripped, non-empty string.
NonBlank = Annotated[StrictStr, StringConstraints(strip_whitespace=True, min_length=1)]


class ConfigError(Exception):
    """The config cannot be used; the message names the file and each bad key."""

    def __init__(self, message: str, *, missing_file: bool = False) -> None:
        super().__init__(message)
        #: No config file exists yet. The message is then the whole instruction to
        #: the person (the file and how to get one), printed with no exception name.
        self.missing_file = missing_file


class NotAuthorizedItem(BaseModel):
    """One thing answers may be barred from authorizing."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Unique identifier; what members refer to in their authorize lists.
    key: NonBlank
    #: What the answer and check steps are told. Never matched on.
    description: NonBlank
    #: Phrases the deterministic answer screen matches. May be empty.
    screen_phrases: tuple[NonBlank, ...]
    denied_by_default: StrictBool


class UserConfig(BaseModel):
    """Amoeba's settings, set once per user."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Squadron model aliases for the answer step and the check step.
    answer_model: ModelAlias
    check_model: ModelAlias
    #: Cost cap of one answering run, in US dollars.
    max_cost_usd: Annotated[StrictInt | StrictFloat, Field(gt=0)]
    #: Most automatic answers one run may take.
    answer_limit: Annotated[StrictInt, Field(ge=1)]
    #: Most characters of passages an answering run is sent.
    passages_max_chars: Annotated[StrictInt, Field(ge=1)]
    #: Longest an answering run may take before it is stopped, in seconds (slice 223).
    answering_wait_seconds: Annotated[StrictInt | StrictFloat, Field(gt=0)]
    #: Longest a resumed run may take to start running before the resume is judged
    #: refused, in seconds (slice 223).
    resume_wait_seconds: Annotated[StrictInt | StrictFloat, Field(gt=0)]
    #: Age in days after which settled scratch, logs and calls-log days are removed
    #: (slice 228, D9).
    prune_after_days: Annotated[StrictInt, Field(ge=1)]
    #: Days a record of the user's words is kept; fixed into each record when it is
    #: written (slice 271, D11).
    said_keep_days: Annotated[StrictInt, Field(ge=1, le=MAX_SAID_KEEP_DAYS)]
    #: Hours a browser stays signed in to the page; fixed into each sign-in when it
    #: is made (slice 380, D9).
    view_sign_in_hours: Annotated[StrictInt, Field(ge=1, le=MAX_VIEW_SIGN_IN_HOURS)]
    #: Hours an open request waits for an answer before it expires; fixed into each
    #: request at send (slice 240, D12). Bounded so ``created_at`` plus the TTL is
    #: always a time the store can hold.
    request_open_ttl_hours: Annotated[
        StrictInt, Field(ge=1, le=MAX_REQUEST_OPEN_TTL_HOURS)
    ]
    #: Deepest a chain of requests may go; a send whose parent is this deep is
    #: rejected (slice 240, D8, D12).
    max_chain_depth: Annotated[StrictInt, Field(ge=1)]
    #: How often ``amoeba-mcp`` checks its member's deliveries for push, in seconds
    #: (slice 241, D2, D7).
    notify_poll_seconds: Annotated[StrictInt | StrictFloat, Field(gt=0)]
    #: How often a serving ``amoeba-mcp`` writes its session row (slice 241, D6).
    session_heartbeat_seconds: Annotated[StrictInt | StrictFloat, Field(gt=0)]
    #: Age of a session's last heartbeat past which it counts as gone (slice 241, D6).
    session_stale_seconds: Annotated[StrictInt | StrictFloat, Field(gt=0)]
    #: Age of a session's ``working`` report past which it reads as silent, judged when
    #: it is shown (slice 381, D8).
    session_silent_seconds: Annotated[
        StrictInt, Field(ge=MIN_SESSION_SILENT_SECONDS, le=MAX_SESSION_SILENT_SECONDS)
    ]
    #: Seconds after a machine's last report or claim until its runs are reported again
    #: (slice 383, D6). Read on the hub for a joined machine.
    machine_report_seconds: Annotated[
        StrictInt, Field(ge=MACHINE_REPORT_SECONDS_MIN, le=MACHINE_REPORT_SECONDS_MAX)
    ]
    #: Longest a woken agent's command may run before its wrapper stops it, in
    #: seconds; fixed into each wake at the claim (slice 244, D7, D8).
    wake_timeout_seconds: Annotated[StrictInt | StrictFloat, Field(gt=0)]
    #: Most wakes started for one member in any rolling 24 hours, failed starts
    #: included (slice 244, D7, D8).
    max_wakes_per_day: Annotated[StrictInt, Field(ge=1)]
    #: The model that judges what an agent hands to the user at the end of its turn, as
    #: Claude Code's ``--model`` takes it: no Squadron alias (slice 320, D8). Read on
    #: the hub for a joined machine, as the seven below are.
    judge_model: NonBlank
    #: The model that lists what a decision orders and the user's words for it, as
    #: Claude Code's ``--model`` takes it (slice 323, D8). ``check_model`` is the old
    #: answering pipeline's.
    judge_check_model: NonBlank
    #: What runs the judge (slice 322, D6).
    judge_runtime: JudgeRuntime
    #: The most one judgement may cost, in US dollars at API prices.
    judge_max_cost_usd: Annotated[
        StrictInt | StrictFloat, Field(gt=0, allow_inf_nan=False)
    ]
    #: Longest a judgement holds a turn open, in seconds.
    judge_turn_seconds: Annotated[
        StrictInt, Field(ge=MIN_JUDGE_TURN_SECONDS, le=MAX_JUDGE_TURN_SECONDS)
    ]
    #: Whether anything is judged. When false each hand-off is recorded for the user.
    stand_in_decides: StrictBool
    #: Days a case waits for the user before it closes; fixed into each case.
    case_open_days: Annotated[StrictInt, Field(ge=1, le=MAX_CASE_DAYS)]
    #: Days a case is kept, from when it opened; fixed into each case.
    case_keep_days: Annotated[StrictInt, Field(ge=1, le=MAX_CASE_DAYS)]
    #: Rules files a member that names none reads, each skipped when absent
    #: (slice 229, D7, D8). Not empty: a default of no rules is ``--no-rules``.
    default_rules_paths: Annotated[tuple[RulesPath, ...], Field(min_length=1)]
    #: Which of a provider's reports a ``--depends-on`` without a mode consumes.
    default_consumed: ConsumedMode
    #: Everything answers may be barred from authorizing. May be empty.
    authorize_items: tuple[NotAuthorizedItem, ...]

    @field_validator("authorize_items")
    @classmethod
    def _keys_are_unique(
        cls, items: tuple[NotAuthorizedItem, ...]
    ) -> tuple[NotAuthorizedItem, ...]:
        seen: set[str] = set()
        for item in items:
            if item.key in seen:
                raise ValueError(f"duplicate key {item.key!r}")
            seen.add(item.key)
        return items

    @model_validator(mode="after")
    def _session_timing_holds(self) -> UserConfig:
        """The heartbeat is no more often than the push check, and the stale limit
        spans at least ``STALE_HEARTBEATS_MIN`` beats and a heartbeat plus two poll
        intervals (slice 263, D5); each failure names the keys it compares."""
        if self.session_heartbeat_seconds < self.notify_poll_seconds:
            raise ValueError(
                "session_heartbeat_seconds must be at least notify_poll_seconds"
            )
        if self.session_stale_seconds < (
            STALE_HEARTBEATS_MIN * self.session_heartbeat_seconds
        ):
            raise ValueError(
                f"session_stale_seconds must be at least {STALE_HEARTBEATS_MIN} "
                "times session_heartbeat_seconds"
            )
        if self.session_stale_seconds < (
            self.session_heartbeat_seconds + 2 * self.notify_poll_seconds
        ):
            # A row is refreshed by the first tick that finds it due, so its gap is a
            # heartbeat plus a poll interval, and one tick may fail (263 D5).
            raise ValueError(
                "session_stale_seconds must be at least session_heartbeat_seconds "
                "plus 2 times notify_poll_seconds"
            )
        return self

    @model_validator(mode="after")
    def _a_case_outlives_its_wait(self) -> UserConfig:
        """A case is kept longer than it may wait, so none is deleted as it closes."""
        if self.case_keep_days <= self.case_open_days:
            raise ValueError("case_keep_days must be above case_open_days")
        return self


def _missing_file(path: Path, kind: str) -> str:
    """The missing-file message: the command that writes the user config, or the one
    that writes a hub's two config files."""
    if kind == USER_CONFIG_KIND:
        return f"no {kind} at {path}; run `{INIT_HINT}` to create one"
    return f"no {kind} at {path}; run `{HUB_INIT_HINT}` on the hub machine to write it"


def read_config_text(path: Path, *, kind: str = USER_CONFIG_KIND) -> str:
    """The text of the file at ``path``, or ``ConfigError``. ``kind`` names the file
    in the missing-file message (``hub.yaml`` is read through this too)."""
    try:
        raw = path.read_bytes()
    except FileNotFoundError as error:
        raise ConfigError(
            _missing_file(path, kind), missing_file=kind == USER_CONFIG_KIND
        ) from error
    except OSError as error:
        raise ConfigError(f"{path}: cannot read: {error}") from error
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ConfigError(f"{path}: not UTF-8: {error}") from error


def _parsed(path: Path, text: str) -> object:
    """``text`` parsed as YAML; ``path`` only names the file in the error."""
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as error:
        raise ConfigError(f"{path}: not YAML: {error}") from error


def read_yaml_document(path: Path, *, kind: str = USER_CONFIG_KIND) -> object:
    """The parsed YAML at ``path``, or ``ConfigError``."""
    return _parsed(path, read_config_text(path, kind=kind))


def config_document(path: Path, text: str) -> dict[str, object]:
    """``text`` parsed as a config mapping; ``path`` only names the file in errors."""
    document = _parsed(path, text)
    if not isinstance(document, dict):
        raise ConfigError(f"{path}: the top level must be a mapping of keys")
    return cast("dict[str, object]", document)


def validation_problems(path: Path, error: ValidationError) -> list[str]:
    """One line per validation problem, each naming the file and the key."""
    return [
        f"{path}: {'.'.join(str(part) for part in problem['loc'])}: {problem['msg']}"
        for problem in error.errors()
    ]


def load_user_config(path: Path, *, kind: str = USER_CONFIG_KIND) -> UserConfig:
    """The config at ``path``. ``kind`` names the file in the missing-file message: a
    hub's ``config.yaml`` must not be told to run `amoeba init`, which fails there.

    Raises:
        ConfigError: The file is missing, unreadable, not UTF-8, not YAML, not a
            mapping, or a key is missing, unknown or has a bad value. Every
            problem found is listed, one per line.
    """
    return user_config_from_text(path, read_config_text(path, kind=kind))


@lru_cache(maxsize=1)
def user_config_from_text(path: Path, text: str) -> UserConfig:
    """The config in ``text``; ``path`` only names the file in each problem.

    The last one is kept: the hub reads its file on every call, and parsing it took
    longer than the rest of a session's tick. A changed text is parsed again, and a
    text with a problem is never kept.

    Raises:
        ConfigError: As ``load_user_config``, for everything but reading the file.
    """
    try:
        return UserConfig.model_validate(config_document(path, text))
    except ValidationError as error:
        raise ConfigError("\n".join(validation_problems(path, error))) from error
