---
docType: review
layer: project
reviewType: slice
slice: session-report
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/381-slice.session-report.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: 20d94843412062fd00c0b6d95a8e4bb2436d86a8
reviewedBlob: d8da006f450bd1f898cd2e701e018fe5bd9484db
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 84
injected:
  - key: input
    path: "project-documents/user/slices/381-slice.session-report.md"
    chars: 34614
    sha256: 13f1b7288c14d6fd546e980595e92a137f73bb60f87cfbbce066226961abd14c
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 31797
    sha256: 9362d1d826f2c2b096258971a890204dccbada74614efdbc8e601f4220ae3d46
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/cli/day_log.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/steps/models.py"
  - "src/amoeba/operations/steps/models_session.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/mcp/presence.py"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/mcp/tick.py"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/store/sessions.py"
  - "src/amoeba/store/models.py"
  - "src/amoeba/mcp/tools.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/cli/wake_command.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/operations/steps/dispatch.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/operations/message_sweep.py"
  - "src/amoeba/amoeba_script.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/config/starter.py"
  - "tests/wire/test_times.py"
  - "tests/user_configs.py"
  - "tests/readable_home.py"
  - "tests/config/test_user_config.py"
searches:
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*=|TICK_TIMES|MAX_TICK_SECONDS|MAX_GAP_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep STORE_TABLES|COPY_RUNTIME_TABLES|HUB_EMPTIED|sweep_due|SESSION_CALLS|STEP_CALLS|STEP_MODELS|STEP_FUNCTIONS in /Users/manta/source/repos/manta/amoeba"
  - "grep WANTED_ENTRIES|RETIRED_EVENTS|def _entry|def stale_events|def wanted_commands|def _changed|report-turn|record-said|start-gate|PreToolUse|StopFailure|Notification|PostToolUse|UserPromptSubmit in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files **/*.py in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def hands_off|def reason_for|class Verdict|SETTLED|CHILD_ENV_VAR|def build_prompt|class Judgement in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep def start_child|Spawner\\s*=|environ|start_new_session|Popen in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/processes.py"
  - "grep class Session\\b|class Session\\(|def upsert_session|ON CONFLICT|def get_session|def prune_stale_sessions|def delete_session|SessionState|ReportSource|LIVE_SESSION in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep is_session_call|write_behind_row|HEADER_SESSION_ID|session_step_source|def steps_for|def invoke in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep standing_tools|message_tools|session_tools|TOOLS\\b|OperationName\\.|class ToolName|def input_schema in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep sessions|SESSIONS in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep list sessions|\"sessions\"|SESSIONS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep session_stale_seconds|session_heartbeat_seconds|prune_after_days|session_silent|notify_poll_seconds|resume_wait_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep starter|write|config.yaml|CONFIG in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/init_command.py"
  - "grep config|starter in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init_files.py"
  - "grep fill_missing_keys|starter_values|write_starter in /Users/manta/source/repos/manta/amoeba/src"
  - "grep register_record_said|register_stand_in|record_said|RECORD_SAID|record-said|SAID_WARN_HOURS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep == 7|== 19|== 18|DOOR_VERSION|len\\(|one entry|WANTED_ENTRIES|RETIRED_EVENTS|HUB_EMPTIED|fourteen|== 14|== 15|table_count|TABLE in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep PreToolUse|UserPromptSubmit|PostToolUse|WANTED_ENTRIES|wanted_commands|stale_events|record-said in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files **/{test_json_unchanged_269.py,test_contract_docs.py,test_stdio_smoke.py,test_mcp_walkthrough_live.py,test_claude_hooks.py,test_stand_in_command.py,test_status_sessions.py,test_store_tables.py,test_times.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep def _hooks_line|stand-in and record-said|wanted_commands|added or updated|removed from in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/init_command.py"
  - "grep judge\\(|run_stand_in\\(|hands_off|def test_ in /Users/manta/source/repos/manta/amoeba/tests/cli/test_stand_in_command.py"
  - "grep def claude_settings_path|AMOEBA_HOME|def logs_dir|def state_dir|XDG_STATE_HOME|XDG_CONFIG_HOME in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep amoeba-mcp|amoeba-start-gate|\\[project.scripts\\]|^amoeba\\s*= in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep ^#+ .*(Go back|back a version|restore) in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep \"view\"|'view'|\"status\"|\"hub\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep class Step|writes|keeps_result|needs_config|name:|def __init__ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/model_base.py"
  - "grep notice in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {page,web,ui,frontend}/**/package.json in /Users/manta/source/repos/manta/amoeba"
  - "list_files docs/*.md in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/slices/38*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep list sessions|page|fixture|migration|019|Excluded|Included|report|State in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep OPERATIONAL_ERRORS\\s*[:=]|OPERATIONAL_ERRORS\\s*=\\s*\\(|class StepDocumentError|ValidationError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep tool_input|tool_response|questions|AskUserQuestion|\\\"question\\\"|'question' in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OPERATIONAL_ERRORS|StepDocumentError|UnknownStepError in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep def stderr_text in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep CHILD_LOG_DIR_NAME|children|STDOUT_LOG_SUFFIX|STDERR_LOG_SUFFIX|def prune|glob\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep amoeba_home_guard_unused_placeholder_xyz|CHILD_ENV_VAR|hub/hub_log|def _start in /Users/manta/source/repos/manta/amoeba/tests/cli/test_record_said_command.py"
  - "list_files {tests/live/channels,tests/live/said,tests/live/mcp,tests/load,tests/cli/render}/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep restore in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "list_files **/380-slices*.md in /Users/manta/source/repos/manta/amoeba/project-documents"
  - "grep 381|382|383|384|400|session report|session_report|report in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep QUOTED_DATA_NOTICE|notice in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tools.py"
  - "grep fill_missing_hub_keys|starter_values|def init_hub|fill in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init.py"
  - "grep sessions|DOOR_VERSION|== 7|== 6|CAPTURED in /Users/manta/source/repos/manta/amoeba/tests/test_json_unchanged_269.py"
  - "grep UserConfig\\(|session_stale_seconds\\s*[:=]|ToolPresence\\(|SessionTickRequest\\(|build_server\\(|call_tool\\(|PresenceState\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep session_stale_seconds in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep session_stale_seconds|len\\(|== \\{|set\\(UserConfig|model_fields|starter in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ToolPresence\\(|SessionTickRequest\\(|call_tool\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep session_stale_seconds|session_heartbeat_seconds in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/presence_rig.py"
  - "grep ToolPresence\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep UserConfig\\( in /Users/manta/source/repos/manta/amoeba/tests"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 85
