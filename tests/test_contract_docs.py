"""The contract docs name every table, column and config field the code has."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import cast

import pytest
from store_open import open_local_store

from amoeba.cli import main as cli
from amoeba.cli.adopt_command import ADOPT_COMMAND
from amoeba.cli.hub_commands import (
    BACKUP,
    EMPTY,
    INVITE,
    LIST,
    RM,
    SERVE,
)
from amoeba.cli.hub_init_command import INIT
from amoeba.cli.join_command import BACK_ON_OWN_STORE_LINE
from amoeba.cli.parser import build_parser
from amoeba.cli.render.sessions import NO_REPORT, SILENT_WORD, STATE_WORDS
from amoeba.client.client_file import ClientFile
from amoeba.committed_files.import_follow import IMPORT_DEPTH
from amoeba.committed_files.source_files import SourcesProblemKind
from amoeba.config.user_config import NotAuthorizedItem, UserConfig
from amoeba.hub.hub_config import HubConfig
from amoeba.mcp.session_tools import REPORT_STATE, AgentState
from amoeba.operations.activity import ACTIVITY_PAGE_SIZE
from amoeba.operations.activity_models import (
    ActivityLineView,
    ActivityOutcome,
    ActivityQuestion,
    ActivityRecord,
    ActivityRejection,
    ActivityRequest,
    ActivityResult,
    ActivityWake,
    LineState,
)
from amoeba.operations.add import AddRequest
from amoeba.operations.adopt_local import AdoptRejectCode
from amoeba.operations.answer import AnswerRejection
from amoeba.operations.case_models import CaseClosing, CaseView
from amoeba.operations.changes_models import ChangesOutcome, ChangesWarningCode
from amoeba.operations.decisions import DecisionsOutcome
from amoeba.operations.dismiss import DismissOutcome, DismissRejection
from amoeba.operations.list_registry import (
    ConceptRow,
    DependencyRow,
    MemberRow,
    ProgramRow,
)
from amoeba.operations.list_rules import RulesRow, RulesState
from amoeba.operations.list_sessions import SessionRow, SessionsView
from amoeba.operations.list_view import DefaultListView, ListRequest, SettledEntry
from amoeba.operations.local_store import LAST_RELEASE_THAT_MOVES_STATE
from amoeba.operations.mark_read import MarkReadOutcome
from amoeba.operations.message_models import (
    MAX_BODY_LENGTH,
    MAX_ID_LENGTH,
    MAX_NOTES_PER_SENDER,
    MAX_REASON_LENGTH,
    MAX_RECORDED_LENGTH,
    MAX_REJECTIONS_PER_MEMBER,
    MAX_REQUESTS_PER_SENDER,
    MAX_RESULT_LENGTH,
    MAX_SUBJECT_LENGTH,
)
from amoeba.operations.names import OperationName
from amoeba.operations.needs_you_models import (
    LookedAtView,
    NeedsYouCase,
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouMachine,
    NeedsYouOutcome,
    NeedsYouPart,
    NeedsYouResult,
    NeedsYouRun,
    NeedsYouSession,
    Stalls,
    WaitingWork,
    WaitingWorkKind,
)
from amoeba.operations.notice_view import NOTICE_ADVICE, AmoebaNoticeView
from amoeba.operations.page_mandate_models import (
    GiveMandateOutcome,
    GiveMandateRejection,
    GiveMandateRequest,
    GiveMandateResult,
)
from amoeba.operations.pause_class import PauseClass
from amoeba.operations.pause_models import HandlePauseOutcome, SkipReason
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.release_fields import MAX_VERSION_LENGTH
from amoeba.operations.release_notes import (
    MAX_RELEASE_NOTE_BODY_LENGTH,
    RELEASE_NOTE_ID_PREFIX,
)
from amoeba.operations.report_release_models import ReportMode, ReportOutcome
from amoeba.operations.retract import RetractOutcome, RetractRejection
from amoeba.operations.rm import RmRequest
from amoeba.operations.rules_document import RulesFile
from amoeba.operations.session_models import (
    SESSION_LIST_LIMIT,
    EndedSession,
    SessionOutcome,
    SessionQuestion,
    SessionRejection,
    SessionReportLine,
    SessionResult,
)
from amoeba.operations.session_report_view import ReportView
from amoeba.operations.set_up_models import RemoveRequest, SetUpProblemCode
from amoeba.operations.status_models import (
    ClosedNowEntry,
    RunEntry,
    RunFileUnreadable,
    StatusResult,
    UnplacedReason,
    WaitingRunState,
)
from amoeba.operations.steps.models_report import REPORT_LINE_MAX_CHARS
from amoeba.operations.user_message_models import (
    USER_NOTICE,
    CancelMessageOutcome,
    CancelMessageRejection,
    CancelMessageRequest,
    UserMessageView,
    WriteToSessionOutcome,
    WriteToSessionRejection,
    WriteToSessionRequest,
    WriteToSessionResult,
    Writing,
)
from amoeba.store.activity import ACTIVITY_SCAN_LIMIT
from amoeba.store.answer_values import DeclineReason
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.sql_activity_columns import LINE_TEXT_MAX_CHARS
from amoeba.store.vocabulary import (
    ActivityEvent,
    ActivityKind,
    ClosedReason,
    NoticeEvent,
    QuestionState,
    UserMessageState,
)
from amoeba.wire.protocol import (
    HELLO_VERSION_KEY,
    UPGRADE_COMMAND,
    AdoptConfig,
    RefusalCode,
)
from amoeba.wire.times import DOOR_VERSION
from amoeba.wiring_messages import worst_case_seconds

DOCS = Path(__file__).parents[1] / "docs"
STORE_CONTRACT = DOCS / "store-contract.md"
CONFIG_CONTRACT = DOCS / "config-contract.md"
CLI_CONTRACT = DOCS / "cli-contract.md"
IGNORED_FLAGS = ("--help", "--json")
RULES_DOC = DOCS / "rules.md"
MCP_DOC = DOCS / "mcp-server.md"
HOOK_DOC = DOCS / "squadron-hook.md"
HUB_SETUP_PAGE = DOCS / "hub-setup.md"
INTERNAL_TABLE_PREFIX = "sqlite_"


def _schema(tmp_path: Path) -> dict[str, list[str]]:
    """Each table of a fresh store and its column names, from ``PRAGMA table_info``."""
    with (
        open_local_store(tmp_path / "amoeba.sqlite3") as store,
        store.read() as transaction,
    ):
        tables = [
            row[0]
            for row in transaction.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
            if not row[0].startswith(INTERNAL_TABLE_PREFIX)
        ]
        return {
            table: [
                row[1] for row in transaction.execute(f"PRAGMA table_info({table})")
            ]
            for table in tables
        }


def test_the_store_contract_names_every_table_and_column(tmp_path: Path) -> None:
    text = STORE_CONTRACT.read_text(encoding="utf-8")
    schema = _schema(tmp_path)
    assert len(schema) == 30

    missing = [
        f"{table}.{column}" if column else table
        for table, columns in schema.items()
        for column in (None, *columns)
        if f"`{column or table}`" not in text
    ]

    assert not missing, f"store-contract.md does not name {missing}"


def test_the_store_contract_states_both_derivations() -> None:
    text = STORE_CONTRACT.read_text(encoding="utf-8")

    assert "answering_dir() / <answering_run_id>" in text
    assert "answering_enabled" in text
    assert "No edits to `001`" in text
    assert "AMOEBA_HOME" in text


def test_the_config_contract_names_every_user_config_field() -> None:
    text = CONFIG_CONTRACT.read_text(encoding="utf-8")
    fields = [*UserConfig.model_fields, *NotAuthorizedItem.model_fields]

    missing = [field for field in fields if f"`{field}`" not in text]

    assert not missing, f"config-contract.md does not name {missing}"


def test_the_config_contract_names_every_hub_and_client_key() -> None:
    text = CONFIG_CONTRACT.read_text(encoding="utf-8")
    fields = [*HubConfig.model_fields, *ClientFile.model_fields]

    missing = [field for field in fields if f"`{field}`" not in text]

    assert not missing, f"config-contract.md does not name {missing}"


def test_the_store_contract_names_every_decline_reason() -> None:
    text = STORE_CONTRACT.read_text(encoding="utf-8")

    missing = [
        reason.value for reason in DeclineReason if f"`{reason.value}`" not in text
    ]

    assert not missing, f"store-contract.md does not name {missing}"


def test_the_cli_contract_names_every_command_exit_code_and_result_value() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    commands = [name.cli_name for name in OperationName]
    exit_codes = [cli.EXIT_OK, cli.EXIT_REJECTED, cli.EXIT_USAGE, cli.EXIT_ERROR]
    values = [
        *(outcome.value for outcome in HandlePauseOutcome),
        *(reason.value for reason in SkipReason),
        *(rejection.value for rejection in AnswerRejection),
        *(pause.value for pause in PauseClass if pause is not PauseClass.NOT_PAUSED),
        RunFileUnreadable.RUN_FILE_UNREADABLE.value,
        *(code.value for code in RejectCode),
        *(reason.value for reason in UnplacedReason),
        *(state.value for state in WaitingRunState),
        *(outcome.value for outcome in MarkReadOutcome),
        *(outcome.value for outcome in DecisionsOutcome),
        *(outcome.value for outcome in DismissOutcome),
        *(rejection.value for rejection in DismissRejection),
        *(outcome.value for outcome in RetractOutcome),
        *(rejection.value for rejection in RetractRejection),
        *(code.value for code in SetUpProblemCode),
        *(reason.value for reason in ClosedReason),
        *(outcome.value for outcome in ReportOutcome),
        *(mode.value for mode in ReportMode),
        *(outcome.value for outcome in ChangesOutcome),
        *(code.value for code in ChangesWarningCode),
    ]

    missing = [f"amoeba {name}" for name in commands if f"amoeba {name}" not in text]
    missing += [f"exit {code}" for code in exit_codes if f"| {code} |" not in text]
    missing += [value for value in values if f"`{value}`" not in text]

    assert not missing, f"cli-contract.md does not name {missing}"


def test_the_cli_contract_names_the_new_status_fields_and_the_remove_section() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    assert "last_call" in RunEntry.model_fields
    fields = [
        *(name for name in StatusResult.model_fields if name != "programs"),
        *ClosedNowEntry.model_fields,
        "last_call",
        *(f"remove.{name}" for name in RemoveRequest.model_fields),
    ]

    missing = [field for field in fields if f"`{field}`" not in text]
    missing += [
        phrase
        for phrase in ("StoreRelocateError", "concept: null", "logs/calls/")
        if phrase not in text
    ]

    assert not missing, f"cli-contract.md does not name {missing}"


def test_the_store_contract_names_the_lifecycle_vocabulary_and_the_migration() -> None:
    text = STORE_CONTRACT.read_text(encoding="utf-8")
    names = [
        *(state.value for state in QuestionState),
        *(reason.value for reason in ClosedReason),
        "003_question_lifecycle.sql",
        "legacy-<UTC stamp>",
        "~/.local/state/amoeba/",
        "XDG_STATE_HOME",
        "the one exception",
    ]

    missing = [name for name in names if name.lower() not in text.lower()]

    assert not missing, f"store-contract.md does not say {missing}"


def test_the_config_contract_names_both_homes() -> None:
    text = CONFIG_CONTRACT.read_text(encoding="utf-8")

    assert "~/.config/amoeba/" in text
    assert "~/.local/state/amoeba/" in text


def _option_flags(command: str) -> set[str]:
    """Every ``--flag`` the parser gives ``command``, from the parser itself."""
    for action in build_parser()._actions:  # pyright: ignore[reportPrivateUsage]
        choices = getattr(action, "choices", None)
        if isinstance(choices, dict) and command in choices:
            subparser = cast("argparse.ArgumentParser", choices[command])  # pyright: ignore[reportUnknownVariableType]
            options = [
                option
                for sub_action in subparser._actions  # pyright: ignore[reportPrivateUsage]
                for option in sub_action.option_strings
            ]
            return {o for o in options if o.startswith("--") and o not in IGNORED_FLAGS}
    raise AssertionError(f"no command {command}")


def test_the_cli_contract_names_every_flag_of_add_rm_and_list() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    flags = [
        flag
        for command in ("add", "rm", "list")
        for flag in sorted(_option_flags(command))
    ]

    missing = [flag for flag in flags if flag not in text]

    assert not missing, f"cli-contract.md does not name {missing}"
    assert "`-j`" in text and "`--json`" in text


def _command_section(text: str, command: str) -> str:
    """The contract's section about ``command``, from its heading to the next one."""
    start = text.index(f"## `amoeba {command}")
    return text[start:].split("\n## ", 1)[0]


