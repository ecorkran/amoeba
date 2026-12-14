---
docType: review
layer: project
reviewType: slice
slice: the-user-s-words-on-record
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/271-slice.the-user-s-words-on-record.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: e8e5478e11f81a70a3fefb9303cd5129854ea313
reviewedBlob: 17f3487e803ebe49aef63448d9406035d3103346
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md"
    chars: 33128
    sha256: 638038fdf1e0d628c6a9475fb5b00b2cc52969c99c0606c2f855a51bc87841c6
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 49971
    sha256: 87a833df7ee4b5e33c0ff00d71f91cbed1bad09ceedf656c97cbc82a04accabc
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/message_models.py"
  - "src/amoeba/operations/message_results.py"
  - "src/amoeba/operations/reject_codes.py"
  - "src/amoeba/operations/send_write.py"
  - "tests/load/test_door_steps_load.py"
  - "src/amoeba/config/user_config.py"
  - "tests/test_contract_docs.py"
  - "tests/user_configs.py"
  - "tests/mcp_server/test_instructions.py"
  - "tests/mcp_server/test_tools.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/cli/init_command.py"
  - "tests/transcript_entries.py"
  - "src/amoeba/operations/steps/dispatch.py"
  - "src/amoeba/client/call.py"
  - "tests/wire/test_protocol.py"
  - "src/amoeba/operations/send.py"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/adoption.py"
  - "tests/store/test_acting_machine.py"
  - "src/amoeba/operations/names.py"
  - "src/amoeba/mcp/server.py"
  - "scripts/update_live.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/operations/here.py"
  - "tests/test_import_boundaries.py"
  - "tests/cli/test_claude_hooks.py"
  - "tests/cli/test_stand_in_standing.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
