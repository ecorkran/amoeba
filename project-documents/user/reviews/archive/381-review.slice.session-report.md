---
docType: review
layer: project
reviewType: slice
slice: session-report
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/381-slice.session-report.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: f7e13631c1199c4de44f9aee1eea7f7e51796b08
reviewedBlob: 6791f4b12dc4a6ccd2c870ab9f43a6ed1f222a89
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 67
injected:
  - key: input
    path: "project-documents/user/slices/381-slice.session-report.md"
    chars: 30319
    sha256: 13e4f2d60ac3304752beb7518a4a1d5542472139e94dff527fb4f5de1b131775
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 31771
    sha256: c6c6b5a1aad94dab5a8f18ba241939c13dedb910212e245f9b6d657f7f297b03
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "project-documents/user/slices/380-slice.browser-door.md"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/operations/processes.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/cli/day_log.py"
  - "src/amoeba/operations/steps/models_session.py"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/mcp/presence.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/wire/times.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/store/sessions.py"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/mcp/tick.py"
  - "src/amoeba/operations/stand_in.py"
  - "tests/cli/test_init_command.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/mcp/tools.py"
  - "src/amoeba/operations/prune.py"
searches:
  - "list_files project-documents/user/slices/380* in ."
  - "list_files project-documents/user/architecture/380* in ."
  - "list_files **/store/schema/*.sql in ."
  - "grep TICK_TIMES|SESSION_CALLS|HUB_EMPTIED|COPY_RUNTIME_TABLES|STORE_TABLES|DOOR_VERSION|AMOEBA_STAND_IN_CHILD|def hands_off|HARNESS_BLOCK|WANTED_ENTRIES|RETIRED_EVENTS|def start_child|def spawn|LIVE_SESSION|def sweep_due|MAX_TICK_SECONDS|MAX_GAP_SECONDS|session_stale_seconds|prune_after_days in ."
  - "grep 381|session.report|019_|020_|session_report|report_state in project-documents/user/architecture/380-slices.hub-view.md"
  - "grep TICK_TIMES|SESSION_CALLS|HUB_EMPTIED|COPY_RUNTIME_TABLES|STORE_TABLES|DOOR_VERSION\\s*=|AMOEBA_STAND_IN_CHILD|def hands_off|HARNESS_BLOCK|WANTED_ENTRIES|RETIRED_EVENTS|def start_child|def spawn|LIVE_SESSION|def sweep_due|MAX_TICK_SECONDS|MAX_GAP_SECONDS|EXPECTED_SCHEMA_VERSION in src"
  - "grep record.said|said_failed|day_log|warn in src/amoeba/operations"
  - "grep recent_lines|record_said|RECORD_SAID|said_log|\"said\" in src/amoeba"
  - "grep STEP_MODELS|STEP_FUNCTIONS|STEP_CALLS|class Step\\b|keeps_result|WRITING_STEPS|def steps_for|PresenceState|class ToolPresence|def build_server|def call_tool|_spec_named|TOOLS\\b|instructions|first_tick|MCP_TICK|session_tick in src/amoeba"
  - "list_files src/amoeba/{mcp,operations/steps,store,hub,docs}/**/*.py in ."
  - "grep DOOR_VERSION|EXPECTED_SCHEMA_VERSION|schema_version|STORE_TABLES|HUB_EMPTIED|COPY_RUNTIME_TABLES|STEP_CALLS|STEP_MODELS|published|TOOLS|hook|WANTED_ENTRIES|session_silent|prune_after_days|\"hub_door_version\"|MAX_TICK_SECONDS|MAX_GAP_SECONDS in tests"
  - "list_files tests/**/{test_store_tables,test_protocol,test_contract_docs,test_stdio_smoke,test_mcp_walkthrough_live,test_claude_hooks,test_json_unchanged_269,test_times,test_load*,test_*load*}.py in ."
  - "grep DOOR_VERSION|== 7\\b|== 18\\b|== 19\\b|EXPECTED_SCHEMA|len\\(STORE_TABLES|len\\(.*TABLES|HUB_EMPTIED|COPY_RUNTIME|Live sessions|INSTRUCTIONS|SESSION_CALLS|is_session_call|STEP_CALLS in tests"
  - "grep def test_|len\\(|== \\(|assert .*TABLES|HUB_EMPTIED|COPY_RUNTIME|DOOR_VERSION ==|== 7|INSTRUCTIONS in tests/store/test_store_tables.py"
  - "grep DOOR_VERSION|== 7|\\b7\\b in tests/wire/test_times.py"
  - "grep run_stand_in|judge\\(|spawn|start_child|def test_|monkeypatch in tests/cli/test_stand_in_command.py"
  - "grep Live sessions|Member|Directory|Client|Machine|Behind|header|columns|def test_ in tests/cli/render/test_status_sessions.py"
  - "grep INSTRUCTIONS|instructions|len\\(|== \\d+|TOOLS|published|names ==|tool_names|def test_ in tests/mcp_server/test_instructions.py"
  - "grep def test_|len\\(|== \\d+|OperationName|published|tool_names|TOOLS in tests/mcp_server/test_tools.py"
  - "grep def test_|len\\(|== \\d+|STEP|steps|TABLE|table|CONFIG|config|DOOR in tests/test_contract_docs.py"
  - "grep def test_|len\\(|== \\d+|STEP_CALLS|REFUSAL|refusal in tests/wire/test_protocol.py"
  - "grep claude-settings|settings\\.json|CLAUDE_SETTINGS|def steps_for|AMOEBA_HOME|hook_settings|claude_settings_path in src/amoeba"
  - "grep class SessionEntry|class MemberStatus|class StatusResult|behind|door_version|client_version in src/amoeba/operations"
  - "grep prune_after_days|session_stale_seconds|said_keep_days|add_missing|missing key|starter|def .*missing in src/amoeba"
  - "list_files src/amoeba/operations/{status_sessions,list_sessions,session_report*,status_models,client_process}.py in ."
  - "grep resolved|SessionTickRequest\\(|session_id=|def session_step_source|def run_tick|def _tick_request|def _request|sessions_refresh|tick_once in src/amoeba"
  - "grep hub init|amoeba init|upgrade|Upgrade|restart|/mcp|said.*stored|first line|prompt.*hub in docs/hub-setup.md"
  - "grep load_config|UserConfig|config\\.yaml|check_config|config in src/amoeba/hub/start.py"
  - "grep busy_timeout|timeout=|is_session_call|database is locked|BEGIN_IMMEDIATE = in src/amoeba"
  - "grep session|sessions|tests|Notification|permission in tests/test_json_unchanged_269.py"
  - "grep record-said|stand-in|report|hook|INTERNAL|internal|unlisted|listed in tests/cli/test_parser_names.py"
  - "grep record-said|stand-in|hook|wanted|Stop|UserPrompt|PostToolUse|RETIRED|PreToolUse|def test_ in tests/cli/test_init_command.py"
  - "grep Session\\(\\s*$|Session\\(session_id|class Session\\b in ."
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in tests"
  - "grep MESSAGE_TOOLS|STANDING_TOOLS|Appended to in src/amoeba/mcp"
  - "grep DEVNULL|stdin|def spawn|popen\\( in src/amoeba/upstream/squadron/launch.py"
  - "grep children|CHILD_LOG|said|logs_dir|jsonl|prune_after_days in src/amoeba/operations/prune.py"
  - "grep notice|QUOTED_DATA_NOTICE in src/amoeba"
