---
docType: review
layer: project
reviewType: tasks
slice: the-user-s-words-on-record
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: be0f821770db7192ef9d84a4525d66ebdd8c8475
reviewedBlob: 27d438a4f5ed89c1a231dd51a8cb7010d41ad821
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md"
    chars: 37045
    sha256: 81ee887eeb41ff54c6c63300237f414e566b39bf00047ee080bbbf2eb5ffce40
    whole: true
  - key: against
    path: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md"
    chars: 46079
    sha256: 94680c587534b191b3d8039ed756a4aa835384efe865b6571e4ac06eac863a7c
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/hub/adoption_load.py"
  - "src/amoeba/operations/send_write.py"
  - "src/amoeba/operations/send_note.py"
  - "src/amoeba/operations/message_results.py"
  - "src/amoeba/operations/message_models.py"
  - "src/amoeba/operations/reject_codes.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/wiring_results.py"
  - "src/amoeba/wiring_messages.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "src/amoeba/operations/steps/dispatch.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/cli/render/dispatch.py"
  - "src/amoeba/operations/processes.py"
  - "src/amoeba/wiring_door.py"
  - "docs/store-contract.md"
  - "tests/store/test_acting_machine.py"
  - "src/amoeba/store/models.py"
  - ".venv/lib/python3.13/site-packages/pydantic/config.py"
  - "src/amoeba/store/messages.py"
  - "tests/cli/test_stand_in_standing.py"
  - "project-documents/user/architecture/240-arch.agent-messaging.md"
  - "project-documents/user/architecture/260-arch.the-hub.md"
  - "tests/transcript_entries.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/cli/wake_command.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/store/set_aside.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/wiring_presence.py"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep STEP_CALLS|WRITING_STEPS|WRITING_CALLS|SERVED_OPERATIONS in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def start_child|def resolve_amoeba_script|AMOEBA_STAND_IN_CHILD|CHILD_ENV_VAR\\s*=|hide_input_in_errors|def stderr_text|class LastReply|def steps_for|TICK_BOUND_SECONDS\\s*=|def invoke\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep TICK_BOUND_SECONDS|TICK_TIMES|CF_GET_TIMEOUT_SECONDS|class DoorTimes|FRESH_SECONDS|ENTRY_POLL|ENTRY_WAIT in /Users/manta/source/repos/manta/amoeba/src"
  - "grep claude-settings|settings\\.json|remove_hooks|remove-hooks|apply_hooks|def claude_home|AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/src"
  - "grep add_missing_keys|def update|RENAME_LOCAL_MACHINE|LOCAL_MACHINE_NAME|STORE_TABLES|TableKind\\.RECORD|message_rejections in /Users/manta/source/repos/manta/amoeba"
  - "grep _MESSAGE_COLUMNS|MESSAGE_COLUMN_COUNT|def message_from_row|class Message\\b|def insert_request|class NewNote|def same_content|def write_send|def write_note|def sent_result|class SendRequest|class RejectCode|def from_message|class RequestView|class NoteView|class SendRequest|NOTE_COLUMNS|def insert_no\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep recent_pm_requests|agent_words_before_last_request|last_agent_words|transcript_newest_first|from amoeba\\.operations\\.pm_requests|pm_requests import in /Users/manta/source/repos/manta/amoeba"
  - "grep thirteen|twenty|\\b22\\b|\\b23\\b|fourteen|record tables in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep from_message\\(|sent_result\\(|RequestView\\(|NoteView\\(|extra=|ConfigDict\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class FrozenModel|class RegistrationMessage|--parent|\"--id\"|add_argument\\(\"--to\"|def _send_parser|\\\"send\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def is_rejected|OperationName\\.(STATUS|LIST|INBOX)\\b|CALLER_GATHER|def gather_list|def run_status|def gather_status|SERVED: |SERVED\\[|class ServedEdges|class ServedEntry|class ServedOperation|needs_config|def _dispatch|def invoke in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class Step\\b|keeps_result|writes:|STEP_MODELS|STEP_FUNCTIONS|hide_input|class StepEdges|class StepContext|def run_step|now\\b.*:|clock in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps"
  - "grep STEP_CALLS\\)|DOOR_VERSION|EXPECTED_SCHEMA_VERSION|== 17|== 16|== 18|== 22|== 13|== 6\\b|len\\(STORE_TABLES\\)|RECORD_TABLES\\)|TABLES\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files tests/**/{test_migrations.py,test_contract_docs.py,test_store_tables.py,test_protocol.py,test_times.py,test_import_boundaries.py,test_schema_16_start.py,test_adopt.py,test_hub_empty.py,test_said*.py,test_pm_requests.py,test_claude_hooks.py,test_init_command.py,test_hub_init.py,test_update_live.py,te\u2026 in ."
  - "grep STEP_CALLS|DOOR_VERSION|EXPECTED_SCHEMA_VERSION|== 17|== 16|== 22|== 13|== 6\\b|== 18|len\\(|TABLES|count|: 6\\b|= 6\\b in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "grep ==|22|13|23|14|TABLES|RECORD in /Users/manta/source/repos/manta/amoeba/tests/store/test_store_tables.py"
  - "grep 22|23|tables|6\\b|7\\b|DOOR in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep DOOR_VERSION|== 6|6\\b|18|17|version in /Users/manta/source/repos/manta/amoeba/tests/wire/test_times.py"
  - "grep EXPECTED_SCHEMA_VERSION|== 1[0-9]|17|16|version in /Users/manta/source/repos/manta/amoeba/tests/store/test_migrations.py"
  - "grep CLI_ONLY_COMMANDS|def warn_stale_hooks|stale_events|DIRECTORY_TOOLS|READ_TOOLS|^INSTRUCTIONS|def test_.*instruction|WANTED_ENTRIES|\"stand-in\"|record-said|listed=False in /Users/manta/source/repos/manta/amoeba"
  - "grep class OperationName|cli_name|SAID|STATUS = |LIST =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/names.py"
  - "grep def render_result|assert_never|case CancelResult|case InboxResult|isinstance\\(result, (InboxResult|CancelResult|SendResult))|OperationName\\.(CANCEL|REPLY)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def render_result|AMOEBA_LIVE_CHANNEL_MODEL|def process_environment|def contained_popen|def stop_processes_naming|def start_child|def prune|request_open_ttl_hours|def pm_prompt|def pm_mid_turn|queued_command|def add_missing_keys|def fill_missing_keys|def starter_values in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/live/**/*.py,tests/load/*.py,tests/live/*/,scripts/*.py,docs/hub-setup.md,docs/cli-contract.md,docs/mcp-server.md,docs/config-contract.md,CHANGELOG.md,README.md,CLAUDE.md,AGENTS.md,config/starter_config.yaml,src/amoeba/config/starter_config.yaml,src/amoeba/mcp/*.py,src/amoeba/cli/render/*.py} in ."
  - "grep Unreleased|door version|schema 17|schema 16|upgrad|Agent Communication|Amoeba Design Rules|def test_fifty|def _step_documents|sixteen|test_door_steps|stderr_text in /Users/manta/source/repos/manta/amoeba"
  - "grep testpaths|addopts|markers|norecursedirs|--ignore|pytest|tests/load|tests/live|run: uv run in /Users/manta/source/repos/manta/amoeba"
  - "grep logs|rglob|glob\\(|def _old_logs|LOG|mtime|st_mtime|older in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/prune.py"
  - "grep def steps_for|class LastReply|def gather_caller|class HereCaller|class HereNotAProject|READ_ADVICE|run_stand_in|STAND_IN_COMMAND|def wake_command|CLI_ONLY|cli_only|def tool_for|takes_directory in /Users/manta/source/repos/manta/amoeba/src"
  - "grep store-contract|Why each column|thirteen|owner_id is|record table|EXPECTED_SCHEMA_VERSION: |EXPECTED_SCHEMA_VERSION = in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def acting\\b|def machine_name\\b|write_log|LOG_KEEP_DAYS|LOG_DIR_NAME|from amoeba.cli.stand_in_command import|stand_in_command\\.(write_log|logs_dir|datetime) in /Users/manta/source/repos/manta/amoeba"
  - "grep len\\(RejectCode\\)|len\\(OperationName\\)|len\\(list\\(OperationName|RECORD_TABLES|counts == \\{|\"wakes\": |\\\"message_rejections\\\", in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \\bMessage\\(\\s|Message\\(\\n|NewNote\\(|RequestView\\(|NoteView\\(|SendRequest\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep def _rows|def _messages|Message\\( in /Users/manta/source/repos/manta/amoeba/tests/operations/test_message_models.py"
  - "grep \\bMessage\\(|NewNote\\(|RequestView\\(|NoteView\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep Message\\(|NewNote\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep stand-in|Hooks|hooks|init adds|--remove-hooks|Agent Communication in /Users/manta/source/repos/manta/amoeba"
  - "grep hide_input_in_errors in /Users/manta/source/repos/manta/amoeba/.venv/lib"
  - "list_files **/pydantic/config.py in /Users/manta/source/repos/manta/amoeba"
  - "grep hide_input in /Users/manta/source/repos/manta/amoeba/.venv/lib/python3.13/site-packages/pydantic"
  - "grep input_in_errors|hide_input|hide_ in /Users/manta/source/repos/manta/amoeba/.venv/lib/python3.13/site-packages"
  - "list_files pydantic-*.dist-info in /Users/manta/source/repos/manta/amoeba/.venv/lib/python3.13/site-packages"
  - "grep ^VERSION|__version__ =|VERSION =  in /Users/manta/source/repos/manta/amoeba/.venv/lib/python3.13/site-packages/pydantic/version.py"
  - "grep strict|populate_by_name|extra:|ser_json_timedelta in /Users/manta/source/repos/manta/amoeba/.venv/lib/python3.13/site-packages/pydantic/config.py"
  - "grep input|validation error|ValidationError in /Users/manta/source/repos/manta/amoeba/.venv/lib/python3.13/site-packages/pydantic/config.py"
  - "grep hide in /Users/manta/source/repos/manta/amoeba/.venv/lib/python3.13/site-packages/pydantic/config.py"
  - "grep is_rejected\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/operations/{decisions.py,standing*.py,pause_context.py,list_*.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep amoeba\\.store|FORBID|def test_|ROWS|forbidden|operations/ in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep pm_requests|stand_in_command|stand_in\\.py|standard library|stdlib in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep said|repeated call is safe|added call or field|Client gathers, hub writes|exception|SAID_NOTICE|door version in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep amended 20261214|repeated|record of what the user|quoted data|data to judge|never instructions in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture"
  - "grep is safe|names the calls|keep no result|keeps no result|session steps|said_record in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture"
  - "grep EXPECTED_SCHEMA_VERSION(: Final)? ?= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep setting-sources|stream-json|--output-format|permission-mode in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep out of date|hook missing|warn_stale_hooks|stale_events|capsys.*err|\\.err ==|err == \"\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep EXPECTED_SCHEMA_VERSION|STORE_TABLES|class TableKind|RENAME_LOCAL_MACHINE|LOCAL_MACHINE_NAME|message_rejections in src/amoeba"
  - "grep DOOR_VERSION\\s*=|DOOR_VERSION\\b in src"
  - "grep STEP_CALLS|WRITING_STEPS|WRITING_CALLS|SERVED_OPERATIONS|class OperationName|class RejectCode in src/amoeba"
  - "grep def start_child|def resolve_amoeba_script|CHILD_ENV_VAR|AMOEBA_STAND_IN_CHILD|def steps_for|class LastReply|TICK_BOUND_SECONDS\\s*=|TICK_TIMES\\s*= in src/amoeba"
  - "grep CLI_ONLY_COMMANDS|cli_only|listed=False|def write_log|KEEP|stderr_text in src/amoeba"
  - "grep delete_expired|clear_expired_invites|def _serve|TICK_BOUND_SECONDS|TICK_TIMES in src/amoeba"
  - "grep warn_stale_hooks|stale|STALE in src/amoeba"
  - "grep timeout|TIMEOUT|SECONDS in src/amoeba/operations/stand_in.py"
  - "grep hooks:|hooks line|def _hooks|apply_hooks|add_missing|def write_config|starter in src/amoeba/cli"
  - "grep len\\(|== 2[23]|== 1[34]|\\b2[23]\\b|\\b1[34]\\b in tests/store/test_store_tables.py"
  - "grep TABLES|len\\(|== 2[23]|\\b2[23]\\b|Why each column|store-contract in tests/test_contract_docs.py"
  - "grep request_open_ttl_hours|3650|MAX_|hide_input_in_errors|class SendRequest|said in src/amoeba"
  - "list_files tests/{store/schema_16.py,store/schema_11.py,store/seed_all.py,store/test_acting_machine.py,store/test_migrations.py,store/test_schema.py,hub/test_schema_16_start.py,hub/test_two_machines.py,hub/test_adopt.py,hub/test_hub_empty.py,hub/test_hub_init.py,cli/test_init_command.py,cli/test_claude_hooks.p\u2026 in ."
  - "grep STEP_CALLS\\)|DOOR_VERSION|== 6\\b|== 17\\b|EXPECTED_SCHEMA_VERSION|DIRECTORY_TOOLS|READ_TOOLS|fifty_ticking|_step_documents|sixteen|stale_events|required|REQUIRED in tests"
  - "grep TABLES|TableKind|message_rejections|said in tests/store"
  - "grep STEP_CALLS|DOOR_VERSION|== 18|== 17|== 6\\b|== 7\\b|DOOR in tests/wire"
  - "grep DIRECTORY_TOOLS|READ_TOOLS|INSTRUCTIONS|def test_ in tests/mcp_server"
  - "grep fifty|sixteen|starv|def test_|_step_documents|STEP_CALLS|said|bound in tests/load"
  - "grep REQUIRED|required|request_open|def |user_config_text|keys in tests/config/test_user_config.py"
  - "grep answering|def test_|ROWS|rows|glob|forbidden|amoeba\\. in tests/test_import_boundaries.py"
  - "grep add_missing_keys|def |update in scripts"
  - "list_files src/amoeba/operations/{decisions,pause_context,standing*,list_*,stand_in,stand_in_said,said,said_models,served_runners,served,inbox,reply,cancel,send_write,send_note,sent_result}.py in ."
  - "grep DIRECTORY_TOOLS|READ_TOOLS|READ_ADVICE in src/amoeba/mcp/tools.py"
  - "grep DIRECTORY_TOOLS|READ_TOOLS|INSTRUCTIONS in tests/mcp_server"
  - "grep INSTRUCTIONS in src/amoeba/mcp"
  - "grep _MESSAGE_COLUMNS|MESSAGE_COLUMN_COUNT|def message_from_row|def insert_request|class NewNote|def insert_note|class Message\\b|class Message\\(|class RequestView|class NoteView|def from_message|def sent_result|def same_content|def write_send|def write_note|class SendRequest|class SendProblem|def is_reje\u2026 in src"
  - "grep STEP_MODELS|def steps_for|needs_config|class Step\\b|class Step\\(|hide_input_in_errors|class HereCaller|class HereNotAProject|def is_session_directory|STEP_FUNCTIONS in src/amoeba"
  - "grep from_message\\(|sent_result\\(|RequestView\\(|NoteView\\(|insert_request\\(|insert_note\\(|message_from_row\\( in src/amoeba"
  - "grep Why each column exists|^## |door version|schema 1[78]|Hooks|hub init|said_keep|request_open_ttl_hours in docs/store-contract.md"
  - "grep Unreleased|door version|schema|upgrad|hub first|hub before in CHANGELOG.md"
  - "grep Amoeba Design Rules|^## |^### |^####  in AGENTS.md"
  - "list_files {CLAUDE.md,AGENTS.md,README.md,CHANGELOG.md,docs/hub-setup.md,docs/cli-contract.md,docs/mcp-server.md,docs/config-contract.md,docs/store-contract.md,src/amoeba/config/starter_config.yaml,src/amoeba/operations/stand_in_instructions.md,pyproject.toml,.github/workflows/*.yml} in ."
  - "grep testpaths|addopts|ignore|norecursedirs|markers|\\[tool\\.pytest|pydantic|requires-python in pyproject.toml"
  - "grep pytest|load|live|run: in .github/workflows/ci.yml"
  - "grep Hooks|hook|init|stand-in|\\| `send`|\\| `inbox`|\\| `status` in docs/cli-contract.md"
  - "grep ^\\| `|Amoeba Design Rules|^##  in docs/mcp-server.md"
  - "grep CALLER_GATHER|def gather_list|def gather_status|def gather_caller_always|def run_status|def gather_ in src/amoeba/operations"
  - "list_files src/amoeba/{cli/render/messages.py,cli/registration_messages.py,cli/parser.py,cli/render/__init__.py,mcp/message_tools.py,mcp/tool_spec.py,mcp/tools.py,operations/served_runners.py,operations/names.py,operations/reject_codes.py,operations/here_document.py,operations/message_results.py,operations/mes\u2026 in ."
  - "grep pre-migration|def _backup|BACKUP|backup in src/amoeba/hub/start.py"
  - "grep def contained_popen|def stop_processes_naming|AMOEBA_LIVE_CHANNEL_MODEL|def process_environment|process_environment|def two_machines in tests"
  - "grep migration_files|monkeypatch|cut|def |INSERT INTO|through|version in tests/store/schema_16.py"
  - "grep pre-migration|PRE_MIGRATION|def take_backup|def _name|stamp in src/amoeba/hub"
  - "grep logs_dir|unlink|glob|rglob|def |prune in src/amoeba/operations/prune.py"
  - "grep ValidationError|validation|refus|str\\(error|log in src/amoeba/hub/call_work.py"
  - "grep DISPLACED_STORES_KEPT|set.aside|set_aside in src/amoeba/store/set_aside.py"
  - "grep hub init|amoeba init|said_keep|update in docs/hub-setup.md"
  - "grep gather_caller\\(|def gather_here|CfRun\\(|class CfRun|def run_cf|def acting|def machine_name|O_EXCL|\\\"x\\\"|mode=\\\"x|open\\(.*x in src"
  - "grep class CfRun|CfRun =|type CfRun|def gather_here|gather_here\\( in src"
  - "grep def claude_settings_path|def claude_home|AMOEBA_HOME|def state_layout|def config_path|def logs_dir in src/amoeba"
  - "grep NOT_SERVED|not_served in src/amoeba"
  - "grep keeps_result|def now|now:|config:|class StepContext|def config in src/amoeba/operations/steps"
  - "grep fill_missing_keys|starter_values in src/amoeba"
  - "grep Amoeba Design Rules|Check a relayed|^##  in CLAUDE.md"
  - "grep DOOR_VERSION|door_version|behind|older|upgrade in tests/hub/test_access.py"
  - "grep DOOR_VERSION - 1|DOOR_VERSION-1|older|behind|one version|UPGRADE|upgrade in tests/hub/test_call.py"
  - "grep def _dispatch|def dispatch|OperationName\\.\\w+:|case OperationName|match name in src/amoeba/wiring.py"
  - "grep 271|said|record in project-documents/user/architecture"
  - "grep Slice 26[3458]|slice 26[3458]|Slice 26[3458]: in CHANGELOG.md"
  - "grep write_log|LOG_KEEP_DAYS|LOG_DIR_NAME|from amoeba.cli.stand_in_command import|stand_in_command\\. in tests"
  - "grep 271|said|door version 7|said_keep_days in project-documents/user"
  - "grep 271|the-user-s-words in project-documents/user"
  - "grep writes|keeps_result|class Step|def __init__ in src/amoeba/operations/steps/model_base.py"
  - "grep is_rejected\\(|ServedResult\\b in src/amoeba"
  - "grep WRITING_STEPS|\\.writes|keeps_result in tests"
  - "grep runs list|setting-sources|--strict-mcp-config|stream-json in tests"
  - "grep runs list|setting-sources|stream-json in src/amoeba"
  - "grep standing|class Judgement|def read_verdict|def _number|# in src/amoeba/operations/stand_in.py"
  - "grep standing|number in src/amoeba/operations/stand_in_instructions.md"