searches:
  - "list_files **/pm_requests.py in ."
  - "list_files **/claude_hooks.py in ."
  - "list_files **/stand_in_command.py in ."
  - "list_files **/store/schema/*.sql in ."
  - "list_files **/operations/steps/*.py in ."
  - "grep HARNESS_BLOCK|AMOEBA_STAND_IN_CHILD|DOOR_VERSION\\s*=|CALLER_GATHER|TICK_BOUND_SECONDS\\s*=|TICK_TIMES\\s*= in ."
  - "grep DOOR_VERSION|extra\\s*=\\s*\"forbid\"|extra=.forbid|ConfigDict\\(.*extra in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files **/{here,wiring_door,adoption,day_log,stand_in,said*,record_said*}*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/{store/sql_*.py,operations/*_models.py,cli/render/*.py,mcp/*.py} in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files {scripts/update_live.py,starter_config.yaml,CLAUDE.md,docs/*.md,tests/transcript_entries.py,tests/test_import_boundaries.py,tests/test_contract_docs.py,tests/store/test_migrations.py,tests/wire/test_protocol.py,tests/operations/test_served.py,tests/cli/test_claude_hooks.py,**/stand_in_instructions.m\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep RECORD|record_table|said|TABLES|_TABLES|owners in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep \\bclass \\w*Inbox\\w*|\\bclass \\w*Request\\w*View|\\bclass \\w*Note\\w*View|class RejectCode|class SendRequest|class RequestView|class NoteView in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class FrozenModel|def write_send|def write_note|id_reused|ID_REUSED|IdReused|recent_pm_requests|agent_words_before_last_request|last_agent_words in /Users/manta/source/repos/manta/amoeba/src"
  - "grep RequestView|NoteView|InboxResult in /Users/manta/source/repos/manta/amoeba/src"
  - "grep CHECK|TRIGGER|message_rejections|EXPECTED_SCHEMA_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep same_content|insert_request\\(|get_message\\(|class Message\\b|def get_message|said in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep STEP_CALLS|STEP_FUNCTIONS|SERVED_OPERATIONS|def steps_for|def gather_caller|class HereCaller|class HereNotAProject|^INSTRUCTIONS|EXPECTED_SCHEMA_VERSION|STORE_TABLES|WANTED_ENTRIES|_AMOEBA_COMMAND in /Users/manta/source/repos/manta/amoeba"
  - "grep class OperationName|SESSION_TICK|SAID|STAND_IN|listed=False|cli_only in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep prune_after_days|backups_kept|invite_minutes in /Users/manta/source/repos/manta/amoeba"
  - "grep stale_events|INSTRUCTIONS|len\\(tools|TOOL_NAMES|tool_names in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def worst_case_seconds|MESSAGE_TOOL_NAMES|_WORST|WORST_CASE|worst_case in /Users/manta/source/repos/manta/amoeba"
  - "grep fill_missing_keys|def write_starter|def starter_values|starter|missing key|add.*key|config\\.yaml in /Users/manta/source/repos/manta/amoeba"
  - "grep remove-hooks|def claude_settings_path|claude-settings|stale_events\\(|CLAUDE_SETTINGS|def read_verdict|standing|\\[\\{.*of.*\\}\\]|of \\{ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def config_home|def state_home|def logs_dir|def _override_home|def is_dev_build|AMOEBA_HOME|return .*_override in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep SESSION_CALLS|keeps no result|keep no result|NO_RESULT|no_result|keeps_result|kept in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep RequestView\\.from_message|NoteView\\.from_message|said in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "list_files src/amoeba/operations/{pause_context,list_*,standing*,decisions}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep WRITING_STEPS|WRITING_CALLS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^## |door|Door version|door version|^version =  in /Users/manta/source/repos/manta/amoeba"
  - "grep CLAUDE_CODE_SESSION_ID in /Users/manta/source/repos/manta/amoeba"
  - "grep timeout|TIMEOUT_SECONDS|CF_TIMEOUT in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge"
  - "grep ^interfaces:.* in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep data|instruction|authority|trust in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/240-arch.agent-messaging.md"
  - "grep project_of|run_cf|CF_GET_TIMEOUT|def gather_caller|def _project|timeout in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/here.py"
  - "grep MAX_CALL_BYTES|def _checks|tests/test_import_boundaries|answering in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep NOT_SERVED|not_served in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "list_files **/{pm_requests,claude_hooks,stand_in_command,stand_in,day_log,wiring_door,here,said,send,adoption,server,protocol,transcript_entries,test_import_boundaries,update_live,test_served,test_migrations,test_contract_docs}.py in ."
  - "list_files **/{CLAUDE.md,starter_config.yaml,cli-contract.md,store-contract.md,config-contract.md,mcp-server.md,stand_in_instructions.md,260-slices.the-hub.md} in ."
  - "list_files **/schema/*.sql in ."
  - "grep day|keep|30|jsonl|logs in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep standing in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_instructions.md"
  - "grep STEP_CALLS|STEP_FUNCTIONS|class OperationName|call_id|session_tick|SESSION_TICK|def steps_for|class Step\\b|class Step\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/operations/steps/*.py in ."
  - "grep WRITING_STEPS|WRITING_CALLS|writes=|needs_config|STEP_MODELS\\b|served|SERVED in /Users/manta/source/repos/manta/amoeba"
  - "grep WRITING_STEPS|writes: bool|writes=|needs_config=|STEP_MODELS\\)|len\\(STEP_MODELS|STEP_CALLS in /Users/manta/source/repos/manta"
  - "grep class RejectCode|class RefusalCode|class HereCaller|class HereNotAProject|def gather_caller|CALLER_GATHER|def write_send|def write_note|def write_inbox|class RequestView|class NoteView|class SendRequest|class NoteRequest|id_reused|ID_REUSED|class SendResult|extra=|extra=\"forbid\"|model_config in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class FrozenModel|class _Frozen|extra= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep message_rejections|CHECK \\(code|len\\(RejectCode\\)|RejectCode\\)\\s*== in /Users/manta/source/repos/manta/amoeba"
  - "grep owner_required|RECORD_TABLES|record_tables|RECORD_TABLE in /Users/manta/source/repos/manta/amoeba"
  - "grep len\\(|== \\d+|SERVED_OPERATIONS|CLI_ONLY|listed in /Users/manta/source/repos/manta/amoeba/tests/operations/test_served.py"
  - "grep INSTRUCTIONS|len\\(tools\\)|tool_count|== \\d+ tools|len\\(SERVED|len\\(OperationName|len\\(list\\(OperationName|mcp tool|TOOL_NAMES in /Users/manta/source/repos/manta/amoeba"
  - "grep Amoeba Design Rules|Agent Communication|^## |^###  in /Users/manta/source/repos/manta/amoeba/CLAUDE.md"
  - "grep def (init|hub_init|write_config|_write_config|starter)|starter_config|exists\\(\\)|config\\.yaml|overwrite|already in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def |add_parser|add_argument\\(|subcommand|\"update\"|\"restore\"|backup in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep prune_after_days|request_open_ttl_hours|max_chain_depth|said|_keep_days|class UserConfig|class UserConfig in /Users/manta/source/repos/manta/amoeba"
  - "list_files {docs/hub-setup.md,src/amoeba/operations/{decisions,pause_context,standing*,list_*}.py,src/amoeba/cli/render/messages.py,src/amoeba/cli/day_log.py,src/amoeba/store/said.py,src/amoeba/answering/__init__.py} in ."
  - "list_files docs/hub-setup.md in ."
  - "list_files src/amoeba/operations/{decisions,pause_context}.py in ."
  - "list_files src/amoeba/operations/list_*.py in ."
  - "list_files src/amoeba/operations/standing*.py in ."
  - "list_files src/amoeba/cli/render/*.py in ."
  - "grep 271|words on record|said in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep claude-settings|AMOEBA_HOME|stale_events|remove_hooks|remove-hooks in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep WANTED_ENTRIES|\"Stop\"|\\[\"hooks\"\\]|stand-in\"|stand-in\\b.*==|_AMOEBA_COMMAND|hooks line|hooks: in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep invoke|build_prompt\\(|recent_pm_requests\\(|PM_REQUESTS_SHOWN|read_verdict\\(|Judgement\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep mirror|def test_|allowed|ALLOWED|EXCEPT|not a reference|REFERENCE in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep EXPECTED_SCHEMA_VERSION\\s*[:=]|def test_|cli-contract|store-contract|config-contract|mcp-server|COMMANDS|subcommand|OperationName in /Users/manta/source/repos/manta/amoeba"
  - "grep _owner_required|owner_required in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep write_log|LOG_KEEP_DAYS|LOG_DIR_NAME in /Users/manta/source/repos/manta/amoeba"
  - "grep CLAUDE_CODE_SESSION_ID|CLAUDE_CODE_ in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|schema_version.*== 1[67]|== 17\\b|== 16\\b|== 18\\b|\\b17\\b.*version|version.*\\b17\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^version\\s*=|0\\.3\\.8|0\\.3\\.9|^## \\[?0\\.3|Unreleased|unreleased in /Users/manta/source/repos/manta/amoeba"
  - "grep typed|types|record|stand-in|UserPromptSubmit|hook in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
