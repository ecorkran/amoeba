---
docType: review
layer: project
reviewType: tasks
slice: the-user-s-words-on-record
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 0f60ddc92c8e13d977cdbf71cbb2a53d33b74679
reviewedBlob: b724b722df1fa91dc339472e35143ab4d6a5be5f
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 105
injected:
  - key: input
    path: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md"
    chars: 40621
    sha256: 2e4575424dc434e5b7f5fc22902baac5c6e820315c1d7874c70bb0425f4e2391
    whole: true
  - key: against
    path: "project-documents/user/slices/271-slice.the-user-s-words-on-record.md"
    chars: 46345
    sha256: 2568d5f915b42ed050e491c50b17a4ef9abac4a4937b023b174be13e60af6895
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - ".github/workflows/ci.yml"
  - "src/amoeba/hub/adoption_load.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "src/amoeba/operations/steps/models.py"
  - "src/amoeba/operations/steps/dispatch.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/wiring_results.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/cli/wake_command.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/operations/processes.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/operations/pm_requests.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "tests/test_contract_docs.py"
  - "tests/cli/test_stand_in_standing.py"
  - "src/amoeba/operations/send_write.py"
  - "src/amoeba/operations/send_note.py"
  - "tests/store/schema_16.py"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/set_aside.py"
  - "tests/mcp_server/test_tools.py"
  - "tests/mcp_server/test_instructions.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/operations/steps/models_session.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/operations/steps/context.py"
  - "src/amoeba/operations/inbox.py"
  - "project-documents/user/architecture/260-arch.the-hub.md"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files tests/store/schema_*.py in ."
  - "list_files tests/hub/test_schema_*.py in ."
  - "list_files src/amoeba/operations/{decisions,pause_context,stand_in,stand_in_said,pm_dialogs,said}*.py in ."
  - "list_files src/amoeba/operations/{standing,list_}*.py in ."
  - "list_files {CLAUDE.md,AGENTS.md,CHANGELOG.md,README.md,docs/*.md,scripts/update_live.py,config/starter_config.yaml,.github/workflows/*.yml} in ."
  - "grep \\[tool\\.pytest|testpaths|addopts|markers|load|live in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep TABLES|23|22|record|owner_id in /Users/manta/source/repos/manta/amoeba/tests/store/test_store_tables.py"
  - "grep EXPECTED_SCHEMA_VERSION|STORE_TABLES|TableKind|message_rejections|RENAME_LOCAL_MACHINE|LOCAL_MACHINE_NAME in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class Step\\b|STEP_MODELS|STEP_FUNCTIONS|def steps_for|writes:|keeps_result|needs_config|WRITING_CALLS|SERVED_OPERATIONS|CALLER_GATHER|def gather_list|def run_|\\bSERVED\\b\\s*[:=]|class LastReply|TICK_TIMES\\s*[:=]|TICK_BOUND_SECONDS\\s*[:=]|class ServedResult|class OperationResult|def is_rejected|def _d\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _serve|delete_expired|clear_expired_invites|def clock|scope in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep DOOR_VERSION\\s*[:=]|TICK_TIMES|TICK_BOUND_SECONDS|CF_GET_TIMEOUT|class .*Times|JUDGE|judge.*timeout|timeout in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep warn_stale_hooks|STALE|stale|UserPromptSubmit|PostToolUse|CLI_ONLY_COMMANDS|hooks: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def start_child|def resolve_amoeba_script|CHILD_ENV_VAR\\s*[:=]|def stop_processes_naming|def contained_popen|def stderr_text|def prune|def _prune|OPERATIONAL_ERRORS\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |^[A-Z_]+: Final|standing|said in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "list_files **/stand_in_instructions.md in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def recent_pm_requests|def transcript_newest_first|def last_agent_words|def agent_words_before_last_request|def _pm_words|HARNESS_BLOCK|SCAN_MARGIN|IMAGE_ONLY|^def |^[A-Z_]+: Final|^import|^from in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pm_requests.py"
  - "list_files tests/**/{transcript_entries,test_pm_requests,test_said*,test_migration_018,test_day_log,test_record_said_command,test_send_said,test_stand_in*,test_message_models,test_note_models,test_access,test_call,test_adopt,test_hub_empty,test_hub_init,test_update_live,test_init_command,test_claude_hooks,test\u2026 in ."
  - "list_files tests/{live,load,cli/render,scripts}/**/* in ."
  - "grep ^def |timestamp|promptId|queued_command in /Users/manta/source/repos/manta/amoeba/tests/transcript_entries.py"
  - "grep request_open_ttl_hours|MAX_|3650|le=|Field\\(|ge= in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep def add_missing_keys|add_missing|fill_missing|def update|def main|starter in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep add_missing_keys|add_missing in /Users/manta/source/repos/manta/amoeba"
  - "grep owner_id|record table|Migrations|migration|highest|thirteen|fourteen|22|23|message_rejections in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep 22|23|TABLES|tables|operation|OperationName|RejectCode|UserConfig|keys in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep CLI_ONLY_COMMANDS|cli_only|listed=|hooks: |added or updated|stand-in added|PreToolUse|Stop\\\"|\\\"Stop\\\"|UserPromptSubmit|WANTED_ENTRIES|write_log|LOG_KEEP_DAYS|LOG_DIR_NAME|stand_in_command\\.|JUDGE_TIMEOUT in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep invoke|gather_standing|ask_model|monkeypatch\\.setattr|def _hook_input|build_prompt in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def |^class |^[A-Z_]+: Final|insert_request|NewNote|message_from_row|MESSAGE_COLUMN_COUNT|RejectCode\\.|trim|DELETE_OLD|make_room|drop in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class RequestView|class NoteView|def from_message|class Message\\b|class NewNote|def insert_request|def insert_note|@dataclass|class SendRequest|class ReplyRequest|class CancelRequest|class .*Result\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Amoeba Design Rules|Agent Communication|AGENTS|@|door version|schema 17|Unreleased|upgrad in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_LIVE_CHANNEL_MODEL|process_environment|setting-sources|sq runs|\\bsq\\b|def process_environment in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def test_fifty|def test_door|sixteen|def _step_documents|said|def test_ in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep def acting|def machine_name|def owner_id|class ActingMachine|def act_as in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep len\\(|== 18|18|STEP_FUNCTIONS|STEP_MODELS|WRITING_STEPS|STEP_CALLS|SERVED_OPERATIONS|CALLER_GATHER|OperationName in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "grep STEP_FUNCTIONS|STEP_MODELS|STEP_CALLS|WRITING_STEPS|SERVED|WRITING_CALLS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION|door_version=|HEADER_DOOR_VERSION.*(5|6)|\"6\"|\\b(5|6)\\b.*door|one version|older client|behind in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION\\s*=\\s*\\d|door_version.*==\\s*\\d|== 6|DOOR_VERSION - 1|DOOR_VERSION \\+ 1|DOOR_VERSION - \\d in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DIRECTORY_TOOLS|READ_TOOLS|def test_|len\\(|== \\{|INSTRUCTIONS|_subcommands in /Users/manta/source/repos/manta/amoeba/tests/mcp_server"
  - "grep ^DIRECTORY_TOOLS|^READ_TOOLS|^WRITE|^READ_ADVICE|^WRITE_ADVICE|def _tool|OperationName\\.\\w+,|name=OperationName in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tools.py"
  - "grep stale|warn_stale|hooks|warning in /Users/manta/source/repos/manta/amoeba/tests/cli"
  - "grep class HereCaller|class HereNotAProject|HereNotAProject\\b.*=|class StepContext|now: datetime|config: UserConfig|def gather_caller\\b|^def gather_caller|class HereKind|HereCaller \\| HereNotAProject|here:  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep HereCaller|HereNotAProject|HereEntry\\b|class StepContext|class HereKind|NOTHING_GATHERED\\b\\s*[:=]|class Gather\\b|class ClientValues in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep standing|reply|JSON|\"verdict\"|verdict in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_instructions.md"
  - "grep hub_version|def check_hub_version|def .*version|hello in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep TABLES\\b|message_rejections|len\\(.*\\) == \\d+|== \\d+ tables|wakes in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep def resolve_amoeba_script|def process_environment|AMOEBA_LIVE_CHANNEL_MODEL|AMOEBA_LIVE_ in /Users/manta/source/repos/manta/amoeba"
  - "list_files {src/amoeba/cli/registration_messages.py,src/amoeba/mcp/message_tools.py,src/amoeba/cli/render/messages.py,src/amoeba/cli/render/dispatch.py,src/amoeba/cli/parser.py,src/amoeba/operations/steps/context.py,src/amoeba/operations/served_runners.py,src/amoeba/operations/inbox.py,src/amoeba/operations/re\u2026 in ."
  - "grep def resolve_amoeba_script|def [a-z_]+\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/amoeba_script.py"
  - "grep from_message\\(|sent_result\\(|RequestView\\(|NoteView\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep fill_missing_keys|starter|write_starter|hub_starter|def run_hub_init|UserConfig|hub\\.yaml in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_init_command.py"
  - "grep def fill_missing_keys|def starter_values|def write_starter|def starter_text in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/starter.py"
  - "grep fill_missing_keys|starter_written|def plan_hub|config_text|starter_values in /Users/manta/source/repos/manta/amoeba/src"
  - "grep is_rejected\\(|StepDocumentError|UnknownStepError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 271|said|SAID|quoted data|exception in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture"
  - "grep two.machine|TwoMachine|two_machines|def two_|def stop|def start|def restart|class InProcessHub in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep AMOEBA_HOME|autouse in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep stand-in|not listed|hooks|Hooks|init in /Users/manta/source/repos/manta/amoeba"
  - "grep SAID_LIST_LIMIT|list_limit|LIMIT in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/271-slice.the-user-s-words-on-record.md"
  - "grep repeated call is safe|keeps no result|said_record|carries no day|expired.*no day|project, not by session|by project|none of 266 or 267|needs none of|amended 20261214 in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture"
  - "grep Quoted|quoted|the user's own|user's own words|SAID_NOTICE|data to judge|exception in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/240-arch.agent-messaging.md"
  - "grep repeated|safe to run twice|keep no result|keeps none|session_tick in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-arch.the-hub.md"