promptTokens: 6836115
cachedTokens: 6515093
cacheWriteTokens: 320956
completionTokens: 170085
durationSeconds: 771.9
costUsd: 0.946193
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: under-specification
    summary: "At Stop, `run_stand_in` cannot tell `waiting` from `idle` with the data `judge()` returns"
    location: "project-documents/user/slices/381-slice.session-report.md:196-198"
  - id: F002
    severity: concern
    category: error-handling
    summary: "Hook failure paths around `ps` are not enumerated, and a null client process reaches a step that rejects it"
    location: "project-documents/user/slices/381-slice.session-report.md:153"
  - id: F003
    severity: concern
    category: under-specification
    summary: "The dialog's question has no named source in the hook input"
    location: "project-documents/user/slices/381-slice.session-report.md:185-186"
  - id: F004
    severity: concern
    category: scope
    summary: "Permission-prompt and StopFailure hooks go beyond the hook moments the architecture and plan name"
    location: "project-documents/user/slices/381-slice.session-report.md:187-194"
  - id: F005
    severity: concern
    category: correctness
    summary: "An approved prompt, a closed dialog or an Esc leaves `waiting` on the session until the turn ends"
    location: "project-documents/user/slices/381-slice.session-report.md:194, 217, 246, 248"
  - id: F006
    severity: concern
    category: architecture
    summary: "Hook-side rules check each incoming report against earlier reports, which the architecture limits to the heartbeat"
    location: "project-documents/user/slices/381-slice.session-report.md:170-177 and :194"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F007
    severity: concern
    category: architecture
    summary: "`report_state` is a step outside the operation-first rule the plan sets"
    location: "project-documents/user/slices/381-slice.session-report.md:138 and :219-222"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F008
    severity: concern
    category: proportionality
    summary: "A hook in any repo that is not a member starts a child, four retries and a log line on every prompt"
    location: "project-documents/user/slices/381-slice.session-report.md:162-164"
  - id: F009
    severity: note
    category: consistency
    summary: "The plan's dependency line for 381 contradicts the design's claim that all of 381 waits on 380"
    location: "project-documents/user/slices/381-slice.session-report.md:66"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F010
    severity: concern
    category: under-specification
    summary: "The component table leaves out files the change touches"
    location: "project-documents/user/slices/381-slice.session-report.md:92-100"
  - id: F011
    severity: concern
    category: test-coverage
    summary: "Existing tests that the changes break are missing from the test list"
    location: "project-documents/user/slices/381-slice.session-report.md:349-359"
  - id: F012
    severity: concern
    category: concurrency
    summary: "The MCP tool's step must run in a worker thread that opens its own steps"
    location: "project-documents/user/slices/381-slice.session-report.md:222-224"
  - id: F013
    severity: concern
    category: operator-walkthrough
    summary: "Three operator steps cannot run as written"
    location: "project-documents/user/slices/381-slice.session-report.md:384, 393-401, 414"
  - id: F014
    severity: concern
    category: proportionality
    summary: "Overweight sections, with cuts"
    location: "project-documents/user/slices/381-slice.session-report.md:349-364, 416-445, 217, 239"
  - id: F015
    severity: note
    category: consistency
    summary: "The tool's blank `line` is rejected, but the step treats an empty line as null"
    location: "project-documents/user/slices/381-slice.session-report.md:230 and :134"
  - id: F016
    severity: note
    category: consistency
    summary: "The reason for registering `session_report` as a session call does not apply to it"
    location: "project-documents/user/slices/381-slice.session-report.md:136"
  - id: F017
    severity: note
    category: consistency
    summary: "Silence in the text is an age, not \"since that time\""
    location: "project-documents/user/slices/381-slice.session-report.md:285"
  - id: F018
    severity: note
    category: consistency
    summary: "The child's stdout and stderr logs have a cleanup the design does not name, and \"bounded by age\" holds only when a sweep runs"
    location: "project-documents/user/slices/381-slice.session-report.md:164 and :255"
  - id: F019
    severity: note
    category: unverified
    summary: "Some design claims about Claude Code cannot be checked in this repo"
    location: "project-documents/user/slices/381-slice.session-report.md:194 and :188"
