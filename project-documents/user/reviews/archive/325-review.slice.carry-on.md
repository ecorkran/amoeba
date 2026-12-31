---
docType: review
layer: project
reviewType: slice
slice: carry-on
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/325-slice.carry-on.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 40067ebb3381373be4d95461589043465d4338f4
reviewedBlob: 9c48aa2c723d74520485d2ef86cbed4c4022895b
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/325-slice.carry-on.md"
    chars: 50120
    sha256: e8a783c30d28124242c99442d53fcbdcd4dfe2f855c2f14349bc71d2cde572cd
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 38984
    sha256: 4d1392b9f56269e7edf805e9c513078fa906634183cff51de588a683d288e3e3
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/operations/turn_decisions.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/guarded_actions.py"
  - "src/amoeba/operations/needs_you_models.py"
  - "tests/operations/test_guarded_actions.py"
  - "tests/operations/test_grants.py"
  - "src/amoeba/operations/answer_case.py"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/store/schema/030_case_answers.sql"
  - "src/amoeba/operations/steps/report_machine.py"
  - "src/amoeba/cli/report_machine_command.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/upstream/context_forge/plan.py"
  - "src/amoeba/operations/grants.py"
  - "docs/cli-contract.md"
  - "src/amoeba/upstream/squadron/run_list.py"
  - "src/amoeba/store/sessions.py"
  - "tests/stand_in_turn.py"
  - "src/amoeba/upstream/context_forge/plan_read.py"
  - "tests/store/test_case_orders.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/runs_document.py"