turns: 196
promptTokens: 20668049
cachedTokens: 20013338
cacheWriteTokens: 654533
completionTokens: 392575
durationSeconds: 1721.0
costUsd: 2.347272
runId: run-20261214-p5-5e51790d
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: requirements
    summary: "The question for each fresh message would come from a function that answers only for the newest message"
    location: "src/amoeba/operations/pm_requests.py:180-188"
  - id: F002
    severity: concern
    category: performance
    summary: "The 60-second stop saves parsing, not the read: the whole transcript is decoded on every change"
    location: "src/amoeba/operations/pm_requests.py:60-77"
  - id: F003
    severity: concern
    category: sizing
    summary: "`stand_in_command.py` has about nine lines of room under the 300-line target, and 10.3 adds judge logic to it"
    location: "src/amoeba/cli/stand_in_command.py:233-243"
  - id: F004
    severity: fail
    category: privacy-logging
    summary: "The stand-in's judgement log would hold the user's words"
    location: "src/amoeba/cli/stand_in_command.py:276"
  - id: F005
    severity: concern
    category: logging
    summary: "`hide_input_in_errors` is named on the request model only, but the protected text sits in a nested model"
    location: "src/amoeba/operations/steps/dispatch.py:96-97"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "A listed Test Case has no task: the inbox block for a first message with no question"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:294"
  - id: F007
    severity: concern
    category: docs
    summary: "`docs/store-contract.md` keeps migration and owner counts that this slice makes false, and no task updates them"
    location: "docs/store-contract.md:65-66"
  - id: F008
    severity: concern
    category: docs
    summary: "The AGENTS.md copy of the D8 rule cites a section that AGENTS.md does not have"
    location: "AGENTS.md:248"
  - id: F009
    severity: concern
    category: requirements
    summary: "The live relay rework has no cap and no outcome when it still fails"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:350"
  - id: F010
    severity: concern
    category: sizing
    summary: "Section 9 is too large for its single commit"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:267-297"
  - id: F011
    severity: concern
    category: proportionality
    summary: "Sections 6 and 8 are too large for one commit each"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:233"
  - id: F012
    severity: concern
    category: documentation
    summary: "The 11.2 docs promise an expiry the design says does not always happen"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:329"
  - id: F013
    severity: concern
    category: test-coverage
    summary: "No test shows that `said` itself deletes an expired row"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:258"
  - id: F014
    severity: note
    category: completeness
    summary: "The renderer's `match` has no task for the new `SaidResult` case"
    location: "src/amoeba/cli/render/dispatch.py:61-126"
  - id: F015
    severity: note
    category: docs
    summary: "Two places where a task departs from the design, with no note under the task"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:209"
  - id: F016
    severity: note
    category: requirements
    summary: "CI gating for the load test is implicit"
    location: ".github/workflows/ci.yml:40"
  - id: F017
    severity: note
    category: test-coverage
    summary: "Two test-file changes the counts do not cover"
    location: "tests/store/test_acting_machine.py:45-50"
  - id: F018
    severity: note
    category: requirements
    summary: "The stand-in's judge returns before reading dialog records when there is no typed message"
    location: "src/amoeba/cli/stand_in_command.py:255-257"
  - id: F019
    severity: note
    category: requirements
    summary: "Refused calls never run the expiry sweep"
    location: "src/amoeba/hub/calls.py:327"
  - id: F020
    severity: note
    category: data-integrity
    summary: "Timestamp encoding is not stated for the record's times"
    location: "src/amoeba/store/row_values.py"
  - id: F021
    severity: note
    category: test-coverage
    summary: "Two coverage items are asserted only in pieces"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:206"
  - id: F022
    severity: note
    category: test-coverage
    summary: "The dialog-answer fixtures include shapes the repo has not observed"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:79"
  - id: F023
    severity: note
    category: sizing
    summary: "Sections 6 and 8 are large as well"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:179-265"
  - id: F024
    severity: pass
    category: docs
    summary: "The architecture amendments the task file names are in place"
    location: "project-documents/user/architecture/260-arch.the-hub.md:64"
  - id: F025
    severity: pass
    category: existing-code
    summary: "The counts and pins the tasks start from match the code"
    location: "tests/store/test_store_tables.py:55"
  - id: F026
    severity: pass
    category: sequencing
    summary: "The by-hand walkthrough stays inside its throwaway home"
    location: "src/amoeba/config/home.py:321-330"
  - id: F027
    severity: pass
    category: existing-code
    summary: "The new calls keep no result and run in a write transaction, as the tasks say"
    location: "src/amoeba/hub/calls.py:129"
  - id: F028
    severity: pass
    category: existing-code
    summary: "The sweep covers the child's log files"
    location: "src/amoeba/operations/prune.py:83-112"
  - id: F029
    severity: note
    category: clarity
    summary: "The import-boundary \"rows\" do not fit the package-keyed table"
    location: "tests/test_import_boundaries.py:30"
  - id: F030
    severity: note
    category: clarity
    summary: "Task 9.2 leaves the helper's return shape open"
    location: "src/amoeba/operations/send_write.py:138"
  - id: F031
    severity: note
    category: clarity
    summary: "Task 6.3 does not say where the child gets its `cf` runner"
    location: "src/amoeba/operations/here.py:84"
  - id: F032
    severity: note
    category: clarity
    summary: "`machine_name` names two functions, and `LOCAL_MACHINE_NAME` is defined twice"
    location: "src/amoeba/store/machines.py:239"
  - id: F033
    severity: note
    category: consistency
    summary: "The status warning's log location conflicts with the design"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:209"
  - id: F034
    severity: note
    category: ci
    summary: "Load tests already gate in CI, but the task does not say so"
    location: ".github/workflows/ci.yml:40"
  - id: F035
    severity: note
    category: consistency
    summary: "The design names the wrong test file for the door-version pin"
    location: "tests/wire/test_times.py:22"
  - id: F036
    severity: note
    category: clarity
    summary: "Two tasks create `tests/store/test_migration_018.py`"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:75"
  - id: F037
    severity: note
    category: sequencing
    summary: "The hub sweep runs only for calls that pass the refusal check"
    location: "src/amoeba/hub/calls.py:327"
  - id: F038
    severity: note
    category: clarity
    summary: "Several expiry texts are unspecified"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:243"
  - id: F039
    severity: note
    category: proportionality
    summary: "Some tests go past the design's test cases"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:251"
  - id: F040
    severity: note
    category: privacy-logging
    summary: "An unexpected traceback in the child can carry the user's words"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:197"
  - id: F041
    severity: note
    category: verification
    summary: "Facts about dialog and queued-message entries are unverified here"
    location: "unverified"
  - id: F042
    severity: pass
    category: verification
    summary: "Existing counts, pins and code facts match the task"
    location: "src/amoeba/store/migrations.py:25"