---

# Review: slice — slice 381

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] At Stop, `run_stand_in` cannot tell `waiting` from `idle` with the data `judge()` returns

The design says `run_stand_in` reports after `judge` returns or raises. `judge()` returns `None` in three cases that need different states: `stop_hook_active` before the message is read (src/amoeba/cli/stand_in_command.py:198-199), `hands_off` false (:203-204), and no PM request (:206-207). `run_stand_in` sees the same `None` in all three (:253-255), so it cannot pick `waiting` (tests at lines 418 and 436) over `idle`. A model failure raised from `ask_model` (:223) also loses the message. Line 196 wants "the last line of it that does" hand something over, but `hands_off` (src/amoeba/operations/stand_in.py:136-138) returns a bool and no line selector exists. For a `FOR_PM` verdict (stand_in.py:110-113) the design does not say whether the line is the closing message's or the model's text. Fix: have `judge` return the hands-off result and the message with the judgement, name the line selector, and say which text a `FOR_PM` verdict reports.

### [CONCERN] Hook failure paths around `ps` are not enumerated, and a null client process reaches a step that rejects it

Line 153 says that when `ps` fails the server sends null and "hook reports then match nothing." Line 125 requires the step's request to carry exactly one of a session id or a client process. A hook with no client process therefore sends a request the step rejects, the child logs `failed` (line 164), and `status` warns on every prompt. The design does not say what the hook does when `ps` fails or finds no client, and `ps` (line 143) has no timeout. Fix: a hook with no client process starts no child and logs `no_session` with a reason, and the `ps` call gets a timeout.

### [CONCERN] The dialog's question has no named source in the hook input