sectionsInDocument: 15
sectionsCovered: 15
effort: xhigh
turns: 106
promptTokens: 12258592
cachedTokens: 11886699
cacheWriteTokens: 371793
completionTokens: 192016
durationSeconds: 781.3
costUsd: 1.326222
costBasis: provider
runId: run-20261214-p5-5e51790d
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Task 4.1 adds the step to the step tables before the tests that pin them are updated"
    location: "tests/wire/test_protocol.py:132"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Tasks 8.4–8.6 leave the suite red, against the per-task check rule"
    location: "tests/mcp_server/test_tools.py:84"
  - id: F003
    severity: concern
    category: design-conflict
    summary: "The stand-in's dialog section can only name the newest 20 records of a session"
    location: "project-documents/user/tasks/271-tasks.the-user-s-words-on-record.md:340"
  - id: F004
    severity: concern
    category: privacy
    summary: "The judgement log can hold the user's words through the model's own text"
    location: "src/amoeba/cli/stand_in_command.py:276"
  - id: F005
    severity: concern
    category: design-conflict
    summary: "An MCP `said` call with only a number would be refused for a missing directory"
    location: "tests/mcp_server/test_tools.py:41"
  - id: F006
    severity: concern
    category: coverage
    summary: "Load tests are gated only implicitly"
    location: ".github/workflows/ci.yml:40"
  - id: F007
    severity: note
    category: proportionality
    summary: "`stand_in_command.py` has little room under the 300-line limit"
    location: "src/amoeba/cli/stand_in_command.py:310"
  - id: F008
    severity: note
    category: existing-code
    summary: "`machine_name` takes a machine id, not the transaction's acting machine"
    location: "src/amoeba/store/machines.py:239"
  - id: F009
    severity: note
    category: existing-code
    summary: "The session-id pattern is new, and the existing one would reject Claude Code's ids"
    location: "src/amoeba/wire/protocol.py:349"
  - id: F010
    severity: note
    category: coverage
    summary: "`test_acting_machine.py` needs a `said_records` case, not only a count change"
    location: "tests/store/test_acting_machine.py:45"