searches:
  - "list_files project-documents/user/**/*stand-in*.md in ."
  - "grep DOOR_VERSION\\s*=|SCHEMA_VERSION\\s*=|judge_check_model|judge_max_cost_usd|stand_in_decides|case_open_days|case_keep_days|session_silent_seconds|MAX_CALL_SECONDS|CARRY_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/**/store/schema/*.sql in ."
  - "grep DOOR_VERSION\\s*=|SCHEMA_VERSION\\s*=|judge_check_model|judge_max_cost_usd|stand_in_decides|case_open_days|case_keep_days|session_silent_seconds|judge_turn_seconds|MAX_CALL_SECONDS|CARRY_SECONDS in /Users/manta/source/repos/manta/amoeba/src"
  - "grep 325|326|327|328|329|331 in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep TICK_BOUND_SECONDS\\s*=|DOOR_VERSION|CURRENT_SCHEMA|SCHEMA_VERSION|timeout\\s*=\\s*120|\"timeout\":\\s*120|120|other_hook|OTHER_HOOK|MAX_SENT_BACK|SEND_BACK|_LIMIT\\s*=\\s*5|five in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/**/{turn_decisions,turn_events,stand_in_command,stand_in_case,stand_in_turn,stand_in_check,check_reply,check_input,judge_input,stand_in_prompt,grants,guarded_actions,case_grants,case_ends,cases,needs_you_cases,needs_you_models,needs_you_runs,list_view,answer_case,notice_view,user_message_\u2026 in ."
  - "grep DOOR_VERSION|TICK_BOUND_SECONDS|CALL_RESULT_LIFETIME|SESSION_TICK_SECONDS|HUB_CONNECT|CONNECT_SECONDS|READ_SECONDS|timeout in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/times.py"
  - "grep REASON_PREFIX|REASON_SUFFIX|def case_named in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep class GrantKind|AUTHORIZED_BY|START_WORK|MERGE|start_work|class Grant\\b|GuardedAction|def .*grant in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class Stalls|stalls|Only you can do|ONLY_YOU|class NeedsYou|class Stall|session: |run:  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep GrantKind|CaseReason|CaseClosedReason|CaseEntryPoint|Stalls|NeedsYouPart|EXPECTED_SCHEMA_VERSION|schema_30|030_|DOOR_VERSION|door_version.*14|== 14|== 30|list\\(GrantKind|len\\(.*Kind|hash|sha256|byte for byte in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {tests/carry_fixture,tests/carrying_session.py,tests/stand_in_turn.py,tests/looking_claude.py,tests/store/schema_30.py,tests/store/test_migration_031.py,tests/live/stand_in,tests/browser,tests/hub,page/src/mandates,page/src/needs-you,page/src/session,page/src/data,page/fixtures,scripts/update_live.p\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION|== 14|== 15|GrantKind|CaseReason|CaseClosedReason|CaseEntryPoint|NeedsYouPart|Stalls|EXPECTED_SCHEMA_VERSION|== 30|== 31|sha256|hash in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files src/amoeba/hub/page/**/src/* in ."
  - "list_files **/package.json in /Users/manta/source/repos/manta/amoeba"
  - "grep --instruction|--run-id|--background|--resume|runs\\\", \\\"wait|\\\"wait\\\"|--timeout|\\\"--phase\\\"|validate\\\", \\\"design|\\\"--slice\\\"|REVIEW_GATE|liveness|\\\"plan\\\"|\\\"slice\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep lost_at|CREATE TABLE sessions|CREATE TABLE messages|CHECK \\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "list_files page/src/* in /Users/manta/source/repos/manta/amoeba"
  - "grep event\\s+IN|entry_point IN|closed_reason IN|reason IN|CREATE TABLE cases|CREATE TABLE messages|_new|PRAGMA|DROP TABLE|ALTER TABLE .* RENAME in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/030_case_answers.sql"
  - "list_files page/src/**/*.tsx in /Users/manta/source/repos/manta/amoeba"
  - "list_files page/fixtures/* in /Users/manta/source/repos/manta/amoeba"
  - "grep lost_at|page_only|PAGE_ONLY|def case_before|previous case|case before|live_session|is_live|def live|session_stale_seconds|silent in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep answer|dismiss|Tool\\(|name= in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tools.py"
  - "grep before|ORDER BY|def _previous|def previous|def latest in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/case_sessions.py"
  - "grep before this one|case before|the case before|previous case|prior case|opened_at < |ORDER BY case_id DESC|case_id <  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep CLOSE_CASES|AGE_CASES|LAPSE_JUDGEMENTS|DELETE_EXPIRED_CASES|SELECT_CASES_DUE in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_cases.py"
  - "grep GrantKind\\.|def confirm|class Source|kind: GrantKind|_standing,|_said,|_rule,|_CHECKS|dispatch|SOURCE_CHECK in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/grants.py"
  - "grep class NewNotice|case_id:|class NoticeEvent|AGED|ANSWERED|notice_event in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep --background|run_exists|REVIEW_GATE_BLOCKED|not_found|--instruction|--slice|complete|pending-pm|pending_pm|review: none|--json in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep REVIEW_GATE_BLOCKED|run_exists|pending-pm|--phase 5|cf build|sq run P|--background in /Users/manta/source/repos/manta/amoeba"
  - "grep gate|GATE in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep started|receipt|run_exists|already|--background|background in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/launch.py"
  - "grep ^def (typed_words|send_words|record_words|machine_report|ask_plain|decide|confirm|answer_case|notice_view|writing_to|live_session_of|live_sessions)\\b|^def (typed_words|send_words|record_words|machine_report)\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_CALL_SECONDS|_CALLS_AROUND|TICK_TIMES|class TickTimes|tick_times in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/times.py"
  - "grep MAX_CALL_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep add_argument\\(\\s*\"--recommended\"|\"--recommended\"|add_parser\\(|add_subparsers|\"carry\"|\"end\"|\"say\"|--reads|--steps in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep --recommended in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep recommend|\"--take|take_recommendation|--yes-recommended|--take in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep case:|\"case:|case:<|parse_case|CASE_PREFIX|startswith\\(\"case:\"\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep AMOEBA_HOME|settings\\.json|claude_settings|\\.claude|Path\\.home\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep settings\\.json|\\.claude/|CLAUDE_CONFIG_DIR|codex.*config\\.toml|home\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep MAX_CALL_SECONDS\\s*[:=]|AMOEBA_LIVE_CHANNEL_MODEL|^#+ Go back a version|^#+ .*[Rr]estore|^## .*Back|^### .*back in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_LIVE_CHANNEL_MODEL in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ended|finished|completed|state|liveness|run_list|list_runs|sq runs list|--all in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/report_machine.py"
  - "grep def |liveness|ended|finished|--all|\"all\"|running|paused in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/run_list.py"
  - "grep list_runs\\(|is_completed|completed|RUNS_LIST_FLAGS|def fates|def run_fates|finished in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MACHINE_REPORT|MachineReportRequest\\(|machine_report|runs_problem|read_runs|runs_listing|\"runs\", \"list\"|RUNS_LIST in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep list_runs|RUNS_LIST|--all|completed|def gather_report_runs|OPEN_RUNS|open_runs|listing|ListedRun|is_completed|finished in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/run_gather.py"
  - "grep def machine_document|def _entry|is_completed|completed|listed\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep def machine_document in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files page/src/data/* in /Users/manta/source/repos/manta/amoeba"
  - "grep class NoticeEvent|AGED|ANSWERED|class NewNotice|case_id:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep class NewNotice|class NoticeEvent|case_id: int \\| None|case_id: int,$ in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep 177|34 of|of 177|in 22|22 he|, 22|twenty-two in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep EXPECTED_SCHEMA_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/migrations.py"
  - "list_files project-documents/user/slices/32*.md in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/architecture/320* in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION\\s*=|SCHEMA_VERSION\\s*=|schema_version in /Users/manta/source/repos/manta/amoeba/src"
  - "grep judge_check_model|judge_max_cost_usd|session_silent_seconds|case_open_days|case_keep_days|stand_in_decides|MAX_CALL_SECONDS|CARRY_SECONDS in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files {tests/carry_fixture,tests/carrying_session.py,tests/stand_in_turn.py,tests/looking_claude.py,tests/live/stand_in,tests/browser,tests/hub,scripts/update_live.py,docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/hub-setup.md} in /Users/manta/source/repos/manta/amoeba"
  - "grep 325|326|327|328|329|carry in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep replay|Replay|hash|byte in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/321-slice.replay.md"
  - "grep DOOR|door_version|EXPECTED_SCHEMA_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^(def |    def |class |\\w+ = |  \\\"?(say|end|carry)\\\"?)|argparse|add_parser|sub\\w*\\.add_parser|\\\"say\\\"|\\\"end\\\"|\\\"carry\\\" in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep carry|mandate in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep GrantKind|AUTHORIZED_BY|class CaseEntry|class CaseReason|class CaseEnd\\b|class CaseEndReason|class CaseEnds|class CaseEntryPoint in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep STAND_IN_TIMEOUT|judge_turn_seconds|CARRY|MAX_CALL_SECONDS|connect.*timeout|timeout.*connect|CONNECT_SECONDS|READ_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep REVIEW_GATE_BLOCKED|run_exists|not_found|\\\"wait\\\"|'wait'|--timeout|liveness|\\\"pending\\\"|complete in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep \\\"said\\\"|'said'|add_parser\\(\\s*\\\"(add|said|answer|dismiss|needs-you|list)\\\"|--recommended in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep settings\\.json|AMOEBA_HOME|expanduser|Path\\.home in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep REVIEW_GATE_BLOCKED|run_exists|started\\\"|\\\"wait\\\"|\\\"runs\\\", \\\"wait\\\"|liveness|\\\"validate\\\"|list\\\", \\\"slices\\\"|\\\"pending\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/store/*{migration,schema}* in /Users/manta/source/repos/manta/amoeba"
  - "list_files page/{src/needs-you,src/session,src/data,fixtures}/* in /Users/manta/source/repos/manta/amoeba"
  - "grep --timeout|\\\"--json\\\"|--json in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron"
  - "grep class Stalls|def case_open|def record_words|def send_words|page_only|PAGE_ONLY|LIVE_WAKE\\s*[:=]|def answer_case|class NoticeEvent|CARRY|carry_on|\\\"carry\\\"|wake_started|WAKE_STARTED in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep settings\\.json|\\.claude in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {src/amoeba/operations/needs_you_cases.py,src/amoeba/operations/needs_you_models.py,src/amoeba/operations/needs_you_runs.py,src/amoeba/operations/list_view.py,src/amoeba/operations/answer_case.py,src/amoeba/operations/notice_view.py,src/amoeba/operations/user_message_models.py,src/amoeba/mcp/tools.p\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep def add_end_options|--reads|--steps|--cited|--max-cost|--seconds|--kill|add_argument\\(\\s*\\\"-- in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep MAX_|LIMIT|five|FIVE|sent_back|SENT in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/turn_decisions.py"
  - "grep def oldest_live_heartbeat|SILENT|silent_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep session_stale_seconds|def sweep_cases|oldest_live_heartbeat\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep add_end_options|--reads|--steps|--said|\\\"carry in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep \\\"(add|said|answer|dismiss|rm|list|needs-you|carry-on|carry-stop)\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep --recommended|case:|page_only|PAGE_ONLY in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep add_parser\\(|register\\(\\s*\\\"|NAME: Final = \\\"(add|said|join|init|carry|rm)\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep --reads|--steps|def add_end_options|def from_args|class TurnEnd in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class NoticeEvent|CASE_OPENED|WAKE|= \\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/vocabulary.py"
  - "grep ^#{2,3} `amoeba (add|said|rm|init|list|needs-you|answer|dismiss)|^#{2,3} `[a-z-]+`|^#{2,3} .*(carry|mandate) in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep Go back a version|^## |^###  in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep \\\"add\\\"|'add'|\\\"said\\\"|\\\"rm\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files .venv/lib/python*/site-packages/{squadron,context_forge}* in /Users/manta/source/repos/manta/amoeba"
  - "grep prompts_hash|PROMPT.*HASH|sha256|hexdigest in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep for \\w+ in GrantKind|list\\(GrantKind\\)|set\\(GrantKind\\)|GrantKind\\) in /Users/manta/source/repos/manta/amoeba"
  - "grep 'look_up'|'standing', 'said'|'said', 'look_up'|'rule'|basis in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep fingerprint|FINGERPRINT|sha256|hexdigest in /Users/manta/source/repos/manta/amoeba/tests/wire/test_fingerprint.py"
  - "grep look_up|BasisKind|basis in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep REVIEW_GATE|--instruction|\\\"validate\\\"|--background|--resume|run_exists|\\\"--run-id\\\"|list_slices_command|--phase in /Users/manta/source/repos/manta/amoeba"
  - "grep WRITING_STEPS|STEP_CALLS|STEP_MODELS|STEP_FUNCTIONS|MAX_CALL_SECONDS\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/{test_import_boundaries.py,test_wheel*.py,test_package*.py,load/test_door_load.py,store/test_store_tables.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep MAX_CALL_SECONDS|MAX_TICK_SECONDS|def test_.*(load|fifty|50) in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep completed|COMPLETED|all_runs|runs_all|list_runs|--all|finished in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/report_machine.py"
  - "grep list_runs\\(|def report_runs|machine_report|MachineReport\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def gather_report_runs|list_runs|--all|completed|is_completed|status in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/run_gather.py"
  - "grep def machine_document|def _entry|is_completed|completed in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep def typed_words|def ask_plain|def confirm\\(|def decide\\(|amoeba\\.sqlite3|AMOEBA_LIVE_CHANNEL_MODEL|review_threshold in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 0\\.26\\.1[0-9]|0\\.19\\.3[0-9]|squadron.*>=|context.forge.*>= in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_LIVE_CHANNEL_MODEL in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def sweep_cases in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep AGE_CASES|SELECT_AGING_QUESTIONS|LAPSE_JUDGEMENTS|DELETE_EXPIRED_CASES in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
