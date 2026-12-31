---
docType: review
layer: project
reviewType: slice
slice: needs-you-by-question
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/324-slice.needs-you-by-question.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 110241f5db9e14f079f21858d29e143cf06784af
reviewedBlob: ec66ebef109092e8e92aff1cbeaba429de38d6cf
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/324-slice.needs-you-by-question.md"
    chars: 41864
    sha256: d2a38c96ea1ff8d9c51575c9a4c1f69dac00b9d8c2b3f0aae8bd849cec3555ac
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 38573
    sha256: 5a73efef1fbf2c309077ea24248cd1bab814bc5b3d1795361b4c79695ffe096e
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/store/sql_activity_columns.py"
  - "src/amoeba/store/schema/021_report_conversation.sql"
  - "src/amoeba/operations/needs_you.py"
  - "src/amoeba/operations/needs_you_models.py"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/store/schema/029_case_orders.sql"
  - "src/amoeba/store/schema/025_user_messages.sql"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/operations/dismiss.py"
  - "src/amoeba/operations/page_calls.py"
  - "src/amoeba/operations/grants.py"
  - "src/amoeba/operations/check_input.py"
  - "src/amoeba/operations/guarded_actions.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/operations/steps/case_grants.py"
  - "src/amoeba/store/said.py"
  - "tests/load/case_load.py"
  - "src/amoeba/store/case_look_ups.py"
  - "src/amoeba/operations/write_to_session.py"
  - "src/amoeba/operations/user_message_models.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/operations/shown_commands.py"
  - "src/amoeba/operations/status_needs_you.py"
  - "page/src/needs-you/rows.ts"
  - "src/amoeba/cli/render/needs_you.py"
  - "tests/browser/session_client.py"
  - "src/amoeba/mcp/channel_event.py"
  - "src/amoeba/operations/inbox.py"
  - "tests/test_contract_docs.py"
  - "tests/store/test_vocabulary_pinning.py"
  - "src/replay/commands.py"
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/operations/check_reply.py"
  - "src/amoeba/operations/needs_you_members.py"
  - "src/amoeba/hub/start.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/operations/steps/said.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/operations/stand_in_instructions.md"
  - "src/amoeba/store/session_reports.py"
  - "tests/test_json_unchanged_269.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/operations/steps/report.py"