The `waiting` line on `PreToolUse` and the `Answered:` line on `PostToolUse` both need the dialog's first question, read from the hook's stdin. The design does not name the field. Nothing under `src/` reads `tool_input` from a hook. The only dialog-question reader, src/amoeba/operations/pm_dialogs.py:4-11 and :62, reads a transcript entry's `toolUseResult.questions`, a different shape. The repo's rule is that a parser's test fixture must be the real input. Fix: name the stdin field and its shape, state what the line is when the field is absent, and add a fixture of real hook JSON. Tests at lines 422 and 428 depend on it.

### [CONCERN] Permission-prompt and StopFailure hooks go beyond the hook moments the architecture and plan name

Line 188 adds a `StopFailure` entry. Lines 187 and 194 add a `Notification` entry with a `permission_prompt` matcher and a `superseded` rule that depends on it, with a test at line 428. The architecture names three moments: the PM's prompt, turn end, and an open question dialog (`project-documents/user/architecture/380-arch.hub-view.md:120`; the plan, `project-documents/user/architecture/380-slices.hub-view.md:62`). Permission prompts and API-error turns are neither. This may be wanted, but then the architecture or plan needs the addition. If not, cut the `Notification` entry, its matcher, the `superseded` rule and test line 428, and the `StopFailure` row.

### [CONCERN] An approved prompt, a closed dialog or an Esc leaves `waiting` on the session until the turn ends

After a permission approval, a dialog closed without an answer, or Esc on a question, nothing writes a new state until the next prompt or the turn's end. `waiting` never goes silent (line 246), and the design says turns "often run long" (line 248). A worked session can therefore show `waiting on you 40m`. The architecture puts "a session whose newest report is 'waiting on a person'" under Needs you (`380-arch.hub-view.md:143`), so 383 would list it as needing the PM. The design calls this the safe side, but it only covers a missed prompt. Fix: decide which way to err and say it. Options: age a no-line hook `waiting` like `working`; or have 383's read exclude no-line hook waits; or accept it in writing with the cost.

### [CONCERN] Hook-side rules check each incoming report against earlier reports, which the architecture limits to the heartbeat

The architecture says "the hub checks it only against what it does know: the session's heartbeat" (`380-arch.hub-view.md:61`) and "reports are only ever added" (:116). D4 drops a hook report whose `hook_order` is not above the session's highest, and D5 answers `superseded` based on the session's current state. Both are checks against earlier reports, not against the heartbeat, and D4 drops a report rather than adding it. Fix: either amend the architecture to allow ordering rules, or restate D4 and D5 as ordering that the architecture's rules already permit.

### [CONCERN] `report_state` is a step outside the operation-first rule the plan sets

The plan says "every panel is an operation first. Each slice adds the read or write as an operation, tested in process" (`380-slices.hub-view.md:27`). D1 rejects an operation form for the report, and D7 keeps `report_state` out of `TOOLS` and `OperationName`. That also contradicts `src/amoeba/mcp/tools.py:3-5`, which says "TOOLS is the one list of what the server offers. A tool's name is its operation's name." The precedent is `said_record`, a step, but the plan's wording is explicit. Fix: make the report an operation with a CLI form that refuses without a session, or amend the plan's principle and the `tools.py` docstring. Either way, say where the tool sits relative to `TOOLS`.

### [CONCERN] A hook in any repo that is not a member starts a child, four retries and a log line on every prompt

Line 164 calls `no_session` "the ordinary result in a repo that is not a member," yet line 162 retries it at 1, 2, 4 and 8 seconds, and line 164 logs it. Every prompt and every Stop in every non-Amoeba Claude Code session on the machine therefore starts a child with up to five store or hub attempts and writes a line to the 30-day log. Retries are only useful for a session that is a member and has no row yet. Fix: have the reply say "not a member" as its own outcome, with no retry and no log line, and keep retries for the no-row case. The step does not take `here` or the directory today, so the request needs one of them.

### [NOTE] The plan's dependency line for 381 contradicts the design's claim that all of 381 waits on 380

The design says 380 "comes first for all of this slice." The plan's line 75 says "[380] for the page; the record, the tool and the hooks need only 260 to 271." The design's migration reason is right, and the plan's Implementation Order (line 177) agrees on sequence. The real constraint is that 380's migration 019 lands first; the page is needed only for the UI part. Fix: state that narrower dependency, and correct plan line 75.

### [CONCERN] The component table leaves out files the change touches