---

# Review: tasks — slice 271

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 4.1 adds the step to the step tables before the tests that pin them are updated

Task 4.1 adds `said_record` to `STEP_MODELS` and `STEP_CALLS` (task line 137), and 4.2 registers its function (line 140). Three existing tests then fail until later tasks land:
- `tests/wire/test_protocol.py:131-132` asserts `set(STEP_CALLS) == set(STEP_MODELS)` and `len(STEP_CALLS) == 18`. The count is placed in 4.4 (line 147).
- `tests/operations/test_step_machinery.py:58` asserts `set(STEP_FUNCTIONS) == set(STEP_MODELS)`. It stays red until 4.2.
- `tests/load/test_door_steps_load.py:349` asserts the timings equal `STEP_CALLS`. The document is added in 4.5 (line 150).

Line 61 says mechanical updates are made in the task that makes the change, and line 60 says checks apply to every task. So 4.1 and 4.2 each leave their touched tests red. Move the count and the load document into 4.1, and register the function in 4.1 or merge 4.1 with 4.2.

### [CONCERN] Tasks 8.4–8.6 leave the suite red, against the per-task check rule

Task 8.4 adds `OperationName.SAID` (line 262). Until 8.5 and 8.6 land, these fail: `test_tools.py:84` (tool names must equal the OperationName values), `tests/hub/test_nothing_unserved.py:24` (every OperationName must be served), `tests/test_contract_docs.py:201` (`amoeba said` in the CLI contract), `:379` (`said` in the MCP doc) and `tests/mcp_server/test_instructions.py:12-14` (every tool named in INSTRUCTIONS). Line 259 acknowledges the group, but line 60 still says checks apply to every task. State that checks for 8.4–8.7 run at the group's end, or land the name with its CLI, tool and doc entries in one task.