searches:
  - "list_files src/amoeba/store/**/*.py in ."
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files src/amoeba/operations/*.py in ."
  - "list_files project-documents/user/slices/32*.md in ."
  - "list_files project-documents/user/architecture/320*.md in ."
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*=|MAX_CALL_SECONDS|def session_of|class CaseNeeds|class CaseClosedReason|NOTICE\\b|class MessageKind|QUESTION_WRITES|class UserMessageView|AUTHORIZED_BY\\s*=|class Authority|class Facts|def confirm\\b|def check_input|def can_grant in src/amoeba"
  - "grep said_keep_days|case_keep_days|case_open_days|prune_after_days|session_stale_seconds|closes_at in src/amoeba"
  - "grep cases_opened|cases_answered|cases_ in src/amoeba/store"
  - "grep MAX_CALL_SECONDS|AUTHORIZED_BY|DOOR_VERSION\\b|door_version in /Users/manta/source/repos/manta/amoeba"
  - "grep session_stale_seconds|case_open_days|case_keep_days|said_keep_days|prune_after_days in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_CALL_SECONDS|AUTHORIZED_BY|CaseNeeds|DOOR_VERSION *[:=]|DOOR_VERSION_|DOOR = |door_version_hint|DOOR_VERSION\\s*: in /Users/manta/source/repos/manta/amoeba"
  - "grep def prune_stale_sessions|session_reports|def sweep\\b|DELETE FROM session_reports in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep sweep_cases\\(|cases_due\\(|close_cases\\(|close_case\\(|wrote_since|first_said_since|said_of_session\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep SELECT_SAID_OF_SESSION|SELECT_FIRST_SAID_SINCE|SELECT_SAID_OF_REPORTED_CONVERSATIONS|CLOSE_CASE\\b|SETTLE_CASE|LAPSE_JUDGEMENTS|AGE_CASES in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep session_of\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files tests/**/schema_*.py in ."
  - "grep BEFORE_LOOK_UPS|DOOR_VERSION\\s*[=:]|=\\s*13\\b|door.*13|\"door_version\": 13|LATEST_SCHEMA|EXPECTED_SCHEMA_VERSION|schema_version.*29|== 29|29\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep MAX_CALL|2\\.0\\b.*second|load|200 cases|fifty sessions in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CALL_SECONDS|MAX_[A-Z_]*SECONDS|seconds.*2\\.0|< 2|<= 2 in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep ^SESSIONS|^SESSIONS:|LOOK_UPS_MAX\\s*[:=]|FACT_MAX_CHARS\\s*[:=]|KEPT_ANSWER_MAX_CHARS\\s*[:=]|PM_REQUESTS_SHOWN\\s*[:=]|ACTIVITY_PAGE_SIZE\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep def insert_user_message|def record_page_words|def write_delivery|def write_to_session|def write_delivery|def user_message_view|class UserMessageView|class UserMessage\\b|amoeba_notice|user_messages:|user_messages\\b.*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep case:|\"case\"|CASE_PREFIX|parse_case|case_number in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def answer|def dismiss|\"answer\"|\"dismiss\"|--recommended|--text|--reason in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep case:|CASE_REF|case_ref|\"case: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def register_activity|def register_needs_you|def _register_needs_you_command|subject|startswith\\(\\\"case|CASE_SUBJECT|parse_subject|activity_subject in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep needs_you_in|_entry_order|NeedsYouKind|NeedsYouKind\\.|KIND_ORDER|_KIND_ORDER in /Users/manta/source/repos/manta/amoeba"
  - "grep def waiting_live_sessions|SELECT_WAITING|WAITING_LIVE|def live_sessions|LIVE_WAITING in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "list_files {src/replay/**/*.py,tests/stand_in_turn.py,tests/browser/session_client.py,src/amoeba/operations/stand_in*.py,src/amoeba/operations/check_reply.py,src/amoeba/operations/stand_in_instructions.md,src/amoeba/operations/steps/models_cases.py,src/amoeba/cli/stand_in_case.py} in ."
  - "grep add_argument\\( in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep add_argument\\(|sys.argv|def main in /Users/manta/source/repos/manta/amoeba/tests/browser/session_client.py"
  - "grep Go back a version|^## |^### .*[Bb]ack in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "list_files {scripts/update_live.py,docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,src/amoeba/mcp/server.py,src/amoeba/mcp/instructions.py,src/amoeba/mcp/channel_event.py} in ."
  - "grep sent by Amoeba|notice, sent|USER_ID_FORM\\s*[:=]|USER_ID_FORM:  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep instructions|INSTRUCTIONS in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep MessageKind|CaseClosedReason|NeedsYouKind|_entry_order|by kind|KIND_ORDER|kind order|ActivityEvent|CaseState in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CHECK|vocabulary|schema.*CHECK in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep it is 13 since slice|since slice 386|door version|DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep amoeba_notice|notice in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/test_channel_event.py"
  - "grep class Writing|told_at_once|when_it_checks|TOLD|BEHIND in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Writing|at_once|AT_ONCE in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/session_models.py"
  - "grep Writing\\.(TOLD_AT_ONCE|WHEN_IT_CHECKS|BEHIND)|def _writing|def writing_of|push_confirmed_at in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep add_argument\\(\\s*\"--(sample|compare|check-model|judge-cost|max-cost|seconds|model)\"|PROMPT_HASH|prompt_hash|def prompts_hash|HASH\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep --compare|--sample|--judge-cost|--max-cost|--check-model in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep for_pm|FOR_PM|class .*Reply|extra=|model_config|left_to_pm in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_reply.py"
  - "grep for_pm|FOR_PM|\"text\"|reply_text|Reply\\. in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_decide.py"
  - "grep for_pm|\"for_pm\"|for PM|FOR_PM in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep 324|needs-you-by-question|Needs you, by question|needs you in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep live fixture in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep live fixture in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/322-slice.looking-things-up.md"
  - "grep AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep amoeba\\.sqlite3|config\\.yaml in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep Authority|AUTHORIZED_BY|is_authorized|can_grant|GrantKind in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^(MAX_BODY_LENGTH|REPORT_LINE_MAX_CHARS|SAID_LIST_LIMIT|CASE_TEXT_MAX_CHARS|SAID_TEXT_MAX_CHARS|MAX_ID_LENGTH)\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep extra=|class CaseSettleRequest|class CaseOpenRequest|class CaseSettleReply|class CaseTerms|class CaseDeclineRequest in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/models_cases.py"
  - "grep class _CaseRequest|class StepModel|model_config = ConfigDict in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps"
  - "list_files {src/amoeba/cli/commands.py,page/src/activity/case-view.tsx,page/src/answer/*.tsx,page/src/needs-you/*.tsx,page/fixtures/*.json,tests/store/schema_28.py,tests/store/test_migration_029.py} in ."
  - "grep MessageKind\\.|MessageKind\\(|vocabulary\\([^)]*MessageKind|message_from_row|kind\\s*=\\s*'|kind IN|kind = '|messages\\.kind in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def prune_notes|PRUNE_NOTES|DELETE_OLD_NOTES|DELETE_PRUNABLE_NOTES|_NOTE:|kind = '\\{MessageKind.NOTE in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep guarded_actions|Authority|AUTHORIZED_BY|GuardedAction in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep AUTHORIZED_BY|Authority|is_authorized in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DELETE_OLD_REPORTS|REPORTS_DUE|SELECT_REPORTS_DUE|NEWEST in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_session_reports.py"
  - "grep _PRUNABLE in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_session_reports.py"
  - "grep \"\"\".*|def test_|mirror|assert in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep cf init --lite|init --lite|\"--lite\"|project rm|\"project\", \"rm\" in /Users/manta/source/repos/manta/amoeba"
  - "grep INSERT_PAGE_WORDS|DESTROY|HIS_ALONE in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/**/*.py in ."
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files src/amoeba/operations/*.py in ."
  - "list_files src/amoeba/operations/*.md in ."
  - "list_files docs/*.md in ."
  - "list_files tests/store/*migration*.py in ."
  - "grep DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|MAX_CALL_SECONDS\\s*[:=] in src"
  - "grep MAX_CALL_SECONDS|EXPECTED_SCHEMA_VERSION|DOOR_VERSION in tests"
  - "grep cases_opened|cases_answered|cases_open|CREATE INDEX[^;]*cases in src/amoeba"
  - "grep case_open_days|case_keep_days|said_keep_days|prune_after_days|session_stale_seconds in src/amoeba"
  - "grep def session_of|class MessageKind|class CaseClosedReason|class CaseNeeds|class Authority|AUTHORIZED_BY\\s*[:=]|class Facts|def can_grant|def confirm\\b in src/amoeba"
  - "grep MAX_CALL_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep QUESTION_WRITES|not_waiting|def insert_user_message|def record_page_words|def write_delivery|def write_to_session|4_?000|USER_TEXT_MAX|MESSAGE_TEXT_MAX|session_reports_conversation in src/amoeba"
  - "grep REFERENCES messages|REFERENCES cases|CREATE TABLE messages|CREATE TABLE user_messages|CREATE TABLE deliveries|kind\\s+TEXT[^,]*CHECK|CREATE TABLE said_records|CREATE TABLE cases in src/amoeba/store/schema"
  - "grep for_pm|FOR_PM|left_to_pm|LEFT_TO_PM in src/amoeba/operations"
  - "grep class NeedsYouKind|class NeedsYouEntry|class NeedsYouSession|class NeedsYouResult in src/amoeba/operations/needs_you_models.py"
  - "grep ^def |^async def |AGED|HE_WROTE|closes_at in src/amoeba/store/case_ends.py"
  - "grep ^def |AGED|HE_WROTE|closes_at|sweep in src/amoeba/store/cases.py"
  - "grep ^def |CaseClosedReason|he_wrote|HE_WROTE|closed_said|closed_words|closes_at in src/amoeba/operations/steps/cases.py"
  - "grep NOT_OPEN|not_open|NO_SUCH_CASE|no_such_case|no_recommendation|NO_RECOMMENDATION in src/amoeba"
  - "grep sweep_cases|cases_due|close_cases|close_case\\b in src/amoeba"
  - "grep NeedsYouKind|_KIND_ORDER|by kind|kind order|needs-you|needs_you in tests"
  - "list_files tests/**/test_contract*.py in ."
  - "list_files {tests/store/schema_28.py,tests/hub/test_schema_28_start.py,scripts/update_live.py,tests/browser/session_client.py,tests/stand_in_turn.py,page/fixtures/*,page/src/needs-you/*,page/src/answer/*} in ."
  - "grep add_argument\\(|add_parser\\(|sub\\.add|choices=|def main|\\\"-- in tests/stand_in_turn.py"
  - "grep add_argument\\(|argv|MODES|mode ==|sys\\.argv|def main|live|answer in tests/browser/session_client.py"
  - "grep def test_|DOCS|docs/|cli-contract|store-contract|mcp-server in tests/test_contract_docs.py"
  - "grep needs|kind|NeedsYou|needs_you in tests/test_json_unchanged_269.py"
  - "grep push_confirmed|confirmed_push|push_ok|has_push|push_capab|confirmed in src/amoeba"
  - "grep door_version|DOOR_VERSION in src/amoeba/store"
  - "grep --compare|--sample|--judge-cost|--max-cost|--check-model|--seconds|default.*opus|CHECK_MODEL|check_model in src/replay"
  - "grep SAID_LIST_LIMIT|words_left_out|WORDS_LEFT|said_limit|SAID_TERMS|TERMS_SAID|class UserMessageView|amoeba_notice in src/amoeba"
  - "grep case:|\\\"said\\\"|\\\"activity\\\"|needs-you|\\\"view\\\" in src/amoeba/cli/parser.py"
  - "list_files {page/src/activity/case-view.tsx,page/src/data/*,tests/live/stand_in/*,src/replay/*.py,tests/store/test_needs_you_reads.py} in ."
  - "grep \"case:|'case:|case:\\{|case:\\(|\\bcase:\\b in src/amoeba"
  - "grep \\\"activity\\\"|\\\"said\\\"|\\\"case\\\"|ACTIVITY|CASE_PREFIX|case_id|\"case in src/amoeba/cli"
  - "grep class ActivityKind|ACTIVITY_KINDS|\\\"case\\\"\\s*[:=,)]|CASE = \\\"case\\\"|OperationName\\.SAID\\b|SAID = \\\"said\\\" in src/amoeba"
  - "grep backup|Go back a version|back a version|restore in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep back a version|Go back|restore|backup in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep (==|=|is) ?29\\b|\\b29\\b.*(schema|version)|schema.*\\b29\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep heartbeat|report|session_id|--session in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep amoeba\\.sqlite3|AMOEBA_HOME|def config_path|config\\.yaml in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep amoeba-mcp|sent by|user_messages|UserMessageView in /Users/manta/source/repos/manta/amoeba"
  - "grep def waiting_live_sessions|def live_sessions|LIVE|stale|heartbeat in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep waiting_live_sessions|def live_session|LIVE_SESSION in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def test_|set\\(|== \\{|keys\\(\\)|sorted\\( in /Users/manta/source/repos/manta/amoeba/tests/test_json_unchanged_269.py"
  - "grep def test_|NeedsYouKind|CaseClosedReason|MessageKind|needs|kind in /Users/manta/source/repos/manta/amoeba/tests/test_page_vocabulary.py"
  - "grep BASELINE_CALLS|BASELINE|baseline in /Users/manta/source/repos/manta/amoeba/tests/test_json_unchanged_269.py"
  - "grep heartbeat|upsert|UPSERT|INSERT INTO sessions|session_stale|def report in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps"
  - "grep 324|answer.*(terminal|command line|grant)|grant.*answer|his words and a grant|a grant in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep config|sweep_cases|def said in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/said.py"
  - "grep insert_user_message|record_page_words|write_delivery|def write_to_session in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/write_to_session.py"
  - "grep backup in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep pre-migration|take_backup\\(|PRE_MIGRATION|before.*migrat in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep stopped|stop_by|STOP|can_stop|stop_at|is_stop|stop= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
