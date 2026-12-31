---
docType: review
layer: project
reviewType: tasks
slice: needs-you-by-question
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/324-tasks.needs-you-by-question.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: fc242a6c16f6da8ec897268b72779edd1d00761c
reviewedBlob: 4a47a1f4edf4f4c206b037bde1021da3fdb7aedc
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/324-tasks.needs-you-by-question.md"
    chars: 35829
    sha256: 8daef5a87420358df3dff5572c2b30a3c212eda7860301b8dc5696dee4192b5d
    whole: true
  - key: against
    path: "project-documents/user/slices/324-slice.needs-you-by-question.md"
    chars: 48569
    sha256: 0b8a13124570749e12090f1c82d8ca39e600127791862388c2af56cb3ecd59e8
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "tests/load/case_load.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/operations/grants.py"
  - "src/amoeba/operations/guarded_actions.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/store/case_ends.py"
  - "/Users/manta/.claude/projects/-Users-manta-source-repos-manta-amoeba/952afa73-98dd-492d-a8a3-8758cdc37a65/tool-results/toolu_01UUFjogiBCmEJFYJevqPfaZ.txt"
  - "page/src/needs-you/rows.ts"
  - "page/src/needs-you/words.ts"
  - "tests/operations/test_needs_you_runs.py"
  - "src/replay/commands.py"
  - "src/replay/prompts_hash.py"
  - "tests/browser/session_client.py"
  - "src/amoeba/operations/steps/said.py"
  - "docs/cli-contract.md"
  - "src/amoeba/operations/write_to_session.py"
  - "page/src/data/constants.ts"
  - "tests/cli/test_needs_you_cli.py"
  - ".github/workflows/ci.yml"
  - "scripts/run_tests.py"
  - "src/amoeba/store/schema/029_case_orders.sql"
  - "src/amoeba/store/schema/025_user_messages.sql"
  - "src/amoeba/operations/session_view.py"
  - "src/amoeba/operations/session_models.py"
  - "src/amoeba/operations/needs_you.py"
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/operations/inbox.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/operations/message_sweep.py"
  - "src/amoeba/operations/dismiss.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/operations/page_calls.py"
  - "src/replay/run.py"
  - "tests/operations/test_grants.py"
  - "tests/operations/test_guarded_actions.py"
