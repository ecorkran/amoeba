---
docType: review
layer: project
reviewType: tasks
slice: adoption
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/264-tasks.adoption.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261201
dateUpdated: 20261201
reviewedSha: 2c7795606f27f70467983aeadeedbcdfb60ac6aa
reviewedBlob: 97d4090d4455739bac06655d7a806fb2ca2cd7f0
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/264-tasks.adoption.md"
    chars: 39520
    sha256: f1e06b910f4ab4d9220113ae9c34ac0990ad53f85d998e3c9d05180d0c832967
    whole: true
  - key: against
    path: "project-documents/user/slices/264-slice.adoption.md"
    chars: 42056
    sha256: 01aa2940f5a1468e94683ea0bba2bd7c99b3cebff579f4cde36e5d7e1e5a93b3
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/store/set_aside.py"
  - "src/amoeba/store/sql_machines.py"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
  - "src/amoeba/store/schema/014_sessions_across_machines.sql"
  - "src/amoeba/store/store.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/relocate.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/hub/start.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/operations/state_move.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/cli/parser.py"
  - "tests/hub/test_set_aside.py"
  - "tests/hub/test_hub_lifecycle.py"
  - "tests/store/test_schema.py"
  - "tests/store/test_migration_011.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "tests/store/schema_11.py"
  - "tests/test_contract_docs.py"
  - "tests/store/test_vocabulary_pinning.py"
  - ".github/workflows/ci.yml"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/operations/errors.py"
  - "src/amoeba/cli/main.py"
  - "tests/wire/test_times.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/operations/naming.py"
  - "src/amoeba/cli/join_command.py"
  - "docs/store-contract.md"
  - "tests/load/test_door_load.py"
  - "src/amoeba/client/errors.py"