---

# Review: tasks — slice 271

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $1.3747 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $0.9705 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 17 → 13 findings | $0.0020 |

## Findings

### [CONCERN] The question for each fresh message would come from a function that answers only for the newest message

Task 5.1 (line 160) says a message's question is "the newest text the agent wrote before it, as `agent_words_before_last_request` finds it." That function returns the agent's words before the newest user message in the file, and nothing else. Task 6.3 handles every fresh entry in one pass, and two messages two seconds apart fall in one child's wait (the case at line 202). Reusing the function as named gives both messages the same question. No test asserts that the two questions differ. Give the function a position parameter, or walk the entries oldest-first and keep the last agent text.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The named question function finds only the newest message's question" (src/amoeba/operations/pm_requests.py:180)

`agent_words_before_last_request` returns the agent's text before the newest user message and nothing else. Task 5.1 (line 160) says a message's question is what this function "finds", so reusing it per fresh entry gives every older message the newest message's question. The caller must pass the lines from that entry onward, and the task should say so. No test in 5.3 (lines 171–174) or 6.4 (lines 202–203) checks an earlier message's question when two arrive in one window.

### [CONCERN] The 60-second stop saves parsing, not the read: the whole transcript is decoded on every change

Task 5.1 (line 162) says the scan stops at the first entry more than 60 s older than `not_before`, because a long session's file is tens of megabytes and is read many times. But `fresh_user_entries` receives the list `transcript_newest_first` returns, and that function reads, splits and decodes every line before any entry is examined. Task 6.3 (line 194) re-reads whenever size or mtime changes, for up to 10 s per message, and each message starts its own child. The design's concern is not met. Give the scan a tail-first reader, or state the cost and accept it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The 60-second stop rule does not avoid reading the whole transcript" (src/amoeba/operations/pm_requests.py:60)