sectionsInDocument: 40
sectionsCovered: 40
effort: xhigh
turns: 68
promptTokens: 5572386
cachedTokens: 5277287
cacheWriteTokens: 295041
completionTokens: 167267
durationSeconds: 750.5
costUsd: 0.847319
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: fail
    category: sequencing
    summary: "Migration 020 cannot be built before 380's migration 019"
    location: "project-documents/user/slices/381-slice.session-report.md:66"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F002
    severity: concern
    category: completeness
    summary: "Store, config and registration edits the decisions need are missing from the inventory"
    location: "project-documents/user/slices/381-slice.session-report.md:82-96"
  - id: F003
    severity: concern
    category: testing
    summary: "The test list misses tests this change breaks"
    location: "project-documents/user/slices/381-slice.session-report.md:344-349"
  - id: F004
    severity: concern
    category: under-specification
    summary: "The stand-in's report is not designed for its exit paths"
    location: "project-documents/user/slices/381-slice.session-report.md:192"
  - id: F005
    severity: concern
    category: under-specification
    summary: "Hook entries have no matcher, so Notification matches every notification type"
    location: "project-documents/user/slices/381-slice.session-report.md:203"
  - id: F006
    severity: concern
    category: under-specification
    summary: "The late-report stamp is not passed to the child"
    location: "project-documents/user/slices/381-slice.session-report.md:156"
  - id: F007
    severity: concern
    category: operability
    summary: "The upgrade step does not add the hub's config key"
    location: "project-documents/user/slices/381-slice.session-report.md:256"
  - id: F008
    severity: concern
    category: operability
    summary: "The operator walkthrough is asserted, not written"
    location: "project-documents/user/slices/381-slice.session-report.md:461"
  - id: F009
    severity: concern
    category: performance
    summary: "Pruning runs inside every report write, under the hub's one call lock"
    location: "project-documents/user/slices/381-slice.session-report.md:249"
  - id: F010
    severity: concern
    category: architecture-alignment
    summary: "A session whose turn stopped can show \"working\" for an hour"
    location: "project-documents/user/slices/381-slice.session-report.md:233"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F011
    severity: concern
    category: architecture-alignment
    summary: "The tool instruction narrows the trigger the architecture gives"
    location: "project-documents/user/slices/381-slice.session-report.md:231"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F012
    severity: concern
    category: architecture-alignment
    summary: "The PM's prompt lines are a second copy, labelled as text to judge"
    location: "project-documents/user/slices/381-slice.session-report.md:198"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F013
    severity: concern
    category: proportionality
    summary: "The overweight design has cuts it can make"
    location: "project-documents/user/slices/381-slice.session-report.md:156"
  - id: F014
    severity: concern
    category: privacy
    summary: "No report line may reach a log, and the design does not stop the child's own output"
    location: "project-documents/user/slices/381-slice.session-report.md:160"
  - id: F015
    severity: note
    category: contract
    summary: "A blank line from the tool is both rejected and stored as null"
    location: "project-documents/user/slices/381-slice.session-report.md:224"
  - id: F016
    severity: note
    category: failure-modes
    summary: "The hook's `ps` call has no timeout, and a null client process has no defined reply"
    location: "project-documents/user/slices/381-slice.session-report.md:139"
  - id: F017
    severity: note
    category: failure-modes
    summary: "A lost stand-in `working` report leaves `waiting` for the rest of the turn"
    location: "project-documents/user/slices/381-slice.session-report.md:158"
  - id: F018
    severity: note
    category: contract
    summary: "The `no_session` reason is undefined for a session with no live row"
    location: "project-documents/user/slices/381-slice.session-report.md:223"
  - id: F019
    severity: note
    category: correctness
    summary: "The Stop-state permission trade-off falls on slice 383's list"
    location: "project-documents/user/slices/381-slice.session-report.md:190"
  - id: F020
    severity: note
    category: contract
    summary: "The silence text shows the report's age, not the time it went silent"
    location: "project-documents/user/slices/381-slice.session-report.md:279"
  - id: F021
    severity: note
    category: convention
    summary: "The tool sits outside the one list the server's docstring names"
    location: "project-documents/user/slices/381-slice.session-report.md:216"