- `src/amoeba/store/sql_sessions.py` is not listed. `_SESSION_COLUMNS` (:23-26), `UPSERT_SESSION` (:32-41) and the `_session` reader (store/sessions.py:134-145, which reads positionally) all change for `client_process`. Without the upsert's `SET` list, ticks never update the column.
- `src/amoeba/operations/steps/session.py:149-179` (`write_behind_session`) builds a `Session` for a refused tick and has no `client_process`. The design should say whether that row keeps or clears it.
- `src/amoeba/operations/status_models.py` (`SessionEntry`) gains `report`, and is not listed.
- `src/amoeba/cli/commands.py:208-240` holds both warnings, which the design wants built by one function, and is not listed.
- `src/amoeba/cli/render/sessions.py:5-7` says sessions "set no notice." That becomes false, and the docstring is not listed.

### [CONCERN] Existing tests that the changes break are missing from the test list

- A required `session_silent_seconds` breaks `tests/user_configs.py:60-84`, the `UserConfig(...)` helper that `user_config()` calls. Most config-based tests go through it. `tests/config/test_user_config.py:21-41` (`TOP_LEVEL_KEYS`) and `tests/mcp_server/presence_rig.py:51-57` also need the key.
- `ToolPresence` (D7) has three constructors, in `tests/load/test_presence_load.py`, `tests/mcp_server/presence_rig.py` and `tests/mcp_server/test_presence_serving.py`. Whether the new field is required or defaulted is not stated. If it is required, all three break.
- `tests/cli/test_record_said_warning.py` pins the existing warning text that the shared function must keep.

Fix: add these to the list, or say which fixtures get the key and field, and whether the field has a default.

### [CONCERN] The MCP tool's step must run in a worker thread that opens its own steps

`src/amoeba/mcp/presence.py:4-7` says only event-loop tasks touch `PresenceState`, and "every step and cf call runs in a worker thread that opens its own steps." `tick.py:180-188` follows that, with `anyio.to_thread.run_sync`. D7 says the tool "runs the step inside the same error handling" and says `ToolPresence` "gains the server's step source," but `ToolPresence` today (presence.py:147-151) has no step source. The design should say the tool runs its step the same way the tick does, or a naive implementation will use a SQLite connection on the loop.

### [CONCERN] Three operator steps cannot run as written

- Step 2: "Register a fixture checkout with `uv run amoeba add`" names no path, and `add` needs a directory (`src/amoeba/mcp/server.py:79-80`). "An MCP client that is not Claude Code" is not named.
- Step 3: `$REPO` is used in the commands and only described in prose ("REPO is this checkout"). The operator must set it.
- Step 5: "the project folder Claude Code made for the fixture checkout" gives no path.

Fix: give the commands and paths, and name the client.

### [CONCERN] Overweight sections, with cuts

- Lines 360-361 restate behaviour that Test Cases already cover (421, 430). Reduce the requirement lines to references.
- The Interrupt paragraph (line 217) is a whole rejected-alternative argument for an event the design does not use. One line would do.
- The tool accepts `idle` (line 239) and nothing asks for it. Cut it, or say who calls it.
- The permission-prompt path (see the scope finding above) is the largest cut candidate.

### [NOTE] The tool's blank `line` is rejected, but the step treats an empty line as null

Line 230 rejects a blank line from the tool, while line 134 makes an empty line null for both sources. Line 125 and the tool's "both required" say the tool's `line` is required. Say where the rejection happens and whether a tool report may have no line.

### [NOTE] The reason for registering `session_report` as a session call does not apply to it

The stated reason is that "a server still running from before an upgrade would otherwise put its older program version back." Only `session_tick` is sent by servers that predate an upgrade (`src/amoeba/hub/call_sessions.py:36`). `session_report` comes from the installed hook child or the new server, which both carry the new version. State the real effect of the registration: the machine's row keeps its version when only hook reports arrive.

### [NOTE] Silence in the text is an age, not "since that time"

The plan (`380-slices.hub-view.md:64`) and the architecture (`380-arch.hub-view.md:123`) both say a silent session is "shown as silent since that time." The text table shows `silent 2h`. The page shows "silent since 08:12" (line 318). Make the text match, or state the difference.

### [NOTE] The child's stdout and stderr logs have a cleanup the design does not name, and "bounded by age" holds only when a sweep runs