### [CONCERN] The stand-in's dialog section can only name the newest 20 records of a session

Task 10.3 (line 340) reads the session's records with `said --session`, and 10.2 (line 335) lists dialog records from that read. Design D4 caps that read at `SAID_LIST_LIMIT` (20) newest records of the session, typed messages included (design line 209). A dialog answer older than the newest 20 records is therefore absent from the prompt and cannot be named. D7 (design line 293) says the prompt lists the session's dialog records, so long sessions with many typed messages lose their answers. Give the stand-in read its own bound, or state in D7 and 10.2 that only the newest 20 are considered, and test that case.

### [CONCERN] The judgement log can hold the user's words through the model's own text

`judge()` writes `judgement.text`, the model's free text, to the judgement log (lines 276–285). Task 10.2 now puts dialog words into the prompt, and the reply format asks the model to "name what settles it" (`src/amoeba/operations/stand_in_instructions.md:45`). The model will likely repeat the words in `text`. Task 10.4's test (line 352) uses a fixed verdict, so it cannot show the log is free of them. Line 64 says nothing this slice adds puts the user's text in a log. Keep record words out of the logged text, or have the test's fake verdict repeat the marker word so the test can fail.

### [CONCERN] An MCP `said` call with only a number would be refused for a missing directory

Task 8.6 says the `said` tool "takes `directory`" (line 270), which puts it in `DIRECTORY_TOOLS`. The existing tests then require `directory` in the schema's required list (`test_tools.py:133-142`) and require `prepare_arguments` to refuse a call without one (`:168-173`). Design D4 (line 212) says only the bare form gathers the caller, and `number` and `session` need none. D8 tells agents to read a number with `said`, so that common call would be refused unless the agent sends a directory it does not need. State in 8.6 that `directory` is needed only for the bare form, and name the exception to those tests.

### [CONCERN] Load tests are gated only implicitly

Task 4.5 adds load-test work (lines 149–151), but no task wires CI to gate on it. The gate already exists: `ci.yml:40` runs `uv run pytest`, `pyproject.toml:67` collects `tests`, and `:72` ignores only `tests/live`, so `tests/load` runs in CI. The rules say CI gating is not left implicit. Name that CI step in 4.5 or 13.2 as the gate.

### [NOTE] `stand_in_command.py` has little room under the 300-line limit