turns: 151
promptTokens: 13130269
cachedTokens: 12586377
cacheWriteTokens: 543754
completionTokens: 353067
durationSeconds: 1464.0
costUsd: 1.784701
runId: run-20261231-p456-60cda060
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: under-specification, test-breakage
    summary: "The mandate grant cannot reach start_work and merge only with the tables as they stand"
    location: "src/amoeba/operations/guarded_actions.py:111-120"
  - id: F002
    severity: concern
    category: under-specification
    summary: "A hold's case has NOT NULL columns the design never fills"
    location: "project-documents/user/slices/325-slice.carry-on.md:259"
  - id: F003
    severity: concern
    category: arch-alignment
    summary: "A closed hold case reopens, against the parent's rule that closed is final"
    location: "project-documents/user/slices/325-slice.carry-on.md:280"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F004
    severity: concern
    category: under-specification, config
    summary: "The time budget hard-codes 35 and 20 seconds and does not reconcile with the judge's own limit"
    location: "project-documents/user/slices/325-slice.carry-on.md:237"
  - id: F005
    severity: concern
    category: arch-alignment
    summary: "The \"Carrying on\" block in Needs you contradicts D7 and the parent's Needs-you rule"
    location: "project-documents/user/slices/325-slice.carry-on.md:396-407"
    conflictsWith: "project-documents/user/architecture/320-slices.stand-in.md"
  - id: F006
    severity: concern
    category: scope
    summary: "The idle-session notice is the run-finish trigger the plan gives to 326"
    location: "project-documents/user/slices/325-slice.carry-on.md:318"
    conflictsWith: "project-documents/user/architecture/320-slices.stand-in.md"
  - id: F007
    severity: concern
    category: operator-walkthrough
    summary: "Verification step 11 cannot run as written"
    location: "project-documents/user/slices/325-slice.carry-on.md:578"
  - id: F008
    severity: concern
    category: arch-alignment
    summary: "Row 2 holds the mandate for any waiting case of the session, not only the step's own cases"
    location: "project-documents/user/slices/325-slice.carry-on.md:218"
  - id: F009
    severity: concern
    category: arch-alignment
    summary: "The replay is not run for changed judge instructions"
    location: "project-documents/user/slices/325-slice.carry-on.md:330"
  - id: F010
    severity: concern
    category: under-specification
    summary: "\"No live session\" is undefined, and two thresholds exist"
    location: "project-documents/user/slices/325-slice.carry-on.md:308"
  - id: F011
    severity: concern
    category: integration
    summary: "A hand-off after a mandate step is recorded as other_hook, so the design's fix does not work"
    location: "src/amoeba/operations/turn_decisions.py:62-63"
  - id: F012
    severity: concern
    category: test-coverage
    summary: "A condition the PM names is enforced only by the session, and no test covers it"
    location: "project-documents/user/slices/325-slice.carry-on.md:159"
  - id: F013
    severity: concern
    category: error-handling
    summary: "Limits with no stated behaviour when they are hit"
    location: "project-documents/user/slices/325-slice.carry-on.md:346"
  - id: F014
    severity: concern
    category: arch-alignment
    summary: "The second reader of the PM's words is a third model role, and it sees unmarked agent text"
    location: "project-documents/user/slices/325-slice.carry-on.md:174"
  - id: F015
    severity: concern
    category: proportionality
    summary: "Proportionality: the design can lose several pieces without losing a requirement"
    location: "project-documents/user/slices/325-slice.carry-on.md:388"
  - id: F016
    severity: fail
    category: decision-logic
    summary: "A \"wait\" typed after the claimed step has finished is ignored, and the next step is started"
    location: "project-documents/user/slices/325-slice.carry-on.md:219-220"
  - id: F017
    severity: concern
    category: under-specification
    summary: "No row for a run listing that cannot be read"
    location: "project-documents/user/slices/325-slice.carry-on.md:217-229"
  - id: F018
    severity: concern
    category: integration
    summary: "The existing case sweep ages a mandate's hold case on its own"
    location: "src/amoeba/store/sql_cases.py:163-167"
  - id: F019
    severity: concern
    category: integration
    summary: "The machine report does not list every run, so idle detection misses finished runs"
    location: "project-documents/user/slices/325-slice.carry-on.md:318"
  - id: F020
    severity: concern
    category: decision-logic
    summary: "A re-attempt's run id is given two ways"
    location: "project-documents/user/slices/325-slice.carry-on.md:248"
  - id: F021
    severity: concern
    category: failure-modes
    summary: "`carry_on` and the page's give have no rule for an unreachable hub"
    location: "project-documents/user/slices/325-slice.carry-on.md:178"
  - id: F022
    severity: concern
    category: state
    summary: "A hold and its case, and a replaced mandate's case, can be left apart"
    location: "project-documents/user/slices/325-slice.carry-on.md:127"
  - id: F023
    severity: concern
    category: dependency
    summary: "Three existing step registries are not in the component table"
    location: "project-documents/user/slices/325-slice.carry-on.md:110"
  - id: F024
    severity: concern
    category: under-specification
    summary: "\"Done\" for a build does not say which branch is the target"
    location: "project-documents/user/slices/325-slice.carry-on.md:200"
  - id: F025
    severity: concern
    category: proportionality
    summary: "`plan_gather` duplicates the existing Context Forge plan reader"
    location: "project-documents/user/slices/325-slice.carry-on.md:107"
  - id: F026
    severity: concern
    category: dependency
    summary: "The run fields D5 relies on are not in the Squadron interface"
    location: "project-documents/user/slices/325-slice.carry-on.md:80-84"
  - id: F027
    severity: concern
    category: integration
    summary: "`/sq:monitor` may clear the pauses a mandate holds"
    location: "project-documents/user/slices/325-slice.carry-on.md:246"
  - id: F028
    severity: concern
    category: proportionality
    summary: "The design is larger than its plan entry"
    location: "project-documents/user/slices/325-slice.carry-on.md:650-672"
  - id: F029
    severity: note
    category: arch-alignment
    summary: "Grant check is per conversation where the parent says per member and initiative"
    location: "project-documents/user/slices/325-slice.carry-on.md:327"
  - id: F030
    severity: note
    category: integration
    summary: "A hold that ages also sends the session the age notice"
    location: "project-documents/user/slices/325-slice.carry-on.md:142"
  - id: F031
    severity: note
    category: nfr
    summary: "The load target is not stated as a number"
    location: "project-documents/user/slices/325-slice.carry-on.md:461"
  - id: F032
    severity: note
    category: verification
    summary: "The Value figures are not in any project document I could open"
    location: "project-documents/user/slices/325-slice.carry-on.md:46"
  - id: F033
    severity: note
    category: documentation
    summary: "The test-helpers row omits `tests/stand_in_turn.py`, which changes"
    location: "project-documents/user/slices/325-slice.carry-on.md:116"
  - id: F034
    severity: note
    category: documentation
    summary: "Test case line 595 reads as two results for one case"
    location: "project-documents/user/slices/325-slice.carry-on.md:595"
  - id: F035
    severity: note
    category: operator-walkthrough
    summary: "Operator row \"He answers nothing\" offers a dismissal that cannot happen"
    location: "project-documents/user/slices/325-slice.carry-on.md:666"
  - id: F036
    severity: note
    category: operator-walkthrough
    summary: "The release check for `amoeba list mandates` names no pass or fail"
    location: "project-documents/user/slices/325-slice.carry-on.md:585"
  - id: F037
    severity: note
    category: verification
    summary: "Squadron and Context Forge facts are unverified in this review"
    location: "project-documents/user/slices/325-slice.carry-on.md:86"
  - id: F038
    severity: note
    category: verification
    summary: "Issue 57 is described as open, but the plan says the request goes out when the slice starts"
    location: "project-documents/user/slices/325-slice.carry-on.md:72"
  - id: F039
    severity: note
    category: integration
    summary: "Which pauses `/sq:monitor` may clear during a mandate is not stated"
    location: "project-documents/user/slices/325-slice.carry-on.md:84"
  - id: F040
    severity: note
    category: tests
    summary: "The test helpers the walkthrough needs are not in the component table"
    location: "project-documents/user/slices/325-slice.carry-on.md:478"
  - id: F041
    severity: note
    category: consistency
    summary: "D8 says the narrowing is still to come, but the architecture already has it"
    location: "project-documents/user/slices/325-slice.carry-on.md:303"
  - id: F042
    severity: note
    category: verification
    summary: "Squadron and Context Forge facts are not verified here"
    location: "project-documents/user/slices/325-slice.carry-on.md:71"
  - id: F043
    severity: note
    category: tests
    summary: "Some pins that the design changes are not named"
    location: "project-documents/user/slices/325-slice.carry-on.md:463"