turns: 184
promptTokens: 18584916
cachedTokens: 17950416
cacheWriteTokens: 634322
completionTokens: 359151
durationSeconds: 1520.4
costUsd: 2.175268
runId: run-20261231-p456-3b21308a
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "`destroy` and `his_alone` cannot be granted by a page answer, and the design says the code does not change"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:234-239"
  - id: F002
    severity: fail
    category: correctness
    summary: "`session_of` does not implement the `/clear` rule, and no function gives a waiting session's conversation"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:166"
  - id: F003
    severity: concern
    category: consistency
    summary: "D1 reverses the parent's stall-first order without saying so"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:148-150"
  - id: F004
    severity: concern
    category: consistency
    summary: "D5 misstates the parent plan and asks for documents that already agree with it"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:219"
  - id: F005
    severity: concern
    category: walkthrough
    summary: "Walkthrough steps 5 and 6 leave a step to a person, or give no command"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:505, 515"
  - id: F006
    severity: fail
    category: integration
    summary: "Page answers and page messages have no conversation, so the check never sees them"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:230-243"
  - id: F007
    severity: concern
    category: sequence
    summary: "A page message does not close an open case, though the state table says \"his next message in that session\""
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:123, 241"
  - id: F008
    severity: concern
    category: sequence
    summary: "A notice has no read state, yet it is \"read\" and would repeat on every `inbox` call"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:128, 257, 351"
  - id: F009
    severity: concern
    category: integration
    summary: "The notice push would raise in the channel builder"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:257"
  - id: F010
    severity: concern
    category: data-model
    summary: "Migration 030 leaves the notice branch, the notice's event, and the CHECK rewrites unspecified"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:341-351"
  - id: F011
    severity: concern
    category: performance
    summary: "The load target assumes a facts-only read that the stored data does not give"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:306, 443-444"
  - id: F012
    severity: concern
    category: duplication
    summary: "`told` is a second definition of an existing rule"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:203-212"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Proportionality: several parts restate or duplicate what the slice needs"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:263-278, 104-128"
  - id: F014
    severity: concern
    category: safety
    summary: "A terminal answer lets the asking agent decide product direction, scope, taste or destruction"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:255"
  - id: F015
    severity: concern
    category: data-loss
    summary: "A stale session's answer is recorded but never delivered, and its window is then hidden"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:210"
  - id: F016
    severity: concern
    category: correctness
    summary: "`told` has no precedence, so a session on an old door can be told \"now\""
    location: "src/amoeba/operations/steps/session.py:170-201"
  - id: F017
    severity: concern
    category: state
    summary: "Aging is applied on read, but D2's hide and the notice use only what the sweep has stored"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:160"
  - id: F018
    severity: concern
    category: consistency
    summary: "D6 says a page answer counts as \"he wrote\" and also that it closes only its own case"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:243"
  - id: F019
    severity: concern
    category: safety
    summary: "Page answers beyond the 20-record window drop out without `words_left_out`"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:230"
  - id: F020
    severity: concern
    category: measurement
    summary: "D9 replaces the parent's measurement bar with a weaker one"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:285"
  - id: F021
    severity: concern
    category: proportionality
    summary: "The slice carries more than its plan entry asks for"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:273"
    conflictsWith: "project-documents/user/architecture/320-slices.stand-in.md"
  - id: F022
    severity: note
    category: consistency
    summary: "`took_recommendation` counts a terminal `--recommended`, though D8 says it counts presses only"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:276, 347"
  - id: F023
    severity: note
    category: scope
    summary: "The measure drops overrules, which the architecture includes"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:278"
  - id: F024
    severity: note
    category: consistency
    summary: "Some words are Amoeba's own, though the text came from a model or an agent"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:194, 221-225, 255"
  - id: F025
    severity: note
    category: error-handling
    summary: "The answer length cap applies to the page only"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:199"
  - id: F026
    severity: note
    category: error-handling
    summary: "A case with no member needs a branch before the list reads its member"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:571"
  - id: F027
    severity: note
    category: integration
    summary: "The server's instructions live in `mcp/instructions.py`, not `mcp/server.py`"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:96, 335"
  - id: F028
    severity: note
    category: test-pins
    summary: "Contract tests pin specific sentences and fields the design changes"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:441, 445"
  - id: F029
    severity: pass
    category: data-model
    summary: "Migration numbering and the schema version are consistent"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:91, 441"
  - id: F030
    severity: pass
    category: integration
    summary: "The named functions and config keys exist"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:80-83, 259"
  - id: F031
    severity: pass
    category: integration
    summary: "Every caller of the case sweep has the staleness value the aged notice needs"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:259"
  - id: F032
    severity: pass
    category: verification
    summary: "The replay flags, the limits and the load figures match the code"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:199, 230, 444, 548-550"
  - id: F033
    severity: note
    category: consistency
    summary: "The destroy and `his_alone` grant follows the architecture's \"next case\", not the plan's \"that very case\""
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:236"
    conflictsWith: "project-documents/user/architecture/320-slices.stand-in.md"
  - id: F034
    severity: note
    category: under-specification
    summary: "\"The case just before this one\" is not defined"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:236"
  - id: F035
    severity: note
    category: under-specification
    summary: "The `aged` notice text fixes \"7 days\", but the count should be the case's own"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:254"
  - id: F036
    severity: note
    category: under-specification
    summary: "Walkthrough step 6 says \"set `case_open_days: 1`\" without a file or an edit"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:515"
  - id: F037
    severity: note
    category: under-specification
    summary: "Migration: the `CHECK` rewrites are not named"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:349"
  - id: F038
    severity: note
    category: tests
    summary: "Test pins not named: the JSON baseline and the per-schema start test"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:445"
  - id: F039
    severity: note
    category: consistency
    summary: "`closed_words` holds the agent's text for a terminal answer under the label \"his words\""
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:349"
  - id: F040
    severity: note
    category: under-specification
    summary: "Page answers are placed \"by time\" against a transcript described as having no times"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:230"
  - id: F041
    severity: note
    category: contract
    summary: "The dependency list differs from the plan"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:74"
  - id: F042
    severity: note
    category: unverified
    summary: "Some walkthrough commands and figures cannot be checked here"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:475"
  - id: F043
    severity: pass
    category: verification
    summary: "Most code references check out"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:80-83"