turns: 127
promptTokens: 11228471
cachedTokens: 10658781
cacheWriteTokens: 569562
completionTokens: 324836
durationSeconds: 1473.9
costUsd: 1.632659
runId: run-20261214-p4-8f27c322
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: fail
    category: uncategorized
    summary: "A second message typed within the wait window is never recorded"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:165"
  - id: F002
    severity: concern
    category: uncategorized
    summary: "A message that opens with a tag is never recorded"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:164"
  - id: F003
    severity: concern
    category: uncategorized
    summary: "D10's \"no such client\" premise is wrong in detail"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:287"
  - id: F004
    severity: concern
    category: uncategorized
    summary: "The owner trigger is not in the migration"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:342-363"
  - id: F005
    severity: concern
    category: uncategorized
    summary: "Existing tests the design breaks are not named"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:392-397"
  - id: F006
    severity: concern
    category: uncategorized
    summary: "Dependencies omit the parts the design uses"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:70-75"
  - id: F007
    severity: concern
    category: uncategorized
    summary: "\"Keeps no result\" contradicts the parent's rule"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:180"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F008
    severity: concern
    category: uncategorized
    summary: "Expired rows and the handed-over store keep user text with no exit"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:462-463"
  - id: F009
    severity: concern
    category: uncategorized
    summary: "Callers of `said` on message views and rows are not accounted for"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:241"
  - id: F010
    severity: concern
    category: uncategorized
    summary: "The live relay test's control asserts nothing"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:402"
    conflictsWith: "project-documents/user/architecture/260-slices.the-hub.md"
  - id: F011
    severity: concern
    category: uncategorized
    summary: "A matching record is made decisive, with no quoted-data notice"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:271"
    conflictsWith: "project-documents/user/architecture/240-arch.agent-messaging.md"
  - id: F012
    severity: concern
    category: uncategorized
    summary: "Null question and image-only text are undecided"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:169"
  - id: F013
    severity: concern
    category: uncategorized
    summary: "The record reading's module placement contradicts itself"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:514"
  - id: F014
    severity: concern
    category: uncategorized
    summary: "The session form gathers a caller it does not use"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:197"
  - id: F015
    severity: concern
    category: uncategorized
    summary: "Overweight: the multi-entry batch and the lazy-import rule"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:167"
  - id: F016
    severity: concern
    category: correctness
    summary: "Record numbers are reissued after a restore, a leave or a set-aside"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:231"
  - id: F017
    severity: concern
    category: docs
    summary: "The hub setup doc is left out, but the privacy statement relies on it"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:513"
  - id: F018
    severity: concern
    category: proportionality
    summary: "The stand-in command is already over the 300-line guide, and this slice adds to it"
    location: "src/amoeba/cli/stand_in_command.py"
  - id: F019
    severity: concern
    category: failure-handling
    summary: "A failed recording reaches neither the user nor the receiving session"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:460"
  - id: F020
    severity: concern
    category: integration
    summary: "The operator step expects the init hooks line to name the new entry"
    location: "src/amoeba/cli/init_command.py:102"
  - id: F021
    severity: note
    category: uncategorized
    summary: "The hook's worst-case bound is stated wrongly"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:175"
  - id: F022
    severity: note
    category: uncategorized
    summary: "`$CLAUDE_CODE_SESSION_ID` is unverified and contradicts the reason given"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:199"
  - id: F023
    severity: note
    category: uncategorized
    summary: "The plan quotes in D4 and D5 are stale"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:199"
  - id: F024
    severity: note
    category: uncategorized
    summary: "The frontmatter lists no interface"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:10"
  - id: F025
    severity: note
    category: uncategorized
    summary: "\"The session says so in its relay\" has no signal behind it"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:460"
  - id: F026
    severity: note
    category: uncategorized
    summary: "The stand-in's Stop-hook budget is not stated"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:255"
  - id: F027
    severity: note
    category: uncategorized
    summary: "Each poll re-reads the whole transcript"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:165"
  - id: F028
    severity: note
    category: uncategorized
    summary: "Adoption will refuse once any joined machine has typed a message"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:306"
  - id: F029
    severity: note
    category: uncategorized
    summary: "Headless firings wait and log"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:166"
  - id: F030
    severity: note
    category: uncategorized
    summary: "The `said` tool has no stated worst-case wait"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:41"
  - id: F031
    severity: note
    category: failure-handling
    summary: "The hook's time budget leaves the `cf` call unbounded"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:175"
  - id: F032
    severity: note
    category: retention
    summary: "Expiry is lazy, but the retention claims say \"for `said_keep_days`\""
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:463"
  - id: F033
    severity: note
    category: scope
    summary: "Scope wording: the stand-in reads record numbers while the Excluded list says nothing reads records to answer"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:68"
  - id: F034
    severity: note
    category: proportionality
    summary: "The session form gathers the caller, so the stand-in depends on `cf`"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:197"
  - id: F035
    severity: note
    category: consistency
    summary: "`said` has its own rejection codes beside the shared `RejectCode`"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:337"
  - id: F036
    severity: note
    category: under-specification
    summary: "The inbox views need a record read that `from_message` cannot do"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:241"
  - id: F037
    severity: note
    category: duplication
    summary: "The answering import rule already exists"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:280"
  - id: F038
    severity: note
    category: docs
    summary: "The rule text overstates recording"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:271"
  - id: F039
    severity: note
    category: wording
    summary: "The quote sits inside a reason that says it is not the user's message"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:258"
  - id: F040
    severity: note
    category: test-design
    summary: "The dedup step of the walkthrough can pass without testing dedup"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:431"
  - id: F041
    severity: note
    category: under-specification
    summary: "The mid-turn entry's `uuid` is not stated"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:149"
  - id: F042
    severity: note
    category: under-specification
    summary: "The request has no machine field"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:184"
  - id: F043
    severity: note
    category: failure-handling
    summary: "A firing that is waiting when adoption marks the store loses its message"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:173"
  - id: F044
    severity: note
    category: under-specification
    summary: "Behaviour above five fresh entries is not stated"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:167"
  - id: F045
    severity: note
    category: risk
    summary: "The `async` prerequisite has no risk entry"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:489"
  - id: F046
    severity: note
    category: performance
    summary: "Each poll reads the whole transcript, and headless firings wait ten seconds"
    location: "src/amoeba/operations/pm_requests.py:71"
  - id: F047
    severity: note
    category: integration
    summary: "Recording makes the hub non-empty, so it blocks adoption"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:306"
  - id: F048
    severity: note
    category: integration
    summary: "`update_live.py` after adoption edits a config nothing reads"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:292"
  - id: F049
    severity: note
    category: scope
    summary: "Recording cannot be switched off without losing the stand-in"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:462"
  - id: F050
    severity: note
    category: nfr
    summary: "The whole-on-hub latency target is not restated"
    location: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md:378"
  - id: F051
    severity: note
    category: parent-doc
    summary: "The parent architecture omits 271 from its slice lists"
    location: "project-documents/user/architecture/260-arch.the-hub.md:10"