---

# Review: slice — slice 325

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 26 findings | $1.0236 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 27 findings | $0.7579 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 38 → 28 findings | $0.0032 |

## Findings

### [CONCERN] The mandate grant cannot reach start_work and merge only with the tables as they stand

Design line 325 says `GrantKind` gains `mandate`, allows only `start_work` and `merge`, and uses "a table of its own beside `AUTHORIZED_BY`" that "does not change." But `can_grant` derives reach from `AUTHORITY_OF`, which gives each kind one `Authority` level. Any level a mandate takes reaches every action at that level: WORDS reaches push, delete, release, send-outside and spend, which line 235 says a mandate never allows. `_RULES` (`src/amoeba/operations/grants.py:305-310`) is keyed by kind, and `Source` requires a number for every non-rule kind (`grants.py:76-79`). Pinned tests fail as soon as the kind is added: `tests/operations/test_guarded_actions.py:52-54` (`AUTHORITY_OF` keys must equal `GrantKind`), `:66-68` (no kind grants the answer-only actions), and `tests/operations/test_grants.py:63-70` (every kind against every action, with `SOURCES` at `:32-35` covering three kinds). The design must say which table `can_grant` reads for a mandate, add its `_RULES` entry and `SOURCES` entry, and say how the `AUTHORITY_OF` pin changes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`GrantKind.MANDATE` breaks existing pins, and the design does not say how the new kind is decided" (src/amoeba/operations/guarded_actions.py:111-120)

Line 325 says `GrantKind` gains `mandate` and that `AUTHORITY_OF` does not change. Existing code and tests need more than that:

- `tests/operations/test_guarded_actions.py:53` asserts `set(AUTHORITY_OF) == set(GrantKind)`.
- `tests/store/test_case_orders.py:186` asserts every grant kind is spelled as a `BasisKind` (`src/amoeba/store/case_values.py:106-118`). So `mandate` must also be a basis kind.
- `src/amoeba/operations/grants.py:273` calls `can_grant(source.kind, …)`, and `grants.py:306-310` dispatches `_RULES[source.kind]`. Either one fails with a KeyError for a kind that has no entry.
- `src/amoeba/operations/stand_in_quotes.py:80-94` quotes each kind, and is not in the component table.

A mandate with `Authority.WORDS` would also pass `is_authorized` for RELEASE, SPEND, DELETE and SEND_OUTSIDE. So `can_grant` has to consult the mandate's own table of `start_work` and `merge`.

Name the table, the `can_grant` branch, the `_RULES` entry, the `BasisKind` value and the test changes.

### [CONCERN] A hold's case has NOT NULL columns the design never fills

Line 259 opens each hold as a case with entry point `mandate` and reason `mandate_held`, and line 388 adds `mandate_id`. The current `cases` table requires `machine`, `directory`, `conversation_id`, `asked`, `message`, `message_cut`, `requests`, `seen_entries`, `based_on`, `opened_at`, `closes_at`, `expires_at` and `state_changed_at` (`src/amoeba/store/schema/030_case_answers.sql:26-52`). A hold has no question and no closing message, so the design must say what each holds. Also, line 390 allows a `carry_on` notice with a null `case_id`, but `NewNotice.case_id` is a required `int` (`src/amoeba/store/session_notices.py:39`). That model and the `messages` constraint both need changes the design does not name.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The hold case's required columns are not given" (project-documents/user/slices/325-slice.carry-on.md:388)