---

# Review: slice — slice 324

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $1.3209 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.8510 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 26 → 21 findings | $0.0034 |

## Findings

### [FAIL] `destroy` and `his_alone` cannot be granted by a page answer, and the design says the code does not change

234-237 give `destroy` and `his_alone` a grant from a page answer to the previous case. Line 239 says `AUTHORIZED_BY` and `Authority` do not change, and that `grants.py` states this beside `can_grant`. In the code:

- Both actions have an empty authority set (src/amoeba/operations/guarded_actions.py:80, 92-93).
- `can_grant` is defined in `guarded_actions.py:111-113`, not in `grants.py`.
- `confirm` returns `not_enough` for an action that no grant kind can allow, before it reads any source (src/amoeba/operations/grants.py:246-249).

So no source, a page answer included, can pass for these two actions. Making D6 work needs a new `Authority` value and grant kind for a page answer to the previous case, with `AUTHORIZED_BY` changed for those two actions only. That changes the vocabulary the replay labels use (src/replay/records.py:151) and the table pinned by tests/operations/test_guarded_actions.py. The design must say so rather than claim nothing changes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D6 grants `destroy` and `his_alone` from a page answer, which the authority table cannot grant" (src/amoeba/operations/guarded_actions.py:83-113)

Design lines 234-239 give `destroy` and `his_alone` a grant when the source is his page answer to the prior case, and say `AUTHORIZED_BY` and `Authority` do not change. In code, `AUTHORIZED_BY[DESTROY]` and `[HIS_ALONE]` are the empty set (`guarded_actions.py:92-93`), and `can_grant` is false for every `GrantKind` (`111-113`). `_missing` returns `not_enough` on its first check (`grants.py:248-249`), before it reads any source. So every such order is withheld, whatever the source.

The rule needs either a changed table or a new grant kind. The design forbids the first, and changing `AUTHORIZED_BY` changes what the replay's labels mean (line 239). Fix: add an authority or grant kind for "his answer to the prior case", list it for these two actions, and say how the replay's existing labels keep their meaning. Also add `guarded_actions.py` to Component Structure. Line 239 places `can_grant` in `grants.py`, which is wrong.

### [FAIL] `session_of` does not implement the `/clear` rule, and no function gives a waiting session's conversation

