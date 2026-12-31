---
docType: review
layer: project
reviewType: tasks
slice: carry-on
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/325-tasks.carry-on.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: def976dc2481d8f79b5ec5410f2c7fb7330ae722
reviewedBlob: 6969cfb6efd7d5268b8680217fc42bef6fc2720d
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/325-tasks.carry-on.md"
    chars: 40519
    sha256: 7ca745da9a9a61e425308cac77d42c35bf992c3913f090181ff015e6d8362150
    whole: true
  - key: against
    path: "project-documents/user/slices/325-slice.carry-on.md"
    chars: 59950
    sha256: 0e6e24be8d6259f2c56743b102b10dd6a0935dcdc8a3ec8debe1cea21a06afee
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/turn_decisions.py"
  - "src/amoeba/store/sql_cases.py"
  - "src/amoeba/store/cases.py"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/operations/needs_you_cases.py"
  - "src/amoeba/operations/answer_case.py"
  - "src/amoeba/store/schema/030_case_answers.sql"
  - "scripts/run_tests.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/answering/decide.py"
  - "src/amoeba/upstream/squadron/checkpoint_kind.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/operations/stand_in_check.py"
  - "docs/store-contract.md"
  - "src/amoeba/operations/claude_call.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/needs_you_models.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/store/sql_said.py"
  - "src/amoeba/store/case_measure.py"
  - "src/amoeba/upstream/git_read.py"