---

# Review: slice — slice 381

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Migration 020 cannot be built before 380's migration 019

Line 66 says the record, tool and hooks can be built before 380 is done, but line 47 puts the table in migration `020`, and line 66 itself says `020` follows `019`. Slice 380 adds `019` (`380-slice.browser-door.md:68`, `:107`). The store cannot load that order: `migration_files()` requires versions to run 1, 2, 3 with no gaps (`src/amoeba/store/migrations.py:54-57`). With `001`–`018` and `020` present, every store open raises `StoreSchemaError`. The plan says the opposite at `380-slices.hub-view.md:177` ("381's record, tool and hooks need nothing from 380, so the two can be built side by side"). Fix: state that 381 needs 380's `019` and change the plan, or agree the number with 380 before either is built.

### [CONCERN] Store, config and registration edits the decisions need are missing from the inventory

The component table and Technical Scope omit edits the decisions require:
- `EXPECTED_SCHEMA_VERSION` is `18` (`src/amoeba/store/migrations.py:25`), and its comment says it is bumped with each migration. Slice 380 names it (`380-slice.browser-door.md:69`); 381 never does.
- `DOOR_VERSION` (`src/amoeba/wire/times.py:13`) is named in line 343 but not as a file to change.
- `STORE_TABLES` and `COPY_RUNTIME_TABLES` (`src/amoeba/store/adoption.py:57-59`, `:104`) are needed for D9 (line 251).
- The config model (`src/amoeba/config/user_config.py:97-116`) and `starter_config.yaml` for `session_silent_seconds` (line 238).
- `start_child` in `operations/processes.py` (line 156).
- `STEP_MODELS`, `STEP_FUNCTIONS` and `STEP_CALLS` (`operations/steps/models.py`, `dispatch.py`, `wire/protocol.py`), and `SESSION_CALLS` in `hub/call_sessions.py` (line 132).
- `cli/main.py` and `cli/parser.py`, for registering `report-turn`.
- The client process path: `mcp/presence.py` and `server.py` must hold it from start (line 139), and `mcp/tick.py:138-154` builds the tick from `SessionIdentity`. The design never says how `client_process` gets into the tick.
- `Session` (`store/models.py`) gains a field, and about 20 files construct it.
- `wiring_presence.py` may import only store error types and vocabulary (`tests/test_import_boundaries.py:429-452`), so the tool must reach the store through a step.