166 says a case belongs to the session `session_of` gives only if that session's newest conversation-naming report names this conversation. Line 80 describes `session_of` as the session "whose newest kept report names a conversation." The code (src/amoeba/store/sql_activity_columns.py:37-45) returns the session of the newest report, among all reports that name the conversation. It checks nothing about that session's later reports. Reports are deleted only when they are older than `prune_after_days` and not the session's newest (src/amoeba/store/sql_session_reports.py:35-44). After `/clear`, the old conversation's reports stay for up to 30 days, and `session_of` keeps returning the session that now has a different conversation. That is the case 166 is meant to stop. The test at line 568 depends on it.

Two further gaps. `session_of` returns a SQL subquery string, not a session, so line 80 reads as if it were called directly. And `waiting_live_sessions` (src/amoeba/store/session_reports.py:79-93) returns each session's newest report of any kind. Agent reports carry no conversation (src/amoeba/store/schema/021_report_conversation.sql), so D2 needs a new query for each waiting session's newest conversation-naming report. The design should specify one rule, "the session whose newest conversation-naming report names X", and one lookup, "the conversation of session S", and use them for the list, the answer and the notice.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`session_of` does not do what D2 needs, and the design describes it wrongly" (src/amoeba/store/sql_activity_columns.py:37-45)

Line 80 says `session_of` gives "the session whose newest kept report names a conversation". It returns the session of the newest report that names the given conversation (lines 41-44). After `/clear`, the window's older reports still name the old conversation, so `session_of` returns the same session. D2 (line 166) requires the session's newest conversation-naming report to name the case's conversation, and `session_of` does not check that. An implementer who uses `session_of` alone delivers an answer to an agent that does not know the question, the very case D2 names. Fix: correct the line 80 description, and make the `/clear` check part of the one function in `store/case_sessions.py`.

### [CONCERN] D1 reverses the parent's stall-first order without saying so

150 orders entries by part first, then by what they stall. The architecture (project-documents/user/architecture/320-arch.stand-in.md:227) and the slice plan (project-documents/user/architecture/320-slices.stand-in.md:122) both say entries that stall more come first, with the parts kept apart. The design does not record the reversal. Two fixes are possible: order by stall within each heading, which keeps both rules, or record the departure and its reason. The page also sorts by kind in `rowsOf`/`isBefore` (page/src/needs-you/rows.ts:49-67), and the CLI's `KIND_WORDS` (src/amoeba/cli/render/needs_you.py:46-52) needs a `case` word. 442 says the page works out none of the order, so the design should name those two pieces of code.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D1 reverses the parent's list order, and the walkthrough says something else" (project-documents/user/slices/324-slice.needs-you-by-question.md:150)

Line 150 sorts by `part` first, then by what stalls. The plan (`320-slices.stand-in.md` line 122) says "Entries that stall more come first", and the architecture (line 227) says "Those come first in that order". Under D1, a stalled paused run sits under "Only you can do", below every "You decide" entry. The walkthrough (line 623) says "Questions by part, those that stall a run or a session first", which reads as stall-first. Fix: pick one order. If it is parts-first, say in D1 that this departs from the plan and why.

### [CONCERN] D5 misstates the parent plan and asks for documents that already agree with it

219 says the plan "said that an answer from any of the three is his words and a grant," and that "the plan and the architecture are changed to say this." The plan says the opposite. Its 324 entry (320-slices.stand-in.md:123) makes a page answer his words and says a CLI or MCP answer "is passed on as his decision and grants nothing." The architecture already says the same (320-arch.stand-in.md:168). Delete the misquote and the request for document changes. The rule as D5 states it already matches the parent.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D5 says the plan made terminal answers grants, but the plan says the opposite" (project-documents/user/slices/324-slice.needs-you-by-question.md:219)

The plan's 324 entry already says a CLI or MCP answer "is passed on as his decision and grants nothing, since any agent could run that command for its own question" (`320-slices.stand-in.md` line 123). The architecture already says so (`320-arch.stand-in.md` line 168). The sentence claiming otherwise is wrong, and it asks the writer to change two documents that need no change. Fix: delete the sentence.

### [CONCERN] Walkthrough steps 5 and 6 leave a step to a person, or give no command

- **Step 5** says "open its address." `amoeba view` takes `--no-open` (pinned in tests/test_contract_docs.py:756), so it opens the page by default. The implementing agent can load the page with the browser tools in tests/browser, which the same step already uses.
- **Step 6** says "set `case_open_days: 1`" with no file or command. With `AMOEBA_HOME` set, the config is `$AMOEBA_HOME/config.yaml` (src/amoeba/config/home.py:44-45). Give the command the agent runs.
- **Step 9:** `cf project rm` and `cf project list` are external tools. I could not run them in this review, so they are unverified.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Walkthrough step 5 hands opening the page to a person" (project-documents/user/slices/324-slice.needs-you-by-question.md:505)

"In a second terminal ... `"$A" view`, and open its address" is written as a manual step. The agent can run `"$A" view` in the background, read the address it prints, and open it with the `tests/browser` tools, as step 5 already does for the press. If the sign-in makes that impossible, the design should say so. Fix: rewrite the step as commands the agent runs.

### [FAIL] Page answers and page messages have no conversation, so the check never sees them

D6 says the terms, the check and the "he wrote since the case opened" rule take the page's answers and messages by conversation (230, 241, 243). A page-written record has no session. `INSERT_PAGE_WORDS` leaves `session_id` out (src/amoeba/store/sql_said.py:34-38), and the migration CHECK for `source = 'page'` requires it to be NULL (src/amoeba/store/schema/025_user_messages.sql:145-147). Therefore:

- `case_grants._records` keeps only records with `record.session_id == conversation` (src/amoeba/operations/steps/case_grants.py:82-85). A page answer never reaches `Facts.said`, and `confirm` returns `no_record`.
- `SELECT_SAID_OF_SESSION` and `SELECT_FIRST_SAID_SINCE` filter on `session_id = ?` (src/amoeba/store/sql_said.py:44-54). `terms.said`, the page messages, and the "wrote since" check never see page rows.

The design names no link from a page record to a conversation. It would have to go through `cases.closed_said` for an answer and `messages.to_session` for a message, mapped to a conversation through the rule in the next finding. D6 and the store queries it changes need to say so.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A page message does not close an open case, though the state table says "his next message in that session"