Line 388 says `cases` gains `mandate_id` and the new values. But `src/amoeba/store/schema/030_case_answers.sql:26-52` makes `asked`, `message`, `message_cut`, `requests`, `seen_entries`, `based_on`, `machine`, `directory`, `conversation_id`, `opened_at`, `state_changed_at`, `closes_at` and `expires_at` NOT NULL.

The design does not say what each of these holds for a mandate's case: the question text, the closing message, which requests. The migration and the case writes cannot be written from this text.

### [CONCERN] A closed hold case reopens, against the parent's rule that closed is final

Line 280 says a closed hold's case "opens again only when he wrote since and that did not lift it." The parent says a closed case is final (arch line 99: "Closed | Final, with how it closed") and that "a closed or dismissed one does not come back" (arch line 109). The code closes every open case of a conversation when the PM writes there (`src/amoeba/store/sql_cases.py:133-137`, `src/amoeba/store/case_ends.py:153-175`), so the hold's case is already closed when the PM types "wait." Reopening needs a transition no code has. Dismissal also leaves a held mandate with no entry. Either give each hold a new case, which keeps closed final, or change the parent.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A closed hold case reopens" (project-documents/user/slices/325-slice.carry-on.md:280)

Line 280 reopens a closed hold case when he writes and that does not lift the hold. Architecture line 99 says a closed case is "Final, with how it closed", and line 109 says "a closed or dismissed one does not come back".

D7 (line 259) says each hold opens a case, which implies one case per hold. A new hold should open a new case, and a closed one should stay closed.

### [CONCERN] The time budget hard-codes 35 and 20 seconds and does not reconcile with the judge's own limit

Line 237 introduces `CARRY_SECONDS` (35) and "20 for the plan and his words." Lines 174 and 289 add a 20-second reading. The parent says time limits come from config "with no default in code" (arch line 117), while line 71 says "no new config key." In the code, `STAND_IN_TIMEOUT` is 120 (`src/amoeba/cli/stand_in_case.py:55`), and `model_seconds` subtracts the 13-second hub bound and 2 seconds of spare from what remains (`stand_in_case.py:94-98`). The judge's allowance is `judge_turn_seconds`, 90 in the starter config (`src/amoeba/config/starter_config.yaml:31`), applied at `stand_in_command.py:184-186`. The design does not say whether the judge's limit becomes 85 or stays 90 capped by what remains, or how `mandate_look` and `mandate_next` (each a hub call bounded at 13 seconds) fit inside the 120. Move the values to config, or derive them from `judge_turn_seconds` and `TICK_BOUND_SECONDS`, and state the arithmetic.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The hook's time budget does not add up" (project-documents/user/slices/325-slice.carry-on.md:237)

D5 (line 237) says the hook has 120 s, and in a carrying session the judge gives up `CARRY_SECONDS` = 35 of them, with 20 s for "the plan and his words side by side" and "the rest for the call". D8 (line 289) says the words reading alone may take up to 20 s. So if the reading takes its full 20 s, nothing is left for the plan read, and D5 leaves 15 s "for the call".

`docs/cli-contract.md:763-768` says the judge gets `judge_turn_seconds` (30–90, starter 90), of which 20 s is kept for the check. At the starter value, 90 s plus 35 s is 125 s, which is over the 120 s hook. The design does not say which budget shrinks.

The 35 s and 20 s are constants in the design. Architecture line 117 says time limits come from config, with no default in code.

Put the carry share and the words-reading limit in config, or derive them from `judge_turn_seconds`. State one budget that fits in 120 s.

### [CONCERN] The "Carrying on" block in Needs you contradicts D7 and the parent's Needs-you rule

Line 284 rejects "a second kind of entry in 'Needs you' for a held mandate." The UI at lines 396-407 adds a part to Needs you whose lines include standing, running mandates, which wait on nothing. The parent says Needs you lists cases that wait on the PM, and "a case where the judge finds that nothing waits on him is no entry" (arch line 227). The plan says a held mandate "sorts high in 'Needs you'" (plan line 149), but line 396 puts the part "below the questions." `NeedsYouPart` has four values with none for mandates (`src/amoeba/operations/needs_you_models.py:35-46`), and `tests/test_contract_docs.py:469` and `tests/test_page_vocabulary.py:96` pin them. Make holds entries at the plan's position, with `stalls: mandate`, and put standing mandates in a separate page block outside Needs you.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The held mandate's place in "Needs you" departs from the slice plan" (project-documents/user/slices/325-slice.carry-on.md:396-423)

Plan line 149 says a held mandate "sorts high in 'Needs you'". Architecture line 227 says "Needs you lists cases, not sessions." The design adds a separate "Carrying on" part "below the questions" (line 396). That part lists standing mandates with a Stop control, not only holds.

Line 284 also rejects "a second kind of entry in 'Needs you' for a held mandate", which this part contradicts.

Either sort the holds into the question list as the plan says, or change the plan with the PM. Changing the list order touches 324's contract, which is why the conflicts-with tag applies.

### [CONCERN] The idle-session notice is the run-finish trigger the plan gives to 326

Line 318 adds an idle path: two reports in a row show the claimed run ended, the session is live and not working, and the hub writes one `carry_on` notice. The plan puts the run-finish trigger in 326: "A machine's report shows that a run of the initiative finished, and the hub hands that machine the next step as work" (plan lines 166-167). Plan 325 has only the turn-end trigger (plan lines 145-146). The data already exists: the report carries `CompletedRun` entries (`src/amoeba/operations/run_gather_document.py:53-57`). The notice event, the `messages.mandate_id` column (line 390) and the report check belong to 326. Moving them leaves one owner for the trigger. Idle sessions still reach the next step at their next turn's end (line 439).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Idle detection is a path the slice plan gives to 326" (project-documents/user/slices/325-slice.carry-on.md:318)

D9 "Idle" adds a machine-report check, a `carry_on` notice to an idle session, and a "two reports in a row" rule. The plan gives this trigger to 326: "A machine's report shows that a run of the initiative finished, and the hub hands that machine the next step as work" (plan line 167). The plan's 325 entry has no idle path.

Move D9's idle part to 326. The dismiss notice (line 282) is also not in the plan's 325 entry. Keep it only if the design shows what wakes a session that is not mid-turn.

### [CONCERN] Verification step 11 cannot run as written

Line 577 prints the matching run ids, but nothing captures them. Line 578 then runs `sq runs prune RUNS --yes`, with the literal word `RUNS`. As written it targets a run named "RUNS" or fails, and the fixture runs stay. Capture the output first (`RUNS=$(...)`, then `sq runs prune $RUNS --yes`), and guard against an empty capture, since prune with no ids may read as all runs. The filter also reads the JSON keys `working_directory` and `run_id`, which the design does not confirm for `sq runs list --all --json`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Walkthrough step 11 passes the literal word RUNS" (project-documents/user/slices/325-slice.carry-on.md:578)

Line 577 prints run ids from a Python one-liner. Line 578 then runs `sq runs prune RUNS --yes`. Nothing assigns `RUNS`, so the command as written prunes a run named `RUNS`. With no ids, the behavior of `sq runs prune --yes` is not stated, and it may act on more than intended.