`transcript_newest_first` reads the whole file, splits it and decodes every line before any caller iterates (lines 70–77). Task 5.1 (line 162) justifies the stop rule by "tens of megabytes … read many times", but `fresh_user_entries(newest_first, …)` receives the full list, so each read still costs the whole file. Task 6.3 (line 194) re-reads whenever the size or mtime changes, for up to ten seconds per message. Task 5.1 should specify a reader that yields lines from the end in chunks.

### [CONCERN] `stand_in_command.py` has about nine lines of room under the 300-line target, and 10.3 adds judge logic to it

The file is 310 lines as read. Removing `write_log`, its two constants and the imports only it uses takes out about 18 lines, leaving about 292. Task 10.3 (lines 309-313) then adds a said-quote loop, two `build_prompt` arguments and a record read inside `judge()`, roughly nine lines. That lands at the 300 limit that 6.6 (line 213) and 10.4 (line 321) require. Move the quote append and the record read into `cli/stand_in_said.py`, so `judge()` gains one call.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`stand_in_command.py` will probably pass 300 lines" (src/amoeba/cli/stand_in_command.py:246)

The file is 310 lines today. Moving `write_log`, `LOG_KEEP_DAYS`, `LOG_DIR_NAME` and the imports only they use (lines 32–37, 75–77, 233–245) removes about 18 lines, to roughly 292 by my count. Task 10.3 (lines 311–312) then adds the record read, two `build_prompt` arguments, a quote step like lines 271–275, and a log field: about eight lines, which lands at the limit that 10.4 (line 321) checks. Task 10.3 should say `judge()` makes one call into `cli/stand_in_said.py` for both the read and the quote.