The state table (123) closes a case as `he_wrote` on "his next message in that session." D6 (241) counts page messages only as stops for the check. The close path reads transcript records by `session_id` (src/amoeba/operations/steps/cases.py:261-269 via `first_said_since`; src/amoeba/operations/steps/said.py:49 via `close_cases`), so it never sees page messages. The case stays listed as "that session waits" after the session has been told something. The design must either say that page messages close a case, which needs the conversation link from the first finding, or say that they do not, and why.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A notice has no read state, yet it is "read" and would repeat on every `inbox` call

128 says a notice "has no state. It is read, and pruned at `prune_after_days`." Nothing records that a notice was read. `inbox` shows a session's user messages while they are open (src/amoeba/operations/inbox.py:117-146), so a state-less notice would appear on every call for 30 days. The `answered` notice says to act on the decision (255), so a repeat can make the agent act twice. The design needs a read point, such as a delivery with a `since` cursor, or an acknowledged state, and it must say how the notice ends. Pruning also needs its own statement: `prune_notes` deletes only `kind = 'note'` (src/amoeba/store/notes.py:115-122; src/amoeba/store/sql_messages.py:63-64), so "pruned as a note is" is not enough.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The notice push would raise in the channel builder

257 gives the push line as `notice, sent by Amoeba`. `channel_event._entry` (src/amoeba/mcp/channel_event.py:60-74) gives the user-message wording only for `MessageKind.USER`. Any other row with no counterparty raises `ValueError`. A notice has no sender, so it would raise. The builder needs a notice wording, as `_USER_MESSAGE_WORDS` already does for user messages, and a test in tests/mcp_server/test_channel_event.py. The row's kind is decoded in src/amoeba/store/push_reads.py:47.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Migration 030 leaves the notice branch, the notice's event, and the CHECK rewrites unspecified

- **`messages`:** the `user` branch of the CHECK (src/amoeba/store/schema/025_user_messages.sql:62-69) requires `said_id`, `said_entry_uuid`, `expires_at`, `to_session` and `to_machine`, and forbids `from_member` and `subject`. A notice has none of the said or expiry columns, so a `notice` branch must be written.
- **Event:** 351 says a notice has "its event," but the only column added is `case_id`. Name where the event is stored.
- **`cases`:** the CHECKs in src/amoeba/store/schema/029_case_orders.sql:52-65 allow `closed_reason` only as `he_wrote` or `aged`, and tie `closed_said` and `closed_words` to `he_wrote`. The new values and the `closed_said` rule need a rewritten CHECK.
- **Meaning of `closed_words`:** 349 says `closed_words` are his words for `answered`. D5 (217) says a terminal answer is not his words. The two must be reconciled.
- **Pinned lists:** tests/store/test_vocabulary_pinning.py:63-84 must gain the new columns (`cases.needs`, `cases.closed_via`). tests/store/test_schema_holds_no_mirrored_state.py pins every column under a reason, so each new column needs a reason in the store contract.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The load target assumes a facts-only read that the stored data does not give

`looked_at` carries name, known and fact (306), and the load target assumes reading 4,000 facts (444). But `cases.look_ups` stores each look-up whole, including its answer of up to 2,000 characters (src/amoeba/look_ups/models.py:25). `look_ups_of` reads the whole column (src/amoeba/store/case_look_ups.py:30-43). A list of 200 cases with 20 look-ups each at the answer limit is about 8 MB of JSON per read, far above the 16 ms the design quotes. The design must name the projection (for example `json_each` over the column, taking name, known and fact only) and the load test must time that statement.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `told` is a second definition of an existing rule

`Writing` (src/amoeba/operations/session_models.py:67-75) already has `TOLD_AT_ONCE`, `WHEN_IT_CHECKS` and `BEHIND`. `session_view._writing` (src/amoeba/operations/session_view.py:162) computes them from `differs_from_hub` and `push_confirmed_at`. D4's table gives the same three meanings under different names (`at_once`, `when_it_checks`, `behind`), plus `ended`. Two rules would drift apart, and the page would show two wordings for one fact. Reuse `Writing` with an `ENDED` member, and state that one function computes it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Proportionality: several parts restate or duplicate what the slice needs

- The `told` table in D4 (203-212) should go, as the `Writing` finding says.
- D8 (263-278) adds an `answered` / `in_session` split and a seven-row table. The plan asks for three counts "each day" (320-slices.stand-in.md:127). Keep the three counts and the newest period, or seven-day totals, and drop the split.
- Data Flow (104-115) and State Management (117-128) restate the D2, D4, D5 and D7 decisions. Keep each rule in one place.
- Technical Scope (53-68) and Value (47-51) restate the plan's entry. Keep only what the slice adds.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A terminal answer lets the asking agent decide product direction, scope, taste or destruction

D5 (lines 221-225) lets an agent answer its own question with `amoeba answer case:N` or over MCP, and the session then acts on it. The `answered` notice (line 255) says the answer "allows no guarded action that needs their own words". But `his_alone` and `destroy` need "his answer to this very case" (architecture lines 148-149; `guarded_actions.py:79-80`), not "words". A terminal answer is never that, but the notice's wording does not clearly exclude these actions. The only guard left is the agent following the text. Fix: the notice and the tool description should say a terminal or MCP answer allows none of the guarded actions, naming `his_alone` and `destroy`. D5 should also limit the session's use of it to choices inside asked-for work.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A stale session's answer is recorded but never delivered, and its window is then hidden

`ended` means "No live session" (line 210). Liveness is a heartbeat within `session_stale_seconds` (`store/sql_sessions.py:15`). A laptop that sleeps stops heartbeating while its newest report still says `waiting`. An answer on the page then closes the case as `answered`, and no message is written, since that happens only for a live session (line 112). When the session wakes, D2 hides it, because the case closed as answered after its last non-waiting report (line 160). The agent waits on a question the PM has already answered, and the list shows nothing. Fix: write the message for a session whose conversation is still open (newest report `waiting`) as undelivered, the way 386 handles a session that ends. Or keep the case open until the session next reports. Use "ended" only when the session has ended. Add a Test Cases line for this.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `told` has no precedence, so a session on an old door can be told "now"

D4 lists `at_once` (live with confirmed push) above `behind` (another door) without an order (lines 207-209). A session whose tick is refused for its door version is kept live, with its heartbeat and push-confirmed time (`steps/session.py:170-201`; `hub/calls.py:317-328`). Its open messages are closed, because it will never read them. So a session that confirmed push before the upgrade gets "The session is told now", which is false. Fix: test the door version before push, and state the order in D4. Test Cases has no line for `behind`; add one.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Aging is applied on read, but D2's hide and the notice use only what the sweep has stored