---

# Review: slice — slice 271

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $0.7869 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 33 findings | $0.8420 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 27 → 20 findings | $0.0038 |

## Findings

### [FAIL] A second message typed within the wait window is never recorded

Step 3 ends the wait when the transcript holds *one* fresh entry of the user's, not the entry for this firing. Take messages A then B, sent 3 s apart. A's firing records A. B's firing finds A still fresh (FRESH_SECONDS is 10), so the wait ends at once, and the call at line 167 holds only A. B's entry lands about 0.2 s later (line 147), but no firing is left to pick it up. The command exits 0 with no log line, because nothing failed. "Yes", then a correction, is an ordinary pattern, so the user's words are lost silently.
The mid-turn case is also unmeasured. The 0.2 s figure (line 147) is for a session's first message. A `queued_command` entry (line 149) may arrive after the 10 s wait, and then that message is lost too.
Fix: end the wait on this firing's own entry (match the hook's `prompt` against the newest fresh entries not yet recorded), say what happens with two identical messages, measure mid-turn arrival, and add a Test Case: two messages within 10 s are both recorded.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A second message typed within ten seconds of the first is never recorded" (project-documents/user/slices/271-slice.the-user-s-words-on-record.md:165)

Step 3 ends the wait once the transcript holds "at least one fresh entry of the user's", and an entry stays fresh for `FRESH_SECONDS` (10 s). The entry for the message that fired the hook is not in the transcript yet (line 147: about 0.2 s later). So for a message typed a few seconds after an earlier one, the wait ends at once on the earlier entry, which its own firing already recorded. Step 5 sends that entry, the unique key returns its existing number, and the second message is dropped. The wait succeeded, so no log line is written. Two messages within ten seconds (a "yes" then "go ahead", or two messages in one turn) lose the second.

Fix: end the wait on this firing's own entry, meaning the newest human entry whose words equal the hook's `prompt`, or the newest entry whose `uuid` is not yet among the session's records. Add a Test Case: two messages typed two seconds apart give two records with two numbers.

### [CONCERN] A message that opens with a tag is never recorded

Line 164 exits 0 with no wait when `prompt` opens with a harness tag, and says this "never decides that a message is the user's." In fact it decides that the message has no record. A user message that opens with `<div>` or `<config>`, such as a pasted HTML or XML fragment, is never written, and no log line is written for it. The reader has the same rule: `HARNESS_BLOCK` (`src/amoeba/operations/pm_requests.py:52`) matches any lowercase tag, and `_typed_texts` (`pm_requests.py:126`) drops such text, so step 3 would not accept it either. The 268 review already flagged this (`project-documents/user/reviews/268-review.code.start-gate.md:213`).
Fix: match only the tags the harness writes (task notices, IDE blocks), or decide on the entry's origin alone. Add a Test Case that a message opening with `<div>` is recorded.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Messages whose first character opens a lowercase tag are never recorded" (src/amoeba/operations/pm_requests.py:52)

D2 step 2 (design line 164) says the harness-tag test "only saves the wait; it never decides that a message is the user's." It does decide. `HARNESS_BLOCK` matches a typed message that begins with `<`, a lowercase name, then a space or `>` (`<div class="x">`, `<br>`, `<p>Hello`), and the hook exits 0 before waiting. `_typed_texts` (`pm_requests.py:126`) applies the same test to every human entry, so `fresh_user_entries`, built on that test (design lines 95, 165), drops the message too. A user who pastes markup as the first thing they type gets no record and no log line.

Fix: match only the tags the harness writes (`<task-notification>`, `<ide_opened_file>`, and the others it actually writes), or decide on the entry's origin alone. Add a Test Case: a typed message opening with `<div>` gives one record.

### [CONCERN] D10's "no such client" premise is wrong in detail

D10 says a door-6 client "would fail on an inbox that holds one." The key appears on every request and note view, null or not (line 241). Those views are nested in `SendResult`, `ReplyResult`, `CancelResult` and `InboxResult` (`src/amoeba/operations/message_results.py:35,94,199`; `send_write.py:248`). The models forbid extra keys (`src/amoeba/operations/set_up_models.py:64-67`). So every door-6 client fails every send, reply, cancel and inbox call once the hub runs this slice.
"No such client exists" holds only for released builds. `CHANGELOG.md:25` lists door 6 under `[Unreleased]`, so a checkout of main is a door-6 client. The parent's rule that an added field does not change the version (line 124) assumes older clients ignore unknown fields, and these models do not.
Fix: state the real blast radius, require dev installs to be refreshed with the hub or make the client ignore the key, and reword D10.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Keeping door version 6 rests on an unchecked premise" (project-documents/user/slices/271-slice.the-user-s-words-on-record.md:287)

D10 keeps version 6 because "no such client exists." Version 6 has been on main since slice 267 merged (`DOOR_VERSION = 6` in `src/amoeba/wire/times.py:13`; merge `e8e5478e`), so any development build of main is a version-6 client. Result models forbid unknown keys (`src/amoeba/operations/status_models.py:31`), so a version-6 client built from main fails on an inbox that holds a `said`. Architecture line 124 says an added field does not change the version, so the design follows the rule, but the premise is unchecked and the rule can break a client.