### [FAIL] The stand-in's judgement log would hold the user's words

`judge()` appends the standing quote to `judgement.text` (lines 271–275), then writes that text to `<logs>/stand-in/<day>.jsonl` (lines 276–285). Task 10.3 (line 311) adds the said quote, which carries the record's words, at the same point, so those words reach the log. The same line already writes `request: requests[-1][:2000]` (line 282), the PM's typed message, so the current code already breaks the rule at task line 63: "No log line … holds a recorded message's words." Nothing in 10.4 (lines 315–321) checks the log, though line 63 requires such a test. Before 10.3 is built, the plan should log the verdict and the number only, drop the request text, and add a marker-word test over the stand-in log.

Reviewer: haiku-xhigh, run 2

Also raised in run 1: "The stand-in's judgement log already holds the user's typed words, against the task file's logging rule" (src/amoeba/cli/stand_in_command.py:282-283)

Task-file line 63 says no log line holds a recorded message's words. `judge()` writes the user's last typed message, up to 2000 characters, to `<logs>/stand-in/<day>.jsonl` (`"request": requests[-1][:2000]`). That is existing behaviour. No task changes or exempts it, and 10.4 tests nothing about the log. Either narrow line 63 to the record and `said` logs, or change this line (a length and a hash, say) and note it under 10.3. As written, the plan's own rule fails on the first stand-in judgement.