`status_at` closes a `for_pm` case whose `closes_at` has passed, on every read (`store/cases.py:6`, `136-147`). The sweep records that closure, and it runs only from `said` (`steps/said.py:28`), `case_open` (`steps/cases.py:89`) and the message sweep (`store/message_sweep.py:59`). Until one of them runs, the list drops the case, but a D2 check on the stored closure still shows its session as waiting with no case, and no `aged` notice goes out. Success criterion line 428 ("the entry is gone at the next read, its session with it") fails in that window. Fix: state that D2 and the notice use the same read-time rule as `status_at`, and say when the notice may be late.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D6 says a page answer counts as "he wrote" and also that it closes only its own case

Line 243 says the hub's "he wrote since the case opened" rule counts answers from the page. Case 6 in the test at line 573 was opened before that answer, so the first clause closes it as `he_wrote`. The test says it is not closed. The second sentence of line 243 ("closes that case only") agrees with the test. Fix: say that a page answer counts for the check's `wrote_since` and does not close other cases, or change the test.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Page answers beyond the 20-record window drop out without `words_left_out`

`terms.said` holds page answers "under the same limit of 20" (line 230). A page answer outside the newest 20 reaches neither the check's records nor its transcript words (`check_input.py:128-150` shows transcript entries only). Only page messages set `words_left_out` (line 241). A "no, don't" typed as an answer that falls outside the window does not withhold an earlier grant. The check model reads stops from what it is shown (`check_reply.py:120-161`). Fix: set `words_left_out` when page answers exceed the window too, and add a Test Cases line.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D9 replaces the parent's measurement bar with a weaker one

Architecture lines 237-240 set the bar at three runs of each order-bearing entry, zero wrong orders, and no rise in needless questions. Its reason is that "one run of a model proves little". Line 285 uses one run and allows a rise of up to two, averaged over a rerun. Line 289 also puts a run at about $25, against the architecture's roughly $10 for a sample, with no reason given. Fix: adopt the parent's bar, or record the change and its reason in the plan's notes as a decision.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The slice carries more than its plan entry asks for

The plan's measure is three things (`320-slices.stand-in.md` line 127), at effort 3 (line 142). D8 adds `answered` and `in_session` (lines 272-273) and a seven-period table in the CLI (line 278). Line 327 adds an `amoeba_notice` key that nothing defines. Line 329's `page_messages_more` names the fact that line 241 calls `words_left_out`. There are also repeats: Value (49-51) restates the Overview, Data Flow (106-115) repeats D4's steps, and the replay bar appears in D9, Success Criteria (437) and walkthrough step 10 (553). Cut the two extra counts and the table, or justify them in the plan's notes. Define or drop `amoeba_notice`. Use one name for the flag. Delete the repeats.

Reviewer: haiku-xhigh, run 2

### [NOTE] `took_recommendation` counts a terminal `--recommended`, though D8 says it counts presses only

276 says `took_recommendation` "counts presses only." 347 sets it for any `answered`, and walkthrough step 4 (503) expects a CLI `--recommended` answer to count as "1 taken as recommended." An agent answering its own case with `--recommended` would then count as him taking the recommendation. Count only page presses, or say what a terminal `--recommended` means.

Reviewer: haiku-xhigh, run 1

### [NOTE] The measure drops overrules, which the architecture includes

278 defers overrule counts to 327. The architecture's measure (project-documents/user/architecture/320-arch.stand-in.md:229) includes overrules, while the plan's 324 entry does not. The design follows the plan, which is the narrower reading for this slice. Record the difference against the architecture so that 327 picks it up.

Reviewer: haiku-xhigh, run 1

### [NOTE] Some words are Amoeba's own, though the text came from a model or an agent

A pressed recommendation is stored as his words (194), and the check later treats those words as his. He did press, and the page shows the recommendation beside the button, which is reasonable. The design should say the whole recommendation is shown before the press, so the grant rests on what he saw. A terminal answer's words may come from an agent, and the notice then says they were "passed on as the user's decision" (255). The architecture says Amoeba "never writes as him" (320-arch.stand-in.md:59). Say in the notice that the words came from the CLI or MCP caller.

Reviewer: haiku-xhigh, run 1

### [NOTE] The answer length cap applies to the page only

199 gives 1 to 4,000 characters, "as a message from the page." The CLI and MCP path has no cap: `AnswerRequest.text` is only `NonBlank` (src/amoeba/operations/answer.py:52-61). Add a test line for each door, or state that the cap is for the page only.

Reviewer: haiku-xhigh, run 1

### [NOTE] A case with no member needs a branch before the list reads its member

`cases.member_id` is nullable, and `_member_id` returns None outside a member's directory (src/amoeba/operations/steps/cases.py:123-130). `ShownMembers.of` takes a member id and raises for a missing row (src/amoeba/operations/needs_you_members.py:29-43). Test line 571 covers the outcome, not the code path. Name the branch.

Reviewer: haiku-xhigh, run 1

### [NOTE] The server's instructions live in `mcp/instructions.py`, not `mcp/server.py`

`INSTRUCTIONS` is defined in src/amoeba/mcp/instructions.py:8. `server.py:182` only passes it on. Name the right file.

Reviewer: haiku-xhigh, run 1

### [NOTE] Contract tests pin specific sentences and fields the design changes

docs/cli-contract.md:2084 says "it is 13 since slice 323." tests/test_contract_docs.py:642-645 requires "it is 14 since slice" once the door moves to 14. The same file requires `UserMessageView`, the needs-you result and entry fields, and the answer rejection values to be named in backticks (lines 454-470, 605-616). Name the sentence and the fields in the contract update.

Reviewer: haiku-xhigh, run 1

### [PASS] Migration numbering and the schema version are consistent

Migration 029 is the newest, 030 is free, and `EXPECTED_SCHEMA_VERSION` is 29 (src/amoeba/store/migrations.py:25). The design's 29 to 30 and the test file names follow the existing pattern (tests/store/schema_28.py, tests/store/test_migration_029.py).

Reviewer: haiku-xhigh, run 1

### [PASS] The named functions and config keys exist