Line 164 mentions the files that hold a child's stdout and stderr, and no cleanup is named. `src/amoeba/operations/prune.py:83-112` removes any log file older than the limit, at `status` and `handle_pause`, so they are bounded. Line 255 says the table is bounded by age. That holds only when a sweep runs: `status`, `handle_pause`, `send`, `reply`, `cancel` and the pause begin step (`src/amoeba/operations/message_sweep.py:1-7`, `src/amoeba/operations/steps/begin.py:101`). Name both cleanups.

### [NOTE] Some design claims about Claude Code cannot be checked in this repo

The notification timing (about six seconds), the `permission_prompt` matcher, the `StopFailure` event, and the exit-2 behaviour all depend on Claude Code's own behaviour. The repo has no copy of its hook documentation, so the only evidence is the design's own dated check. Re-check these at implementation, as the plan asks (`380-slices.hub-view.md:184`).

### Run Digest

- Response length: 27366 chars
- Response is newline-free: no
- Tool calls made: 84
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 85
- Tokens — prompt / cached / cache write / completion / reasoning: 6836115 / 6515093 / 320956 / 170085 / not computed
- Duration: 771.9 s
- Cost: $0.95 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19

## Resolution

1. **`waiting` or `idle` at Stop:** changed. D5: only a settled judgement gives `working`; otherwise `run_stand_in` reads the closing message itself and applies `hands_off`. `judge` does not change. A new `handoff_line` picks the line, always from the closing message, `FOR_PM` included.
2. **Hook failures around `ps`:** changed. D2: `ps` gets 2 seconds, and a hook with no client process starts no child and logs `no_session` with the reason.
3. **Source of the dialog's question:** changed. D5 names `tool_input.questions[0].question`, read from real hook input on 20261217, and says the line is null when it is missing. Fixtures are captured input.
4. **Permission prompts and StopFailure:** kept, and the parents changed. The architecture and the plan now name permission prompts, which an earlier review of this design asked for. `StopFailure` is a turn's end, which both already name.
5. **`waiting` left after an approval, a closed dialog or Esc:** accepted in writing. D5 gives the reason and the cost to 383's list. Checked on 2.1.325: closing a dialog with Esc fires no hook event.
6. **Checks against earlier reports:** changed. The architecture now says late or less specific hook reports are dropped to keep the order, and D4 refers to it.
7. **A step outside the operation-first rule:** kept, and the plan changed. It now says that what a program reports about itself is a step. D7 says where the tool sits beside `TOOLS`, and that the `tools.py` docstring says so.
8. **Work done in repos that are not members:** changed. The request gains `here` and the reply `not_member`, with no retry and no log line. Retries stay for a member's session with no row yet. The child still starts once per event, as `record-said`'s does.
9. **Plan's dependency line (note):** changed. The plan now names the migration as well as the page. The design already said this.
10. **Files missing from the component table:** changed. Added `sql_sessions.py`, `status_models.py`, `cli/commands.py` and the `render/sessions.py` docstring. A refused tick's row has its client process cleared.
11. **Tests missing from the list:** changed. Added the config fixtures, the three `ToolPresence` constructors (the field is required) and `test_record_said_warning.py`.
12. **The tool's step and threads:** changed. D7: it runs in a worker thread that opens its own steps, as a tick does.
13. **Operator steps that could not run:** changed. The walkthrough gives the variables, the fixture checkout, a scripted MCP client and the clean-up paths. The checkout and the client were tried on today's build with an existing tool.
14. **Overweight sections:** changed in part. The two repeated requirements, the `Interrupt` argument and the tool's `idle` are cut. The permission-prompt path stays (4).
15. **Blank line (note):** rejected, no change. The two rules are for different callers: the tool refuses a blank line, and the step takes null because hooks send it.
16. **Reason for the session-call registration (note):** rejected, no change. After a later upgrade that keeps the door version, a server still running sends `report_state` with its older program version, which is the case D1 names.
17. **Silence shown as an age (note):** no change. Text shows ages in every column, and the page shows the time.
18. **Log clean-up and the sweep (note):** no change. Both are existing behavior, and D9 already names the message sweep.
19. **Claims about Claude Code (note):** no change. They are dated in the design, and the plan already asks for a re-check.