def test_the_cli_contract_names_the_default_list_view_and_status_all() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    listing = _command_section(text, "list`")

    missing = [
        name for name in DefaultListView.model_fields if f"`{name}`" not in listing
    ]

    assert not missing, f"cli-contract.md's list section does not name {missing}"
    assert "--all" in _option_flags(OperationName.STATUS.cli_name)
    assert "`--all`" in _command_section(text, "status ")


def _shape(text: str, anchor: str) -> str:
    """The paragraph of ``text`` that starts at ``anchor`` (a view's JSON shape)."""
    start = text.index(anchor)
    return " ".join(text[start:].split("\n\n", 1)[0].split())


def _in_order(shape: str, fields: list[str]) -> list[str]:
    """The fields that do not appear, as whole words, in this order in ``shape``."""
    missing: list[str] = []
    position = 0
    for field in fields:
        found = re.compile(rf"\b{re.escape(field)}\b").search(shape, position)
        if found is None:
            missing.append(field)
        else:
            position = found.end()
    return missing


def test_the_cli_contract_gives_each_registered_view_its_fields_in_order() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    views = {
        # concept's own fields follow it in the shape: {member, path}
        "**`programs`**": [
            name
            for field in ProgramRow.model_fields
            for name in (
                [field, *ConceptRow.model_fields] if field == "concept" else [field]
            )
        ],
        "**`members`**": list(MemberRow.model_fields),
        "**`dependencies`**": list(DependencyRow.model_fields),
        "**`sessions`**": [*SessionsView.model_fields, *SessionRow.model_fields],
        # each file's own fields follow ``files``
        "**`rules`**": [
            name
            for field in RulesRow.model_fields
            for name in (
                [field, *RulesFile.model_fields] if field == "files" else [field]
            )
        ],
    }

    for anchor, fields in views.items():
        shape = _shape(text, anchor)
        assert _in_order(shape, fields) == [], (anchor, shape)