Capture the output into `RUNS`, check it is not empty, and then prune.

### [CONCERN] Row 2 holds the mandate for any waiting case of the session, not only the step's own cases

Row 2 holds the mandate for any case of this session that waits on the PM or is being judged. The plan (line 156) and the parent (arch line 190) hold it for "a case about its last step" (the parent adds "its leftovers included"). An unrelated question in the same session would stop the carry. Narrow the row to cases about the claimed step's work. The release case at line 235 fits that narrower rule.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Row 2 is wider than the architecture and the plan" (project-documents/user/slices/325-slice.carry-on.md:218)

Row 2 blocks claims while "a case of this session" waits on him. Architecture line 190 and plan line 156 both block only for "a case about its last step". So an unrelated question in the session stalls the mandate.

Narrow row 2 to the step's own cases, or say why the wider rule is needed.

### [CONCERN] The replay is not run for changed judge instructions

The parent requires a replay "for every change to the instructions, the model or the guarded list," and the whole set "before a release that changes any of them" (arch line 240). Line 330 says the replay is not run, because the new text appears only with a mandate and no set entry has one. That holds for every existing entry, but the mandate grant then has no measurement beyond invented live cases (line 572), and the parent's goal is "measured before it is used" (design goal line 39). State that the replay leaves every entry's output unchanged, and that the live tier is the only measure of the grant, or run the replay.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Replay is skipped for a change to the judge's and the check's prompts" (project-documents/user/slices/325-slice.carry-on.md:330)

Architecture line 240 requires a replay of a fixed sample "for every change to the instructions, the model or the guarded list", and of the whole set "before a release that changes any of them." D10 changes the judge's and the check's prompts when a mandate exists (lines 326 and 328). Line 330 then says "The replay is not run".

The argument that no replay entry has a mandate is about the measure. It does not show that instructions did not change. The replay is the 321 slice (`project-documents/user/slices/321-slice.replay.md`).

Either run the sample before release, or say that the replay's prompt hash changes and why no measure is needed.

### [CONCERN] "No live session" is undefined, and two thresholds exist

Line 308 says the sweep "notes when a mandate's conversation has no live session" and never says what "live" means. The code has `live_session_of` (`src/amoeba/store/case_sessions.py:48`) and `live_sessions` (`src/amoeba/store/sessions.py:95`), both based on heartbeats within `session_stale_seconds` (90, `starter_config.yaml:19`). The hold waits `session_silent_seconds` (3600, line 20). Walkthrough step 8 (line 548) relies on MCP presence ("No `amoeba-mcp` runs for it"). A laptop asleep for an hour, or a closed window, becomes a `session_ended` hold in normal use. Name the signal and the threshold, and say whether a session without MCP can carry a mandate at all.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: ""Live session" is undefined, and D9 uses the wrong threshold" (project-documents/user/slices/325-slice.carry-on.md:308-318)

D9 says the sweep "notes when a mandate's conversation has no live session" and holds after `session_silent_seconds`. It never says what "live" means. The code already has that rule: `src/amoeba/store/case_ends.py:248` calls `live_session_of(transaction, conversation, now, stale_seconds)` with `session_stale_seconds` (90 s, `src/amoeba/config/starter_config.yaml:19`). `src/amoeba/operations/list_sessions.py:96` uses the same key.

`session_silent_seconds` (3600 s by default) is the age of a `working` report (`src/amoeba/operations/session_report_view.py:26-40`). That is a different signal. Walkthrough step 8 (line 551) also relies on a signal it never defines ("No `amoeba-mcp` runs").

Name `live_session_of` and `session_stale_seconds` for the test. If a grace period is intended on top of it, say so and give its key.

### [CONCERN] A hand-off after a mandate step is recorded as other_hook, so the design's fix does not work

Design line 252 says a step "begins a turn for `turn_decisions`", so the first hand-off after it is judged. The code does not do that. `standing()` returns `OTHER_HOOK` whenever no decision is counted and Claude Code reports the hook continued. A step is printed as a block reason, so the next Stop carries `stop_hook_active` (read at `src/amoeba/cli/stand_in_command.py:132`). With no counted decision, the hand-off becomes an unjudged `other_hook` case (`stand_in_command.py:86-89`). Only `origin` entries begin a turn (`turn_decisions.py:99-100`), and Stop-feedback entries have no origin, so making the step a boundary alone still leaves `standing()` returning `OTHER_HOOK`. Every run that pauses or fails, and whose closing message hands something over, hits this. Specify the change to `standing()` so that a continuation a step gave is judged, and add a test line: "a hand-off after a step is judged, not other_hook."

Reviewer: haiku-xhigh, run 1

### [CONCERN] A condition the PM names is enforced only by the session, and no test covers it

Lines 159 and 249 hand a stop with a condition ("not if a design gets over 600 lines") to the session: "start nothing when that holds." Code cannot check it. A session that misjudges it starts a step the PM said not to start, with no hold and no record. The Risk Assessment (lines 620-632) does not name this, and Test Cases (lines 587-618) has no condition line. Add: "a condition the PM named holds at a step's start: the session is told to start nothing, says so, and the mandate is not held." The parent's agent-checked conditions for decisions (arch line 172) are the same pattern, so this is a coverage gap, not a departure.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Limits with no stated behaviour when they are hit

Lines 346 (`said`: 1 to 3 numbers), 348 (`stops`: at most 50) and 350 (`conditions`: at most 10 of 500 characters) give limits and say nothing about a call over them. The Amoeba design rules require every limit to say what happens when it is hit. The rejection list at line 352 has no code for these. Name a rejection with the field, or a truncation, and add a test line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The second reader of the PM's words is a third model role, and it sees unmarked agent text

The parent has one judge and one check. The check is a second call whose input code selects, and agent-written text in it is marked as such (arch lines 157 and 188: "the check compares the record with his words"). D2's reader (line 174, `judge_check_model` through `ask_plain`) gets the records and "the agent's text before each," with no marking. D8 (line 289) does the same. Rejecting the record (line 182) is a reasoned choice, but it departs from the parent's check and adds a prompt family (`mandate_read.md`, `mandate_give.md`, line 108). Either name this reader as a new role in the parent, or mark agent text in its input as the check does, and say which role owns the comparison.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Proportionality: the design can lose several pieces without losing a requirement

The design is 679 lines for a slice the plan rates effort 5. Cuts, each with its lighter option:
- The idle notice, its event and its `messages.mandate_id` column (lines 318, 390): move to 326 (see the finding on the run-finish trigger).
- Two links between a hold and its case: `mandates.hold_case` (line 381) and `cases.mandate_id` (388), plus `messages.mandate_id` (390) beside `case_id`. Keep one per direction.
- `mandate_steps.given` (line 386) and `attempt` both count a step's tries. Keep `attempt`.
- Walkthrough steps 3 to 7 (lines 500-546) and the Test Cases lines for the same behaviour (602, 605-609, 611-612) repeat each other. Keep the list, and make the walkthrough setup and commands only.
- The folded list of mandates ended in the last seven days (line 423) is a view the plan does not name.
- "Special Considerations" (lines 676-679) restates Squadron's cap and the store contract.