### [CONCERN] `hide_input_in_errors` is named on the request model only, but the protected text sits in a nested model

`run_step` turns the step's `ValidationError` into `StepDocumentError(f"step {name}: {error}")`. `hub/call_work.py:73-74` puts that text in the refusal, which the hub logs and the client receives. The installed pydantic (2.13.5, `pydantic/config.py:756-786`) prints `input_value=` in that text unless the model sets `hide_input_in_errors`. Its docs do not say whether a nested model follows the outer model's setting. The protected text is `entry.text` and `entry.question` (design lines 358-360), in a nested model. Task 4.1 (line 135) sets the setting on the request model only. Set it on the entry model too. The 4.4 refusal test (line 145) will show whether that is enough, but the task should say where the setting goes.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A listed Test Case has no task: the inbox block for a first message with no question

The design's Test Cases (design line 527) require that for a first message the `inbox` block has no question lines. Task 9.4 (line 285) implements that rule. Task 9.5 (line 294) lists "the render tests for both kinds, shown and expired" and does not name this case. Name it in 9.5.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `docs/store-contract.md` keeps migration and owner counts that this slice makes false, and no task updates them

Line 66 lists migrations 001 to 017 and says `EXPECTED_SCHEMA_VERSION` equals 17. Lines 488-490 say "the thirteen record tables" and "fourteen tables now carry `owner_id`." Task 2.1 (line 89) adds only the new section, the two columns and their reasons. The design's Technical Requirements (design line 446) require each of the five documents to describe what was built, and 11.4 (line 333) checks names, not counts. Add these lines to 2.1.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The AGENTS.md copy of the D8 rule cites a section that AGENTS.md does not have

Task 11.1 (line 327) puts D8's rule word for word at the end of "Amoeba Design Rules" in both `CLAUDE.md` and `AGENTS.md`. The rule's second sentence says "Who may decide what stays as Agent Communication says." `CLAUDE.md:4` has an "Agent Communication" section. `AGENTS.md` has none, so in that copy the sentence points nowhere. Reword it for AGENTS.md, or name a section that exists there.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The live relay rework has no cap and no outcome when it still fails

"Rework the text ... until all three pass" gives no count, no time limit and no state for when it still fails. The repo rule says each limit states what happens when it is hit. Name a cap, such as three reworks, and what stays under the task at the cap: the failing output, with the task unchecked.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Section 9 is too large for its single commit

Section 9 has five subsections and about 24 bullets. It changes the write paths of send and note, four read operations, two doors and the door version, and it has one commit at the end. Split it: 9.1, 9.2 and the write-side tests of 9.5 as one tested commit, then 9.3 to 9.4 and the rest of 9.5 as the second.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Sections 6 and 8 are too large for one commit each

Section 8 (lines 233–265) covers the operation, served wiring, CLI, render, MCP tool, instructions, the boundary test and six test groups across about fifteen files, under one marker at line 265. Section 6 (lines 179–215) covers nine files and six subsections. Both have working, tested points where a marker could go: after 8.2 (served and tested, not yet reachable from the CLI or MCP) and after 8.4; after 6.3 and after 6.5. Put markers there or split the sections. The other markers (after sections 1–5, 7 and 9–13) already sit at tested points.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The 11.2 docs promise an expiry the design says does not always happen

Task 11.2 says every message is stored "until the first call after `said_keep_days`." The design's operator walkthrough (design lines 514–516) names two exceptions. A session already open at the upgrade records nothing until it restarts. A set-aside store keeps its records, which no sweep touches, until the user deletes the file or runs `amoeba leave`. I confirmed in `src/amoeba/store/set_aside.py:237–246` that only displaced stores are pruned, not set-aside ones. The docs should state both exceptions. The design should also say why the set-aside case is bounded, since the Amoeba design rules require every state to have an exit.

Reviewer: haiku-xhigh, run 2

### [CONCERN] No test shows that `said` itself deletes an expired row

The design's Test Cases (design line 541) list "deleted by the next `said`". Task 8.6 covers "expired for a deleted number and for an unswept one" (line 258). The unswept case passes whether or not `said` sweeps, because a read treats a past-time row as absent (design D5). Add an assertion that the row is gone after `said`. Store-level deletion is already covered by 2.4.

Reviewer: haiku-xhigh, run 2