`session_of`, `confirm`, `Facts`, `check_input`, `insert_user_message`, `write_delivery`, `record_page_words`, `QUESTION_WRITES` and `UserMessageView` all exist as named. So do `session_stale_seconds`, `case_open_days`, `case_keep_days`, `said_keep_days` and `prune_after_days` (src/amoeba/config/starter_config.yaml; src/amoeba/config/user_config.py). The `cases_opened` index exists (src/amoeba/store/schema/027_cases.sql:61). Only `session_of`'s behavior is wrong, as the finding above says.

Reviewer: haiku-xhigh, run 1

### [PASS] Every caller of the case sweep has the staleness value the aged notice needs

`sweep` takes `stale_seconds` (src/amoeba/store/message_sweep.py:31-59). `case_open` has the config (src/amoeba/operations/steps/cases.py:87-89), and `said_record` has the config (src/amoeba/operations/steps/said.py:25-28). So the design's claim that "each of its callers has" the value holds.

Reviewer: haiku-xhigh, run 1

### [PASS] The replay flags, the limits and the load figures match the code

The replay accepts `--sample`, `--model`, `--check-model`, `--seconds`, `--judge-cost`, `--max-cost` and `--compare` (src/replay/commands.py:62-113). The 4,000-character body cap, the 200-character report line, the 20-record list, the 20 look-ups, the 200-character fact and the 50 sessions in the load test all match the design's numbers. The check runs only on a `settled` verdict (src/amoeba/operations/steps/cases.py:209-214), so D3's "the check does not run on `for_pm`" is correct.

Reviewer: haiku-xhigh, run 1

### [NOTE] The destroy and `his_alone` grant follows the architecture's "next case", not the plan's "that very case"

The plan (line 123) says a page answer "is his answer to that very case for the grants". The architecture (line 168) says it "holds for the next case of that session", and D6 follows the architecture. A case closes when answered, so "that very case" could never grant. Name the choice in D6 so the plan can be corrected.

Reviewer: haiku-xhigh, run 2

### [NOTE] "The case just before this one" is not defined

Define "just before" as the order of `opened_at, case_id` within the conversation. The sentence "With no case in between, the second question is the first one again" needs an example, or a Test Cases line.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `aged` notice text fixes "7 days", but the count should be the case's own

Compute the day count from the case's own length (`closes_at` minus `opened_at`), not a fixed 7. The starter default is 7 (`config/starter_config.yaml:33`), but the walkthrough sets 1.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 6 says "set `case_open_days: 1`" without a file or an edit

With `AMOEBA_HOME` set, the config is `$AMOEBA_HOME/config.yaml` (`config/home.py:45`, `175`). Say so, and say whether the sweep must run after the edit. The step's `UPDATE` also ages the `nothing` case from step 3, which is harmless but should be noted.

Reviewer: haiku-xhigh, run 2

### [NOTE] Migration: the `CHECK` rewrites are not named

`029_case_orders.sql:63-64` ties `closed_said` and `closed_words` to `he_wrote` only. The `messages` `CHECK`s (`025_user_messages.sql:21`, `48-60`) allow a `note` only with a sender. The rebuild must rewrite them for `answered`, `dismissed` and `notice`. Say so, so the migration test covers them.

Reviewer: haiku-xhigh, run 2

### [NOTE] Test pins not named: the JSON baseline and the per-schema start test

`tests/test_json_unchanged_269.py` compares `status -j` byte for byte with captured baselines, and its `_needs_you` helper writes entries out by hand (lines 62-100, 191-193). The new keys and order change it. `tests/hub/test_schema_28_start.py` is the per-schema start test that 030 would follow, and no `test_schema_29_start.py` is named. Line 445 covers these in general. Name them.

Reviewer: haiku-xhigh, run 2

### [NOTE] `closed_words` holds the agent's text for a terminal answer under the label "his words"

Line 349 says `closed_words` are his words for `answered`. D5 (line 217) says a terminal answer is not recorded as his words. For a terminal answer, store the text as a copy under the door it came through, and label it that way in `activity`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Page answers are placed "by time" against a transcript described as having no times

Line 230 says the transcript "does not" say when a page answer came. But transcript entries carry `written_at` (`check_input.py:61`). Say how the placement uses it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The dependency list differs from the plan

The design lists 383 and 386 as prerequisites (lines 74-75). The plan lists [320, 322, 323] (`320-slices.stand-in.md` line 139). Both are merged, so nothing is blocked. Align the plan with the real dependencies.

Reviewer: haiku-xhigh, run 2

### [NOTE] Some walkthrough commands and figures cannot be checked here

I had no shell, so I did not run `cf init --lite` (line 475), `cf project rm` or `sq runs list --all` (lines 539-540), or the replay (546-553). The replay run id `20261229T224438Z` and the figures (38 hand-offs, about 13, the $400 cap under standing answer 7, 16 ms) live on the PM's machine. Verify them before relying on them.

Reviewer: haiku-xhigh, run 2

### [PASS] Most code references check out

Confirmed in code: `insert_user_message`, `record_page_words` and `write_delivery`, which `write_to_session` uses (`write_to_session.py:28-167`); `confirm` and `Facts` (`grants.py:171`, `205`); `check_input` (`check_input.py:76`); `session_of` (`sql_activity_columns.py:37`); `EXPECTED_SCHEMA_VERSION` 29 and `DOOR_VERSION` 13 (`migrations.py:25`, `wire/times.py:13`); `cases_opened` (027, 029); the config keys (`user_config.py`); `MAX_CALL_SECONDS` 2.0 (`tests/load/door_load_support.py:48`); `SAID_LIST_LIMIT` 20 (`said_models.py:34`); `MessageKind` and `CaseClosedReason` (`vocabulary.py:91`, `case_values.py:80`); the replay flags (`src/replay/commands.py`); `amoeba-mcp` (`pyproject.toml:20`). The sweep's three callers all have config or `stale_seconds`. The hub takes a pre-migration backup (`hub/start.py:183-190`), and "Go back a version" exists in `hub-setup.md`. The exception is `can_grant`, which is in `guarded_actions.py`, not `grants.py` (see the FAIL above).

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 31606 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 184
- Tokens — prompt / cached / cache write / completion / reasoning: 18584916 / 17950416 / 634322 / 359151 / not computed
- Duration: 1520.4 s
- Cost: $2.18
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