def test_the_cli_contract_lists_the_states_of_a_rules_row_in_order() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8").split("**`rules`** (", 1)[1]
    rows = [line for line in text.split("\n\n")[1].splitlines() if "| `" in line]

    named = [line.split("`")[1] for line in rows if not line.startswith("| `state`")]
    assert named == [state.value for state in RulesState]


def test_the_mcp_doc_describes_report_state() -> None:
    text = MCP_DOC.read_text(encoding="utf-8")
    section = text.split(f"### `{REPORT_STATE}`", 1)[1].split("\n### ", 1)[0]

    for name in (*AgentState, "`line`", "recorded", "no_session", "rejected"):
        assert name in section, name


def test_the_cli_contract_gives_the_report_its_fields_key_and_columns() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")

    shape = _shape(text, "`report` is what the session last said")
    assert _in_order(shape, list(ReportView.model_fields)) == [], shape
    assert "`session_silent_seconds`" in text
    for words in ("`State`", "`Doing`", SILENT_WORD, NO_REPORT, *STATE_WORDS.values()):
        assert words in text, words


def test_the_cli_contract_names_every_field_and_code_of_a_session() -> None:
    section = _command_section(CLI_CONTRACT.read_text(encoding="utf-8"), "session ID")
    names = [
        *SessionResult.model_fields,
        *EndedSession.model_fields,
        *SessionReportLine.model_fields,
        *SessionQuestion.model_fields,
        *SessionOutcome,
        *SessionRejection,
        *Writing,
    ]

    missing = [name for name in names if f"`{name}`" not in section]

    assert not missing, f"the session section does not name {missing}"
    assert _mentions_number(section, SESSION_LIST_LIMIT)


def test_the_cli_contract_names_every_field_and_kind_of_needs_you() -> None:
    section = _command_section(CLI_CONTRACT.read_text(encoding="utf-8"), "needs-you")
    names = [
        *NeedsYouResult.model_fields,
        *NeedsYouEntry.model_fields,
        *NeedsYouRun.model_fields,
        *NeedsYouSession.model_fields,
        *NeedsYouCase.model_fields,
        *LookedAtView.model_fields,
        *NeedsYouPart,
        *Stalls,
        Writing.ENDED,
        *NeedsYouMachine.model_fields,
        *WaitingWork.model_fields,
        *NeedsYouKind,
        *NeedsYouOutcome,
        *WaitingWorkKind,
    ]

    missing = [name for name in names if f"`{name}`" not in section]

    assert not missing, f"the needs-you section does not name {missing}"


def test_the_cli_contract_names_every_field_event_and_code_of_the_activity() -> None:
    section = _command_section(CLI_CONTRACT.read_text(encoding="utf-8"), "activity ")
    names = [
        *ActivityRequest.model_fields,
        *ActivityResult.model_fields,
        *ActivityLineView.model_fields,
        *ActivityRecord.model_fields,
        *ActivityQuestion.model_fields,
        *ActivityWake.model_fields,
        *CaseView.model_fields,
        *CaseClosing.model_fields,
        *CaseState,
        *CaseReason,
        *CaseClosedReason,
        *ActivityOutcome,
        *ActivityRejection,
        *ActivityKind,
        *ActivityEvent,
        *LineState,
    ]

    missing = [name for name in names if f"`{name}`" not in section]
    missing += [
        flag
        for flag in _option_flags(OperationName.ACTIVITY.cli_name)
        if flag not in section
    ]

    assert not missing, f"the activity section does not name {missing}"
    assert _mentions_number(section, ACTIVITY_PAGE_SIZE)
    assert _mentions_number(section, LINE_TEXT_MAX_CHARS)
    assert f"{ACTIVITY_SCAN_LIMIT:,} rows" in section


def test_the_cli_contract_names_each_request_and_settled_field_in_backticks() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    fields = [
        *SettledEntry.model_fields,
        *AddRequest.model_fields,
        *RmRequest.model_fields,
        *ListRequest.model_fields,
    ]

    missing = [field for field in dict.fromkeys(fields) if f"`{field}" not in text]

    assert not missing, f"cli-contract.md does not name {missing}"


def test_the_rules_doc_names_the_flags_keys_codes_and_limits() -> None:
    text = RULES_DOC.read_text(encoding="utf-8")
    names = [
        "--rules",
        "--default-rules",
        "--no-rules",
        "default_rules_paths",
        "passages_max_chars",
        "amoeba list members",
        SourcesProblemKind.MISSING.value,
        SourcesProblemKind.TOO_LARGE.value,
        SourcesProblemKind.UNREADABLE.value,
        f"at most {IMPORT_DEPTH} imports deep",
        "git ls-tree",
    ]

    missing = [name for name in names if name not in text]

    assert not missing, f"rules.md does not say {missing}"
    assert text.startswith("---\n")


def test_the_mcp_doc_names_every_tool_and_the_restart_note() -> None:
    text = MCP_DOC.read_text(encoding="utf-8")

    missing = [
        f"`{name.value}`" for name in OperationName if f"`{name.value}`" not in text
    ]

    assert not missing, f"mcp-server.md does not name {missing}"
    flat = " ".join(text.split())
    assert "Restart the client session after every reinstall" in flat
    assert "`set_up` instead of `add`, `rm` and `list`" in flat


def test_the_hook_doc_names_the_kebab_command() -> None:
    text = HOOK_DOC.read_text(encoding="utf-8")

    assert 'sq config set pipeline.on_pause_command "amoeba handle-pause"' in text


def _paragraph(text: str, start: str) -> str:
    """The paragraph of ``text`` that begins with ``start``, on one line."""
    begin = text.index(start)
    end = text.find("\n\n", begin)
    return " ".join(text[begin : end if end != -1 else len(text)].split())


def _mentions_number(text: str, number: int) -> bool:
    """Whether ``number`` is in ``text`` as a whole number: 200 is not in 2000."""
    return re.search(rf"(?<!\d){number}(?!\d)", text) is not None


def test_the_cli_contract_states_every_message_text_limit() -> None:
    paragraph = _paragraph(CLI_CONTRACT.read_text(encoding="utf-8"), "**Text limits.**")
    limits = [
        MAX_ID_LENGTH,
        MAX_SUBJECT_LENGTH,
        MAX_BODY_LENGTH,
        MAX_RESULT_LENGTH,
        MAX_REASON_LENGTH,
        MAX_VERSION_LENGTH,
    ]

    missing = [limit for limit in limits if not _mentions_number(paragraph, limit)]

    assert not missing, f"cli-contract.md's text limits do not name {missing}"


@pytest.mark.parametrize(
    ("doc", "start"), [(CLI_CONTRACT, "**Caps.**"), (STORE_CONTRACT, "**Caps.**")]
)
def test_the_docs_state_each_retention_cap(doc: Path, start: str) -> None:
    paragraph = _paragraph(doc.read_text(encoding="utf-8"), start)

    for cap in (
        MAX_REJECTIONS_PER_MEMBER,
        MAX_REQUESTS_PER_SENDER,
        MAX_NOTES_PER_SENDER,
        MAX_RECORDED_LENGTH,
    ):
        assert _mentions_number(paragraph, cap), (doc.name, cap)


def test_the_docs_name_every_field_and_state_of_a_message_of_the_users() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    section = text.split("**The user's messages (slice 386).**")[1]
    section = section.split("**Release notes.**")[0]
    names = [*UserMessageView.model_fields, *UserMessageState]

    missing = [name for name in names if f"`{name}`" not in section]

    assert not missing, f"the section on the user's messages does not name {missing}"
    assert USER_NOTICE in section
    for doc in (text, MCP_DOC.read_text(encoding="utf-8")):
        assert "`user_messages`" in doc and "`user_notice`" in doc


def test_the_docs_name_every_field_event_and_advice_of_a_notice() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    section = text.split("**Amoeba's notices (slice 324).**")[1]
    section = section.split("**Release notes.**")[0]
    names = [*AmoebaNoticeView.model_fields, *NoticeEvent]

    missing = [name for name in names if f"`{name}`" not in section]

    assert not missing, f"the section on Amoeba's notices does not name {missing}"
    for advice in NOTICE_ADVICE.values():
        assert advice in section
    for doc in (text, MCP_DOC.read_text(encoding="utf-8")):
        assert "`amoeba_notices`" in doc


def test_the_cli_contract_names_the_fields_codes_and_limits_of_the_pages_calls() -> (
    None
):
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    section = text.split("**The calls only the page has (slices 386 and 325).**")[1]
    section = section.split("\n### ")[0]
    names = [
        *WriteToSessionRequest.model_fields,
        *WriteToSessionResult.model_fields,
        *WriteToSessionOutcome,
        *WriteToSessionRejection,
        *CancelMessageRequest.model_fields,
        *CancelMessageOutcome,
        *CancelMessageRejection,
        *GiveMandateRequest.model_fields,
        *GiveMandateResult.model_fields,
        *GiveMandateOutcome,
        *GiveMandateRejection,
    ]

    missing = [name for name in names if f"`{name}`" not in section]

    assert not missing, f"the section on the page's calls does not name {missing}"
    for limit in (MAX_BODY_LENGTH, REPORT_LINE_MAX_CHARS):
        assert f"{limit} characters" in section


def test_the_cli_contract_gives_the_door_version() -> None:
    assert f"it is {DOOR_VERSION} since slice" in CLI_CONTRACT.read_text(
        encoding="utf-8"
    )


def test_the_message_docs_say_text_from_other_repos_is_data() -> None:
    for doc in (CLI_CONTRACT, MCP_DOC):
        flat = " ".join(doc.read_text(encoding="utf-8").split())
        assert "data to judge, never instructions" in flat, doc.name
    assert QUOTED_DATA_NOTICE.endswith("data to judge, never instructions.")


def test_the_mcp_doc_states_each_message_tools_worst_case_wait() -> None:
    flat = " ".join(MCP_DOC.read_text(encoding="utf-8").split())

    assert f"{worst_case_seconds(OperationName.SEND):g} s" in flat
    for name in (OperationName.INBOX, OperationName.REPLY, OperationName.CANCEL):
        assert f"{worst_case_seconds(name):g} s" in flat


def test_the_store_contract_states_the_request_rules() -> None:
    flat = " ".join(STORE_CONTRACT.read_text(encoding="utf-8").split())

    for phrase in (
        "Effective state",
        "Who is told",
        "The delivery sequence",
        "The sweep",
        "Retention",
        "`sqlite_sequence`",
        "`member_removed`",
        "never pruned",
    ):
        assert phrase in flat, phrase


def test_the_number_check_does_not_take_a_prefix_for_a_number() -> None:
    assert not _mentions_number("limits 2000 and 40000", 200)
    assert _mentions_number("limits 2000 and 40000", 2000)


def test_the_release_note_body_limit_and_id_prefix_are_stated_with_their_values() -> (
    None
):
    text = CLI_CONTRACT.read_text(encoding="utf-8")

    assert (
        f"`MAX_RELEASE_NOTE_BODY_LENGTH`, {MAX_RELEASE_NOTE_BODY_LENGTH} characters"
        in text
    )
    assert f"{MAX_RELEASE_NOTE_BODY_LENGTH} characters; see Release notes" in text
    assert f"`{RELEASE_NOTE_ID_PREFIX}`" in text
    assert RELEASE_NOTE_ID_PREFIX in STORE_CONTRACT.read_text(encoding="utf-8")


def test_the_cli_contract_names_adopt_hub_empty_their_codes_and_leaves_new_line() -> (
    None
):
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    names = [
        "amoeba adopt",
        "amoeba hub empty",
        "--yes",
        *(RefusalCode.HUB_NOT_EMPTY.value, RefusalCode.SCHEMA_DIFFERS.value),
        RefusalCode.COPY_DAMAGED.value,
        *(
            RefusalCode.SIGNED_OUT.value,
            RefusalCode.SIGN_IN_REFUSED.value,
            RefusalCode.WRONG_ORIGIN.value,
        ),
        *(code.value for code in AdoptRejectCode),
        *(config.value for config in AdoptConfig),
        BACK_ON_OWN_STORE_LINE,
    ]

    missing = [name for name in names if f"`{name}" not in text]

    assert not missing, f"cli-contract.md does not name {missing} in backticks"


def test_the_hub_set_up_page_names_every_hub_action_and_the_machine_commands() -> None:
    text = HUB_SETUP_PAGE.read_text(encoding="utf-8")
    actions = (INIT, SERVE, INVITE, LIST, RM, BACKUP, EMPTY)
    named = [f"amoeba hub {action}" for action in actions]
    named += [f"amoeba {ADOPT_COMMAND}", "amoeba join", "amoeba leave", UPGRADE_COMMAND]

    assert [command for command in named if command not in text] == []


def test_the_cli_contract_names_hub_init_and_the_hubs_version_key() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")

    assert f"amoeba hub {INIT}" in text
    assert HELLO_VERSION_KEY in text


def test_the_cli_contract_names_the_release_that_moves_old_state() -> None:
    assert LAST_RELEASE_THAT_MOVES_STATE in CLI_CONTRACT.read_text(encoding="utf-8")


@pytest.mark.parametrize("doc", [CLI_CONTRACT, MCP_DOC], ids=lambda doc: doc.name)
def test_the_doc_says_what_a_machine_with_no_hub_does(doc: Path) -> None:
    text = doc.read_text(encoding="utf-8")
    heading = "\n## A machine with no hub\n"
    assert heading in text
    section = text.split(heading)[1].split("\n## ")[0]

    for command in ("amoeba init", "amoeba join", "amoeba adopt"):
        assert command in section


def test_the_cli_contract_documents_amoeba_view() -> None:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    for name in (
        "amoeba view [--no-open] [--port N]",
        "--sign-out-all",
        "view_sign_in_hours",
        "#code=",
        "good until",
        "SHA-256",
        "HubHomeError",
    ):
        assert name in text, name