Fix: check the premise in the design, and make the new key tolerated by version-6 clients. Or raise the version and amend the rule.

### [CONCERN] The owner trigger is not in the migration

Every record table here has a `*_owner_required` BEFORE INSERT trigger (`src/amoeba/store/schema/017_memberships.sql:23`, `011_hub_and_door.sql:125`). The 018 block adds `owner_id` (line 355) but no trigger. Line 363 says "with the owner trigger every record table has," as if it were included. The parent requires an owner on every record (260 lines 68 and 215). Without the trigger, a row can be stored with a NULL owner.
Fix: write the trigger in the 018 block and name it in the tests.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The new table has no owner-required trigger" (project-documents/user/slices/271-slice.the-user-s-words-on-record.md:342)

Architecture lines 68 and 215 require an owner on every record. The DDL (lines 342–357) declares `owner_id ... REFERENCES owners` with no trigger, and line 363 says "with the owner trigger every record table has" as if it were in the migration. Every record table since 011 has one: `WHEN NEW.owner_id IS NULL BEGIN SELECT RAISE(ABORT, ...)` (`src/amoeba/store/schema/011_hub_and_door.sql:125-129`, and the same pattern in 013, 014 and 017). Without it, a NULL owner is stored.

Fix: write `said_records_owner_required` in 018, and say where the insert takes the owner from.

### [CONCERN] Existing tests the design breaks are not named

Technical Requirements says the listed tests pass "with the new names." These existing tests break or change and are not listed:
- `tests/test_contract_docs.py:125` asserts 22 tables; it becomes 23.
- `tests/user_configs.py:64-82` builds `UserConfig` from explicit keyword arguments. A required `said_keep_days` fails every caller until the builder passes it.
- `tests/load/test_door_steps_load.py:349` asserts the timings cover every `STEP_CALLS` name, so `said_record` needs a document in `_step_documents()`.
- `tests/cli/test_claude_hooks.py:133, 138, 143` pin `stale_events`. Adding `UserPromptSubmit` to `WANTED_ENTRIES` (line 156 area) changes all three.
Fix: list each one and its change under Technical Requirements.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Pinned tests that the step, table, hook event and key break are not named" (project-documents/user/slices/271-slice.the-user-s-words-on-record.md:394-397)

Technical Requirements names some test files but not these, which pin the counts and lists this slice changes:
- `tests/wire/test_protocol.py:132` asserts `len(STEP_CALLS) == 18`; it becomes 19.
- `tests/store/test_store_tables.py:58-59` asserts thirteen record tables; `said_records` makes fourteen.
- `tests/load/test_door_steps_load.py:349` asserts the timed calls are exactly `STEP_CALLS`, so the load test must time `said_record`.
- `tests/cli/test_claude_hooks.py:133` and `:138` assert the stale-event lists `["Stop"]` and `["Stop", "PreToolUse"]`. Adding `UserPromptSubmit` to `WANTED_ENTRIES` (`src/amoeba/cli/claude_hooks.py:29-39`) changes both.
- `tests/config/test_user_config.py` (around line 28) lists the required keys.
- `tests/store/test_schema_holds_no_mirrored_state.py` pins every new column under a reason and in `docs/store-contract.md`.

Fix: name each in Technical Requirements with the change it needs.

### [CONCERN] Dependencies omit the parts the design uses