Reviewer: haiku-xhigh, run 1

### [FAIL] A "wait" typed after the claimed step has finished is ignored, and the next step is started

D5 says "the first that fits decides". Row 3 (line 219) says that when the plan shows the claimed step done, the step is done and the turn goes on. Row 4 (line 220), which holds on a stop or a change of order, comes after it. Row 1 only covers words newer than the look, so it does not catch this.

So when the step is already done at the turn's end, row 3 fires, row 13 claims the next step, and the session is told to start it. A "wait" is never read. This contradicts success criterion line 452 ("'Wait with this' … holds the mandate at the next turn's end"), walkthrough step 7 (lines 541–546: after "Wait with the rest." the expected result is `held: he_wrote`, and "nothing is started"), and architecture line 172 (an instruction to stop or wait "beats every grant").

Fix: put the hold on a stop or change (row 4, using the D8 reading) above row 3, and say in the table's preamble that the reading is taken before row 3.

Reviewer: haiku-xhigh, run 2

### [CONCERN] No row for a run listing that cannot be read

Row 6 holds the mandate as `unreadable` only when the plan cannot be read. Line 440 says that when Squadron or Context Forge cannot be read, the mandate is held and says which. The table does not do that for runs. `src/amoeba/upstream/squadron/run_list.py` already returns `RunListProblem` on a timeout, a non-zero exit or a missing `sq`.

Without a row, `mandate_next` has no runs to test row 7 ("a run of the initiative is running") against. It could then claim a step while a run of that initiative is still going.

Add a row before row 7: runs unreadable → hold `unreadable`, naming the listing.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The existing case sweep ages a mandate's hold case on its own

`AGE_CASES` closes any `for_pm` case whose `closes_at` has passed, with no filter by entry point. `sweep_cases` (`src/amoeba/store/case_ends.py:218-226`) then tells a live session that its question closed by age, to drop that line of work (`_tell_of_age`, lines 240–250).

The design gives a hold's case a `closes_at` (line 142) and says the mandate ends as `aged` with its case. It does not say the mandate's own aging runs first, or that `AGE_CASES` skips mandate cases.

As written, the hold's case closes, the session is told to drop its work, and the mandate stays `held` with a closed case. D7 (line 280) does not reopen it unless he writes, so the mandate may never end.

Exclude mandate cases from the generic sweep, and run the mandate's own aging in the same transaction.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The machine report does not list every run, so idle detection misses finished runs

D9 says "The machine's report (383) already lists every run." The report includes completed runs only while the document fits `RUNS_DOCUMENT_MAX_BYTES`. Completed runs are added last and counted as `left_out` (`src/amoeba/operations/runs_document.py:11-13`, `src/amoeba/operations/run_gather.py:123-138`, `src/amoeba/operations/run_gather_document.py:53-67`).

So a claimed run that has ended is exactly the kind that is dropped when the document is full, and the two-reports rule never sees it. Plan line 182 says 326 "adds the finished run to a machine's report", which also disagrees with the design's claim.

Correct the claim. Say what the hub does when the claimed run is left out.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A re-attempt's run id is given two ways

Line 248 says that for a step tried before, the command is `sq run --resume <id>` when that run failed or paused, "else `sq run` with a new id". Row 9 (line 225) says the same step is "given again". The test case at line 602 expects "the same step … with the same run id" after an interruption where the run never started.

Squadron refuses a run id it has already started (line 231). So a new id after a never-started attempt leaves the claim pointing at an id that was never used.