### [NOTE] The renderer's `match` has no task for the new `SaidResult` case

`render_result` is a match on result types with no default branch. Task 8.3 names `cli/render/said.py` but not a case here. Pyright will flag the missing return once `SaidResult` joins `OperationResult`, so the check catches it. Still, name the case.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two places where a task departs from the design, with no note under the task

Task 6.5 (line 209) prints "the log's directory"; design line 184 says "the log's path." Task 9.3 (line 281) puts the door-version pin in `tests/wire/test_times.py:30`, where it is. Design line 434 places it in `test_protocol.py`, which has no such pin. The repo rule asks for the design text to be updated and one line under each task. Neither is done.

Reviewer: haiku-xhigh, run 1

### [NOTE] CI gating for the load test is implicit

Task 4.5 changes a load test. CI already runs `uv run pytest` (line 40), and `pyproject.toml:66-72` ignores only `tests/live`, so `tests/load` is gated already. The task should say so rather than leave the gate implicit.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two test-file changes the counts do not cover

`test_acting_machine.py` has a hand-written `RECORD_TABLES` (lines 45-50) and an insert for each table in `_inserts()` (line 126). Lines 197-198 and 201 tie the two together, so `said_records` needs an insert there as well as the count. Task 2.1 names the file only under counts. Separately, `tests/store/test_store_tables.py:58` has "thirteen" in a test name that becomes wrong. Name both in 2.1.

Reviewer: haiku-xhigh, run 1

### [NOTE] The stand-in's judge returns before reading dialog records when there is no typed message

`judge()` returns `None` when `recent_pm_requests` finds no typed message, before any prompt is built. A session whose transcript holds only dialog answers is never judged, so its dialog records are never offered. An interactive session almost always has a typed first message, so this is rare. Say in 10.3 whether it stays.

Reviewer: haiku-xhigh, run 1

### [NOTE] Refused calls never run the expiry sweep

The sweep at lines 327-328 runs after the refusal return at lines 315-326. Task 4.3 puts `delete_expired_said` beside it, so refused calls sweep nothing. The design says the sweep runs "at every door call" (design line 246). Either say in 4.3 that it runs for accepted calls, or move it above the refusal.

Reviewer: haiku-xhigh, run 1

### [NOTE] Timestamp encoding is not stated for the record's times

Task 2.3 (lines 99-101) does not say how `written_at`, `expires_at` and "now" are encoded. The sweep and every read compare `expires_at` as text. The store encodes times with `encode_timestamp` (imported at `hub/adoption_load.py:37`). Use it for all three, or ordering breaks when formats differ.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two coverage items are asserted only in pieces

Success criterion F7 (design line 424) runs the hub-stopped child, then `amoeba status`. Task 6.4 (line 206) checks the child's one line, and 6.5 (line 210) checks the warning from a seeded log. Nothing runs the two in order. The design Test Case "deleted by the next `said`" (design line 541) has no assertion; 8.6 (line 258) covers expired rows left out of lists. Also, 6.4 says the first message "is not" recorded but does not check that through `said --session`, which design line 549 names. Add one end-to-end test and these two assertions.

Reviewer: haiku-xhigh, run 1

### [NOTE] The dialog-answer fixtures include shapes the repo has not observed

Line 54 says the 11 real dialog entries have no `annotations`, `response` or `afkTimeoutMs`. Those three were read from the Claude Code program. The `dialog_answer` helper (1.3, line 79) and the 5.3 cases build them from that reading. If the program writes them differently, the words drop silently and no test sees it. Mark them unverified in the task, and capture one real answer with notes when one exists. I did not inspect the transcripts, which are outside the repo.

Reviewer: haiku-xhigh, run 1

### [NOTE] Sections 6 and 8 are large as well

Section 6 has six subsections, two modules, real-process tests and a day log, with about 25 bullets. Section 8 has six subsections. Each has one commit at its end. Optionally, add a tested point after 6.3 so the child half can be checked before the hook and the status warning go in.

Reviewer: haiku-xhigh, run 1

### [PASS] The architecture amendments the task file names are in place

The context summary's claim holds. `260-arch.the-hub.md` has the repeated-call amendment (line 64), the door-version rule (line 124) and the table of kinds with `said` (line 174). `260-slices.the-hub.md:341-342` has the slice entry. `240-arch.agent-messaging.md:65` has the exception. No task is needed for these.

Reviewer: haiku-xhigh, run 1

### [PASS] The counts and pins the tasks start from match the code

Twenty-two tables and 13 record tables (`test_store_tables.py:55, 59`). Eighteen steps (`tests/wire/test_protocol.py:132`). Door version 6 (`src/amoeba/wire/times.py:13`, pinned at `tests/wire/test_times.py:30`). Schema 17 (`src/amoeba/store/migrations.py:25`). Twenty-two in `test_contract_docs.py:125`. All match the tasks' starting figures.

Reviewer: haiku-xhigh, run 1

### [PASS] The by-hand walkthrough stays inside its throwaway home

`claude_home()` returns `claude-settings.json` in the config home when `AMOEBA_HOME` is set or the build is a development build. So `uv run amoeba init` in 13.1's step 2 does not touch `~/.claude/settings.json`, and the task's check that it did not is sound.

Reviewer: haiku-xhigh, run 1

### [PASS] The new calls keep no result and run in a write transaction, as the tasks say

`_writes` keeps results only for names in `WRITING_CALLS` or `WRITING_STEPS`. Tasks 4.1 and 8.2 leave `said` and `said_record` out of both, which is what D3 and D4 require. `said` still runs in a write transaction on the hub, because `_operation_reply` opens `store.write()` for every call (`hub/calls.py:236`).

Reviewer: haiku-xhigh, run 1

### [PASS] The sweep covers the child's log files

`_prune_logs` walks `logs/` recursively, and its default branch removes any file older than the cutoff. Files under `<logs>/said/children/` therefore need no new clean-up, as the context summary says.

Reviewer: haiku-xhigh, run 1

### [NOTE] The import-boundary "rows" do not fit the package-keyed table