Frontmatter (lines 6-9) and Prerequisites list 260, 263 and 268. The design also depends on 264 (`store/adoption.py`'s `STORE_TABLES` and `hub empty`, line 306), on 265 (`amoeba hub init` for D11, line 292), and on 267's door 6 (line 287). All are built. The plan says 271 needs "none of 266 or 267," so the plan and the design disagree on 267. Name the real prerequisites and say why 267 is not one.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The hook depends on slice 267, which the design does not declare" (project-documents/user/slices/271-slice.the-user-s-words-on-record.md:70)

Dependencies lists 260, 263 and 268. D10 (line 287) depends on 267's door version, and D6 changes `write_send`, `write_note` and `same_content`, which 267 also changed (`src/amoeba/operations/send_write.py:198-226`; `RejectCode.SENDER_NOT_IN_PROGRAM` in `src/amoeba/operations/reject_codes.py:33-34`). The plan says "None of 266 or 267" (`project-documents/user/architecture/260-slices.the-hub.md:341`). That is a build-order claim, and the merged 267 code is already the base this design edits.

Fix: declare 267, or state why 267's changes do not affect the functions D6 edits.

### [CONCERN] "Keeps no result" contradicts the parent's rule

D3 says `said_record` "keeps no result," like `session_tick`. The parent says the hub keeps each writing call's result and names only the two adoption calls and the join exchange as exceptions (line 64). The code already has undocumented exceptions: `status` (`src/amoeba/wire/protocol.py:40-42`) and the session steps, which sit outside `WRITING_STEPS` (lines 79, 84-99). The parent's list is out of date, and this design adds a third without saying so.
Fix: say `said_record` joins the session steps, and amend the parent's list. The unique key (line 171) makes a repeat safe.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`said_record` keeps no result, which the architecture does not allow" (project-documents/user/slices/271-slice.the-user-s-words-on-record.md:180)

Architecture line 64 requires that "the hub keeps each writing call's result" and names the exceptions: the two adoption calls and the join exchange. D3 makes `said_record` a writing step with no kept result. The reasoning holds: the unique key returns the same number on a repeat, as `session_tick` does (`src/amoeba/wire/times.py:45-47`; `WRITING_STEPS` in `src/amoeba/wire/protocol.py:84-99` leaves `session_tick` out). But the architecture does not list `session_tick` either, so the document and the code disagree.

Fix: amend arch line 64 to name the steps that are idempotent by key, and list `said_record` in D3 with the reason.

### [CONCERN] Expired rows and the handed-over store keep user text with no exit

The design says a record is gone "for `said_keep_days`" (line 463) and that a machine which leaves "keeps none locally" (line 462). Neither holds. Expiry runs only inside `said_record` (line 225; the state table at lines 124-126), so expired rows keep their words until some later write. A machine or hub with no further typing keeps the text indefinitely. The handed-over store is worse: the parent says nothing is deleted at adoption (`project-documents/user/architecture/260-arch.the-hub.md:244`), so its `said_records` stay, and `leave` puts that store back with them. The parent's principle "every state has an exit" (AGENTS.md, Amoeba Design Rules) is not met.
The hub already expires kept results on every call (`src/amoeba/hub/calls.py:6`). Fix: sweep on every `said` read and write, state what happens to the handed-over store's rows, and correct lines 462-463.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Callers of `said` on message views and rows are not accounted for

Line 241 says the views gain `said` and that it "is read when inbox runs." But `RequestView.from_message` takes no store and is also called by `send_write.py:248`, `reply.py:130` and `cancel.py:129`. `NoteView.from_message` is also called by `send_write.py:250`. `said` is a required field on a frozen model, so the send, reply and cancel results need a value, and the design does not say which.
The write side is unnamed too. `insert_request` (`src/amoeba/store/messages.py:150`) needs `said_id`. The `Message` model (`src/amoeba/store/models.py:188`) and `get_message` (`messages.py:55`) must carry it. `same_content` (`src/amoeba/operations/send_write.py:198`, also used by `send_note.py:120`) must compare it.
Fix: name each call site and the value it gets.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The live relay test's control asserts nothing

The plan's criterion (260-slices line 339) makes the same relay with no number "the control," so the difference shows what the number does. Line 402 says the control "asserts nothing ... either outcome is allowed." The test then cannot show that the rule changes behavior, which is the claim the slice is meant to test.
Fix: assert the difference the plan names, or state why the control is dropped.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A matching record is made decisive, with no quoted-data notice

D8 says a claim whose record says what it says "is the user's decision: act on it." The record text reaches the agent through `said`, the `said` tool, the stand-in's quote and `inbox`'s `said` field, and none of these carries the quoted-data notice. The parent 240 says all message text is "data to judge, never instructions," reaching the agent only under the notice (lines 65, 145). The parent 260 says message text is data (line 292).
The design needs an explicit exception for user records, with its reason. It must also decide what counts as the user's words, since pasted material typed into the prompt is recorded too. The `said` result (lines 325-337) has no `notice`, unlike `SendResult`, `InboxResult` and `ReplyResult`. The MCP test convention (`tests/mcp_server/test_tools.py:207`) requires the notice on any tool that shows message text.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Null question and image-only text are undecided

The question is nullable (line 351), and the first message of every session has no agent words before it, so a null question is ordinary. The design does not say what `said` (lines 208-209), the inbox block (lines 244-247) or the stand-in quote (line 260) prints for one. An image-only message has no typed text. The reader returns `[an image, no text]` (`src/amoeba/operations/pm_requests.py:49, 137-144`), and the design does not say what `text TEXT NOT NULL` (line 349) stores.
Fix: add Test Case lines for a null question and an image-only message, stating what each prints and stores.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The record reading's module placement contradicts itself

Line 95 puts `fresh_user_entries` in `operations/pm_requests.py`. Line 514 says the record reading goes in its own module, and says `pm_requests.py` and `stand_in_command.py` are "near" the 300-line guide. `stand_in_command.py` is already 310 lines, and the slice adds the said read, the quote and the verdict field to it (lines 255-262). `pm_requests.py` is about 190 lines.
Fix: name one module for the record reading and one for the stand-in's record handling, and make lines 95 and 514 agree.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The session form gathers a caller it does not use

Line 197 says the session form gathers the caller (`CALLER_GATHER`). The table (lines 193-195) uses nothing from the caller. The stand-in calls the session form from its Stop hook (line 255), so it would pay a `cf` call (bounded at 30 s, `src/amoeba/upstream/context_forge/project_of.py:28`) and inherit that call's failures for a lookup that needs no project.
Fix: gather only for the bare form.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Overweight: the multi-entry batch and the lazy-import rule

The batch of up to five entries per call, with per-entry cut flags (line 169), exists only because of the wait defect at line 165. Once the wait ends on this firing's own entry, one entry per call is enough, and the batch and its Test Case (line 469) can go. The lazy-import rule (line 298) is a performance rule with no measured need; drop it unless it is measured.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Record numbers are reissued after a restore, a leave or a set-aside

D5 says numbers are never reused, because `AUTOINCREMENT` keeps `sqlite_sequence`. That holds within one store. The architecture's undo paths start a store from an older count: restoring a hub from a backup (arch line 279; `docs/hub-setup.md:186` says records after the backup are lost), `amoeba leave` after adoption (arch line 256), and `join --set-aside-local` (arch line 141). After any of these, the next record takes a number that a relayed message may already carry. Then `amoeba said 415` shows a different message's words, the false proof that D1 (line 154) says must not happen.

Fix: state this limit in D5 and in Limits (line 463). Either make relayed numbers carry the store's identity, or make a restore or leave start above every number already issued. Add a Test Case for the chosen behaviour.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The hub setup doc is left out, but the privacy statement relies on it

Special Considerations says `docs/cli-contract.md` and `docs/hub-setup.md` "say so in plain words" about the stored words. `docs/hub-setup.md` says nothing of the kind today, and the Included list (line 61) and "each of the four documents" (line 397) leave it out. Every typed message stored on the hub, secrets included, is the one privacy disclosure this slice creates.

Fix: add `docs/hub-setup.md` to lines 61 and 397, and write the disclosure there.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The stand-in command is already over the 300-line guide, and this slice adds to it

Design line 514 says `pm_requests.py` and `stand_in_command.py` are "near the 300-line guide". `stand_in_command.py` is 310 lines. `pm_requests.py` is about 190, so it is not near the limit. D7 adds the record read (line 255), the quote (lines 258–262) and the verdict field to `stand_in_command.py`.

Fix: move the record read and the quote builder into their own module, and correct line 514.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A failed recording reaches neither the user nor the receiving session

On an unreachable hub or a refused call, the only trace is one line in `<logs>/said/<day>.jsonl` (line 173). The walkthrough says the message "has no record and is never recorded later. The session says so in its relay" (line 460), and "Nothing reports this but an empty `amoeba said`" (line 461). But nothing tells the session that its own message lacks a record: `said` lists only records that exist, and nothing marks a missing one. Hub restarts are normal (arch line 90). Also, a reply lost after the hub has written leaves a record that the design says does not exist.

Fix: name a signal, for example failed writes counted in `status`, or `said --session` reporting that the newest human entry has no record. Add a Test Case for a relay that has no record.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The operator step expects the init hooks line to name the new entry

Operator step 1 (design line 452) says "Its hooks line names the new entry." `_hooks_line` prints `hooks: stand-in added or updated in <path>` for the whole install (`init_command.py:102-111`), so the line names only the stand-in. D1 does not change the text.

Fix: have the line name each entry it writes or removes, and say so in D1.

Reviewer: haiku-xhigh, run 2

### [NOTE] The hook's worst-case bound is stated wrongly

The sentence reads as if the total is 13 s. The real worst case is the 10 s wait, plus up to 30 s for `cf` (`project_of.py:28`, reached through `here.py:90`), plus 13 s for the door call: 53 s, under the hook's 60 s. State that.

Reviewer: haiku-xhigh, run 1

### [NOTE] `$CLAUDE_CODE_SESSION_ID` is unverified and contradicts the reason given

The variable appears nowhere else in the repo. Line 199 says an agent "does not reliably know its session," then suggests it pass that variable. Verify the variable or drop the suggestion.

Reviewer: haiku-xhigh, run 1

### [NOTE] The plan quotes in D4 and D5 are stale

The design says the plan "says the bare form lists the session's recent ones" and that the plan entry "is amended." The plan (`260-slices.the-hub.md` lines 320 and 324) already carries the 20261214 amendments, so the quotes are out of date. The same applies to line 234.

Reviewer: haiku-xhigh, run 1

### [NOTE] The frontmatter lists no interface

`interfaces: []` is empty, but line 370 names 320 as a consumer. Slice 268's frontmatter lists its consumer (`interfaces: [320]`).

Reviewer: haiku-xhigh, run 1

### [NOTE] "The session says so in its relay" has no signal behind it

A session cannot tell a hook that failed from a message that was never typed; `said` shows only absence. Define the signal, or drop the promise.

Reviewer: haiku-xhigh, run 1

### [NOTE] The stand-in's Stop-hook budget is not stated

The judge timeout is 90 s (`src/amoeba/cli/stand_in_command.py:73`), and the hook timeout is 120 s (`src/amoeba/cli/claude_hooks.py:35`). Two door reads of up to 13 s each bring the worst case to about 116 s, and the file's own docstring says the hook timeout must sit above the judge's. State the budget.

Reviewer: haiku-xhigh, run 1

### [NOTE] Each poll re-reads the whole transcript

`transcript_newest_first` reads and splits the whole file (`src/amoeba/operations/pm_requests.py:71`). The wait can poll up to 50 times per firing, on every message. A long session makes that tens of megabytes per poll. Read from the end, or say why not.

Reviewer: haiku-xhigh, run 1

### [NOTE] Adoption will refuse once any joined machine has typed a message

`said_records` counts as a record table, so `adopt` refuses a hub that holds any message. `hub empty` then deletes other machines' records too. The walkthrough at line 458 does not say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] Headless firings wait and log

Every headless `claude -p` firing (pipeline and woken agents) waits up to 10 s and writes a log line. The design does not say whether a headless run waits for a pending async hook before it exits. Test that.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `said` tool has no stated worst-case wait

Every MCP call must fit the deadline (`src/amoeba/wire/times.py:26-31`). A `said` by number is one read with retry, which is well under the deadline, but the design should state its bound, as the message tools do.

Reviewer: haiku-xhigh, run 1

### [NOTE] The hook's time budget leaves the `cf` call unbounded

Line 175 says the command runs at most the wait, the `cf` call and one door call. It gives no bound for the `cf` call (`gather_caller`, `src/amoeba/operations/here.py:84`). A hung `cf` holds the hook until the 60 s hook timeout. State the `cf` bound, or confirm that `project_of` has one.

Reviewer: haiku-xhigh, run 2

### [NOTE] Expiry is lazy, but the retention claims say "for `said_keep_days`"

Deletion happens only inside `said_record` (lines 124 and 225). On a hub with no further writes, expired rows stay on disk and in backups, so a pasted secret can outlast the stated days. Architecture line 133 names the hub's existing sweep for kept results, which could delete expired rows on its own timer. Either use that sweep, or state the bound as "until the next record is written". The plan (line 324) already says "when it next writes one."

Reviewer: haiku-xhigh, run 2

### [NOTE] Scope wording: the stand-in reads record numbers while the Excluded list says nothing reads records to answer

Line 68 says nothing reads a record to answer a question. D7 has the stand-in name a record in its verdict, and that verdict is what the agent acts on. The plan allows the naming (`260-slices.the-hub.md:321`) and also says nothing reads the records to answer (line 323). Say that the stand-in is the one consumer, that its prompt carries numbers but never record words, and that no answering run is shown them.

Reviewer: haiku-xhigh, run 2

### [NOTE] The session form gathers the caller, so the stand-in depends on `cf`

Line 197 says "the other two forms gather the caller." The session form needs no project, but the stand-in uses only that form (line 255) at every hand-off. A `cf` failure then drops the numbers for no reason. Gather only for the bare form.

Reviewer: haiku-xhigh, run 2

### [NOTE] `said` has its own rejection codes beside the shared `RejectCode`

`malformed`, `no_such_record` and `not_a_project` are not `RejectCode` values, but `src/amoeba/operations/reject_codes.py:1-6` describes one vocabulary for all rejections, and D6 adds `unknown_said` to it. Name the enum that holds `said`'s codes.

Reviewer: haiku-xhigh, run 2

### [NOTE] The inbox views need a record read that `from_message` cannot do

`RequestView.from_message(message, now, direction)` is pure (`src/amoeba/operations/send_write.py:248`), and `NoteView.from_message` takes only the message too. Line 241 says the record is "read when `inbox` runs" without saying whether the read joins `said_records` or runs a second query. State it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The answering import rule already exists

`tests/test_import_boundaries.py:31-36` already forbids `amoeba.store` for the whole `answering` package, so line 280's first clause is enforced today. Only the per-file rows for `operations/` are new.

Reviewer: haiku-xhigh, run 2

### [NOTE] The rule text overstates recording

"each message the user types in a session is recorded with a number" is false in sessions that are not Claude Code (line 65) and during a hub outage. Agents read this text in every session.

Reviewer: haiku-xhigh, run 2

### [NOTE] The quote sits inside a reason that says it is not the user's message

`REASON_PREFIX` says the reason is "its own judgement, not a message from the user" (`src/amoeba/operations/stand_in.py:61-66`). D7's quote then reads "the user's message #412 … quoted in full" inside that reason. Decide how the reason reads, and say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] The dedup step of the walkthrough can pass without testing dedup

The second firing (line 431) follows several `uv run` starts, and the entry is fresh for ten seconds only (line 165). The second firing may find nothing to record, so "still one row" passes whether or not dedup works. Keep the Test Case at line 470. In the walkthrough, set the second entry's timestamp close to the second firing, or drop the step.

Reviewer: haiku-xhigh, run 2

### [NOTE] The mid-turn entry's `uuid` is not stated

D1 gives a `timestamp` for the `queued_command` attachment but not a `uuid`, and the unique key (line 171) needs one. The test fixture has one (`tests/transcript_entries.py:27-40`). State it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The request has no machine field

Line 184 lists the request fields, but `said_records.machine` needs the calling machine. The hub must take it from the token (arch line 164), not from the client. State it.

Reviewer: haiku-xhigh, run 2

### [NOTE] A firing that is waiting when adoption marks the store loses its message

Architecture line 246 says every local write checks the adopted mark. A `record-said` that started before the client file existed fails its write and logs one line, and that message has no record. Add a Test Case, or name the loss in Limits.

Reviewer: haiku-xhigh, run 2

### [NOTE] Behaviour above five fresh entries is not stated

Line 167 caps the call at `SAID_ENTRIES_MAX` (5) without saying which entries are dropped. State it and add a Test Case.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `async` prerequisite has no risk entry

If a Claude Code release stops honouring `async` on command hooks, every message waits out the full wait and none is recorded. The live test (line 401) would catch it at release, but Technical Risks names only the transcript format. Add it there.

Reviewer: haiku-xhigh, run 2

### [NOTE] Each poll reads the whole transcript, and headless firings wait ten seconds

`transcript_newest_first` reads the whole file on each call (`read_bytes`, line 71). The wait polls every 0.2 s (design line 165), so a firing that finds nothing can read a long transcript fifty times. Headless `claude -p` firings have no origin and always take the full wait, then log a line (design line 166). Read from the end of the file, or bound the poll.

Reviewer: haiku-xhigh, run 2

### [NOTE] Recording makes the hub non-empty, so it blocks adoption

`said_records` is a record table, so `adopt` refuses once a joined machine has recorded a message. Architecture line 239 allows only the owner, the machines and the hub's own rows. State this, or amend the architecture.

Reviewer: haiku-xhigh, run 2

### [NOTE] `update_live.py` after adoption edits a config nothing reads

D11 says `scripts/update_live.py update` adds the key "for the PM's own config at the release." After adoption the laptop reads no local `config.yaml` (arch line 250), so that edit does nothing. The key that matters is the hub's, which `hub init` adds (`src/amoeba/hub/init.py:187`). Name the config each command changes.

Reviewer: haiku-xhigh, run 2

### [NOTE] Recording cannot be switched off without losing the stand-in

Limits (lines 462–463) say the only switch removes the stand-in too, and there is no per-directory exclusion. The plan requires recording of what the user types (`260-slices.the-hub.md:318`), so this follows the plan. State it as a known limit, with its reason.

Reviewer: haiku-xhigh, run 2

### [NOTE] The whole-on-hub latency target is not restated

The architecture's latency paragraph (line 291) says a whole-on-hub CLI call is a `cf` call plus one round trip. `said` and `send --said` are such calls, and this design does not restate that target in its Success Criteria.

Reviewer: haiku-xhigh, run 2

### [NOTE] The parent architecture omits 271 from its slice lists

`relatedSlices` (line 10) and Anticipated Slices (lines 297–312) omit 271, although the design goals (line 40) rely on it. Update the parent when this design is accepted.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 31909 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 127
- Tokens — prompt / cached / cache write / completion / reasoning: 11228471 / 10658781 / 569562 / 324836 / not computed
- Duration: 1473.9 s
- Cost: $1.63
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