searches:
  - "list_files src/amoeba/store/**/* in ."
  - "grep CREATE TABLE|AUTOINCREMENT in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*=|BUSY_TIMEOUT_SECONDS\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep closed_mark|CLOSED_MARK in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def |BUSY_TIMEOUT|_refuse_if_closed|LocalStoreClosedError|call_scope in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep def |_open_read_only|SIDECAR_SUFFIXES\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/relocate.py"
  - "grep ^def |^class |^[A-Z_]+\\s*(:|=)|_CALL_ORDER|HELLO_CALL|LocalStoreClosedError|StoreBusyError|_needs_config|_writes\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep ^def |^class |^[A-Z_]+\\s*(:|=)|LocalStoreClosedError|StoreError|HELLO_CALL in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/call_work.py"
  - "grep ^def |^class |def create_app|upload|route|Route|add_route|@app|Refuser|DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/app.py"
  - "grep ^def |^class |prepare_start|_open_store|step|Step|loading|closed in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/start.py"
  - "grep def for_exception|OPERATION_ERRORS|LocalStoreClosedError|StoreError|hub_fault|HUB_ERROR|def refuse in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def |PRIVATE_FILE_MODE|^[A-Z_]+ *(:|=) in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/atomic_file.py"
  - "grep def |^class |hub_file|CONFIG_FILE_NAME|from_backup|backups_kept in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/admin.py"
  - "grep def |^class |hub_file|CONFIG_FILE_NAME|HUB_FILE|config_path|adopt|ADOPT|StateLayout\\(|store_path|client_file|cert in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep def hub_config_loader|def run_serve|def run_hub|from_backup|hub_file|CONFIG_FILE_NAME|with_name|handle_call|create_app|prepare_start in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_commands.py"
  - "grep handle_call|create_app|prepare_start|def start|def call|load_hooks|upload|StartHooks|DoorHooks|class |def build_rig|layout_under|StateLayout\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def |^class |^[A-Z_]+\\s*(:|=)|removed|cleared_mark|between in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_door.py"
  - "grep ^def |^class |^[A-Z_]+\\s*(:|=)|^    def |HubUnreachableError|HubRefusedError|retry|RETRY|socket|settimeout in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/call.py"
  - "grep def |cleared_mark|closed mark|put_back|_left_lines|LEFT|lines in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/join_command.py"
  - "grep def invoke|OPERATIONAL_ERRORS|after_step|^def open_store|class StandingView|STANDING|class ListSubject|CLI_ONLY_COMMANDS|gather_standing|cli_only in /Users/manta/source/repos/manta/amoeba/src"
  - "grep gather_standing|lambda: \"\"|lambda _cwd|CLI_ONLY|stand_in_command in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep stand-in|STAND_IN|timeout in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep TABLES|COLUMN_REASONS|ENUM_FOR_COLUMN|EXPECTED_SCHEMA_VERSION|== 14|schema 14|\"014\"|closed_mark|set aside for the hub|takes no more writes|closed mark was cleared|back on the local store in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep _migrate_to\\(|def migrated|def _version_ten|open_local_store|make_local_store\\( in /Users/manta/source/repos/manta/amoeba/tests/store/test_migration_011.py"
  - "grep 20|tables|TABLE in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep ^def |TABLES|sqlite_ in /Users/manta/source/repos/manta/amoeba/tests/store/schema_11.py"
  - "list_files tests/{cf_stub.py,store_open.py,fault_injection.py,ast_strings.py,laptop_home.py,store/seed.py,store/schema_1*.py,load/lock_probe.py,load/door_load_support.py,load/test_no_cf_under_write_lock.py,load/test_door_load.py,hub/test_handle_call.py,hub/test_door_operations.py,operations/test_served.py,wire\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep def |^[A-Z_]+\\s*(:|=) in /Users/manta/source/repos/manta/amoeba/tests/load/lock_probe.py"
  - "grep MAX_TICK_SECONDS|CLASS|class |def  in /Users/manta/source/repos/manta/amoeba/tests/load/door_load_support.py"
  - "grep def |^[A-Z_]+\\s*(:|=)|^class  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/vocabulary.py"
  - "grep ^def |^class  in /Users/manta/source/repos/manta/amoeba/tests/store/seed.py"
  - "list_files {src/amoeba/config/starter_config.yaml,src/amoeba/hub/serve.py,src/amoeba/cli/parser.py,src/amoeba/cli/main.py,src/amoeba/cli/adopt_command.py,src/amoeba/hub/adoption.py,src/amoeba/hub/upload.py,src/amoeba/store/adoption.py,src/amoeba/operations/adopt_local.py,src/amoeba/wiring_adopt.py,src/amoeba/c\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep build_parser|CLI_ONLY|cli_only|def main|JOIN_COMMAND|LEAVE_COMMAND|HUB_COMMAND|register_leave|register_join in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep ^def |^class |kind in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep layout|StateLayout|def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/serve.py"
  - "grep ^def |^[A-Z_]+\\s*(:|=)|^class  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/machines.py"
  - "grep handle_call\\b|create_app\\(|write_closed_mark\\(|REPLACE_CLOSED_MARK|_open_read_only|_write_mark\\(|gather_standing\\(|refuse_joined_or_hub_home|InProcessHub\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep class CallRefused|def __init__|OPERATION_ERRORS|MALFORMED_CALL\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep ^#{1,4} |^- .*0\\d\\d|Migrations|Why each column|Machines, owners|closed_mark|The hub and joined|hub command|refusal in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep CLI_CONTRACT|_subcommands|build_parser|def test_ in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep CLI_CONTRACT|cli-contract in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CHECK_LIST\\s*[:=]|CHECK_LIST: |CHECK\\\\s in /Users/manta/source/repos/manta/amoeba/tests/store/test_vocabulary_pinning.py"
  - "grep tests/load|pytest|load|markers|addopts|norecursedirs|testpaths in /Users/manta/source/repos/manta/amoeba"
  - "grep assert_never|case RefusalCode|RefusalCode\\)|in RefusalCode|list\\(RefusalCode\\)|REFUSAL_STATUS\\[|for code in RefusalCode in /Users/manta/source/repos/manta/amoeba"
  - "grep CREATE TABLE|AUTOINCREMENT in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "list_files src/amoeba/store/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep EXPECTED_SCHEMA_VERSION|\\b14\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def call_scope|def write\\b|def _refuse_if_closed|BUSY_TIMEOUT_SECONDS|class LocalStoreClosedError|_refuse_if_closed\\(|SELECT_CLOSED_MARK|closed_mark in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def |_CALL_ORDER|_needs_config|_writes|_check_without_store|call_scope|LocalStoreClosedError|StoreError|HUB_ERROR in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep def |LocalStoreClosedError|StoreError|HUB_ERROR|call_scope|SERVED_OPERATIONS|STEP_CALLS|HELLO_CALL in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/call_work.py"
  - "grep class |def |^[A-Z_]+ *(:|=) in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/call_refusals.py"
  - "grep OPERATION_ERRORS|class CallRefused|class HubHomeError|class StoreError|class StoreBusyError|OSError|exit|EXIT_ in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def (open_read_only|_open_read_only|backup_store|_write_mark|_mark_of|_clear_mark|put_back|set_aside_stores|holds_closed_mark|write_closed_mark|machine_for_token|hash_token|open_state_store|refuse_joined_or_hub_home|layout_under|load_user_config|user_config_from_text|write_through_rename|create_app|\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep write_closed_mark|_write_mark|REPLACE_CLOSED_MARK|_clear_mark|DELETE_CLOSED_MARK|_open_read_only|holds_closed_mark|_mark_of\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep TABLES|COLUMN_REASONS|ENUM_FOR_COLUMN|== 20|== 21|len\\(|closed_mark|SCHEMA_ELEVEN|SCHEMA_THIRTEEN in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep 20|tables|TABLE|table in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep PINNED|pinned|TIMES|ADOPT|_SECONDS|__all__|dir\\(|vars\\(|getmembers|Final in /Users/manta/source/repos/manta/amoeba/tests/wire"
  - "grep ^def |^class |^[A-Z_]+: Final|LocalStoreClosedError|StoreError|readiness|ready|guard|--from-backup|from_backup|add_argument|hub_config_loader|backup_path|action|_ACTIONS|choices in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/admin.py"
  - "grep ^def |^class |^[A-Z_]+: Final|add_argument|hub_config_loader|CONFIG_FILE_NAME|with_name|ready|guard|from_backup|choices|SERVE|INVITE|BACKUP|REMOVE|MACHINES|_ACTION|OperationName in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_commands.py"
  - "grep ^def |^class |between|MACHINE_PLACEHOLDER|HELLO_CALL|write_client|client_file|write_through_rename|cert|certificate|_write|\\.write_text|write_bytes|unlink in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/join.py"
  - "grep ^def |^class |^[A-Z_]+: Final|HubRefusedError|HubUnreachableError|retry|RETRY|retry_seconds|timeout|socket|raise  in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/call.py"
  - "grep OPERATIONAL_ERRORS|class LeaveReport|removed|def leave|cleared_mark|put_back|client_file|certificate|adoption in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_door.py"
  - "grep def invoke\\b|after_step|OPERATIONAL_ERRORS\\s*[:=]|class StandingView|STANDING\\b|gather_standing|def judge|closed mark was cleared|CLI_ONLY_COMMANDS|lambda: \"\" in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/hub/in_process_hub.py,tests/hub/call_support.py,tests/hub_fixture.py,tests/load/lock_probe.py,tests/load/door_load_support.py,tests/load/test_door_load.py,tests/load/test_no_cf_under_write_lock.py,tests/store/seed.py,tests/store_open.py,tests/cf_stub.py,tests/fault_injection.py,tests/ast_stri\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep cleared|back on|put back|leave in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep handle_call\\(|create_app\\(|gather_standing|write_closed_mark|REPLACE_CLOSED_MARK|_open_read_only|RefusalCode\\b.*==|REFUSAL_STATUS|InProcessHub\\(|HubRig\\(|build_rig\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep handle_call\\(|cleared|set_aside_local|set-aside-local|_left_lines|LeaveReport in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep handle_call|create_app|InProcessHub|HubRig|build_rig in /Users/manta/source/repos/manta/amoeba/tests/operations/test_served.py"
  - "grep handle_call|create_app|InProcessHub\\(|HubRig\\(|build_rig\\( in /Users/manta/source/repos/manta/amoeba/tests/hub/test_door_operations.py"
  - "grep handle_call\\(|create_app\\(|def start|def call|def build_rig|class HubRig|class InProcessHub|def __init__|load_hooks|upload in /Users/manta/source/repos/manta/amoeba/tests/hub"
  - "grep create_app\\(|handle_call|handle_call\\b|run_serve|def serve|uvicorn|Server\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep machine_runs|MACHINE_RUNS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def |standing|wake|note|request|answer|name=|def seed in /Users/manta/source/repos/manta/amoeba/tests/store/seed.py"
  - "grep StateLayout\\(|def build_rig|def invite|def seed|^def |class HubRig|class InProcessHub in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep name_members|def name_members|cf|store.write|write\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/member_naming.py"
  - "grep def name_members|def _name_one|store\\.write\\(|\\.write\\(\\)|subprocess|def _|cf_run|run_cf in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/naming.py"
  - "grep ^#{1,4} .*(hub and joined|The hub and joined|Machines, owners|Why each column|Migrations|closed_mark|### amoeba hub|### amoeba leave|### amoeba join|hub command|refusal|hub_error|RefusalCode) in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep cli-contract|store-contract|CONTRACT|def test_|parser|build_parser|HUB|hub_error|RefusalCode|REFUSAL in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep ^    \"[a-z_]+\": frozenset|^    #  in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep ^class \\w+\\(|^class \\w+\\(StoreError\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/errors.py"
  - "grep except \\(sqlite3|except sqlite3|except OSError|sqlite3\\.Error in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep def execute|def store_error_for|sqlite3\\.Error|OperationalError|raise .*StoreError in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep \\.execute\\(|executemany|amoeba init|def config_path|CONFIG_FILE_NAME\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def write_lock_is_held|MAX_TICK_SECONDS\\s*[:=]|def refuse_unless_a_ready_hub|def config_path|amoeba init|class InProcessHub|def __init__|def start\\(|def invite|load_hooks|upload_hooks|upload_times in /Users/manta/source/repos/manta/amoeba"
  - "grep load|pytest|tests/|-m |marker|addopts|testpaths|ignore|--ignore|deselect in /Users/manta/source/repos/manta/amoeba"
  - "grep schema|include|package-data|artifacts|force-include|\\[tool\\.hatch|\\[build-system\\]|\\[tool\\.setuptools in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep set aside for the hub|takes no more writes|put it back|same `amoeba join` again|closed mark|LocalStoreClosedError in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep RefusalCode|REFUSAL_STATUS|HELLO_CALL in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "grep hub invite|`invite`|`machines`|`rm-machine`|`backup`|command table|\\| `serve` in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep set_aside\\(|open_state_store|prepare_state_home|open_store\\(|def join|def _set_aside|between=|migrate in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_door.py"
turns: 179
promptTokens: 15873584
cachedTokens: 15263529
cacheWriteTokens: 609885
completionTokens: 379896
durationSeconds: 1634.6
costUsd: 2.025356
runId: run-20261201-p5-54537889
squadronVersion: 0.24.48
findings:
  - id: F001
    severity: concern
    category: consistency
    summary: "A cut-off adoption leaves reads on the stale laptop store, so \"every command names the hub\" is untrue for reads"
    location: "src/amoeba/operations/state_move.py:175"
  - id: F002
    severity: concern
    category: sequencing
    summary: "A retry of the upload can be refused by the in-process flag and then not retried"
    location: "project-documents/user/tasks/264-tasks.adoption.md:133"
  - id: F003
    severity: concern
    category: consistency
    summary: "\"Before the hub is called\" contradicts the flow, where `hello` runs before the config is read"
    location: "project-documents/user/tasks/264-tasks.adoption.md:204"
  - id: F004
    severity: concern
    category: existing-code
    summary: "An existing test breaks once migration 015 adds `closed_mark.reason`, and the plan does not name it"
    location: "tests/hub/test_set_aside.py:368"
  - id: F005
    severity: concern
    category: existing-code
    summary: "`write_through_rename` takes `bytes`, but task 2.2 passes `text`"
    location: "src/amoeba/wire/atomic_file.py:22"
  - id: F006
    severity: concern
    category: existing-code
    summary: "The fixture is described as seeded by `seed.py`, which has no note, request or standing-answer helper"
    location: "tests/store/seed.py:27"
  - id: F007
    severity: concern
    category: tests
    summary: "The \"not on the hub\" assertion is vacuous because the fixture seeds no session, run or result"
    location: "project-documents/user/tasks/264-tasks.adoption.md:190"
  - id: F008
    severity: concern
    category: tests
    summary: "The writer-during-step-6 test cannot be reached with the named seams"
    location: "project-documents/user/tasks/264-tasks.adoption.md:149"
  - id: F009
    severity: concern
    category: sequencing
    summary: "With the hub down, the stand-in hook can reach its 120-second limit"
    location: "src/amoeba/cli/stand_in_command.py:231"
  - id: F010
    severity: concern
    category: error-handling
    summary: "A laptop-side copy failure escapes as a traceback, not exit 3"
    location: "src/amoeba/cli/main.py:108"
  - id: F011
    severity: concern
    category: test-plan
    summary: "The table-equality test fails on `sqlite_sequence`"
    location: "project-documents/user/tasks/264-tasks.adoption.md:98"
  - id: F012
    severity: concern
    category: error-handling
    summary: "An early refusal from the upload route would be reported as \"unreachable\""
    location: "src/amoeba/client/call.py:140"
  - id: F013
    severity: concern
    category: test-plan
    summary: "`leave`'s new output is not pinned by the contract test"
    location: "project-documents/user/tasks/264-tasks.adoption.md:247"
  - id: F014
    severity: concern
    category: scope
    summary: "Task 3.1 is too large for one task"
    location: "project-documents/user/tasks/264-tasks.adoption.md:131"
  - id: F015
    severity: note
    category: process
    summary: "Task 0.1's \"clean\" check conflicts with the untracked task file"
    location: "project-documents/user/tasks/264-tasks.adoption.md:66"
  - id: F016
    severity: note
    category: consistency
    summary: "Task 1.2 points at 6.1 for the `refuse_hub_home` call, which is in 6.2"
    location: "project-documents/user/tasks/264-tasks.adoption.md:89"
  - id: F017
    severity: note
    category: existing-code
    summary: "Task 6.3 says to refuse a hub home \"as `join` does\", but `join` raises a different error"
    location: "src/amoeba/wiring_door.py:136"
  - id: F018
    severity: note
    category: existing-code
    summary: "Two test files named as `handle_call` callers do not call it"
    location: "project-documents/user/tasks/264-tasks.adoption.md:119"
  - id: F019
    severity: note
    category: scope
    summary: "`closed_mark_address` and `AdoptStoreError` are used but no task creates them"
    location: "project-documents/user/tasks/264-tasks.adoption.md:197"
  - id: F020
    severity: note
    category: consistency
    summary: "The load drops other machines' `machine_runs` rows, and the design does not say so"
    location: "project-documents/user/tasks/264-tasks.adoption.md:140"
  - id: F021
    severity: note
    category: existing-code
    summary: "`backup_store` creates its target, which step 6 says must never happen"
    location: "src/amoeba/store/relocate.py:211"
  - id: F022
    severity: note
    category: ci
    summary: "CI gating for the new load test is implicit"
    location: ".github/workflows/ci.yml:40"
  - id: F023
    severity: note
    category: tests
    summary: "The `sqlite_master` check in 1.4 needs the `sqlite_%` filter"
    location: "project-documents/user/tasks/264-tasks.adoption.md:98"
  - id: F024
    severity: note
    category: completability
    summary: "Fifteen implementation tasks have no success line of their own"
    location: "project-documents/user/tasks/264-tasks.adoption.md:111"
  - id: F025
    severity: note
    category: granularity
    summary: "Task 3.1 bundles several behaviours at effort 5"
    location: "project-documents/user/tasks/264-tasks.adoption.md:131"
  - id: F026
    severity: note
    category: tests
    summary: "The pause-hook and cf-failure walkthrough cases have no test"
    location: "project-documents/user/slices/264-slice.adoption.md:444"
  - id: F027
    severity: note
    category: consistency
    summary: "A saved certificate with no client file after a failed `adopt` happens only on a kill"
    location: "src/amoeba/client/join.py:85"
  - id: F028
    severity: note
    category: tests
    summary: "Adding `adoption` to `schema_11.TABLES` contradicts that list's comment"
    location: "tests/store/schema_11.py:117"
  - id: F029
    severity: note
    category: existing-code
    summary: "Two callers named in 2.2 do not call `handle_call`"
    location: "project-documents/user/tasks/264-tasks.adoption.md:119"
  - id: F030
    severity: note
    category: existing-code
    summary: "`test_set_aside.py` is named as a caller it does not have"
    location: "project-documents/user/tasks/264-tasks.adoption.md:83"
  - id: F031
    severity: note
    category: existing-code
    summary: "`schema_11.TABLES` gains a table that schema 11 does not have"
    location: "tests/store/schema_11.py:115"
  - id: F032
    severity: note
    category: task-sequencing
    summary: "Task 1.2 points to the wrong task for the `refuse_hub_home` call"
    location: "project-documents/user/tasks/264-tasks.adoption.md:89"
  - id: F033
    severity: note
    category: task-sequencing
    summary: "Task 3.1 uses `LoadHooks` and the load before 3.2 defines them"
    location: "project-documents/user/tasks/264-tasks.adoption.md:132"
  - id: F034
    severity: note
    category: scope
    summary: "The new load test is already gated by CI, but the task does not say so"
    location: ".github/workflows/ci.yml:40"
  - id: F035
    severity: note
    category: data-state
    summary: "A load drops other machines' last-reported runs"
    location: "src/amoeba/store/schema/014_sessions_across_machines.sql:26"
  - id: F036
    severity: note
    category: data-state
    summary: "`replaced` discards the hub's previous `config.yaml` with no copy"
    location: "project-documents/user/tasks/264-tasks.adoption.md:117"
  - id: F037
    severity: note
    category: task-spec
    summary: "The upload's reply envelope is not specified"
    location: "project-documents/user/tasks/264-tasks.adoption.md:136"
  - id: F038
    severity: note
    category: existing-code
    summary: "`closed_mark_address` is named but never created"
    location: "project-documents/user/tasks/264-tasks.adoption.md:197"
  - id: F039
    severity: note
    category: test-plan
    summary: "The lock-wait test needs a long busy timeout, and the design's wording is looser than the mechanism"
    location: "project-documents/user/tasks/264-tasks.adoption.md:217"
  - id: F040
    severity: note
    category: test-plan
    summary: "\"A second run of the same cut\" is unclear"
    location: "project-documents/user/tasks/264-tasks.adoption.md:220"
  - id: F041
    severity: note
    category: code-structure
    summary: "The upload route duplicates existing header parsing"
    location: "src/amoeba/hub/app.py:39"
  - id: F042
    severity: note
    category: docs
    summary: "Two walkthrough claims have no task, and one is wrong"
    location: "project-documents/user/slices/264-slice.adoption.md:444"
  - id: F043
    severity: pass
    category: existing-code
    summary: "The `loading` mark refuses `adopt_begin` through `call_scope`"
    location: "src/amoeba/store/store.py:210"
  - id: F044
    severity: pass
    category: existing-code
    summary: "`cf` runs before the write lock, as task 6.6 requires"
    location: "src/amoeba/operations/naming.py:249"
  - id: F045
    severity: pass
    category: existing-code
    summary: "The version and table pins match the code, and the CHECK parser accepts the new column"
    location: "src/amoeba/store/migrations.py:25"
  - id: F046
    severity: pass
    category: existing-code
    summary: "`join --set-aside-local` migrates the store before it writes the mark"
    location: "src/amoeba/wiring_door.py:161"
---

# Review: tasks — slice 264

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $0.9216 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 26 findings | $1.1017 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 17 → 14 findings | $0.0021 |

## Findings

### [CONCERN] A cut-off adoption leaves reads on the stale laptop store, so "every command names the hub" is untrue for reads

Task 6.5 (line 220) and design lines 147 and 454 say that after a cut past the mark, every laptop command names the hub. `open_state_store` refuses only a joined home, a hub home, or a set-aside with no store at the path (`state_move.py:175-186`). The closed mark is checked only in write transactions (`store.py:259-268`); `Store.read()` passes `check_closed=False` (`store.py:192`). So `amoeba list`, `status`, and the stand-in hook's standing read (D7) all return the pre-adoption records as current while writes fail. Task 6.5 fails as written. Either add a read refusal for a marked store with no client file and name it in 6.2, or correct the design text.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A retry of the upload can be refused by the in-process flag and then not retried

Task 3.1 checks the flag before the body and before the SHA-256 repeat check (task 3.2 step 2, line 139). That repeat check is what makes a retry safe. A retry that arrives while the first upload's load still holds the flag gets `hub_error` ("an adoption is loading"). `call` raises a refusal at once and retries only a missing reply (`src/amoeba/client/call.py:223-228`), and task 5.1 (line 177) says to retry as `call` does. `adopt` then fails after the hub has loaded and the laptop is unmarked, which design line 146 says needs `hub empty`. Task 5.2 (line 180) only tests a retry after the first attempt has finished, so it does not reach this. Either check the repeat before the flag, or have the client retry an "adoption is loading" refusal.

Reviewer: haiku-xhigh, run 1

### [CONCERN] "Before the hub is called" contradicts the flow, where `hello` runs before the config is read

Design line 349 requires `adopt` with no or unloadable `config.yaml` to exit 3 "before the hub is called". The Data Flow (design lines 91–92) and task 6.3 (line 204) call `hello` first (`src/amoeba/client/join.py:78`), then read the config in `between`. Task 6.4 (line 211) checks only that `adopt_begin` was not called, which matches neither. The cut-off walkthrough (design line 444) says a cf failure exits "before anything is sent", but `adopt_begin` sends the config text before the store opens (design line 93). The simple fix is to load the config in `wiring_adopt.adopt` before calling `join`, which keeps `join` unchanged. Then say so in 6.3 and 6.4.

Also raised in run 2: "Config is read after the hub is called, against the "before the hub is called" criterion" (project-documents/user/tasks/264-tasks.adoption.md:204)

Reviewer: haiku-xhigh, run 1

### [CONCERN] An existing test breaks once migration 015 adds `closed_mark.reason`, and the plan does not name it

`INSERT INTO closed_mark VALUES (1, 'other:1', ?)` supplies three positional values. Task 1.1 (line 77) makes the table four columns wide. The insert runs in the `marked_differently=True` case of a current-schema store, so it fails after 1.1. Task 1.2 (line 83) names `test_set_aside.py` only as a caller of `write_closed_mark`, which it is not. The mechanical-update rule (task line 55) covers changed types, signatures and pinned sets, not raw positional inserts. Name this test and make it use an explicit column list. `test_migration_011.py:168` is safe because its fixture stops at schema 11.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `write_through_rename` takes `bytes`, but task 2.2 passes `text`

Task 2.2 (line 117) calls `write_through_rename(path, text, PRIVATE_FILE_MODE)`. The signature is `write_through_rename(path: Path, data: bytes, mode: int)`. The call needs `text.encode("utf-8")`, as `client/join.py:72` does. Pyright strict rejects the call as written.

Also raised in run 2: "`write_through_rename` is called with a `str`, but it takes `bytes`" (src/amoeba/wire/atomic_file.py:22)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The fixture is described as seeded by `seed.py`, which has no note, request or standing-answer helper

Task 6.1 (line 190) says the fixture is "seeded with `tests/store/seed.py`" including a note, a request and two standing answers. `seed.py` has helpers for programs, members, checkouts, pairs, questions, answers and wakes (lines 27–189), and none for those three. Point the task at `store/notes.py`, `store/messages.py` and `store/standing.py`, or say these must be written.

Also raised in run 2: "The laptop fixture's seed helpers do not cover the items the task lists" (project-documents/user/tasks/264-tasks.adoption.md:190)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The "not on the hub" assertion is vacuous because the fixture seeds no session, run or result

Design line 345 and task 6.4 (line 207) require the laptop's session rows, reported runs and kept results to be absent from the hub. Task 6.1 seeds none of `sessions`, `machine_runs` or `call_results`, so the assertion passes whether or not the load works. Add one row of each to the fixture and assert that each is absent after `adopt`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The writer-during-step-6 test cannot be reached with the named seams

Task 3.4 (line 149) needs a writer that "waits and then sees the new rows" while step 6 runs, started "through `after_loading_mark`". That hook fires after step 3 (task line 138, design line 218), before steps 4 and 5, and no seam fires between step 5 and the backup. A writer started there either gets the lock at once or waits on nothing. The reader half works, since a reader opened there stays open through step 6. Add a `before_copy` seam between steps 5 and 6, and name it in 3.2 and 3.4.

Reviewer: haiku-xhigh, run 1

### [CONCERN] With the hub down, the stand-in hook can reach its 120-second limit

Task 7.2 (line 235) makes `gather_standing` call the hub through `wiring.invoke`. `route` calls `client.call` with default `DoorTimes` (`src/amoeba/wiring_door.py:108`), so a dead hub costs `retry_seconds` = 30 s of retries (`wire/times.py:19`, `client/call.py:232-235`) before the could-not-read line. `judge` runs `gather_standing` before `ask_model`, which may take `JUDGE_TIMEOUT_SECONDS` = 90 (`stand_in_command.py:69`). The Stop hook's timeout is 120 (`src/amoeba/cli/claude_hooks.py:34`). Together that is about 120 s plus overhead. Design line 274 says the hook "goes on" but does not budget the wait. Give the standing read shorter `DoorTimes` and say so in 7.2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A laptop-side copy failure escapes as a traceback, not exit 3

Task 6.2 step 2 (line 200) creates the copy file and calls `backup_store`, with no wrapping. `backup_store` (`src/amoeba/store/relocate.py:203-214`) does not catch errors, so a full disk raises a raw `sqlite3.Error` or `OSError`. The CLI boundary (`src/amoeba/cli/main.py:108-120`) catches only `OPERATIONAL_ERRORS`, so the process exits with an uncaught traceback (status 1, which the CLI contract reads as "rejected"). Task 6.3 (line 205) only says to add `AdoptStoreError`. The design's walkthrough (line 445) promises exit 3 with the path. Precedent: `src/amoeba/store/set_aside.py:172-181` wraps both errors in `StoreRelocateError`. Fix: wrap them in `hand_over`, and add a test with a patched ENOSPC on the laptop side that checks exit 3, no copy left and no mark.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The table-equality test fails on `sqlite_sequence`

Task 1.4 (line 98) asserts that `STORE_TABLES` equals the tables read from `sqlite_master`. Several migrations use AUTOINCREMENT (`src/amoeba/store/schema/001_baseline.sql:44`, `010_standing_answers.sql:11`, `011_hub_and_door.sql:16`), so `sqlite_master` also lists `sqlite_sequence`, and the equality fails as written. The repo's own count already filters the `sqlite_` prefix (`tests/test_contract_docs.py:79` and `:93`). Fix: say to exclude names that start with `sqlite_`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An early refusal from the upload route would be reported as "unreachable"

Task 3.1 refuses several requests before it reads the body: missing headers, a bad token, and a second upload while one is in progress (lines 133, 135, 153). Task 5.1 (line 177) sends the whole file and then reads the reply. `call` already sends the full body with `request()` and only then calls `getresponse()` (`src/amoeba/client/call.py:140-147`). An `OSError` during the send is treated as "no reply" and retried (`:218-220`). For the upload, the hub's early refusal would show up as a broken pipe during the send, be retried, and after `retry_seconds` surface as `HubUnreachableError` (exit 3) instead of the hub's refusal. The in-progress flag makes this plausible on a retry: a retry that arrives before the hub notices the dropped connection gets `hub_error`. Fix: the client reads the reply after a send error before treating it as no reply, or the route drains the body before refusing. Add a test for the second-upload case.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `leave`'s new output is not pinned by the contract test

The design's success criteria (slice design line 366) say `tests/test_contract_docs.py` pins the CLI contract's `adopt`, `hub empty`, the refusal codes and `leave`'s new output. Task 8.1 pins `adopt`, `hub empty`, `--yes`, the refusal codes, `AdoptRejectCode` and `AdoptConfig`. It does not pin the new `leave` line, even though line 245 has 8.1 write that text. Fix: add the new line's phrase to the test.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 3.1 is too large for one task

Task 3.1 covers the handler and its flag, the `create_app`, `run_serve` and `InProcessHub` wiring, the header and counts gate, the token check, the streamed body with its idle timeout and cleanup, the `OSError` mapping, the SHA check and the dispatch to the load. That is about nine separately testable behaviors, and 3.4 tests them all at once. Split 3.1 into (a) wiring, the gate and the refusals before the body, and (b) body stream, cleanup, SHA and dispatch, each with its own test.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 0.1's "clean" check conflicts with the untracked task file

At the start, git status showed `?? project-documents/user/tasks/264-tasks.adoption.md`. Line 66 requires the target to be "checked out and clean", and line 63 says the task file is committed there. Say which planning commit carries this file, so 0.1 can pass.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1.2 points at 6.1 for the `refuse_hub_home` call, which is in 6.2

"6.1 calls it on its own" should say 6.2. Task 6.1 is the fixture, and `check_laptop` (line 197) is where the call belongs.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 6.3 says to refuse a hub home "as `join` does", but `join` raises a different error

`_refuse_in_a_hub_home` raises `JoinError`. D1 row 1 and task 1.2 (`refuse_hub_home`) require `HubHomeError`. Since `check_laptop` runs first, the outcome is `HubHomeError`. Drop the "as `join` does" clause so the two are not confused.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two test files named as `handle_call` callers do not call it

Task 2.2 (line 119) names `tests/hub/test_door_operations.py` and `tests/operations/test_served.py` as direct callers. The first mentions `handle_call` only in its docstring (line 1), the second only in a comment (line 312). The real callers are `tests/hub/test_handle_call.py:320`, `call_support.py` and `in_process_hub.py`. Fix the list.

Reviewer: haiku-xhigh, run 1

### [NOTE] `closed_mark_address` and `AdoptStoreError` are used but no task creates them

Task 6.2 uses a public `closed_mark_address(path)` (line 197) and an `AdoptStoreError` (line 199). `set_aside.py` has only the private `_mark_of`, and nothing defines `AdoptStoreError`. Name the file each one is added to.

Reviewer: haiku-xhigh, run 1

### [NOTE] The load drops other machines' `machine_runs` rows, and the design does not say so

Step 4 deletes the copy's `machine_runs` and reinserts only the machines. The hub's `machine_runs` (one row per machine, `schema/014_sessions_across_machines.sql:11-12,26-31`) are replaced, so other machines' reported runs are lost until each reports again. D5 keeps them on `hub empty`. The loss heals on the next report, but the difference should be stated.

Reviewer: haiku-xhigh, run 1

### [NOTE] `backup_store` creates its target, which step 6 says must never happen

Task 3.2 step 6 (line 141) copies into the hub store with the backup call and says the destination is never created. `backup_store` opens its target with `sqlite3.connect(new)` (`relocate.py:212`), which creates a missing file. `open_hub_store`'s existence check runs before it, so the guard holds in practice. Say so in 3.2, or use a create-free target.

Reviewer: haiku-xhigh, run 1

### [NOTE] CI gating for the new load test is implicit

The Tests step runs `uv run pytest` (`ci.yml:40`). `pyproject.toml` sets `testpaths = ["tests"]` and ignores only `tests/live` (lines 65, 70). So `tests/load/test_adopt_upload_load.py` is gated by the existing step. Task 3.5 (lines 154–156) should say so, not leave it implicit.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `sqlite_master` check in 1.4 needs the `sqlite_%` filter

`AUTOINCREMENT` tables create `sqlite_sequence`, which `sqlite_master` lists. Task 1.4 asserts that `STORE_TABLES` equals the freshly migrated tables but does not say to exclude `sqlite_%`. `tests/store/test_schema.py:95-101` and `tests/test_contract_docs.py:91-93` already do.

Reviewer: haiku-xhigh, run 1

### [NOTE] Fifteen implementation tasks have no success line of their own

Tasks 1.1, 1.2, 1.3, 2.1, 2.2, 3.1, 3.2, 3.3, 3.4, 4.1, 5.1, 6.2, 6.3, 6.5 and 7.1 have no `Success:` line. Each section ends with a checks-pass line, so a gate exists, but a junior cannot tell from 3.1 alone that the route is done. Give 3.1 a line naming the 3.4 cases it must pass.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 3.1 bundles several behaviours at effort 5

3.1 covers the handler and its state, the `create_app`, `run_serve` and `InProcessHub` wiring, ordered header and token checks, the flag, idle and short-body cleanup with file modes, `OSError`, locking, logging and the SHA check. Consider splitting it into validation and the flag, and streaming, cleanup and the SHA check.

Reviewer: haiku-xhigh, run 1

### [NOTE] The pause-hook and cf-failure walkthrough cases have no test

Design lines 444 (cf failure) and 449 (pause hook during adoption) describe behaviour no task tests. The cf case is common: `open_state_store` calls cf on every laptop open. Add a test that a cf failure exits 3 and leaves the copy and marks untouched, noting that `adopt_begin` may already have written the hub's config.

Reviewer: haiku-xhigh, run 1

### [NOTE] A saved certificate with no client file after a failed `adopt` happens only on a kill

Design line 113 lists this state after a failed `adopt`. `join`'s `finally` removes the saved certificate on any failure before the client file is written, so only a killed process leaves it. Say so in the row.

Reviewer: haiku-xhigh, run 1

### [NOTE] Adding `adoption` to `schema_11.TABLES` contradicts that list's comment

Task 1.1 (line 80) adds `adoption` to `schema_11.TABLES`, which the comment defines as "every table of schemas 11 and 12". `row_counts` skips absent tables (line 156), so nothing breaks, but the list would no longer describe schema 11. Leave it out, or change the comment.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two callers named in 2.2 do not call `handle_call`

Task 2.2 names `tests/operations/test_served.py` and `tests/hub/test_door_operations.py` as direct callers. `test_served.py` mentions `handle_call` only in a comment (line 312). `test_door_operations.py` reaches it only through `build_rig` and `HubRig`. The direct callers are `tests/hub/test_handle_call.py:320` and `tests/hub/call_support.py:82`. The Context Summary's mechanical-update rule covers them anyway, so correct the list.

Reviewer: haiku-xhigh, run 2

### [NOTE] `test_set_aside.py` is named as a caller it does not have

Task 1.2 names `tests/hub/test_set_aside.py` as a caller of `write_closed_mark` or `_write_mark`. Neither is called there. The only test callers are in `tests/store/test_closed_mark.py` (lines 40-103). The rule covers a changed assertion if one exists, so the fix is just the list.

Reviewer: haiku-xhigh, run 2

### [NOTE] `schema_11.TABLES` gains a table that schema 11 does not have

The list is documented as "Every table of schemas 11 and 12" (lines 115-116), and task 1.1 (line 80) adds `adoption`. The `if table in present` filter keeps this harmless. Either leave the list alone, or add the table only if a test calls `row_counts` on a head store, and fix the comment.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 1.2 points to the wrong task for the `refuse_hub_home` call

Line 89 says "6.1 calls it on its own". 6.1 is the fixture. The call belongs in `check_laptop`, which is 6.2 (line 197).

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 3.1 uses `LoadHooks` and the load before 3.2 defines them

Line 132 gives `UploadHandler` a `LoadHooks` field, and line 136 calls "the load (3.2)". Both are defined in 3.2 (lines 137-138). Taken in order, 3.1 does not compile and cannot run until 3.2 is done. Either swap the order, or say that 3.1 relies on 3.2's names. The first testable point is the commit at line 158.

Reviewer: haiku-xhigh, run 2

### [NOTE] The new load test is already gated by CI, but the task does not say so

Task 3.5 adds `tests/load/test_adopt_upload_load.py` (line 154) with no CI step. CI runs `uv run pytest` over all of `tests/` except `tests/live` (`pyproject.toml:70`), so the load test is already gated. Say so in 3.5, so the gating is explicit.

Reviewer: haiku-xhigh, run 2

### [NOTE] A load drops other machines' last-reported runs

Step 4 (line 140) deletes the copy's `machine_runs` and re-inserts the hub's other machines with new ids. It does not carry their `machine_runs` rows. Those rows hold each machine's last reported runs, and design D5 (line 250) keeps them through `hub empty`. A load replaces the whole store, so other machines' runs vanish until each one reports again. The rows are keyed by `machine_id`, so carrying them needs an id remap. Decide, and either remap or state that they are dropped and why.

Reviewer: haiku-xhigh, run 2

### [NOTE] `replaced` discards the hub's previous `config.yaml` with no copy

Step 4 (line 117) replaces the hub's `config.yaml` on `replaced`, keeps no copy, and a later failure does not restore it. The design accepts this (slice design line 165) and says "the result says so", but the result does not give the old text. Decide whether to keep the old text beside the file, and say which in the result.

Reviewer: haiku-xhigh, run 2

### [NOTE] The upload's reply envelope is not specified

Line 136 says "its result is the reply". Task 5.1 says the client reuses the reply handling, which uses `parse_reply` and expects a `DoneReply` or `RefusedReply` envelope (`src/amoeba/client/call.py:222-230`). The task does not say the upload answers in the same envelope (`done_reply` / `refused_reply` in `wire/protocol.py`). If it does not, `parse_reply` returns `None` and the client retries. Say so in 3.1.

Reviewer: haiku-xhigh, run 2

### [NOTE] `closed_mark_address` is named but never created

`check_laptop` row 4 uses a public `closed_mark_address(path)`. It does not exist. The nearest code is `holds_closed_mark` (`src/amoeba/store/set_aside.py:119`) and `_mark_of` (`:104`), which returns the address and time. No task creates the new function. Name it in 6.2, or say to use `holds_closed_mark` and `_mark_of`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The lock-wait test needs a long busy timeout, and the design's wording is looser than the mechanism

A command that waits on the lock gets `StoreBusyError` after the store's busy timeout (`BUSY_TIMEOUT_SECONDS = 5.0`, `src/amoeba/store/store.py:34`). A store opened with `busy_timeout_seconds` (`store.py:127`) waits longer. The upload holds the lock for up to 153 s (slice design line 101), so an ordinary waiter gets `StoreBusyError`, not `LocalStoreClosedError`. The criterion at design line 350 holds only for a waiter that is still waiting when the mark commits. Say in 6.5 that the test opens its own store with a long busy timeout.

Reviewer: haiku-xhigh, run 2

### [NOTE] "A second run of the same cut" is unclear

Line 220 says "In a second run of the same cut, `leave` puts the machine back". A rerun of `adopt` on the marked store is refused as `store_closed` (D1 row 4), so the phrase presumably means a fresh fixture with the same cut. Say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] The upload route duplicates existing header parsing

The route needs the same `Content-Length` parsing as `_declared_length` (`src/amoeba/hub/app.py:39-44`) and the same bearer parsing as `_token_hash` (`src/amoeba/hub/calls.py:103-108`). Task 3.1 (lines 133-134) does not say to reuse them, and the project rule against duplicated logic applies. Say to make them public and import them.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two walkthrough claims have no task, and one is wrong

The design's walkthrough says a `cf` failure exits 3 "before anything is sent" (line 444). By then `hello` and `adopt_begin` have been sent, and the hub's `config.yaml` is written (Data Flow, lines 91-93). The pause-hook claim at line 449 has no task or test. Task 0.1 is where design text gets corrected; add both there.

Reviewer: haiku-xhigh, run 2

### [PASS] The `loading` mark refuses `adopt_begin` through `call_scope`

`call_scope` runs `_transaction(BEGIN_IMMEDIATE, check_closed=True)` (`store.py:210`), which calls `_refuse_if_closed` before it yields. `handle_call` maps the resulting `LocalStoreClosedError`, an operation error, to `hub_error` (`src/amoeba/hub/call_refusals.py:57-60`). So task 2.2 (line 118) and test 2.3 (line 124) hold on the current code.

Reviewer: haiku-xhigh, run 2

### [PASS] `cf` runs before the write lock, as task 6.6 requires

`name_members` calls `project_details(cf)` before `store.write()` (`naming.py:253` and `:258`). `open_state_store` calls it after `Store.open` with no lock held (`src/amoeba/operations/state_move.py:194`). The 6.6 test (line 223) holds on the current code.

Reviewer: haiku-xhigh, run 2

### [PASS] The version and table pins match the code, and the CHECK parser accepts the new column

`EXPECTED_SCHEMA_VERSION` is 14 (`migrations.py:25`), `DOOR_VERSION` is 5 (`src/amoeba/wire/times.py:13`), and `tests/test_contract_docs.py:106` counts 20 tables. `RefusalCode` has 7 values, pinned at `tests/wire/test_protocol.py:81`, so task 2.1 covers it. The `CHECK` parser accepts `reason IS NULL OR reason IN (...)` (`tests/store/test_vocabulary_pinning.py:36-37`).

Reviewer: haiku-xhigh, run 2

### [PASS] `join --set-aside-local` migrates the store before it writes the mark

`_migrate_before_marking` opens the store, which migrates it to 15, before `set_aside` writes the mark (`wiring_door.py:161-166`, called at `:214`). So `REPLACE_CLOSED_MARK` with a `reason` column is safe on the join path.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 23698 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 179
- Tokens — prompt / cached / cache write / completion / reasoning: 15873584 / 15263529 / 609885 / 379896 / not computed
- Duration: 1634.6 s
- Cost: $2.03
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

- F001 (concern, reads on a marked store): Decide. Only writes check the mark, so after a cut past the mark every write names the hub and reads still show the handed-over store. Added this to the Context Summary's design differences (0.1 corrects D1's cut-off table and the walkthrough), and 6.5 now asserts that writes name the hub and `list` still reads.
- F002 (concern, retry refused by the flag): Decide. The route now waits for an upload in progress, up to `upload_seconds`, and once it holds the flag it checks the repeat from the header's SHA-256 before reading the body (3.5; recorded as a design difference for D2 and D3). 3.6 tests a second upload sent during the first load: it waits, answers `loaded`, and the load runs once.
- F003 (concern, config read after `hello`): Decide. 6.3 loads the local config before `client.join.join`, so `between` runs steps 4 to 8. Recorded as a Data Flow difference. 6.4 asserts the hub was never called (no certificate, no `hello`, no `adopt_begin`).
- F004 (concern, positional insert in `test_set_aside.py`): Test. 1.1 names the insert at about line 368 and gives it a column list.
- F005 (concern, `write_through_rename` takes bytes): Fixed in 2.2: `text.encode("utf-8")`.
- F006 (concern, `seed.py` lacks helpers): Fixed in 6.1, which names `insert_note`, `insert_request` and `give_standing`.
- F007 (concern, vacuous "not on the hub" assertion): Test. 6.1 seeds one row each in `sessions`, `machine_runs` and `call_results`.
- F008 (concern, writer-during-step-6 seam): Decide. Added `LoadHooks.before_copy` between steps 5 and 6 (3.1). The 3.3 test starts the writer and the reader there.
- F009 (concern, stand-in hook can reach its limit): Decide. `wiring.invoke` gains `door_times` (default today's times), and the hook passes `TICK_TIMES`. 7.2 tests that the could-not-read line comes within `TICK_BOUND_SECONDS` plus one second.
- F010 (concern, laptop copy failure escapes as a traceback): Decide and test. 6.2 wraps `sqlite3.Error` and `OSError` from the copy and the hash in `AdoptStoreError`. 6.4 tests a patched ENOSPC: exit 3, no copy, no mark.
- F011 (concern, `sqlite_sequence`): Fixed in 1.4: names starting with `sqlite_` are left out.
- F012 (concern, early refusal seen as unreachable): Decide and test. 5.1's client reads the reply after a failed send before counting the attempt as unanswered. 3.5 states the route answers in the call door's envelope. 5.2 tests a bad token with a multi-MB file, which gives `HubRefusedError(bad_token)`.
- F013 (concern, `leave`'s line not pinned): Fixed in 8.1. The contract test pins the new `leave` phrase, which is defined once in `cli/join_command.py`.
- F014 (concern, 3.1 too large): Section 3 is split: the load (3.1), the start clean-up (3.2) and load tests (3.3), committed together; the raw sender (3.4, its own commit); the route up to the body (3.5) and its tests (3.6); the body and the load call (3.7) and its tests (3.8); the load test (3.9).
- F015 (note, 0.1 "clean" check): No change. The task file is committed to the target as a planning commit after this review, before 0.1 runs, so the check holds then.
- F016 (note, 6.1 should say 6.2): Corrected.
- F017 (note, "as `join` does"): Removed. `check_laptop` raises `HubHomeError`.
- F018 (note, wrong `handle_call` callers): Corrected. 2.2 names `tests/hub/test_handle_call.py`, beside `HubRig.call` and `InProcessHub.start`.
- F019 (note, `closed_mark_address` and `AdoptStoreError` not created): Corrected. 6.2 names their files: `store/set_aside.py` and `store/errors.py`.
- F020 (note, other machines' `machine_runs` dropped): No change. A note adds no material, and each machine's runs come back at its next report.
- F021 (note, `backup_store` creates its target): No change. Step 6 does not use `backup_store`. It opens the hub store with `mode=rw`, as 3.1 says.
- F022 (note, CI gating implicit): No change. A note adds no material, and the existing `uv run pytest` step already runs `tests/load`.
- F023 (note, `sqlite_%` filter): Fixed with F011.
- F024 (note, missing success lines): No change. A note adds no material. Each section still ends with a checks-pass line, and the split of section 3 gives the load its own success line.
- F025 (note, 3.1 bundles behaviors): Resolved by F014's split.
- F026 (note, pause-hook and cf-failure tests): No change. A note adds no material. The wrong cf claim in the design is corrected under F042.
- F027 (note, certificate left only on a kill): Corrected. It is listed in the Context Summary's design differences, and 0.1 fixes the State Management row.
- F028 (note, `schema_11.TABLES`): Removed. 1.1 no longer adds `adoption` to that list.
- F029 (note, wrong `handle_call` callers): Corrected with F018.
- F030 (note, `test_set_aside.py` not a caller): Corrected. 1.2 names only `tests/store/test_closed_mark.py`, and the set-aside test is handled under F004.
- F031 (note, `schema_11.TABLES` gains a table): Removed with F028.
- F032 (note, 6.1 should say 6.2): Corrected with F016.
- F033 (note, 3.1 uses names from 3.2): Resolved by the reorder. The load and `LoadHooks` (3.1) now come before the route (3.5 and 3.7).
- F034 (note, CI gating): No change, as F022.
- F035 (note, load drops runs): No change, as F020.
- F036 (note, `replaced` keeps no copy): No change. The design accepts it (the hub is empty, so that file governed nothing), and a note adds no material.
- F037 (note, reply envelope): Covered by F012's resolution. 3.5 states the call door's envelope.
- F038 (note, `closed_mark_address`): Corrected with F019.
- F039 (note, lock-wait test needs a long busy timeout): No change. 6.5 already uses "a long busy wait", and F001's correction covers the design wording.
- F040 (note, "a second run of the same cut"): Corrected. It now says "on a fresh laptop home and hub with the same cut".
- F041 (note, header parsing duplicated): No change. A note adds no material, and the repo's DRY rule already binds the implementer to reuse `_declared_length` and `_token_hash`.
- F042 (note, wrong walkthrough claims): The wrong cf claim is listed in the Context Summary's design differences for 0.1 to correct. The missing pause-hook test is not added (a note adds no material).
- F043 (pass): No change.
- F044 (pass): No change.
- F045 (pass): No change.
- F046 (pass): No change.