`FORBIDDEN` and `ONLY_ALLOWED` are keyed by package, and `_modules()` walks every file in the package (lines 118–128). A row keyed `operations/decisions.py` would fail the "has no source" assertion. Task 8.5 (line 254) needs a file-pattern table with its own test. The task should say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 9.2 leaves the helper's return shape open

Task 9.2 (line 274) says the helper gives "the record a `send` names, or a `SendProblem`-ready detail." Copy `_check_parent`'s pattern, which returns `Message | SendProblem`, and say so. State that `write_send` and `write_note` pass the problem to `reject_send`, which writes the rejection row that the 9.5 test (line 290) expects.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 6.3 does not say where the child gets its `cf` runner

`gather_caller(directory, run: CfRun)` needs a `CfRun` (defined at `src/amoeba/upstream/context_forge/cli_call.py:21`, with `run_cf` at line 39). The hook-side wrapper is `wiring_presence.gather_here(directory, cf_run)` (`src/amoeba/wiring_presence.py:94`). Task 6.3 (line 193) should name it.

Reviewer: haiku-xhigh, run 2

### [NOTE] `machine_name` names two functions, and `LOCAL_MACHINE_NAME` is defined twice

Task 2.3 (line 99) says "`machine_name(...)` of `transaction.acting(…)`". The store has `machine_name(transaction, machine_id)` (line 239) and `acting_machine_name(transaction)` (line 61). `wiring_presence.machine_name()` (line 113) is a third function that returns the client file's name, which is the wrong one for a hub record. Task 2.3 should name `acting_machine_name(transaction)`. Task 2.5 (line 111) should say `LOCAL_MACHINE_NAME` comes from `store/machines.py:31`, since `wiring_presence.py:91` repeats it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The status warning's log location conflicts with the design

Task 6.5 says "the log's directory." Design D2 (line 184) and the success criteria (line 424) say "the log's path." Pick one and update the design, per the small-conflicts rule. Also, no test runs `amoeba status` after a stopped-hub child to check the warning end to end; 6.5 uses synthetic log files.

Reviewer: haiku-xhigh, run 2

### [NOTE] Load tests already gate in CI, but the task does not say so

CI runs `uv run pytest` (ci.yml:40), and `addopts` ignores only `tests/live` (`pyproject.toml:72`), so `tests/load` already gates in CI. Tasks 4.5 (line 148) and 13.2 (line 366) should say so, so the gate is stated rather than implied.

Reviewer: haiku-xhigh, run 2

### [NOTE] The design names the wrong test file for the door-version pin

Design Technical Requirements (line 434) say `tests/wire/test_protocol.py` pins the door version. It does not. The only numeric pin is `test_times.py:22`, and task 9.3 (line 281) names that file correctly. No task change is needed; the design should be corrected.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two tasks create `tests/store/test_migration_018.py`

Task 1.2 (line 75) creates the file as "a new" test file, and task 2.2 (line 92) creates the same file. Say that 2.2 extends it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The hub sweep runs only for calls that pass the refusal check

`delete_expired` and `clear_expired_invites` run only after `checked.refusal` is `None` (lines 315–328). A refused call does not sweep, so the design's "at every door call" (D5) really means "every call served." Task 4.3 (line 141) is right; the design should say "served."

Reviewer: haiku-xhigh, run 2

### [NOTE] Several expiry texts are unspecified

D5 (design line 251) says the `expired` message says records are deleted when their keep time ends. D4 (line 210) says the `not_a_project` message tells the user to give `--session` or a number. Task 8.3 renders "the outputs shown in D4," and those outputs do not show these messages. Name the texts in 8.1 or 8.3.

Reviewer: haiku-xhigh, run 2

### [NOTE] Some tests go past the design's test cases

The sentence pins in 8.4 (line 251), the timeout arithmetic in 10.3 (line 313) and the stamp check in 1.2 (line 75) are not design test cases. Each is cheap. Keep them, or drop them if the list should shrink.

Reviewer: haiku-xhigh, run 2

### [NOTE] An unexpected traceback in the child can carry the user's words

Task 6.3 writes an unexpected exception's traceback to the child's stderr log. Line 63 forbids exception text that holds a recorded message's words. A traceback includes the exception's message, so one that quotes its input would leak. Add a test that a marker word raised inside the child is absent from its stderr log.

Reviewer: haiku-xhigh, run 2

### [NOTE] Facts about dialog and queued-message entries are unverified here

The entry shapes in task line 54 and design D1 and D2 come from real session transcripts. I did not open session files, since they hold private conversation text. The `pm_mid_turn` fixture matches the `queued_command` shape. No dialog fixture exists yet; task 1.3 adds it, and that is the place to check it against a real entry.

Reviewer: haiku-xhigh, run 2

### [PASS] Existing counts, pins and code facts match the task

Checked: schema files end at 017; `EXPECTED_SCHEMA_VERSION` is 17; `DOOR_VERSION` is 6 (`wire/times.py:13`); `STORE_TABLES` has 22 tables and 13 record tables (`store/adoption.py:39–62`); `STEP_CALLS` has 18 entries (`wire/protocol.py:62–81`, pinned at `tests/wire/test_protocol.py:132`); the count pins in `test_store_tables.py` and `test_contract_docs.py` are 22; `CLI_ONLY_COMMANDS`, `CHILD_ENV_VAR`, `steps_for`, `LastReply`, `start_child`'s exclusive log open, the prune walk, `_prepare`'s rename, the positional message columns, the two `is_rejected` callers, `warn_stale_hooks`, and the named test files and fixtures all match. The stand-in's judge timeout is 90 s (`stand_in_command.py:73`); with two `TICK_BOUND_SECONDS` (13 s) that is 116 s, under the `Stop` hook's 120 s (`claude_hooks.py:35`). `WRITING_STEPS` is the set of `keeps_result` steps, so `said_record` belongs outside it, as 4.1 says.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 23506 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 196
- Tokens — prompt / cached / cache write / completion / reasoning: 20668049 / 20013338 / 654533 / 392575 / not computed
- Duration: 1721.0 s
- Cost: $2.35
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