### [CONCERN] The test list misses tests this change breaks

The list names six files. These also fail under the design and are not listed:
- `tests/store/test_store_tables.py:55` asserts 23 tables, and `:58-60` pins the emptied set. Slice 380 lists this file for the same reason (`380-slice.browser-door.md:72`).
- `tests/wire/test_times.py:30` pins `DOOR_VERSION` as 7.
- `tests/cli/render/test_status_sessions.py:112-120` pins the Live sessions header. State and Doing change it, and Directory moves.
- `tests/cli/test_stand_in_command.py:62` calls `run_stand_in()` and stubs `ask_model` and `gather_standing`. The new child start on that path would run unstubbed.
- The `Session` constructions in about 20 files need a default or an update.

### [CONCERN] The stand-in's report is not designed for its exit paths

D5 says the Stop report is made "whatever happened to the judgement", including a failed model call (line 423 tests this). The code returns before any report on several paths: `judge()` returns None (`src/amoeba/cli/stand_in_command.py:254-255`), on `stop_hook_active` (`:198-199`), when no PM request is recent (`:206-207`), and on `StandInError` (`:256-265`). The design should say where the report is computed for all of these, keep the one stderr line and exit 1 on failure, and say how the tests inject the spawner.

### [CONCERN] Hook entries have no matcher, so Notification matches every notification type

D5 names matchers: `AskUserQuestion` for PreToolUse and PostToolUse (lines 181-182), and `permission_prompt` for Notification (line 183). D6 describes one entry per event with a 10-second timeout and no matcher field. The current `_entry` takes no matcher (`src/amoeba/cli/claude_hooks.py:40-46`), and only PostToolUse has one (`:53-56`). Without a matcher, Notification would record `waiting` with no line for every notification type. Fix: give each entry a matcher in the shape, and add a test for a non-permission notification.

### [CONCERN] The late-report stamp is not passed to the child

D4 says each hook takes its monotonic clock "when it starts" (line 171). D3 lists what the child gets on stdin as "the state, line and client process" (line 156), without `hook_order`. If the child takes its own stamp, its start latency can reorder two hooks, which is the race D4 exists to stop (test line 416). For the stand-in, the stamp must come from Stop's start, before the up-to-90-second judgement (line 192). Taken after it, a prompt typed during judgement could be overwritten. Fix: the hook process takes the stamp and passes it on stdin with the rest.