The file is 310 lines. Moving `write_log`, its keep time and its directory constant (lines 75–77 and 233–245), plus two imports, removes about 18 lines (task 6.1, line 189). Task 10.3 (line 353) then adds the read, the prompt arguments, the quote and the `said` log key in `judge()`, which by my count is about 8–10 lines. That leaves the file near 300. Name the lines that move in 10.3 (the quote logic into `cli/stand_in_said.py`, for example) and check with `wc -l`.

### [NOTE] `machine_name` takes a machine id, not the transaction's acting machine

Task 2.3 (line 100) says the owner and name come from `machine_name(...)` of `transaction.acting("said_records")`. `machine_name(transaction, machine_id)` takes an id (`machines.py:239`). `acting_machine_name(transaction)` (`machines.py:61`) returns the acting machine's name in one call. Name the call the task means.

### [NOTE] The session-id pattern is new, and the existing one would reject Claude Code's ids

Task 4.1 (line 135) defines a new pattern for `said`'s session id (letters, digits and `-`, 1–64 characters). The existing `SESSION_ID_PATTERN` (`protocol.py:349-356`) accepts only 32 lowercase hex characters, which Claude Code's dashed ids (design line 218) fail. The new pattern is right. Say that `is_session_id` must not be reused, or a later implementer may reuse it and refuse every Claude Code session.

### [NOTE] `test_acting_machine.py` needs a `said_records` case, not only a count change

Task 2.1 (line 91) names `test_acting_machine.py` among the counts and pins. The file keeps `RECORD_TABLES` (lines 45–49) and asserts that each record table has an acting-machine insert (line 198, parametrized at 201). A new record table therefore needs a `said_records` insert case. That is a mechanical change under line 61, so it is recorded here only.

### Run Digest

- Response length: 28504 chars
- Response is newline-free: no
- Tool calls made: 105
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 106
- Tokens — prompt / cached / cache write / completion / reasoning: 12258592 / 11886699 / 371793 / 192016 / not computed
- Duration: 781.3 s
- Cost: $1.33 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 10
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 10
- Finding-shaped matches — surviving validation: 10

## Resolution

- **Concern, 4.1 adds the step before its pins are updated:** fixed. 4.1 only defines the step. 4.2 lists it in `STEP_MODELS`, `STEP_FUNCTIONS` and `STEP_CALLS` together with its function, the count in `tests/wire/test_protocol.py` and the `said_record` load document; those two are removed from 4.4 and 4.5.
- **Concern, 8.4 to 8.6 leave the suite red:** fixed. The check rule now says that 8.4 to 8.6 are checked together at 8.7.
- **Concern, the dialog section can only name the newest 20 records:** decided. The bound stays. D7 and 10.2 say that only the newest 20 are read, and 10.4 tests a dialog answer older than those.
- **Concern, the judgement log can hold the user's words through the model's text:** decided; the claim was too wide, the log does not change. The rule now covers what the code writes (the number, never the quote) and says that the model's own `text` is logged as today and may repeat what it was shown. Removing `text` is rejected: the log is local, already holds the user's last message, and is what the stand-in's wrong rulings are diagnosed from. D7 says the same.
- **Concern, an MCP `said` call with only a number is refused for a missing directory:** decided. `directory` stays required on every call, as for `list` and `rm`, whose named forms do not use it either. The tool's schema asks for it, so the existing tests hold and no exception is needed. D4 and 8.6 say so, and the tool's description says which form uses it.
- **Concern, load tests are gated only implicitly:** fixed. 13.2 names CI's `Tests` step as the gate for 4.5.
- **Note, `stand_in_command.py` has little room:** no change. 10.3 already puts the read and the quote in `cli/stand_in_said.py`, and 10.4 checks the length with `wc -l`.
- **Note, `machine_name` takes a machine id:** fixed. 2.3 names `acting_machine_name(transaction)`.
- **Note, the session-id pattern is new:** no change. 4.1 already defines its own pattern with its characters and length.
- **Note, `test_acting_machine.py` needs a `said_records` case:** no change. 2.1 names the file, and the rule on mechanical updates covers the insert, as the finding says.