searches:
  - "grep def sweep_cases|def sweep\\b|def sweep_due|def sweep\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep sweep_cases\\(|sweep_due\\(|\\bsweep\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OTHER_HOOK|def standing in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep subprocess\\.run|def call_claude|StandInError in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/claude_call.py"
  - "grep session_silent_seconds|case_keep_days|case_open_days|session_stale_seconds|judge_check_model|judge_turn_seconds|judge_max_cost_usd|stand_in_decides|MCP_CALL_DEADLINE_SECONDS|MAX_CALL_SECONDS|TICK_TIMES|TICK_BOUND_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep \\bsweep_due\\(|\\bsweep\\(|sweep_cases\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep session_silent_seconds|case_keep_days|case_open_days|session_stale_seconds|judge_check_model|judge_turn_seconds|judge_max_cost_usd|stand_in_decides|MCP_CALL_DEADLINE_SECONDS|MAX_CALL_SECONDS|TICK_TIMES|TICK_BOUND_SECONDS in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep CASE_COLUMNS|def case_from_row|INSERT_CASE|def _insert|SELECT_CASES_DUE|AGE_CASES|SELECT_AGING_QUESTIONS|CLOSE_CASES|def open_for_pm|def open_mandate_case in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _dealt_with|CLOSED_WORDS|def cases_due|SELECT_ANSWER_BEFORE|SELECT_MEASURE in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/store/schema/03*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION\\s*[:=]|DOOR_VERSION\\s*[:=]|RENAME_\\w+|STORE_TABLES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def refs_args|prefix|merged in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/git_read.py"
  - "grep MCP_CALL_DEADLINE_SECONDS|SERVED_OPERATIONS|UNKNOWN_ADVICE|WRITING_CALLS|PAGE_CALLS|WRITING_STEPS|STEP_CALLS|STEP_MODELS|STEP_FUNCTIONS|^SERVED\\b|_PAGE_SUBJECTS|prompts_hash in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class (GrantKind|BasisKind|Authority|Stalls|ListSubject|CheckpointKind|OperationName)\\b|^AUTHORITY_OF|^AUTHORIZED_BY|^_RULES|def can_grant in /Users/manta/source/repos/manta/amoeba"
  - "grep def handle_pause|def route|def invoke|CARRY_ON in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/{store/schema_29_fixture.py,store/test_schema_29_fixture.py,store/table_dump.py,hub/test_schema_30_start.py,hub/test_schema_29_start.py,cf_stub.py,cf_stub_gates.py,fake_sq.py,sq_stub.py,looking_claude.py,stand_in_turn.py,turn_end_options.py,browser/session_client.py,load/session_load.py,load/c\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files {scripts/run_tests.py,scripts/update_live.py,src/amoeba/upstream/squadron/checkpoint_kind.py,src/amoeba/upstream/squadron/run_list.py,src/amoeba/upstream/context_forge/*.py,src/amoeba/operations/plan_read.py,src/amoeba/operations/target_read.py,src/amoeba/operations/read_target.py,src/amoeba/operati\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep CHECK|CREATE TRIGGER|CREATE (UNIQUE )?INDEX in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/030_case_answers.sql"
  - "grep def without_migration|def without_|schema_29|schema_30 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CaseReason|CaseClosedReason|CaseEntryPoint|parametrize|pending|skip in /Users/manta/source/repos/manta/amoeba/tests/operations/test_every_case_exits.py"
  - "grep def test_every_operation_but_handle_pause_is_served|handle_pause|carry|def test_ in /Users/manta/source/repos/manta/amoeba/tests/hub/test_nothing_unserved.py"
  - "grep def run_stand_in|finally|def model_seconds|judge\\(|return None in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep def model_seconds|TICK_TIMES|TICK_BOUND_SECONDS|def judge\\b|return None in /Users/manta/source/repos/manta/amoeba/src"
  - "grep START_WORK|MERGE\\b|class GuardedAction|= \"start_work\"|= \"merge\"|class GrantKind|= \"words\"|= \"rule\"|= \"nothing\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/guarded_actions.py"
  - "grep --mandate|--sample|--check-model|--judge-cost|--max-cost|--compare|--seconds|--continue|--model\\b in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep class ListedRun|def list_runs|params|liveness|class CheckpointKind|loop_exhausted|awaits_human|not_converging|def run_list|def parse in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron"
  - "grep ^def |^class |^[A-Z_]+ *(: Final)? *= in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge/plan_read.py"
  - "grep ^def |^class  in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge/target_read.py"
  - "grep def live_session_of|def remove_member|withdraw_member_standing|def set_up_remove|remove_member\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep add_parser\\(|add_subparsers|\"say\"|\"end\"|argv\\[1\\]|def main|subcommand|choices= in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep \"needs-you\"|\"said\"|\"answer\"|\"carry-stop\"|\"add\"\\b|\"init\"|--recommended|\"case:\"|case: in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep class Stalls|RUN\\s*=|SESSION\\s*=|MANDATE|class UserMessageView|class NeedsYouCase|mandate in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep SELECT_ANSWER_BEFORE: Final|SELECT_MEASURE: Final|entry_point in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep load|live|run_tests|pytest in /Users/manta/source/repos/manta/amoeba/scripts/run_tests.py"
  - "list_files .github/workflows/*.{yml,yaml} in /Users/manta/source/repos/manta/amoeba"
  - "grep tests/load|load|MAX_CALL_SECONDS|AMOEBA_LIVE_CHANNEL_MODEL|contained_popen in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep run_tests|load|live|pytest|matrix|group in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "list_files page/{src/constants.ts,src/needs-you/needs-you-schemas.ts,src/data/write-schemas.ts,src/needs-you/EntryHead.tsx,src/needs-you/Outcome.tsx,src/session/case-words.ts,src/case-words.ts,fixtures/full.json,src/needs-you/needs-you.test.tsx,src/session/case-answer.test.tsx,src/needs-you/needs-you.test.tsx} in /Users/manta/source/repos/manta/amoeba"
  - "grep \"(lint|typecheck|test|build)\"\\s*: in /Users/manta/source/repos/manta/amoeba/page/package.json"
  - "list_files {page/src/needs-you/*.tsx,page/src/session/*.tsx,page/src/data/*.ts,page/src/*.ts,page/fixtures/*.json,page/src/**/*case-answer*,page/src/**/*needs-you*test*} in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_LIVE_CHANNEL_MODEL|contained_popen in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files page/src/**/{Outcome,case-words,constants}.{ts,tsx} in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_LIVE_CHANNEL_MODEL|MAX_CALL_SECONDS\\s*[:=]|def contained_popen in /Users/manta/source/repos/manta/amoeba"
  - "grep ORDER|class Stalls|RUN = |SESSION = |MANDATE|    [A-Z_]+ = \"[a-z_]+\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/needs_you_models.py"
  - "grep prompts_hash|def ask_plain|def typed_words|def confirm\\b|def decide\\b|def record_words|def send_words|class HubUnreachableError|class Facts|def settle_case|def case_open\\b|def mandate in /Users/manta/source/repos/manta"
  - "grep marks|AGENT|agent's text|def .*agent|_MARK|MARK\\b|FENCE|untrusted|quoted in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_check.py"
  - "grep prompts_hash|def ask_plain|def typed_words|def confirm\\b|def decide\\b|def record_words|def send_words|class HubUnreachableError|class Facts|def case_open\\b|class MandateTerms in /Users/manta/source/repos/manta/amoeba"
  - "grep \\bdef\\b.*(\\bcase_open\\b|grant|settle)|\"case_open\"|CASE_OPEN in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/cases.py"
  - "grep open_runs|machine_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SUBJECT_ALIASES|ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED|class ListSubject in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep STAND_IN_TIMEOUT\\s*[:=]|SPARE_SECONDS\\s*[:=]|TICK_BOUND_SECONDS\\s*[:=]|TICK_TIMES\\s*[:=]|DoorTimes\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def test_|parse_listing|recorded|fixtures?/ in /Users/manta/source/repos/manta/amoeba/tests/upstream"
  - "grep is_paused|class \\w*Run\\w*\\(|status|open_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/runs_document.py"
  - "grep open_runs:|class OpenRun|class RunReport|class \\w+Run\\w*\\(FrozenModel|is_paused|status: in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/machine_runs.py"
  - "grep recorded|0\\.26|fixture|def test_ in /Users/manta/source/repos/manta/amoeba/tests/upstream/squadron/test_run_list.py"
  - "grep _LIST_VIEWS|_BASIS_WORDS|CheckpointKind\\.\\w+\\s*:|BasisKind\\.\\w+\\s*:|Stalls\\.\\w+\\s*:|CaseEntryPoint\\.\\w+\\s*:|_REASON_WORDS|CaseReason\\.\\w+\\s*: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep CheckpointKind\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep import|REGISTRATIONS|registration_|TOOLS\\s*[:=]|def register|tool_list|mcp_tools|\\(\\s*\\w+_tools\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep ^[A-Z_]+\\s*(: Final)?\\s*=|^def \\w+|^from amoeba\\.mcp\\.\\w+ import|tools\\.\\w+|register_\\w+\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "list_files tests/{operations/test_guarded_actions.py,operations/test_grants.py,operations/test_case_grants.py,operations/test_stand_in_prompt.py,operations/test_stand_in_check.py,operations/test_stand_in_quotes.py,store/test_case_orders.py,cli/test_question_arguments.py,hub/test_view_case_writes.py,cli/test_ne\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep MESSAGE_TOOLS|SESSION_TOOLS|TOOLS\\b|tool_specs|registration_questions|REGISTRATION|registration_arguments in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep he_wrote|\"dismissed\"|\"answered\"|\"left_to_pm\"|check_failed in /Users/manta/source/repos/manta/amoeba/page/src"
  - "list_files src/replay/{judging.py,check_then.py,commands.py,run.py,records.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep def build_argv|def resume_argv|REVIEW_GATE_BLOCKED|Building context for|def ask_plain|timeout_seconds|event in /Users/manta/source/repos/manta/amoeba"
  - "grep owner_required|owner_for|owner trigger|owner triggers|BEFORE INSERT in /Users/manta/source/repos/manta/amoeba"
  - "grep register_answer|register_dismiss|def build_parser|add_registrations|register_\\w+\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep FORBID|forbid|claude|subprocess|cf|sq|git|def test_|STEP|steps in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep python_files|addopts|testpaths in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep def sweep_cases|def sweep\\b|def sweep_due|def standing|def judge\\b|def run_stand_in|def call_claude|def case_from_row|INSERT_CASE\\b|CASE_COLUMNS\\s*=|def _insert|def _dealt_with|CLOSED_WORDS\\s*=|SELECT_ANSWER_BEFORE\\s*=|SELECT_MEASURE\\s*=|def refs_args|def live_session_of|SELECT_AGING_QUESTIONS\\s*=|A\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/{case_ends,message_sweep,cases,sql_cases,case_values,case_measure,sql_said,adoption,migrations,mandates,mandate_steps,mandate_ends,mandate_values,sql_mandates}.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/upstream/**/{run_list,checkpoint_kind,git_read,plan_read,target_read,gate_read}.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/{cf_stub,cf_stub_gates,fake_sq,sq_stub,looking_claude,turn_end_options,stand_in_turn,schema_29,schema_30,test_schema_29_fixture,session_client,carrying_session,test_import_boundaries,test_wheel_contents,test_nothing_unserved,test_adopt,test_hub_empty,table_dump}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep def sweep_cases|def sweep\\b|def sweep_due|def standing|def judge\\b|def run_stand_in|def call_claude|def case_from_row|INSERT_CASE\\b|CASE_COLUMNS\\s*=|def _insert|def _dealt_with|CLOSED_WORDS\\s*=|SELECT_ANSWER_BEFORE\\s*=|SELECT_MEASURE\\s*=|def refs_args|def live_session_of|SELECT_AGING_QUESTIONS\\s*=|A\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep sweep_cases\\(|\\bsweep\\(|sweep_due\\(|from amoeba\\.store\\.message_sweep import|from amoeba\\.store\\.case_ends import in /Users/manta/source/repos/manta/amoeba/src"
  - "grep session_silent_seconds|session_stale_seconds|stand_in_decides|judge_turn_seconds|judge_max_cost_usd|judge_check_model|case_open_days|case_keep_days|case_silent|stale_seconds|silent_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^(CASE_COLUMNS|CLOSED_WORDS|SELECT_ANSWER_BEFORE|SELECT_MEASURE|SELECT_AGING_QUESTIONS|AGE_CASES|SELECT_CASES_DUE|CLOSE_CASES|STORE_TABLES|EXPECTED_SCHEMA_VERSION|DOOR_VERSION|TICK_TIMES|TICK_BOUND_SECONDS|MCP_CALL_DEADLINE_SECONDS|MAX_CALL_SECONDS|SERVED|SERVED_OPERATIONS|WRITING_CALLS|UNKNOWN_ADVI\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/**/{test_page_vocabulary,test_page_fixtures,test_contract_docs,test_vocabulary_pinning,test_schema_holds_no_mirrored_state,test_case_orders,test_guarded_actions,test_grants,test_case_grants,test_stand_in_prompt,test_stand_in_check,test_stand_in_quotes,test_stand_in_turn,test_question_arguments\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/live/stand_in,tests/replay_tool,tests/mcp_server,tests/load,tests/cli,tests/operations,tests/wire,tests/browser,.github/workflows}/**/*.{py,yml,yaml} in /Users/manta/source/repos/manta/amoeba"
  - "grep rename|RENAME|machine_rename|local in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep rename|RENAME|adoption in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/adoption_load.py"
  - "list_files {src/amoeba/operations/{shown_commands,orders,case_recommendation,dismiss,write_to_session,list_view,stand_in_check,check_input,judge_input,stand_in_prompt,check_reply,stand_in_quotes,user_message_models,pm_dialogs,stand_in_judge,claude_call,grants,guarded_actions},src/amoeba/operations/steps/{case_\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files {docs/store-contract.md,docs/cli-contract.md,docs/mcp-server.md,docs/hub-setup.md,scripts/run_tests.py,page/fixtures/full.json,page/src/needs-you/**/*,page/src/**/constants.ts,page/src/**/case-words.ts,page/src/**/needs-you-schemas.ts,page/src/**/write-schemas.ts,page/src/**/EntryHead.tsx,page/src/*\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep load|run_tests|pytest|tests/ in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep load|LOAD|tests/load|MAX_CALL_SECONDS|marker|testpaths|addopts in /Users/manta/source/repos/manta/amoeba/scripts/run_tests.py"
  - "grep def test_every_operation_but_handle_pause_is_served|handle_pause|SERVED|OperationName|carry in /Users/manta/source/repos/manta/amoeba/tests/hub/test_nothing_unserved.py"
  - "grep session_load|case_load|import|def test_|from tests in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_steps_load.py"
  - "grep session_load|case_load in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep not_converging|liveness|params|class ListedRun|slice|plan in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron"
  - "grep HANDLE_PAUSE|handle_pause|def invoke|route\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class NewCase|asked:|message:|question|recommendation|needs in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/cases.py"
  - "grep class Stalls|    RUN = |    SESSION = |class ListSubject|class ListSubject|MANDATE|singular|PAGE_CALLS|\"write_to_session\"|class UserMessageView|class AnsweredCase|mandate_waits|page_only|def dismiss|def answer in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep def without_migration|def without_|def schema_29|SCHEMA|def build in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep subprocess\\.run|subprocess\\.Popen|patch\\([^)]*subprocess|call_claude\\(|def without_|machine_runs|open_runs|withdraw_member_standing|remove_member\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep subprocess|Popen|claude_call|call_claude in /Users/manta/source/repos/manta/amoeba/tests/operations/test_claude_call.py"
  - "grep monkeypatch.setattr\\([^)]*subprocess|patch\\(\\s*\"[^\"]*subprocess|subprocess\\.run\"|\"subprocess\\.Popen|subprocess\\.Popen\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CaseReason|CaseClosedReason|CaseEntryPoint|def test_|pending|PENDING in /Users/manta/source/repos/manta/amoeba/tests/operations/test_every_case_exits.py"
  - "grep def test_|FORBIDDEN|forbidden|ALLOWED|allowed|claude|squadron|context_forge|\"amoeba\\.|steps in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep \\.md|\\.json|\\.sql|wheel|expected|EXPECTED in /Users/manta/source/repos/manta/amoeba/tests/test_wheel_contents.py"
  - "grep [Dd]oor version|DOOR_VERSION|door_version|version 14|version 15|324 in /Users/manta/source/repos/manta/amoeba/docs"
  - "list_files src/amoeba/**/{orders,case_recommendation,stand_in_report,turn_events,stand_in_case,check_input,judge_input,check_reply,user_message_models,steps/case_grants,steps/case_basis}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep operations\\.steps|steps/|upstream in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def (cases_due|read_target|ask_plain|build_argv|resume_argv|without_migration_030|without_migration_\\w+|open_mandate_case)\\b|^def without_|AMOEBA_LIVE_CHANNEL_MODEL|RECORD = |RECORD: |    RECORD\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_|upstream|claude|mandate in /Users/manta/source/repos/manta/amoeba/tests/store/table_dump.py"
  - "grep ^def (cases_due|read_target|ask_plain|build_argv|resume_argv)\\b|^def without_|migration in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def without_|def \\w+\\(|migration_0 in /Users/manta/source/repos/manta/amoeba/tests/store/table_dump.py"
  - "grep \"amoeba\\.upstream\"|amoeba\\.upstream|upstream.*forbid|FORBIDDEN.*upstream in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep RECORD|HUB_KEPT|class TableKind in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep def test_\\w*(upstream|reach|import|steps_do|step_imports|cf_sq|runs_cf|no_step)\\w* in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep read_target|build_argv|resume_argv in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep --judge-cost|--max-cost|--compare|--sample|--check-model|--continue|--seconds|--model in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep --recommended|amoeba\\.sqlite3 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep add_parser\\(|\"say\"|\"end\"|reads in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep Building context for|REVIEW_GATE_BLOCKED in /Users/manta/source/repos/manta/amoeba"
  - "grep report_turn_end|TurnEnd\\(|hub|monkeypatch\\.setattr\\(.*(call|wiring|report) in /Users/manta/source/repos/manta/amoeba/tests/cli/test_stand_in_command.py"
  - "grep def report_turn_end|def _report|hub|wiring\\.invoke|TurnEnd in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/turn_events.py"
  - "grep def report_turn_end|class TurnEnd|wiring\\.invoke|invoke\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep report_turn_end|TurnEnd|hub|stand_in_turn|wiring in /Users/manta/source/repos/manta/amoeba/tests/cli/stand_in_support.py"
  - "grep CHECK|entry_point|closed_reason|reason in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/030_case_answers.sql"
  - "grep MAX_CALL_SECONDS\\s*[:=]|def hold_the_bounds in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "list_files src/amoeba/mcp/{instructions,tools}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep he_wrote|aged|dismissed|closed_reason|closedReason in /Users/manta/source/repos/manta/amoeba/page/src"
turns: 156
promptTokens: 10964689
cachedTokens: 10356168
cacheWriteTokens: 608403
completionTokens: 364057
durationSeconds: 1424.2
costUsd: 1.783098
runId: run-20261231-p456-60cda060
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: coverage
    summary: "Test Case \"second mandate while a run goes\" has no test"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:126"
  - id: F002
    severity: concern
    category: schema
    summary: "The rebuild does not widen the CHECK lists it exists for"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:95"
  - id: F003
    severity: concern
    category: existing-code
    summary: "`moved_on` has no ending walk in `test_every_case_exits.py`"
    location: "tests/operations/test_every_case_exits.py:165"
  - id: F004
    severity: concern
    category: ci
    summary: "The mandate load scenario may never be collected, and its CI gate is implicit"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:307"
  - id: F005
    severity: concern
    category: process
    summary: "Invented $400 BLOCKED limit, and a loop back to 10.6"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:285"
  - id: F006
    severity: concern
    category: granularity
    summary: "Test tasks are batched after their implementation, not beside it"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:125"
  - id: F007
    severity: concern
    category: granularity
    summary: "Tasks 2.5 and 6.1 are too large for a junior to take in one pass"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:119"
  - id: F008
    severity: concern
    category: sequencing
    summary: "4.1 takes the reading of his words, which 5.2 defines"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:161"
  - id: F009
    severity: concern
    category: schema
    summary: "The two new tables get no owner trigger"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:96"
  - id: F010
    severity: concern
    category: existing-code
    summary: "`open_mandate_case` cannot take the mandate's machine as written"
    location: "src/amoeba/store/cases.py:250"
  - id: F011
    severity: concern
    category: existing-code
    summary: "The stop cannot reach the reading of his words"
    location: "src/amoeba/operations/stand_in_check.py:41"
  - id: F012
    severity: concern
    category: wiring
    summary: "`list mandates` has no view registered"
    location: "src/amoeba/operations/served.py:297"
  - id: F013
    severity: concern
    category: wiring
    summary: "The new CLI registration is not wired into the parser"
    location: "src/amoeba/cli/parser.py:62"
  - id: F014
    severity: concern
    category: wiring
    summary: "The new MCP tools are not appended to `TOOLS`"
    location: "src/amoeba/mcp/tools.py:52"
  - id: F015
    severity: concern
    category: proportionality
    summary: "13.3 repeats the walkthrough that 9.2 already ran"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:327"
  - id: F016
    severity: concern
    category: coverage
    summary: "No test asserts that each HoldReason has a place in the list"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:164"
  - id: F017
    severity: concern
    category: existing-code
    summary: "`open_mandate_case` cannot write a hold's case through INSERT_CASE or `_insert`"
    location: "src/amoeba/store/cases.py:237"
  - id: F018
    severity: concern
    category: existing-code
    summary: "The import rule that the code facts cite does not exist, so the hub-never-imports rule is unenforced"
    location: "tests/test_import_boundaries.py:38"
  - id: F019
    severity: concern
    category: missing-outcome
    summary: "A failed reading of his words has no outcome in D5 or in task 4.1"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:161"
  - id: F020
    severity: concern
    category: contract
    summary: "The privacy rule forbids the quoting that D2 and walkthrough step 3 require"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:74"
  - id: F021
    severity: concern
    category: test-coverage
    summary: "Design Test Case \"stand_in_decides off: the page says so\" has no page test"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:298"
  - id: F022
    severity: concern
    category: existing-code
    summary: "Task 5.1 cannot stop `call_claude` as written"
    location: "src/amoeba/operations/claude_call.py:104"
  - id: F023
    severity: concern
    category: test-coverage
    summary: "No wheel test names `mandate_instructions.md`"
    location: "tests/test_wheel_contents.py:16"
  - id: F024
    severity: concern
    category: sizing
    summary: "Section 6 is too large for one commit"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:214"
  - id: F025
    severity: note
    category: existing-code
    summary: "Append `mandate_id` to `CASE_COLUMNS`"
    location: "src/amoeba/store/sql_cases.py:27"
  - id: F026
    severity: note
    category: spec-gap
    summary: "The hold's case has no `expires_at` value"
    location: "project-documents/user/slices/325-slice.carry-on.md:272"
  - id: F027
    severity: note
    category: schema
    summary: "`steps_left` mirrors plan state, and its reason is not recorded"
    location: "project-documents/user/slices/325-slice.carry-on.md:391"
  - id: F028
    severity: note
    category: clarity
    summary: "Page file names lack their folders"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:224"
  - id: F029
    severity: note
    category: clarity
    summary: "\"The page's four commands\" is never listed where it is used"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:104"
  - id: F030
    severity: note
    category: private-text
    summary: "Fixtures for Context Forge output should be invented"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:147"
  - id: F031
    severity: note
    category: wording
    summary: "\"by hand\" in 9.1 reads like a person's step"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:260"
  - id: F032
    severity: note
    category: spec-gap
    summary: "The hook's exit code 1 is not in the design"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:244"
  - id: F033
    severity: pass
    category: coverage
    summary: "Code facts in the Context Summary hold"
    location: "src/amoeba/store/case_ends.py:218"
  - id: F034
    severity: pass
    category: coverage
    summary: "Test Cases covered except one"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:126"
  - id: F035
    severity: pass
    category: process
    summary: "Commit markers placed at tested points; no merge or push"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:40"
  - id: F036
    severity: note
    category: sequencing
    summary: "Task 2.4 uses hold texts that 4.3 creates later"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:117"
  - id: F037
    severity: note
    category: existing-code
    summary: "`mandate_id` must be appended to CASE_COLUMNS"
    location: "src/amoeba/store/cases.py:280"
  - id: F038
    severity: note
    category: existing-code
    summary: "The reply-before lookup must skip mandate cases in its inner MAX"
    location: "src/amoeba/store/sql_said.py:96"
  - id: F039
    severity: note
    category: clarity
    summary: "\"Pair of D8's table\" in 4.2 is ambiguous"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:162"
  - id: F040
    severity: note
    category: commit-cadence
    summary: "Section 10 says it is one commit, but 10.6 has a second marker"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:269"
  - id: F041
    severity: note
    category: clarity
    summary: "\"The page's four commands\" is defined only in the rules"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:70"
  - id: F042
    severity: note
    category: clarity
    summary: "Task 12.2's success command sets one of the live tier's four variables"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:315"
  - id: F043
    severity: note
    category: proportionality
    summary: "Task 13.3 reruns part of 9.2"
    location: "project-documents/user/tasks/325-tasks.carry-on.md:327"
  - id: F044
    severity: note
    category: verification
    summary: "Squadron and Context Forge facts are unverified in this review"
    location: "unverified"
---

# Review: tasks — slice 325

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 27 findings | $0.9499 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.8301 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 31 → 24 findings | $0.0031 |

## Findings

### [CONCERN] Test Case "second mandate while a run goes" has no test

Design Test Case line 606 (`project-documents/user/slices/325-slice.carry-on.md:606`) says a second mandate given while the first stands with a run going replaces it as `replaced`, and the second waits for that run (row 6). 2.7 (line 126) tests replacement only while the first is held. 4.2 (line 163) lists row 6 cases, but not this one. Name the test in 2.7 or 4.2.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Design Test Case "second mandate while a run goes" has no task" (project-documents/user/tasks/325-tasks.carry-on.md:126)

Design line 606: "He gives a second mandate for the same initiative while a run goes: the first is `replaced`, and the second waits for that run (row 6)." Task 2.7 (line 126) covers `replaced` only when the first mandate is held, and 4.2 has no row-6 replacement case. Add it to 2.7 or 4.2.

### [CONCERN] The rebuild does not widen the CHECK lists it exists for

SQLite cannot widen a CHECK in place, which is why `cases` is rebuilt (`src/amoeba/store/schema/030_case_answers.sql:7`). 030 pins `entry_point IN ('turn_end')` (line 28), the `reason` list (lines 41–45) and the `closed_reason` list (lines 60–61). 1.3 says every column, index and trigger is carried over, but not that these lists gain the new values. Without that, a `mandate` entry point, `mandate_held`, `mandate_ended` or `moved_on` is refused on insert. Name the three widened lists in 1.3.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Schema rebuild does not widen the three `cases` CHECK lists the new values need" (src/amoeba/store/schema/030_case_answers.sql:28)

Migration 030 pins `entry_point IN ('turn_end')` (line 28), `reason` in a CHECK list (lines 40–42), and `closed_reason IN ('he_wrote','aged','answered','dismissed')` (lines 60–61). The design says the rebuild exists because SQLite cannot widen these (design line 389). Task 1.3 (lines 94–97) lists the rebuild's contents and the new tables' CHECKs but never says to widen these three lists for `mandate`, `mandate_held`, `mandate_ended` or `moved_on`. The row-level CHECKs (lines 77–94) already accept a typed-words `he_wrote` with no `closed_via`, and a `moved_on` with none, so they need no change. Name the three lists in 1.3.

### [CONCERN] `moved_on` has no ending walk in `test_every_case_exits.py`

Line 165 asserts `set(ENDINGS) == set(CaseClosedReason)`, and `ENDINGS` (lines 154–158) has four entries. 1.2 adds `CaseClosedReason.MOVED_ON`, so the suite fails at section 1's commit unless an ending is added. 1.6 (task line 103) names pending walks only for the two new `CaseReason` values. Name the `moved_on` ending in 1.6 and say which test reaches it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Section 1 commit fails the whole-suite rule: `moved_on` has no walk in test_every_case_exits" (tests/operations/test_every_case_exits.py:162)

Task 1.2 adds `CaseClosedReason.MOVED_ON` (line 92). `test_every_state_and_reason_has_a_walk` asserts `set(ENDINGS) == set(CaseClosedReason)` (line 165), and `test_a_case_that_is_his_for_each_reason_ends_each_way` is parametrized over every `CaseClosedReason` and indexes `ENDINGS`. Task 1.6 (line 103) names pending walks only for the two new `CaseReason` values and assigns them to 2.6. Nothing gives `MOVED_ON` an `ENDINGS` walk, so the commit at line 106 breaks the rule at line 70 that the whole suite passes. Name a pending `moved_on` walk in 1.6 and the task that supplies it. Task 2.7's replacement test (line 126) is the natural one.

### [CONCERN] The mandate load scenario may never be collected, and its CI gate is implicit

CI runs `tests/load/*.py` as the `load` group (`.github/workflows/ci.yml:49`; `scripts/run_tests.py:37`), but pytest collects `test_*.py` by default and `pyproject.toml` overrides nothing. 12.1 adds `mandate_load.py` as a helper, and its success line names only `test_door_load.py` and `test_door_steps_load.py`. Nothing says which test runs the ten-mandate scenario or the 200-mandate sweep. Name the `test_` file that runs it, and say it is in CI's `load` group.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The new load helper is run by no named test, so its gating is implicit" (tests/load/test_door_load.py:36)

Task 12.1 (lines 306–307) adds `tests/load/mandate_load.py`, a helper like `session_load.py`. The success line names only `test_door_load.py` and `test_door_steps_load.py`, and they import `session_load` (test_door_load.py:36) and `case_load` (test_door_steps_load.py:43), not `mandate_load`. CI's `load` group runs `tests/load/*.py` (`scripts/run_tests.py:37`, `.github/workflows/ci.yml:49`), so the gate exists only through that glob, and it fails only if a test file exists to run. Name the test function that asserts the mandate bounds, such as `tests/load/test_mandate_load.py`, and state that CI's load group picks it up. The bound is `MAX_CALL_SECONDS` in `door_load_support.py:48`.

### [CONCERN] Invented $400 BLOCKED limit, and a loop back to 10.6

10.6 says to write `BLOCKED:` when the slice's total passes $400. The design authorizes each run at $40 under standing answer 7 and sets no total (design line 340). 12.2 (task line 314) sends mended judge or check wording back to 10.6, which is already committed. No count of reruns is given, so the loop stops only at that figure. Use the authorized per-run limit, and state a cap on reruns.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The $400 BLOCKED threshold in 10.6 is not in the design" (project-documents/user/tasks/325-tasks.carry-on.md:285)

The design says the sample costs about $24, each run is capped at $40, and "the PM's standing answer 7 covers them" (design line 340). Line 285 adds a $400 slice total as a `BLOCKED:` condition. Spend within authorization is pre-authorized, and `BLOCKED:` is for spend beyond it. Remove the $400 clause and rely on the run's own `--max-cost 40` (walkthrough step 12).

### [CONCERN] Test tasks are batched after their implementation, not beside it

The test-with pattern holds in sections 3, 4 and 10. It breaks in sections 1, 2, 6, 7, 8 and 11. 2.7 tests 2.1–2.6 after all six (line 125). 1.6 tests 1.2–1.5 (line 100). 6.8 tests 6.3–6.7 (line 207). 7.5 tests 7.1–7.4 (line 225). 8.5 tests 8.2–8.4 (line 246). Move each test task directly after its implementation, as 3.1/3.2 and 4.1/4.2 already do.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Tests trail their groups of implementation tasks in sections 1, 2, 6, 7, 8 and 11" (project-documents/user/tasks/325-tasks.carry-on.md:125)

Test tasks come after groups, so each implementation is untested until its group's last task: 1.2–1.5 until 1.6 (line 100), 2.1–2.6 until 2.7 (line 125), 6.3–6.7 until 6.8 (line 207), 7.1–7.4 until 7.5 (line 225), 8.2–8.4 until 8.5 (line 247), and 11.4–11.5 until 11.6 (line 298). Put each test task directly after the implementation it covers, or split the group so each commit holds its tests. Sections 3, 4 and 10, and 11.1–11.3, already follow the pattern.

### [CONCERN] Tasks 2.5 and 6.1 are too large for a junior to take in one pass

2.5 (lines 119–123) bundles the `SweepTimes` plumbing across seven operations modules and five store callers, the mandates' sweep, the JSON run check, `cases_due`, and the skip in three general statements. 6.1 (lines 192–196) bundles four hub steps, their four registrations, `case_open`'s terms and `DOOR_VERSION`. Split 2.5 into the plumbing and the mandate sweep, and 6.1 into the two pairs of steps plus the rest.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 2.5 bundles four changes, one touching twelve callers" (project-documents/user/tasks/325-tasks.carry-on.md:119)

Task 2.5 (lines 119–123) changes the staleness argument of `sweep_cases` and `sweep` and all their callers to `SweepTimes`. The callers are `sweep_cases` at `store/case_ends.py:218` plus five callers (line 56), and `sweep` in seven modules of `operations`. It also adds the mandate sweep, the `machine_runs.document` `json_each` read, and changes `cases_due` (`case_ends.py:229`). Split it: the `SweepTimes` change with its mechanical updates first, then the mandate sweep and its reads.

### [CONCERN] 4.1 takes the reading of his words, which 5.2 defines

4.1 (`mandate_next`, pure) takes "the reading of his words" and applies D8's rows 3 and 4, so it needs a `go_on`/`hold`/`neither` value. That value is created in 5.2 (task line 177), which comes after section 4's commit (line 171). Nothing says where it lives when 4.1 is built. Define it in 4.1 and have 5.2 return it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The two new tables get no owner trigger

The store contract says each table that carries `owner_id` has a `BEFORE INSERT` trigger `<table>_owner_required` that aborts on null (`docs/store-contract.md:714`). `cases` has one (`docs/store-contract.md:725`). `mandates` and `mandate_steps` both carry `owner_id` (design lines 391 and 396). 1.3 names no trigger for either, and 1.6 tests none. Add `mandates_owner_required` and `mandate_steps_owner_required` to 1.3, and list them in 1.5.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `open_mandate_case` cannot take the mandate's machine as written

`_insert` binds `acting_machine_name(transaction)` and takes no machine argument. 2.3 says `open_mandate_case` takes "the mandate's machine", and D7 says a sweep may run on another machine. 2.3 does not say to add that parameter to `_insert`, or to have `open_for_pm` and the judging writer pass the acting machine. Name that change in 2.3.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The stop cannot reach the reading of his words

5.1 gives `call_claude` an optional stop event, and 5.2 sends the reading through `ask_plain`. But `ask_plain(prompt, model, seconds, *, max_cost_usd, cwd)` takes no event. D5 (design line 248) and 8.5 (task line 249) need a reading still running to be stopped when the judge decides. Name adding the event to `ask_plain` in 5.1 or 5.2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `list mandates` has no view registered

`_list_result` looks up `_LIST_VIEWS[subject]` for every subject except none (line 314). The dict has seven entries. 6.5 adds `ListSubject.MANDATES` and a view in `list_mandates.py`, but not the registration. So `list mandates` raises `KeyError` on the served path. Name the entry in 6.5.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The new CLI registration is not wired into the parser

`build_parser` calls each registration function by name (lines 74–158). 6.6 creates `cli/registration_mandates.py` but names no call from `build_parser`, so `carry-on` and `carry-stop` would not parse. Name the calls in 6.6.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The new MCP tools are not appended to `TOOLS`

`TOOLS` takes each tool module by splat (lines 307–308: `*MESSAGE_TOOLS`, `*STANDING_TOOLS`). 6.7 creates `mcp/mandate_tools.py` but names no append, so the server would not offer `carry_on` or `carry_stop`. Name the append in 6.7.

Reviewer: haiku-xhigh, run 1

### [CONCERN] 13.3 repeats the walkthrough that 9.2 already ran

9.2 (lines 261–262) runs steps 2–8 and 11. 13.3 (lines 327–328) runs steps 1–11 again. Steps 9 and 10 are the browser and live tests already named in 13.1 and 12.2. Cut 13.3 to steps 1 and 11, and keep 9.2's run.

Reviewer: haiku-xhigh, run 1

### [CONCERN] No test asserts that each HoldReason has a place in the list

The design's Technical Requirement (design line 465) says a test names each `HoldReason` and holds that it has a text, a rule for lifting and a part of the list. 4.2 covers the rule (line 165) and 4.4 the text (line 168). No task asserts the list part: 2.7 only reaches each state in a walk, and 7.5 covers answers. Add the assertion to 7.5.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `open_mandate_case` cannot write a hold's case through INSERT_CASE or `_insert`

`INSERT_CASE` writes no `needs`, `question` or `recommendation` (src/amoeba/store/sql_cases.py:37–43). `_insert` takes the machine from `acting_machine_name(transaction)` (line 250), which is the caller's machine. A hold's case needs all three fields set (design line 272), and its mandate's machine, which a sweep run on another machine does not have. Task 2.3 (line 115) says only "with the mandate's machine and number". Name the change: extend the insert or add a second statement in the same transaction, and pass the machine into `_insert`. `open_for_pm` (cases.py:184) sets none of the three fields.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The import rule that the code facts cite does not exist, so the hub-never-imports rule is unenforced

Line 65 says the test "lets no step, and nothing the hub reaches, import a module that runs `cf`, `sq` or `git`". It does not. `FORBIDDEN` (lines 38–74) has no entry for `operations/steps`, and its `hub` entry forbids only direct `amoeba.upstream` imports. The one transitive check, `test_the_hub_reaches_no_client_module_through_any_import` (lines 267–273), looks only for `amoeba.client`. So a step can import `plan_gather`, which reaches `cf` through `gate_read`, and nothing fails. The design relies on the rule (design line 122: the hub's steps never import `plan_gather` or `mandate_words`), and no task (3.5, 6.1, 6.2) adds a test for it. Correct line 65, and add a named task for a transitive check from `hub` and `operations/steps` that forbids `plan_gather`, `mandate_words` and the upstream modules.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A failed reading of his words has no outcome in D5 or in task 4.1

D8 says a call that fails holds the mandate as `unreadable`, and its words then count as unread (design line 311). Test Case 8.5 (line 248), "'stop' typed and the reading of it fails: held", depends on that outcome. D5's twelve rows have no row for a failed reading (design lines 225–238). Task 4.1 (line 161) takes the reading as an input without saying what a failed one gives, and 5.2 (line 180) covers only the second call's `hold` for copied words that are not in his record. Add the row to 4.1 (`unreadable`, his words count as unread) and a case to 4.2.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The privacy rule forbids the quoting that D2 and walkthrough step 3 require

Line 74 says "No error, log line or refused request holds his words, a case's text or a model's reply." D2 step 4 (design line 183) requires `not_what_was_said` with "his words quoted for each difference". Walkthrough step 3 (design line 511) expects the refusal to quote "stop before 102". Tasks 5.2 and 6.3 do not say which wins. Decide in the rule: a refusal of his own command may quote his words to him, while logs and fixtures may not. Then say so in 6.3.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Design Test Case "stand_in_decides off: the page says so" has no page test

Design line 637 requires that the page says decisions are off. Task 4.2 (line 163) covers the outcome, and 11.4 (line 296) says the page shows it. Task 11.6 (line 298) lists the page tests (states, stop, form, markup, empty) and none checks the decisions-off text. Add it to 11.6.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 5.1 cannot stop `call_claude` as written

Task 5.1 (lines 175–176) requires an event that ends "the call's process and its children". `call_claude` uses `subprocess.run(..., timeout=seconds)` (lines 104–113). That cannot be stopped from another thread, its timeout kills only the direct child, and it starts a new session only in `apart_from_the_terminal` mode (line 112). The task must name a `Popen` with a wait loop, a new session for every stoppable call, and a kill of the process group. `tests/operations/test_claude_call.py` already exercises `call_claude`, so its cases must still pass.

Reviewer: haiku-xhigh, run 2

### [CONCERN] No wheel test names `mandate_instructions.md`

Design line 466 lists `mandate_instructions.md` among the wheel files. Task 10.2 (line 272) puts it in the wheel. Task 5.4 (line 185) tests the wheel for `mandate_give.md` and `mandate_read.md` only, and no task names the third. The list pinned at `tests/test_wheel_contents.py:16–19` needs it added, and 10.3 should say so.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Section 6 is too large for one commit

Section 6 has nine tasks: four hub steps and `DOOR_VERSION` (6.1), the machine operation (6.3), `carry_stop` (6.4), `list mandates` (6.5), the CLI (6.6), MCP (6.7), tests (6.2, 6.8), and docs (6.9). They share one commit at line 214, which spans the hub and the machine. Split after 6.2: the hub steps and version (6.1–6.2) get their own marker, and the machine surfaces (6.3–6.9) follow.

Reviewer: haiku-xhigh, run 2

### [NOTE] Append `mandate_id` to `CASE_COLUMNS`

`case_from_row` reads by index (`src/amoeba/store/cases.py:280-312`). 2.3 says `CASE_COLUMNS` gains `mandate_id`. Appending it after `took_recommendation` (index 35) keeps every index. Inserting it anywhere else shifts them all.

Reviewer: haiku-xhigh, run 1

### [NOTE] The hold's case has no `expires_at` value

`INSERT_CASE` writes `expires_at`, which is `NOT NULL` (`src/amoeba/store/sql_cases.py:41`; `030_case_answers.sql:52`). `DELETE_EXPIRED_CASES` deletes closed cases at that time (`src/amoeba/store/sql_cases.py:172`). D7 gives the hold's case values for most columns but not this one. Add its value to the design, and name it in 2.3.

Reviewer: haiku-xhigh, run 1

### [NOTE] `steps_left` mirrors plan state, and its reason is not recorded

The no-mirror test (`tests/store/test_schema_holds_no_mirrored_state.py:3-8`) asks whether each new column mirrors Context Forge or Squadron. `steps_left` is a copy as of the last look. 1.5 asks for each column's reason, and the design gives none for this one. Record one in 1.5.

Reviewer: haiku-xhigh, run 1

### [NOTE] Page file names lack their folders

1.2 (line 93) and 7.4 name `constants.ts`, `case-words.ts`, `Outcome.tsx`, `needs-you-schemas.ts` and `write-schemas.ts` without folders. They are at `page/src/data/`, `page/src/activity/`, `page/src/answer/`, `page/src/data/` and `page/src/data/`. Give each its folder.

Reviewer: haiku-xhigh, run 1

### [NOTE] "The page's four commands" is never listed where it is used

Lines 104, 230 and 330 rely on the phrase, and line 70 mentions the commands only in passing. `page/package.json` defines `lint`, `typecheck`, `test` and `build`. Name them at line 70.

Reviewer: haiku-xhigh, run 1

### [NOTE] Fixtures for Context Forge output should be invented

3.4 says "tests on output recorded from Context Forge 0.19.39". Line 74 says fixtures are invented, and 3.3 says "invented ids and paths" for its listing. Say the same in 3.4, and say how the recording is made.

Reviewer: haiku-xhigh, run 1

### [NOTE] "by hand" in 9.1 reads like a person's step

"Tried by hand with `sq run`" describes the agent's own run. Write "run `sq run` directly" so no one reads it as a hand-off.

Reviewer: haiku-xhigh, run 1

### [NOTE] The hook's exit code 1 is not in the design

8.3 gives exit 1 when the hub cannot be reached after an earlier step. D5 (design line 250) says only that stderr is written. Add the code to the design or drop it.

Reviewer: haiku-xhigh, run 1

### [PASS] Code facts in the Context Summary hold

Verified: `sweep_cases` has five callers, and `sweep`/`sweep_due` have seven operations callers. `standing()` gives OTHER_HOOK (`src/amoeba/operations/turn_decisions.py:63`). `call_claude` uses `subprocess.run` (`src/amoeba/operations/claude_call.py:104`). `CASE_COLUMNS` is read by position. `_dealt_with` and `CLOSED_WORDS` name every closed reason. `refs_args` takes `held_by`. The five pinning test files, the stubs and `cf_stub_gates.py` exist. `EXPECTED_SCHEMA_VERSION` is 30 and `DOOR_VERSION` is 14. The `RENAME_*` set and the three-rename loop match. The config keys the plan uses exist, so no new key is needed.

Reviewer: haiku-xhigh, run 1

### [PASS] Test Cases covered except one

Of design Test Cases 601–647, every line has a test task except 606 (above). The rest map to 1.6, 2.7, 3.2, 3.6, 4.2, 4.4, 5.4, 6.8, 7.5, 8.5, 10.3 and 11.3.

Reviewer: haiku-xhigh, run 1

### [PASS] Commit markers placed at tested points; no merge or push

Markers are plain lines at section ends, after working states. No task merges or pushes a branch, and no step is handed to the Project Manager.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2.4 uses hold texts that 4.3 creates later

Task 2.4 writes holds with a question and recommendation. Those words come from `mandate_texts.py`, which 4.3 (line 166) creates after the store section. Say that 2.4 takes them as arguments, as design line 272 implies, so section 2 needs nothing from section 4.

Reviewer: haiku-xhigh, run 2

### [NOTE] `mandate_id` must be appended to CASE_COLUMNS

`case_from_row` reads `CASE_COLUMNS` by index, and the last column is `row[34]` (line 311). `mandate_id` must be appended to the end of `CASE_COLUMNS` (`store/sql_cases.py:27–34`) and read as index 35. Task 2.3 (line 115) does not say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] The reply-before lookup must skip mandate cases in its inner MAX

`SELECT_ANSWER_BEFORE` picks its row from an inner `MAX(case_id)` below the number (lines 96–99). Filtering only the outer `WHERE` (task 2.6, line 124) still lets a hold be the chosen row, and the reply to the question before it is then lost. Say that the inner `MAX` skips the entry point. The test at 2.7 (line 129) would catch the error.

Reviewer: haiku-xhigh, run 2

### [NOTE] "Pair of D8's table" in 4.2 is ambiguous

D8's table has three words and two states: that is six pairs or three rows. Say which the test should cover.

Reviewer: haiku-xhigh, run 2

### [NOTE] Section 10 says it is one commit, but 10.6 has a second marker

The section header says "Section 10 is one commit". Task 10.6 (line 288) adds a second marker within the same section. Say that 10.6 has its own commit.

Reviewer: haiku-xhigh, run 2

### [NOTE] "The page's four commands" is defined only in the rules

Lines 104, 230, 300 and 330 refer to "the page's four commands". Line 70 is the only place that names them (lint, typecheck, test, build). Say so where they are used, or in one place in the rules.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 12.2's success command sets one of the live tier's four variables

The success line sets only `AMOEBA_LIVE_CHANNEL_MODEL=sonnet`. The live stand-in tier also needs the answer model, the check model and the max cost, as the 320 slice's live step names them (`project-documents/user/slices/320-slice.cases.md:562`). Add them to the command.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 13.3 reruns part of 9.2

Task 13.3 reruns steps 1–11, which includes 9.2's steps 2–8 and 11 (line 261). A rerun after the grant and page changes is reasonable, but say why it is needed.

Reviewer: haiku-xhigh, run 2

### [NOTE] Squadron and Context Forge facts are unverified in this review

I had no shell, so I could not run `cf` or `sq`. The facts at task lines 55 and 81–96, and the recorded shapes in 3.4 (line 147), are unverified here. Every other code claim in the file's code facts (lines 53–66) and in its task text checked out, apart from the import claim above.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 23785 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 156
- Tokens — prompt / cached / cache write / completion / reasoning: 10964689 / 10356168 / 608403 / 364057 / not computed
- Duration: 1424.2 s
- Cost: $1.78
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Task numbers are those of the revised task file.

- Finding 1: fixed. The Test Case "second mandate while a run goes" is in 2.5 (the first `replaced`, its step `left`) and in 4.2 (row 6).
- Finding 2: fixed. 1.3 names the three `CHECK` lists and the values each gains.
- Finding 3: fixed. 1.4 names `mandate_held`, `mandate_ended` and `moved_on` as pending walks, and 2.10 supplies all three.
- Finding 4: fixed. 12.1 adds `tests/load/test_mandate_load.py` with its bound, says that CI's `load` group runs it, and has it in the success command.
- Finding 5: fixed. The $400 limit is gone. 10.6 allows three sample runs at most, 12.2's reruns among them; a third miss is `BLOCKED:` as a change of scope.
- Finding 6: fixed. Each test task follows its implementation directly in sections 1, 2, 5, 6, 7, 8 and 11.
- Finding 7: fixed. The old 2.5 is now 2.6 (`SweepTimes`, with its own commit) and 2.7 (the mandates' sweep); the old 6.1 is now 6.1 and 6.3.
- Finding 8: fixed. 4.1 defines the type of the reading, and 5.3 returns it.
- Finding 9: fixed. 1.3 names the two owner triggers, 1.4 tests them and 1.7 documents them.
- Finding 10: fixed. 2.3 has `_insert` take the machine; the two existing writers pass the acting one, as today, and a test holds it.
- Finding 11: fixed. 5.1 gives the event to `ask_plain` too, which hands it to `call_claude`.
- Finding 12: fixed. 6.10 names `_LIST_VIEWS` and the result types of `list_view.py` and `wiring_results.py`.
- Finding 13: fixed. 6.12 names `build_parser` in `cli/parser.py` and the documents in `cli/commands.py`.
- Finding 14: fixed. 6.14 puts the two tools into `TOOLS`, as `STANDING_TOOLS` is.
- Finding 15: fixed. 13.3 runs step 1 only, and says where each other step was run.
- Finding 16: fixed. 7.6 tests for each `HoldReason` that its entry is there, in the part that D7 gives it.
- Finding 17: fixed. 2.3 has `INSERT_CASE` gain `needs`, `question`, `recommendation` and `mandate_id`.
- Finding 18: fixed, though wrong in part: the rules exist in `tests/test_import_boundaries.py` (`RUNS_EXTERNAL_TOOLS`, `CLIENT_PART_MODULES`). They did not cover the new modules, so 3.5 and 5.3 add `plan_gather` and `mandate_words` to the list, and the code fact is exact now.
- Finding 19: fixed. The design's D5 row 3, D7 and D8 say that a failed reading holds as `unreadable`, with his words unread; 4.1 and 4.2 cover it.
- Finding 20: fixed. The privacy rule, 6.6 and the design's Patterns name the one exception: `not_what_was_said` quotes his words to whoever made the call, and no log has them.
- Finding 21: fixed. 11.6 tests that the page says when `stand_in_decides` is off.
- Finding 22: fixed. 5.1 says how a call is stopped: `Popen` in a session of its own, waited for in short turns, its process group ended with `terminate_group`.
- Finding 23: fixed. 10.3 names `tests/test_wheel_contents.py` for `mandate_instructions.md`.
- Finding 24: fixed. Section 6 has two commits: the hub's steps (6.1 to 6.5) and the machine's surfaces (6.6 to 6.16).
- Finding 25: rejected, no change. `CASE_COLUMNS` is read by position, which the code facts say; where the column goes is the implementer's.
- Finding 26: rejected, no change. A detail for the implementer, inside 2.3.
- Finding 27: rejected, no change. A note that asks only for a recorded reason; 1.7 documents the columns with their reasons.
- Finding 28: rejected, no change. The file names are unique under `page/`.
- Finding 29: rejected, no change. The four commands are named once, in the rules that hold for every task.
- Finding 30: rejected, no change. The rules say that fixtures are invented.
- Finding 31: fixed. "by hand" is gone from 9.1.
- Finding 32: rejected, no change. Exit 1 is the hook's existing convention for a failure.
- Finding 33: pass, no change.
- Finding 34: pass, no change. The one exception is finding 1.
- Finding 35: pass, no change.
- Finding 36: rejected, no change. The functions of 2.4 take the question and the recommendation as arguments.
- Finding 37: rejected, no change. As finding 25.
- Finding 38: rejected, no change. 2.9 has the lookup skip a mandate's cases, and the test in 2.10 fails if its inner `MAX` does not.
- Finding 39: rejected, no change. D8 has one table.
- Finding 40: rejected, no change. The section's first line already says "but for the replay's notes".
- Finding 41: rejected, no change. As finding 29.
- Finding 42: rejected as wrong. Slice 324 ran `tests/live/stand_in` with only `AMOEBA_LIVE_CHANNEL_MODEL` set: 120 passed, none skipped.
- Finding 43: fixed by the change for finding 15.
- Finding 44: no change. The Squadron and Context Forge facts were tried on 20261231 against the installed 0.26.15 and 0.19.39.