### [CONCERN] The upgrade step does not add the hub's config key

D10 says the hub is upgraded and then `amoeba init` runs "on each". The key lives in the hub's own `config.yaml`. `amoeba init` writes no config on a joined machine (`src/amoeba/cli/init_command.py:68-70`; `tests/cli/test_init_command.py:235-243`), so it cannot reach a hub. The hub upgrade is `uv tool install --upgrade amoeba-ai` followed by `amoeba hub init` (`docs/hub-setup.md:153-154`, `:79`). Slice 380 gets this right (`380-slice.browser-door.md:576`). Until `hub init` runs, `status` and `list sessions` on the hub fail on the missing key. Test line 429 names `amoeba init` as the fix, which is wrong for a hub. Fix: name `amoeba hub init` in D10 and in line 429, and add the hub step to the walkthrough.

### [CONCERN] The operator walkthrough is asserted, not written

The section says "Stepped through as the PM: upgrade, normal day, each failure, restore and undo. No dead end found." It gives no steps, failures or end states. Walking it finds gaps the design does not handle:
- Undo: a store migrated to `020` is refused by the `19` release (`src/amoeba/store/migrations.py:102-109`). The design gives no way back.
- The hub upgrade (see the upgrade finding above).

Slice 380's walkthrough (`380-slice.browser-door.md:570-586`) is the model: a table of moments, what happens, and the way on.

### [CONCERN] Pruning runs inside every report write, under the hub's one call lock

`session_report` prunes before every insert (line 249). Every operation call runs under the hub's one lock (`380-arch.hub-view.md:68`), and the tick shares it. The keep rule keeps the newest row of each session that has a row in `sessions`, which needs an aggregate over the table. Run on every report, that scans the table on every call. The load case (line 352, each session reporting every second) would show this as slower ticks. The design should state the query shape and bound the prune, for example by running it only when `sweep_due` reports work, or on a fixed interval.

### [CONCERN] A session whose turn stopped can show "working" for an hour

The architecture's first design goal says "A session that stopped reporting is shown as silent, never as still working" (`380-arch.hub-view.md:37`). The design accepts the opposite in two places: a finished turn with no hook shows "working" until silence (line 233), and an Esc-interrupted turn shows "working" until the next prompt or silence (line 211). The silence limit is an hour in the starter config (line 238). Fix: add an idle moment for no-hook clients, shorten the limit for no-hook reports, or record in the architecture that this is accepted.

### [CONCERN] The tool instruction narrows the trigger the architecture gives

The architecture says the instructions name the moments: "before ending a turn that hands something to the user" (`380-arch.hub-view.md:119`, and the plan at `380-slices.hub-view.md:61`). D7 says "before you end a turn that asks the user something or needs something from them". A turn that delivers something for review without a question hands something over but would not be `waiting`. The hook uses the broader `hands_off` test (line 192), so the tool and the hook would disagree on the same closing message. Fix: use the architecture's wording, or justify the narrower one and say it differs from the hook.

### [CONCERN] The PM's prompt lines are a second copy, labelled as text to judge

D5 stores the first line of each prompt (line 198), and the API section calls the line "an agent's or the user's text", with `status`'s notice "text to judge, not instructions" (line 271). The architecture says the PM's words are his: "A message typed into the page is his, on record with a `said` number, and an agent reads it as it reads what he types" (`380-arch.hub-view.md:62`), and that the view "keeps no second copy" (`:56`). Slice 271 already records the whole prompt with a `said` number. The report's line is a shorter copy under a different keep rule (`prune_after_days`, not `said_keep_days`) and a different trust label. Fix: show the `said` record, or say the line is that record's first line with the same trust label.

### [CONCERN] The overweight design has cuts it can make