searches:
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/store/schema_*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/store/test_migration_*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/hub/test_schema_*_start.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/browser/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files .github/workflows/*.y*ml in /Users/manta/source/repos/manta/amoeba"
  - "list_files scripts/run_tests.py in /Users/manta/source/repos/manta/amoeba"
  - "grep load|run_tests|pytest in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep load|all|tests/ in /Users/manta/source/repos/manta/amoeba/scripts/run_tests.py"
  - "grep MAX_CALL_SECONDS|CASE|case|200|5000|5_000 in /Users/manta/source/repos/manta/amoeba/tests/load/case_load.py"
  - "grep CASE_COLUMNS|def case_from_row|row\\[\\d+\\]|case_from_row in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep SELECT_MESSAGE\\b|def message_from_row in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _CARRIED|class PmMessage|own_ids in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def sweep_cases|sweep_cases\\(|def sweep\\b|def sweep\\(|def sweep_due|def prune_notes|def prune_\\w+ in /Users/manta/source/repos/manta/amoeba/src"
  - "grep installed_state_home|def adopt|cases\\.machine|to_machine in /Users/manta/source/repos/manta/amoeba/src"
  - "grep UPDATE cases|cases SET|machine in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep CASE_COLUMNS|def case_from_row|row\\[\\d+\\] in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/cases.py"
  - "grep CASE_COLUMNS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class Writing|def _writing|Writing\\b.*=|def session_of|def read_verdict|class Judgement|def _as_shown|def judge_hand_off|def clean_line|CASE_TEXT_MAX_CHARS\\s*[:=]|class CaseSettleRequest|def _settle|def leave_case|DOOR_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep decisions|DECISIONS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_case.py"
  - "grep decisions|stopped|STOPPED in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class NeedsYouKind|_entry_order|def needs_you_in|KIND_WORDS\\s*[:=]|class CaseClosing|CLOSED_WORDS|WRITING_WORDS|def isBefore|function isBefore|askedOf|pauseKey|documentFor|QUESTION_WRITES|def page_words|page_words|first_said_since|def case_open|cases_opened|def status_at|def looked_at in /Users/manta/source/repos/manta/amoeba"
  - "grep class CaseNeeds|class CaseClosedReason|class CaseReason|class MessageKind|class NoticeEvent|class CaseState\\b|class CaseEntryPoint in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SELECT_MESSAGE\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_messages.py"
  - "grep DOOR_VERSION|door_version|13 in /Users/manta/source/repos/manta/amoeba/tests/wire/test_times.py"
  - "grep door version 13|version 13|DOOR_VERSION|door version in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep DESTROY|HIS_ALONE|his_alone|destroy in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep KeyError|_CARRIED|NOT_ENOUGH|not_enough in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep NeedsYouKind|KIND_ORDER|_entry_order|needs_you_in in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep MessageKind|CaseClosedReason|CaseReason\\.|CaseState\\. in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep Writing\\.|_writing|session_view in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep tool|description|instructions in /Users/manta/source/repos/manta/amoeba/tests/mcp_server"
  - "grep DESTROY|HIS_ALONE|his_alone|destroy in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DESTROY|HIS_ALONE|destroy|his_alone in /Users/manta/source/repos/manta/amoeba/tests/operations"
  - "grep NeedsYouKind|KIND|kind|order|waiting|session in /Users/manta/source/repos/manta/amoeba/tests/operations/test_needs_you_placing.py"
  - "grep def test_|NeedsYouKind\\.SESSION|waiting|Session in /Users/manta/source/repos/manta/amoeba/tests/operations/test_status_needs_you.py"
  - "grep NeedsYouKind\\.SESSION|NeedsYouKind\\.QUESTION|kind == \"session\"|\"session\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def test_.*(order|sort|kind)|NeedsYouKind\\.|_KIND|KIND_ in /Users/manta/source/repos/manta/amoeba/tests/operations/test_needs_you.py"
  - "grep order|before|after|\\[.*NeedsYouKind\\..*,.*NeedsYouKind\\.|SESSION|kind in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files page/src/{needs-you,answer,message,activity,session,data}/**/*.test.{ts,tsx} in /Users/manta/source/repos/manta/amoeba"
  - "list_files page/fixtures/*.json in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/{operations/needs_you_rig.py,hub/page_rig.py,stand_in_turn.py,looking_claude.py,test_stand_in_turn.py,operations/test_stand_in.py,operations/test_stand_in_judge.py,operations/test_stand_in_said.py,operations/test_check_input.py,operations/test_write_to_session.py,operations/test_case_steps.py,\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep def without_migration_\\d+|without_migration_029|without_migration_028 in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "list_files src/amoeba/operations/{served_runners.py,served.py,shown_commands.py,page_calls.py,write_to_session.py,answer.py,dismiss.py,inbox.py,message_results.py,stand_in_instructions.md,stand_in_said.py,stand_in_judge.py,stand_in_check.py,check_instructions.md,stand_in_prompt.py,case_models.py,steps/case_gra\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep add_argument\\(\\s*\"--(sample|model|check-model|seconds|judge-cost|max-cost|compare|continue)\"|\"--(sample|model|check-model|seconds|judge-cost|max-cost|compare|continue)\"|\"(run|show|continue)\" in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep def prompts_hash|prompts_hash in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION\\s*[:=]|SAID_TEXT_MAX_CHARS\\s*[:=]|LOOK_UPS_MAX\\s*[:=]|MAX_CALL_SECONDS\\s*[:=]|STOP_SECONDS\\s*[:=]|def find_client_process in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/replay/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep instructions|\\.md|def |_HASH|sha|hash in /Users/manta/source/repos/manta/amoeba/src/replay/prompts_hash.py"
  - "grep prompts_hash|PROMPTS_HASH|[0-9a-f]{64} in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def run_answer|deadline|def dismiss|door|def answer|DismissRequest|AnswerRequest in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep replaces|def write_to_session|insert_user_message|write_delivery|sweep in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/write_to_session.py"
  - "grep def _entry|counterparty|user|kind in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/channel_event.py"
  - "grep REFERENCES\\s+(cases|messages)\\b|REFERENCES\\s+\\w+\\s*\\(\\s*case_id|REFERENCES\\s+\\w+\\s*\\(\\s*message_id|FOREIGN KEY.*(cases|messages) in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep CREATE (TRIGGER|INDEX|TABLE)[^\\n]*(cases|messages)\\b|CREATE TRIGGER in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/029_case_orders.sql"
  - "grep CREATE TRIGGER|CREATE INDEX|CREATE TABLE|REFERENCES in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/025_user_messages.sql"
  - "grep add_argument\\(\\s*\"--(reply|worked|question|recommend|needs|say|end|mode|live)|add_parser\\(\\s*\"(end|say|live|answer|answer_for_pm)\"|\\\"(say|end|live)\\\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def agent\\(|def find_client_process|find_client_process|def start|Popen|contained_popen in /Users/manta/source/repos/manta/amoeba/tests/browser"
  - "grep Go back a version|back a version|## .*[Bb]ack|upgrade|Upgrade in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep heading|order|Session|kind|waiting|closed|Closed|Answer|Dismiss|rows|entry in /Users/manta/source/repos/manta/amoeba/tests/browser/test_needs_you_page.py"
  - "grep Closed|closed|CLOSED|words|Words in /Users/manta/source/repos/manta/amoeba/tests/browser/test_cases_page.py"
  - "list_files page/src/{data/*.ts,needs-you/*.tsx,answer/*.tsx,activity/case*.ts*,message/WriteToSession.tsx} in /Users/manta/source/repos/manta/amoeba"
  - "grep doorVersion|door_version|DOOR|\"Writing\"|enum Writing|Writing\\s*=|export enum NeedsYouKind|export enum CaseClosedReason|WaitingWorkKind in /Users/manta/source/repos/manta/amoeba/page/src/data/constants.ts"
  - "grep class InboxResult|class UserMessageView|class CaseOpenReply|class CaseOpenRequest|def _left\\b|def _left\\(|class AskedQuestion|export type AskedQuestion|export interface AskedQuestion|terms|def case_settle|class CaseSettleOutcome in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/{mcp/tools.py,mcp/instructions.py,store/said.py,store/sql_said.py,store/sql_activity_columns.py,store/sql_cases.py,store/cases.py,store/case_values.py,store/vocabulary.py,store/sql_messages.py,store/messages.py,store/user_messages.py,store/adoption.py,store/deliveries.py,operations/case_m\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep NeedsYou|needs_you|needs-you|WAITING|SessionState\\.WAITING in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def test_.*(waiting|session|question) in /Users/manta/source/repos/manta/amoeba/tests/operations/test_needs_you.py"
  - "grep 12_000|12000|MESSAGE_MAX_CHARS\\s*[:=]|REQUEST_MAX_CHARS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep malformed|MALFORMED|\":\" in|colon|split\\(\":\"\\)|startswith\\(\"user:\"\\)|\"user:\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep def reply\\b|def reply\\(|def parse_message_id|def message_id|_ID_PATTERN|ID_RE|re\\.compile\\(.*user|startswith\\(.user|user: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep union|discriminated|z\\.enum|kind|Writing in /Users/manta/source/repos/manta/amoeba/page/src/data/needs-you-schemas.ts"
  - "grep order|before|after|rowsOf|isBefore|kind|Kind in /Users/manta/source/repos/manta/amoeba/page/src/needs-you/needs-you.test.tsx"
  - "grep CREATE TABLE\\s+\\w+|CREATE TABLE (IF NOT EXISTS )?\\w+ in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/029_case_orders.sql"
  - "grep rebuild|Rebuild|_new|procedure in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep export (async )?function (sendAnswer|sendDismissal|documentFor)|const (sendAnswer|sendDismissal) in /Users/manta/source/repos/manta/amoeba/page/src/data/writes.ts"
  - "grep _ID_FORM|USER_ID_FORM in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/message_models.py"
  - "grep orders|look_ups in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/029_case_orders.sql"
  - "grep orders|look_ups in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_cases.py"
  - "grep EXPLAIN QUERY PLAN|query_plan|QUERY PLAN|SEARCH .* USING INDEX in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep EXPLAIN|query plan|scan|index in /Users/manta/source/repos/manta/amoeba/project-documents/ai-project-guide/project-guides/rules/sql.md"
  - "grep ^SESSIONS\\s*[:=]|SESSIONS: Final|SESSION_LOAD_SECONDS\\s*[:=]|^FULL_SESSION|NOTICE in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "list_files src/amoeba/cli/render/text.py in /Users/manta/source/repos/manta/amoeba"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/cases.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/cases.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/grants.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/case_ends.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/needs_you.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/said.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/page/src/needs-you/NeedsYouPage.tsx"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/session_view.py"
  - "grep \"(lint|typecheck|test|build)\"\\s*: in /Users/manta/source/repos/manta/amoeba/page/package.json"
  - "grep pyright|ruff in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files tests/store/schema_*.py in ."
  - "list_files tests/store/table_dump.py in ."
  - "list_files tests/load/*.py in ."
  - "list_files tests/browser/*.py in ."
  - "list_files tests/live/stand_in/*.py in ."
  - "list_files tests/hub/test_*adopt*.py in ."
  - "list_files tests/hub/page_rig.py in ."
  - "list_files tests/mcp_server/test_channel_event.py in ."
  - "list_files tests/mcp_server/test_tick.py in ."
  - "list_files tests/store/test_message_sweep.py in ."
  - "list_files tests/wire/test_times.py in ."
  - "list_files scripts/run_tests.py in ."
  - "list_files .github/workflows/* in ."
  - "grep EXPECTED_SCHEMA_VERSION\\s*[:=]|^DOOR_VERSION|DOOR_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep class CaseNeeds|class CaseClosedReason|class MessageKind|NOTICE|class NoticeEvent|CaseReason\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep CASE_COLUMNS|def case_from_row|SELECT_MESSAGE\\b|def message_from_row in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _CARRIED|BY_REPLY|class Facts|def _missing in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class PmMessage|def sweep_cases|def sweep\\b|def sweep_due|def prune_notes|def sweep\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep sweep_cases\\(|sweep_due\\(|prune_notes\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep def _writing|class Writing\\b|class Writing\\(|ENDED|_entry_order|def needs_you_in|class NeedsYouKind|class InboxResult|class AnswerRequest|class DismissRequest|def run_answer|class UserMessageView|def own_ids|own_ids\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class Judgement|def read_verdict|def judge_hand_off|def clean_line|CASE_TEXT_MAX_CHARS|def _as_shown|class CaseSettleRequest|def _settle|def leave_case|def session_of|def prompts_hash|QUESTION_WRITES|class CaseClosing|CLOSED_WORDS|KIND_WORDS in /Users/manta/source/repos/manta/amoeba"
  - "grep pauseKey|documentFor|WRITING_WORDS|isBefore|askedOf|AskedQuestion|CLOSED_WORDS|case-words|KIND_WORDS in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep MAX_CALL_SECONDS|def find_client_process|STOP_SECONDS|def contained_popen|def installed_state_home|def without_migration|def agent\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def installed_state_home|def contained_popen|MAX_CALL_SECONDS\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep case_keep_days|case_open_days|session_stale_seconds|said_keep_days|prune_after_days in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep def find_client_process|find_client_process in /Users/manta/source/repos/manta/amoeba"
  - "grep case_keep_days|case_open_days|session_stale_seconds|said_keep_days|prune_after_days in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep WORDS|KIND|Writing|CLOSED|CaseClosed|NEEDS in /Users/manta/source/repos/manta/amoeba/tests/test_page_vocabulary.py"
  - "list_files tests/operations/{needs_you_rig,test_needs_you,test_needs_you_order,test_needs_you_cases,test_case_steps,test_case_models,test_stand_in,test_stand_in_judge,test_stand_in_said,test_check_input,test_grants,test_guarded_actions,test_case_grants,test_write_to_session,test_every_case_exits,test_page_word\u2026 in ."
  - "list_files tests/**/{stand_in_turn,looking_claude,test_stand_in_turn,test_case_live,test_stand_in_case,test_check_input,test_case_models,test_case_steps,test_session_notices,test_case_sessions,test_cases_ends,test_adopt,test_channel_event}.py in ."
  - "list_files tests/replay_tool/*.py in ."
  - "list_files page/src/**/{needs-you-schemas,rows,NeedsYouPage,EntryHead,AnswerForm,Outcome,KeptQuestions,ThisCheckout,constants,writes,write-schemas,drafts,case-view,case-schemas,needs-you.test,case.test}.{ts,tsx} in ."
  - "list_files page/**/{needs-you-schemas,constants,writes,write-schemas,case-schemas}.ts in ."
  - "list_files page/fixtures/*.json in ."
  - "grep door|Door|def run_answer|def run_dismiss|dismiss\\(|answer\\(|QUESTION_WRITES|MCP_DEADLINE|deadline in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served_runners.py"
  - "grep dismiss|DISMISS|answer|ANSWER in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served.py"
  - "grep _entry\\b|def _entry|counterparty|user message|kind in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/channel_event.py"
  - "grep --continue|--judge-cost|--max-cost|--compare|--check-model|--seconds|--sample|\"run\"|'run' in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep add_argument\\(|--say|--end|--needs|--recommend|--reply|def main|argv|SERVER|MODE in /Users/manta/source/repos/manta/amoeba/tests/browser/session_client.py"
  - "grep add_argument\\(|--reply|--worked|def main|def end|\"end\"|worked|--question|--recommend in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep Go back a version|go back|Go back|Upgrade|upgrade in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "list_files tests/hub/test_schema_*.py in ."
  - "grep z\\.union|discriminatedUnion|z\\.discriminated|kind|NeedsYouKind in /Users/manta/source/repos/manta/amoeba/page/src/data/needs-you-schemas.ts"
  - "list_files src/replay/*.py in ."
  - "grep prompts_hash|PROMPTS_HASH|_HASH\\b|sha256|[0-9a-f]{12,} in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep prompts_hash|instructions|stand_in_instructions|check_instructions in /Users/manta/source/repos/manta/amoeba/src/replay/prompts_hash.py"
  - "grep stand_in_instructions|check_instructions|judge_input|check_input|said|PmMessage|recent_pm_messages in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep prompts_hash|prompt_hash|same_prompt|different prompt|wording in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep prompts_hash|prompt_hash|same_prompt|hash in /Users/manta/source/repos/manta/amoeba/tests/replay_tool"
  - "grep compare|baseline in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "list_files src/amoeba/{store/case_sessions,store/session_notices,store/case_measure,operations/writing,operations/case_recommendation,operations/needs_you_cases,operations/answer_case,operations/shown_commands,operations/status,operations/inbox,mcp/tools,mcp/instructions,mcp/channel_event,cli/render/needs_you,\u2026 in ."
  - "list_files src/amoeba/operations/{stand_in_instructions.md,check_instructions.md} in ."
  - "list_files {docs/store-contract.md,docs/cli-contract.md,docs/mcp-server.md,docs/hub-setup.md} in ."
  - "list_files src/amoeba/**/{stand_in_instructions,check_instructions}.md in ."
  - "list_files src/amoeba/operations/steps/{case_basis,case_grants}.py in ."
  - "grep DESTROY|HIS_ALONE|class GuardedAction|BY_REPLY|def can_grant|AUTHORIZED_BY|class Authority in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/guarded_actions.py"
  - "grep cases\\.machine|to_machine|UPDATE cases|UPDATE messages|machine = \\? in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep malformed|MALFORMED|is_message_id|message_id_pattern|_ID_PATTERN|fullmatch|split\\(\":\"\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "list_files tests/{test_contract_docs,store/test_vocabulary_pinning,store/test_schema_holds_no_mirrored_state,test_page_vocabulary,test_page_fixtures}.py in ."
  - "grep def runs_dir|def run_ids|runs/|\"runs\"|RUNS_DIR|def run_path|\\.json|sqlite in /Users/manta/source/repos/manta/amoeba/src/replay/files.py"
  - "grep ^SESSIONS|SESSIONS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep def reply|malformed|MALFORMED|split\\(\":\"|is_entry_id|def _id|colon|\":\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/reply.py"
  - "list_files /Users/manta/.local/state/amoeba/**/20261229T224438Z/run.json in ."
  - "grep class ReplyRequest|message_id|pattern|Field\\(|MESSAGE_ID|_ID in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/reply.py"
  - "grep Writing\\.|WRITING_WORDS|writing_words|Writing\\] in /Users/manta/source/repos/manta/amoeba"
  - "grep inbox|FROM messages|messages\\b.*count|assert.*messages|user_messages in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep inbox|FROM messages|assert.*messages|user_messages|case|aged|AGED|closes_at|stale in /Users/manta/source/repos/manta/amoeba/tests/store/test_message_sweep.py"
  - "grep DESTROY|HIS_ALONE|his_alone|destroy in /Users/manta/source/repos/manta/amoeba/tests/operations"
turns: 209
promptTokens: 13034517
cachedTokens: 12477906
cacheWriteTokens: 556469
completionTokens: 344275
durationSeconds: 1360.0
costUsd: 1.751633
runId: run-20261231-p456-3b21308a
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: design-conformance
    summary: "4.7 has the page order its own rows, against Technical Requirement 433"
    location: "page/src/needs-you/rows.ts:63"
  - id: F002
    severity: concern
    category: coverage
    summary: "The design's \"undelivered after the session ends\" test case has no test task"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:161"
  - id: F003
    severity: concern
    category: correctness
    summary: "7.5 leaves the two `can_grant` gates in `_missing`, so a reply can never grant `destroy` or `his_alone`"
    location: "src/amoeba/operations/grants.py:248"
  - id: F004
    severity: concern
    category: test-coverage
    summary: "Tests that D1 reverses are not noted under their task, and one breaks on the new kind"
    location: "tests/cli/test_needs_you_cli.py:136"
  - id: F005
    severity: concern
    category: coverage
    summary: "No test covers the terminal \"yes, release it\" that success criterion 424 names"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:246"
  - id: F006
    severity: concern
    category: sequencing
    summary: "3.3 says `leave_case` stores the three fields, but no task changes the store's `Judgement` or the `LEAVE_CASE` statement"
    location: "src/amoeba/store/case_ends.py:38"
  - id: F007
    severity: concern
    category: design-conformance
    summary: "The Context says \"the design allows\" a single sample run, but the design still requires one after step 3"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:610"
  - id: F008
    severity: concern
    category: scope
    summary: "Section 2 puts a migration, store, CLI, page and docs in one commit"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:126"
  - id: F009
    severity: concern
    category: proportionality
    summary: "The list's reads go into `store/cases.py`, and several grown files are already past the line guideline"
    location: "src/amoeba/store/cases.py"
  - id: F010
    severity: concern
    category: vocabulary
    summary: "The page's kind words file is not in the plan"
    location: "page/src/needs-you/words.ts:4"
  - id: F011
    severity: concern
    category: callers
    summary: "`dismiss` has no config, so its sweep cannot run"
    location: "src/amoeba/operations/dismiss.py:66"
  - id: F012
    severity: concern
    category: dry
    summary: "`close_cases_of` duplicates an existing closing"
    location: "src/amoeba/store/case_ends.py:140"
  - id: F013
    severity: concern
    category: existing-code
    summary: "The load fixture is not as task 4.8 says"
    location: "tests/load/case_load.py:65"
  - id: F014
    severity: concern
    category: test-coverage
    summary: "A pre-upgrade case is not tested as answerable"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:200"
  - id: F015
    severity: concern
    category: test-coverage
    summary: "The `answered` notice has no test"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:201"
  - id: F016
    severity: concern
    category: ci
    summary: "CI gating of the load tests is implicit"
    location: ".github/workflows/ci.yml:49"
  - id: F017
    severity: concern
    category: clarity
    summary: "\"D3's last rule but one\" refers to no rule"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:149"
  - id: F018
    severity: concern
    category: proportionality
    summary: "Sections 2 to 7 are overweight for one task file"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md"
  - id: F019
    severity: note
    category: design-conformance
    summary: "The door version moves from design step 7 to task 3.3 without a note"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:614"
  - id: F020
    severity: note
    category: coverage
    summary: "`KIND_WORDS` on the page is keyed by `NeedsYouKind`, and 4.7 does not name the file"
    location: "page/src/needs-you/words.ts:4"
  - id: F021
    severity: note
    category: wording
    summary: "\"one statement over `orders`\" names a column, not a table"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:153"
  - id: F022
    severity: note
    category: sequencing
    summary: "The load test is already gated in CI, and 10.1 leaves the gate implicit"
    location: ".github/workflows/ci.yml:49"
  - id: F023
    severity: note
    category: scope
    summary: "4.8 cuts the load's user cases from 1,250 to 200 and does not name the constants that move"
    location: "tests/load/case_load.py:73"
  - id: F024
    severity: note
    category: test-coverage
    summary: "The new MCP descriptions of `answer` and `dismiss` have no test"
    location: "src/amoeba/mcp/tools.py"
  - id: F025
    severity: note
    category: coverage
    summary: "Success criterion 422 (the same entries and order on the page) has no test that compares the page with the hub"
    location: "page/src/needs-you/NeedsYouPage.tsx"
  - id: F026
    severity: note
    category: coverage
    summary: "Integration requirement 444 (\"an open case from before the upgrade … can be answered\") is only half tested"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:163"
  - id: F027
    severity: note
    category: wording
    summary: "\"Run it, on the PM's Mac\" reads like a hand-off"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:86"
  - id: F028
    severity: note
    category: clarity
    summary: "Two functions named `answer_case`"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:113"
  - id: F029
    severity: note
    category: sequencing
    summary: "The section 7 commit range does not match its marker"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:230"
  - id: F030
    severity: note
    category: sequencing
    summary: "\"but for the line of the measure\" in 6.9"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:224"
  - id: F031
    severity: note
    category: clarity
    summary: "The activity list still labels a closed case by reason"
    location: "src/amoeba/cli/render/activity.py:211"
  - id: F032
    severity: note
    category: test-coverage
    summary: "The known-to-change tests for 7.8 are not named"
    location: "tests/operations/test_grants.py:67"
  - id: F033
    severity: note
    category: clarity
    summary: "The page has two `askedOf` functions"
    location: "page/src/session/ThisCheckout.tsx:31"
  - id: F034
    severity: note
    category: process
    summary: "A stopped run cannot be continued after its wording is mended"
    location: "src/replay/run.py:144"
  - id: F035
    severity: note
    category: verification
    summary: "Items I could not check from this session"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:545"
  - id: F036
    severity: pass
    category: process
    summary: "No task merges, pushes or opens a pull request"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:41"
  - id: F037
    severity: pass
    category: sequencing
    summary: "Each test task follows the work it tests"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:105"
  - id: F038
    severity: pass
    category: existing-code
    summary: "The code facts in the file match the code"
    location: "project-documents/user/tasks/324-tasks.needs-you-by-question.md:53"
---

# Review: tasks — slice 324

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 18 findings | $1.0058 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.7437 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 20 → 18 findings | $0.0022 |

## Findings

### [CONCERN] 4.7 has the page order its own rows, against Technical Requirement 433

`isBefore` orders by `KIND_ORDER`, then `since`. Task 4.7 (line 171) changes it to compare `part`, `stalls` and time. Technical Requirement 433 (design line 433) says the order is "written once" and that "the page works out none of them". The design's Architecture row (design line 100) asks for the same page comparison, so the design contradicts itself, and the task follows the row. That leaves two copies of D1's order, one in Python and one in the page, which will drift. Either the hub gives each entry a position or sort key that `rowsOf` uses, or design 433 is amended and the change noted under 4.7.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The page is asked to keep an order of its own" (page/src/needs-you/rows.ts:63)

Task 4.7 (task l.171) keeps `isBefore` comparing part, stalls and time. `rowsOf` uses it to place rows (`rows.ts:86`). The design says the order is written once and "The page works out none of them" (design l.433). Its Architecture row (design l.100) says `isBefore` compares D1's values. The plan carries the contradiction without resolving it. Choose one: the page compares only to place a kept form, stated as such, or the server supplies placement. Record the choice in the design.

### [CONCERN] The design's "undelivered after the session ends" test case has no test task

Design line 567 has two parts. First, the session ends after it was told and before it answers, and the message is "listed as undelivered". Second, a resend to another session with a case that is his "arrives with its question, and that case stays open". The second part is covered by 7.8 (line 245). The first is in no test list: 4.5 (lines 161–165), 6.4 (lines 208–212) and 7.8 do not name it, though 4.4 adds undelivered messages to `decide`. Add it to 4.5.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A design Test Case about an undelivered message has no task" (project-documents/user/tasks/324-tasks.needs-you-by-question.md:245)

Design l.567: the session ends after it was told and before it answers, so the message is listed as undelivered; sent again to another session with a case that is his, it arrives with its question and the case stays open. No task tests the listing. Task 4.5 (task l.161–165) and 6.4 (task l.207–212) do not name it. Task 7.8 (task l.245) has only "a message sent again to a session with a case that is his", which tests the closing and not the listing or the arrival with its question. Add it to 6.4 or 7.8.

### [CONCERN] 7.5 leaves the two `can_grant` gates in `_missing`, so a reply can never grant `destroy` or `his_alone`

`_missing` returns `NOT_ENOUGH` at line 248 when no grant kind can authorize the action, and again at line 259 when `can_grant(source.kind, action)` is false. `AUTHORIZED_BY[DESTROY]` and `[HIS_ALONE]` are the empty `_NOTHING_BEFOREHAND`, and 7.5 keeps `can_grant`, `AUTHORIZED_BY` and `Authority` unchanged (task line 241, design line 229). A `SAID` source therefore fails at line 248 before any reply rule runs. Task 7.5 says only "`_missing` … by D6". It does not say that both gates are skipped for `BY_REPLY` when `reply` is set, while they stay in force for every other action. Without that, success criterion 425 cannot pass. Name both gates in 7.5 and state the bypass.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Tests that D1 reverses are not noted under their task, and one breaks on the new kind

The rule requires each test that a named decision reverses to be noted under its task. Task 4.5 (line 165) names only `test_needs_you.py`. `test_needs_you_cli.py:136` asserts the hub's entries come out in `list(NeedsYouKind)` order, which D1 replaces. Its seed `_seed_every_kind` (lines 100–109) creates no case, so once `NeedsYouKind` gains `CASE` the assertion also fails, because no case entry exists. The page test `page/src/needs-you/needs-you.test.tsx:62` ("each kind is shown, in the hub's order") may need the same note. Add both to 4.5 and 4.7, and add a case to the seed.

Reviewer: haiku-xhigh, run 1

### [CONCERN] No test covers the terminal "yes, release it" that success criterion 424 names

Design line 424 requires that the same "Yes, release it" text through `amoeba answer` or the tool allows no release, while the page's answer allows one. Task 7.8 (line 246) tests a terminal answer only as a withhold for `destroy` and `his_alone`. The release case is untested. Add "a terminal or MCP answer of 'yes, release it' allows no release" to 7.8.

Reviewer: haiku-xhigh, run 1

### [CONCERN] 3.3 says `leave_case` stores the three fields, but no task changes the store's `Judgement` or the `LEAVE_CASE` statement

`leave_case` (case_ends.py:83) takes the store's `Judgement`, which has `decision`, `based_on`, `cost_usd`, `seconds`, `look_ups` and `orders`, and no `needs`, `question` or `recommendation`. `LEAVE_CASE` in `sql_cases.py` writes none of them either. Task 3.1 changes only the `Judgement` in `operations/stand_in.py`. An implementer following the file would not know which class to change or that the SQL must write the columns. Name the store class (or the new `leave_case` arguments) and the `LEAVE_CASE` statement in 3.3.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The Context says "the design allows" a single sample run, but the design still requires one after step 3

The Context (task line 51) says the sample runs once, after section 7, "and not after section 3 as well: the design allows it", and the Context says the decisions were "written into the design". Development Approach step 3 says "Then the sample on the new wording" (design line 610). Line 617 lets steps 3 and 6 share one run only "when they are made together", and sections 3 and 7 are not made together. The design is unchanged. The small-conflict rule requires the design text to be updated and the change noted. Either update design lines 610 and 617 to one run after the last wording change, or keep the run after step 3.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Section 2 puts a migration, store, CLI, page and docs in one commit

Section 2 has ten sub-tasks and one commit, marked at line 126. It covers the migration, the vocabularies and their pins, store functions and tests, the page's `case-view.tsx`, `case-schemas.ts`, `constants.ts` and `full.json`, `CaseClosing`, the CLI render and two contract docs. The page's vocabulary part is needed only so that `test_page_vocabulary.py` agrees with the Python enums, so it belongs with 2.3. Commit after 2.5 (schema, vocabulary and their tests), and again after 2.10. Each commit passes the suite on its own.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The list's reads go into `store/cases.py`, and several grown files are already past the line guideline

The Rules keep new files under 300 lines, and AGENTS asks for about 300 lines per source file where practical. These files already exceed it, counted as non-blank lines: `store/cases.py` 317, `operations/steps/cases.py` 293, `operations/grants.py` 281, `operations/needs_you.py` 263. The plan adds to all four: 4.3 puts the list's reads in `store/cases.py` (design line 93), 4.4 grows `needs_you.py`, 7.5 grows `grants.py`, and 7.6 grows `steps/cases.py`. Put the list reads in a new `store/case_list.py`, the `BY_REPLY` rule in its own module, and the new step code in a new module, and say so in the tasks.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The page's kind words file is not in the plan

Task 4.7 (task l.170) names `constants.ts` and `needs-you-schemas.ts` for the new `case` kind. The page's `KIND_WORDS` is in `words.ts:4`, typed `Record<NeedsYouKind, string>`. Adding `NeedsYouKind.Case` fails typecheck until that record has a `case` key. `tests/test_page_vocabulary.py:163` also pins it to the CLI's `KIND_WORDS`. Name `words.ts` in 4.7, and in the section 4 commit (task l.179).

Reviewer: haiku-xhigh, run 2

### [CONCERN] `dismiss` has no config, so its sweep cannot run

`dismiss(store, document, *, clock)` takes no config. `served.py:136` registers DISMISS without `needs_config`, while ANSWER has it at `served.py:161`. Task 6.1 (task l.199) makes dismiss sweep the cases first, and the sweep needs `session_stale_seconds` for notices (5.1, task l.183). Task 6.2 (task l.205) gives dismiss its door and nothing else. Add config to the operation, `needs_config=True` in `served.py`, and the change to `run_dismiss` (`served_runners.py:124`).

Reviewer: haiku-xhigh, run 2

### [CONCERN] `close_cases_of` duplicates an existing closing

`close_cases` already closes, with the user's words, every case of a conversation that is the user's (`CLOSE_CASES` at `case_ends.py:146`). Task 2.7 (task l.114) adds `close_cases_of` with the same rule plus `closed_via` = page, and 7.1 (task l.232) uses it. Extend `close_cases` with the door and reuse it. The repo's DRY rule applies.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The load fixture is not as task 4.8 says

Task 4.8 (task l.175) says the load "keeps its bound" with 200 of the 5,000 stored cases the user's. The fixture cycles SETTLED, FOR_PM, SETTLED, CLOSED (`case_load.py:67-72`), so 1,250 cases are `for_pm` today. The plan's own code fact (task l.65) says a quarter. Going to 200 reshapes the fixture. That changes `DECIDED_CASES` and `READ_CASES` (`case_load.py:73-75`), the `decided == DECIDED_CASES` assertion (l.143) and the ordering-session numbering (l.151). None of that is stated. Say the change and its knock-ons, and merge 4.8 into 10.1 (task l.285), which measures the same fixture.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A pre-upgrade case is not tested as answerable

The integration requirement (design l.444) says an open case from before the upgrade "can be answered". Task 4.5 tests only that it is listed (task l.163). Task 6.1 (task l.200) records "his words with the case's question", but a pre-upgrade case has no question: 2.2 leaves it null (design l.329). The plan does not say what the record's question is then, and no test answers such a case. Specify it, and add the test to 6.4.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The `answered` notice has no test

Task 6.1 (task l.201) writes the `answered` notice when a terminal or MCP answer reaches a live session. D7 gives it its own text. Task 5.5 (task l.187–191) tests only `aged`, and 6.4 names no notice test. Walkthrough step 5 checks it, but in 11.5 that is a manual run, not a test. Add to 6.4: a live session gets one `answered` notice, and a session that cannot be told gets none.

Reviewer: haiku-xhigh, run 2

### [CONCERN] CI gating of the load tests is implicit

The `load` group in the CI matrix (`ci.yml:49`, run at `:66`) runs `scripts/run_tests.py load`, which picks up `tests/load/*.py` (`scripts/run_tests.py:37`). So the load tests are already gated. Section 10 (task l.283–288) never says so, and the NFR restatement calls for CI gating to be named. Add to 10.1: CI runs these files in the `load` group of `ci.yml` with `TMPDIR=/dev/shm`; confirm the group still picks them up.

Reviewer: haiku-xhigh, run 2

### [CONCERN] "D3's last rule but one" refers to no rule

D3 has no numbered rules. The recommendation of a case is one paragraph (design l.174): the decision for a withheld or declined case, the new field for `left_to_pm`, none when the case was not judged, and `check_failed` counts as withheld. Refer to that paragraph by name so 4.2 can be done.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Sections 2 to 7 are overweight for one task file

Eleven sections and about 90 items, with 13 commit markers. Sections 2, 4, 6 and 7 each mix Python, page and docs work across 8 to 10 sub-items. Two merges cut size without dropping a check: (a) fold 4.8 into 10.1, as above; (b) move the door-labelled closing words of 2.10 (task l.121) into 6.x, since only 6.1 writes `closed_via`. The per-section docs (2.10, 3.5, 4.9, 5.6, 6.9, 7.9) are required by the same-commit rule, so they stay.

Reviewer: haiku-xhigh, run 2

### [NOTE] The door version moves from design step 7 to task 3.3 without a note

Development Approach step 7 puts "the door version" with the measure and the page. Task 3.3 bumps `DOOR_VERSION` to 14 in section 3. Nothing breaks, but it is a change from the design that the task file does not record. The small-conflict rule asks for a one-line note under the task and the design updated to match.

Reviewer: haiku-xhigh, run 1

### [NOTE] `KIND_WORDS` on the page is keyed by `NeedsYouKind`, and 4.7 does not name the file

`Record<NeedsYouKind, string>` must gain a `Case` key, or `pnpm typecheck` fails. Task 4.7 names `constants.ts`, `needs-you-schemas.ts`, `rows.ts`, `NeedsYouPage.tsx` and `EntryHead.tsx`, but not this file. The check would catch it, so this is a naming gap, not a missing behavior.

Reviewer: haiku-xhigh, run 1

### [NOTE] "one statement over `orders`" names a column, not a table

`orders` is `TEXT NOT NULL DEFAULT '[]'` on `cases` (`src/amoeba/store/schema/029_case_orders.sql:58`). No table of that name exists. Say `json_each(cases.orders)` with the action bound as a value, as `looked_at` uses `json_each` over `look_ups`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The load test is already gated in CI, and 10.1 leaves the gate implicit

The `load` group runs `tests/load/*.py` (`scripts/run_tests.py:37`), so `test_door_load.py` and `test_door_steps_load.py` already run in CI. No wiring task is needed. Name the existing gate in 10.1 so it is not left implicit.

Reviewer: haiku-xhigh, run 1

### [NOTE] 4.8 cuts the load's user cases from 1,250 to 200 and does not name the constants that move

Today a quarter of the 5,000 cases are `for_pm`: `STATES` cycles through four states, so 1,250 cases are waiting on the PM (lines 67–76). Design line 435 asks for 200, so the cut is intended, but it is a large reduction. It moves `DECIDED_CASES`, `READ_CASES`, `UNREAD_CASES`, the assert at line 143 and `advance_markers`, and 4.8 names none of them.

Reviewer: haiku-xhigh, run 1

### [NOTE] The new MCP descriptions of `answer` and `dismiss` have no test

Task 6.6 changes the descriptions to say, per D5, that the text must be a decision the PM gave. `tests/mcp_server/test_tools.py` and `test_instructions.py` pin the existing text, so the mechanical update is covered by the rule, but the new wording is not asserted anywhere.

Reviewer: haiku-xhigh, run 1

### [NOTE] Success criterion 422 (the same entries and order on the page) has no test that compares the page with the hub

Task 4.5 compares `needs_you`, `status` and the CLI. The page tests in 4.7 check parts and text. Nothing compares the page's list with the hub's output.

Reviewer: haiku-xhigh, run 1

### [NOTE] Integration requirement 444 ("an open case from before the upgrade … can be answered") is only half tested

Task 4.5 tests that a pre-migration open case is listed with the agent's line. No test answers one, and 6.4 does not name one.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Run it, on the PM's Mac" reads like a hand-off

The checkout is on that Mac and the agent runs the commands there. Say so, so the step is not read as a task for the PM. No PM action is needed. At 1.1 the checkout still has `main`'s wording, so continuing the run from either directory grades the same code.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two functions named `answer_case`

Task 2.7 (task l.113) puts `answer_case` in `store/case_ends.py`, and 6.1 (task l.199) puts `answer_case` in `operations/answer_case.py`. Rename one, for example the store function to `answer_case_words`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The section 7 commit range does not match its marker

Line 230 says 7.1 to 7.7 are one commit, but the marker (task l.253) follows 7.9, so it includes 7.8 and 7.9. Restate the range. The grouping itself is right: the check and the grant must land together.

Reviewer: haiku-xhigh, run 2

### [NOTE] "but for the line of the measure" in 6.9

Walkthrough step 4's last line needs the measure (8.3), which comes after 6.9. Say that 6.9 is checked without it and 11.5 rechecks it. The sentence is unclear as written.

Reviewer: haiku-xhigh, run 2

### [NOTE] The activity list still labels a closed case by reason

`CLOSED_WORDS[CaseClosedReason(line.detail)]` gives "answered" for both doors. Task 2.10 (task l.121) labels by door only in `CaseClosing` and the case view. Design l.205 says activity shows the door. Decide whether the list line shows it too, and name `activity.py:211` and `case-words.ts:81` in 2.10 if so.

Reviewer: haiku-xhigh, run 2

### [NOTE] The known-to-change tests for 7.8 are not named

Task 7.8 (task l.249) says tests "that say no kind of source at all can allow the two actions" change, and names none. Repo rules require each such test to be noted. `test_grants.py:67-71` pins destroy and his_alone with no source, which still holds under D6. Name the tests that change, or say none does.

Reviewer: haiku-xhigh, run 2

### [NOTE] The page has two `askedOf` functions

Task 4.7 (task l.171) says `askedOf` in `ThisCheckout.tsx`. The design (design l.100) and `rows.ts:16` use the rows function. Say which one the kept-form change touches.

Reviewer: haiku-xhigh, run 2

### [NOTE] A stopped run cannot be continued after its wording is mended

`go_on` refuses to continue a run when `prompts_hash()` differs from the run's stored hash. Tasks 3.4 and 7.7 change the prompts, so a run stopped before a mend cannot be continued after it. Task 9.2 (task l.266) already says to run again after a mend, so this only bites the walkthrough's `--continue` path (design l.550). The plan should say to finish a stopped run before any mend.

Reviewer: haiku-xhigh, run 2

### [NOTE] Items I could not check from this session

The baseline run `20261229T224438Z` lives in the installed state home, which this session cannot read, so its existence is unconfirmed. The `cf project rm`, `sq runs list --all` and `sqlite3` commands (design l.531–533) are unchecked too. The replay flags were checked against `src/replay/commands.py`.

Reviewer: haiku-xhigh, run 2

### [PASS] No task merges, pushes or opens a pull request

Line 41 says not to merge or push, and no sub-item does either. Commit markers are plain lines.

Reviewer: haiku-xhigh, run 2

### [PASS] Each test task follows the work it tests

Tests come after their work in 2.5, 2.9, 3.2, 3.7, 4.5, 5.5, 6.4, 7.8, 8.2 and 11.2–11.3, and 2.1 is the fixture written first.

Reviewer: haiku-xhigh, run 2

### [PASS] The code facts in the file match the code

Checked: `EXPECTED_SCHEMA_VERSION` 29 (`src/amoeba/store/migrations.py:25`); `DOOR_VERSION` 13 (`src/amoeba/wire/times.py:13`); `_CARRIED` has no destroy or his_alone (`src/amoeba/operations/grants.py:158`); `PmMessage` has no time (`src/amoeba/operations/pm_requests.py:190`); `SELECT_MESSAGE` leaves out only `user` (`src/amoeba/store/sql_messages.py:36`); `own_ids` (`src/amoeba/operations/inbox.py:120`); the adoption renames (`src/amoeba/store/adoption.py:98`); `case_from_row` reads by position (`src/amoeba/store/cases.py:267`); the `case_load` quarter; `sweep_cases` callers (`steps/cases.py:89`, `steps/said.py:28`).

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 19713 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 209
- Tokens — prompt / cached / cache write / completion / reasoning: 13034517 / 12477906 / 556469 / 344275 / not computed
- Duration: 1360.0 s
- Cost: $1.75
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

"Tasks" is `324-tasks.needs-you-by-question.md` and "design" is `324-slice.needs-you-by-question.md`. Nothing is deferred.

- **Finding 1 (concern): fixed.** The page keeps the hub's order and compares part, stalls and time only to place a kept form whose entry has gone. The design's Technical Requirement and task 4.7 now both say so.
- **Finding 2 (concern): fixed.** 6.4 tests that the message is listed as undelivered with its question. 7.8 tests that it arrives with its question when sent again, and that the other case stays open.
- **Finding 3 (concern): fixed.** 7.5 names both `can_grant` questions in `_missing`, and says when neither is asked: for the two actions with `reply` set.
- **Finding 4 (concern): fixed.** 4.5 names the CLI test, whose seed gains a case, and the order test of the page's fixtures. 4.7 names the page's own test.
- **Finding 5 (concern): fixed.** 7.8 tests that "Yes, release it" from the CLI and over MCP allows no release.
- **Finding 6 (concern): fixed.** 3.3 names the store's `Judgement`, `_judgement` in `steps/cases.py`, `leave_case` and `LEAVE_CASE`.
- **Finding 7 (concern): fixed.** The design's Development Approach now has one run on the new wording, after step 6, and the sentence on sharing a run is gone.
- **Finding 8 (concern): fixed.** Section 2 has a commit after 2.5 (the migration, the vocabularies, what the pins ask of the page and the CLI, the store contract) and one after 2.9.
- **Finding 9 (concern): fixed, but for `grants.py`.** The list's reads go to the new `store/case_list.py`, the order to `operations/needs_you_order.py`, the sessions' entries out of `needs_you.py`, and the page's words in the terms to `operations/steps/page_words.py`. The rule for a reply stays in `grants.py`: it is a few lines, and a module of its own would import back from it. 7.5 says so.
- **Finding 10 (concern): fixed.** 4.7 names `needs-you/words.ts`.
- **Finding 11 (concern): fixed.** 6.2 gives `dismiss` the config, with `needs_config` and `run_dismiss`. The design's API Contracts say it too.
- **Finding 12 (concern): fixed.** `close_cases_of` is gone. 2.7 gives `close_cases` the conversation and the door, and 7.1 uses it.
- **Finding 13 (concern): fixed, but not merged into 10.1.** 4.8 says how the fixture changes. Every second case stays settled, so `DECIDED_CASES`, its assertion and the numbering do not move. It stays in section 4, because the load group runs at that section's commit with `needs_you` reading the cases.
- **Finding 14 (concern): fixed.** The record's question is the one the entry shows, which for a case from before is the agent's line (the design's D4, 6.1). 6.4 answers such a case.
- **Finding 15 (concern): fixed.** 6.4 tests the `answered` notice: one for a live session, none for a session that ended or is on another door version.
- **Finding 16 (concern): fixed.** 10.1 names the CI group `load` that already gates both files.
- **Finding 17 (concern): fixed.** 4.2 names D3's paragraph "The recommendation of a case".
- **Finding 18 (concern): fixed.** The words by door of 2.10 moved to section 6 (6.9), and section 2 has two commits after its fixture. The other merge is not made, for the reason under Finding 13. The file has 319 lines, under the guide's 450.
- **Finding 19 (note): fixed.** The design's Development Approach has the door version in step 3, and the Context Summary says why.
- **Finding 20 (note): fixed** with Finding 10.
- **Finding 21 (note): fixed.** 4.3 says `json_each` over the column `orders`.
- **Finding 22 (note): fixed** with Finding 16.
- **Finding 23 (note): fixed** with Finding 13. The constants do not move.
- **Finding 24 (note): no change.** The tests that pin the descriptions are updated with them, by the rule on existing tests.
- **Finding 25 (note): no change.** The page keeps the order it is given, and its tests read the same fixture that `tests/test_page_fixtures.py` holds to the hub.
- **Finding 26 (note): fixed** with Finding 14.
- **Finding 27 (note): fixed.** 1.1 says "here, where the set is".
- **Finding 28 (note): fixed.** The store's functions are `close_answered` and `close_dismissed`.
- **Finding 29 (note): fixed.** It says "Section 7 is one commit".
- **Finding 30 (note): fixed.** 6.10 says that the measure's line comes with section 8.
- **Finding 31 (note): no change.** A line of the activity list says that the case was answered. The record it opens says through which door, which is what D5 asks for.
- **Finding 32 (note): fixed.** No such test changes, since `reply` is null in all of them, so the line is removed, and D6's part of it from the rules.
- **Finding 33 (note): fixed.** 4.7 says that both functions change.
- **Finding 34 (note): no change.** 1.1 leaves no run unfinished, and 9.2 runs the sample again after a mending.
- **Finding 35 (note): no change.** The run 20261229T224438Z is in the installed state home, looked up on 20261230. The walkthrough's commands are run in 11.5.
- **Finding 36 (pass): no change needed.**
- **Finding 37 (pass): no change needed.**
- **Finding 38 (pass): no change needed.**