Pick one rule per case: same id if the run never started, new id after a run ended without moving the plan (walkthrough step 7's "attempt 2"). Say so in D6.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `carry_on` and the page's give have no rule for an unreachable hub

D2 reads the records from the hub, and D3 writes the words, gives the mandate and sends a message. No rejection code or sentence says what happens when the hub cannot be reached. The rejections list at line 352 has no code for it.

Line 178 says a failed call "records nothing" and that the same call "finds the mandate and says `unchanged`". That is only true if the first call succeeded.

State the outcome for an unreachable hub on each door. Make the page's three writes idempotent under the key that D3 already names.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A hold and its case, and a replaced mandate's case, can be left apart

Line 127 puts the hold in one transaction but does not say that its case is written in the same transaction. A crash between the two leaves a held mandate with no entry in "Needs you".

Line 161 says a new mandate for the same initiative replaces the first. It does not say what happens to a held first mandate's case. `moved_on` is defined only for a stop (line 191).

Name both transitions, and say that a hold's case is written with the hold.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Three existing step registries are not in the component table

The design adds four steps (`mandate_terms`, `mandate_give`, `mandate_look`, `mandate_next`; lines 362–368). Each has to be registered in three places that the component table leaves out:

- `src/amoeba/wire/protocol.py` `STEP_CALLS` (lines 67–96), and `WRITING_STEPS` (line 99) for those that write. The comment at line 66 says a test asserts `STEP_CALLS` equals `STEP_MODELS`.
- `src/amoeba/operations/steps/models.py` `STEP_MODELS` (line 97).
- `src/amoeba/operations/steps/dispatch.py` `STEP_FUNCTIONS` (line 42).

`src/amoeba/wire/times.py:13` (`DOOR_VERSION = 14`) is also not in the table. Add them.

Reviewer: haiku-xhigh, run 2

### [CONCERN] "Done" for a build does not say which branch is the target

D4's build row says "no branch `{index}-slice.*` is left that is not merged into the target." The target is not defined. AGENTS.md (Git rules) says the target is `git.integration_branch` or `main`, read per checkout. A worktree may have a different one.

If the wrong branch is read, a finished build looks unmerged, and the mandate stops at `not_moved` on a step that is complete. This is normal use, so the design should name where the target comes from.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `plan_gather` duplicates the existing Context Forge plan reader

The component table makes `operations/plan_gather.py` new, to join the plan for an initiative. `src/amoeba/upstream/context_forge/plan_read.py` already reads `cf list initiatives`, `cf list slices` and `cf list tasks` for a checkout (`read_initiatives` at line 41, `read_task_counts` at 50, `read_slice_list` at 97). The design lists only `gate_read.py` as a new Context Forge reader.

Name `plan_read` as the reader. Add `gate_read` only for the gate and `cf validate`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The run fields D5 relies on are not in the Squadron interface

D5 (line 233) and D9 need a run's `slice`, `plan` and `liveness`. The Interfaces table lists `sq runs wait` but not the `sq runs list` fields. `src/amoeba/upstream/squadron/run_list.py:49-108` reads `run_id`, `pipeline`, `status`, `working_directory`, `checkpoint`, `active_step` and `started_at`, ignores other keys, and has no `slice`, `plan` or `liveness`.

Add the fields to the table, say when they were read, and say how the reader gets them. The component table says `run_list.py` supplies them, but the code does not yet.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `/sq:monitor` may clear the pauses a mandate holds

The D6 text tells the session to watch the run with `/sq:monitor`. Line 84 says monitor "clears pauses that are not the PM's and fixes real findings". Architecture line 284 says that when both monitor and Amoeba take pauses, exactly one must own each, and that the change belongs to the paused-runs slice (328).

D5's rows 8 and 10 hold on `loop_exhausted`, `not_converging`, `awaits_human` and a failed review. If monitor clears those first, the mandate never holds, which breaks architecture line 186 ("always stops at a review that failed"). Have the session use `sq runs wait` for mandate runs in 325, or name the interim owner of each pause.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The design is larger than its plan entry

Cut or defer:

1. The operator walkthrough table (lines 650–672) repeats D5–D9 and the verification steps.
2. The idle path (line 318), the dismiss notice (line 282) and the reopen rule (line 280) are not in the 325 plan entry.
3. "Mandates that ended in the last seven days are listed folded" (line 423) is UI the plan does not ask for.
4. The Value figures (line 46: 649, 177, 34, 22) restate the plan's analysis (`320-slices.stand-in.md` lines 381–383). One reference is enough.

Keep the six bullets of the plan entry as the scope.

Reviewer: haiku-xhigh, run 2

### [NOTE] Grant check is per conversation where the parent says per member and initiative

The parent's grant "names this member and this initiative, still stands, and has not reached a stop" (arch line 164). Line 327 checks "is this conversation's." The design is stricter, so a decision in another session for the same initiative is refused. Safe, but it should match the parent or the parent should change.

Reviewer: haiku-xhigh, run 1

### [NOTE] A hold that ages also sends the session the age notice

Line 142 says the mandate ends as `aged`, its hold's case closes with it, and "a new case says so." The existing `_tell_of_age` (`src/amoeba/store/case_ends.py:240-260`) also sends the session "he did not answer, drop that line of work" for any aging question. The design should say which notice the session gets, or whether the hold's case is excluded.

Reviewer: haiku-xhigh, run 1

### [NOTE] The load target is not stated as a number

Line 461 says the calls stay "under `MAX_CALL_SECONDS`." That constant is 2.0 seconds in `tests/load/door_load_support.py:48`. State the target as 2 seconds, as the parent's "every call stays cheap on the hub" requires a specific target.

Reviewer: haiku-xhigh, run 1

### [NOTE] The Value figures are not in any project document I could open

The 54 matches the parent (arch line 68, "about 54 of the 163"). The plan has 649 and 174 (plan line 381). I found no source for "34 of 177 from 24 December" or "In 22 he wanted to stop." Cite the source or drop the figures.

Reviewer: haiku-xhigh, run 1

### [NOTE] The test-helpers row omits `tests/stand_in_turn.py`, which changes

The walkthrough (line 478) needs a new `carry` subcommand and `--reads-*` options, and `--reads` on `end`. The file currently has only `say` and `end` (`tests/stand_in_turn.py:220-224`). Add it to the helpers row.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test case line 595 reads as two results for one case

"Refused at the giving, and `not_in_plan` when it is added later" gives two outcomes. Split it into a giving case and a later-look case.

Reviewer: haiku-xhigh, run 1

### [NOTE] Operator row "He answers nothing" offers a dismissal that cannot happen

After `case_open_days` the case has ended and no entry remains. "Give it again, or dismiss that" should read "give it again," or say where the ended mandate is listed.

Reviewer: haiku-xhigh, run 1

### [NOTE] The release check for `amoeba list mandates` names no pass or fail

Line 585 says that after a hub upgrade, `amoeba list mandates` runs once from each machine at release. It names no check and no failure to act on. Name what it checks, or drop it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Squadron and Context Forge facts are unverified in this review

`--background` and its receipt, `run_exists`, `started: false`, `REVIEW_GATE_BLOCKED`, `cf build --instruction`, `cf validate design … pending`, and the `--timeout 3000` in D6 (line 246) appear in no code or test in the repo. The code uses `--run-id`, `--resume` and `sq runs wait --json --timeout 0` (`src/amoeba/upstream/squadron/launch.py:105`, `resume_argv.py`, `run_outcome.py:36-37`). Re-run these before the first task that depends on them.

Reviewer: haiku-xhigh, run 1

### [NOTE] Issue 57 is described as open, but the plan says the request goes out when the slice starts

Line 72 treats `ai-project-guide` issue 57 as already open. Plan line 41 says the request is sent when the slice starts, and the parent says the same (arch line 200). I could not check the issue here. Confirm that issue 57 is that request, or file it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Which pauses `/sq:monitor` may clear during a mandate is not stated

Line 84 says `/sq:monitor` "clears pauses that are not the PM's," and D6 (line 246) sends the session to use it. The parent says it leaves an agent's question to Amoeba since Squadron 0.26.8, and that exactly one owner must act on each kind of pause (arch line 284). State which pauses the monitor may clear during a 325 mandate.

Reviewer: haiku-xhigh, run 1

### [NOTE] The test helpers the walkthrough needs are not in the component table

`tests/stand_in_turn.py` has only `say` and `end` (lines 218–231). `tests/turn_end_options.py` has no `--reads`, `--steps` or `--said`. The walkthrough calls `turn carry …`, `carry … --reads go_on --steps 1`, and `--reads-order` and `--reads-stop`.

Lines 477–478 say "This slice adds" them, but the component table (line 116) does not list `stand_in_turn.py`, `turn_end_options.py` or `looking_claude.py` as changed.

Reviewer: haiku-xhigh, run 2

### [NOTE] D8 says the narrowing is still to come, but the architecture already has it

`project-documents/user/architecture/320-arch.stand-in.md:212` already says "The next step of a mandate needs no model, unless he wrote in that session since." Reword line 303 to say that the architecture has the sentence and this slice makes it true.

Reviewer: haiku-xhigh, run 2

### [NOTE] Squadron and Context Forge facts are not verified here

The design says these were tried on 20261231. I could not confirm them: no shell, and the commands are not in the repo. `--background`, `run_exists`, `started: false`, `REVIEW_GATE_BLOCKED`, `cf build --phase` and `cf validate design` do not appear in `src/` or `tests/`.

`sq runs wait … --timeout 0 --json` does match `src/amoeba/upstream/squadron/run_outcome.py:37`. The versions in line 71 (Squadron 0.26.15, Context Forge 0.19.39) are not pinned in the repo. Run the commands once and record their output in the Interfaces table.

Reviewer: haiku-xhigh, run 2

### [NOTE] Some pins that the design changes are not named

Line 463 lists the tables and columns, the served operations and tools, the wheel's files and the import rules, but names no tests. The repo has `tests/store/test_store_tables.py`, `tests/store/test_schema_holds_no_mirrored_state.py`, `tests/test_wheel_contents.py` and `tests/test_import_boundaries.py`. The store pattern is `schema_N.py` with `test_schema_N_fixture.py`, and line 459 names only `schema_30.py`. Name them so the update is complete.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 35674 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 151
- Tokens — prompt / cached / cache write / completion / reasoning: 13130269 / 12586377 / 543754 / 353067 / not computed
- Duration: 1464.0 s
- Cost: $1.78
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