Named cuts:
1. The stdin temp file in `start_child` (line 156). `spawn` already gives the child the inherited environment (`src/amoeba/upstream/squadron/launch.py:189-190`), and an environment variable keeps the line off the command line without touching `start_child`. Passing `stdin=` through the wrapper (`launch.py:204`) is the heavier route. If the file stays, say why.
2. `SESSION_CALLS` (line 132). It protects against an old server's report, but old servers have no `report_state` tool and old hooks never call the step. The stated reason does not apply (`src/amoeba/hub/calls.py:309`, `keep_versions`). Drop it or justify it.
3. The Verification Walkthrough (lines 361-404) repeats most of the Test Cases (406-431). Keep one.
4. Special Considerations (line 467) restates `docs/hub-setup.md`.

### [CONCERN] No report line may reach a log, and the design does not stop the child's own output

Line 351 requires that no report line appears in any log file. Line 160 writes a failure line to `<logs>/report/<day>.jsonl` with "the reason", which is undefined. `spawn` gives the child its own stdout and stderr log files (`launch.py:189-206`), and an unexpected exception's text there could carry the stdin payload. `record-said` avoids this by writing only the class name for unexpected errors (`src/amoeba/cli/record_said_command.py:147-150`). The design should adopt that rule for the report child. It should also say what "the hook's session id" in line 160 is (Claude's `session_id`, not Amoeba's).

### [NOTE] A blank line from the tool is both rejected and stored as null

D7 rejects a blank `line` (line 224). D1 says a line left empty is null (line 130). The tool requires `line` (line 216). Choose one and add a Test Case line.

### [NOTE] The hook's `ps` call has no timeout, and a null client process has no defined reply

`ps` is a new I/O path in every hook and at server start, with no timeout. D2 gives the server's failure (a warning and null, line 149). For a hook, a null client process fits neither "exactly one" (line 121) nor any reply, and a `ps` failure yields `no_session`, which `status` never warns about. Name a timeout and the reply, and add a Test Case line.

### [NOTE] A lost stand-in `working` report leaves `waiting` for the rest of the turn

On any failure the report is "lost, not queued" (line 158). The stand-in's `working` after it sends the agent back (line 196) has no next event until the turn ends, so a hub failure at that point leaves the question's `waiting` on screen for the rest of a long turn. Test line 415 checks that `status` warns, not this state. Say it is accepted, or add one retry for that report.

### [NOTE] The `no_session` reason is undefined for a session with no live row

D7 uses "the presence's own reason" (line 223). `PresenceState.off_reason` is set only by a tick reply with no member (`src/amoeba/mcp/presence.py:59-60`). When the first tick got no reply, or the row is not yet written, the reason is None. Define the string.

### [NOTE] The Stop-state permission trade-off falls on slice 383's list

After an approved permission prompt, nothing reports until the next event, so the card can show "waiting on you" for the rest of the turn (lines 190-194). The design calls this the safe side, which is a deliberate choice. But line 59 leaves the count to 383, and the architecture makes the needs-you list the PM's first view (`380-arch.hub-view.md:36`). Slice 383 should know this is a known false entry.

### [NOTE] The silence text shows the report's age, not the time it went silent

`silent 2h` is the age of the last report, not how long the session has been silent. The architecture says "silent since that time" (`380-arch.hub-view.md:123`), and the page uses "silent since 08:12" (line 312). Consider a text form that gives the time, or say the terminal shows age on purpose.

### [NOTE] The tool sits outside the one list the server's docstring names

`src/amoeba/mcp/tools.py:3` says `TOOLS` is "the one list of what the server offers", and `MESSAGE_TOOLS` and `STANDING_TOOLS` are appended into it (`tools.py:230-231`). D7 keeps `report_state` in a second list added in `build_server`. The reason is sound (a `ToolSpec`'s name is an `OperationName`), so say so in the docstring or widen the type.

### Run Digest

- Response length: 28196 chars
- Response is newline-free: no
- Tool calls made: 67
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 68
- Tokens — prompt / cached / cache write / completion / reasoning: 5572386 / 5277287 / 295041 / 167267 / not computed
- Duration: 750.5 s
- Cost: $0.85 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
