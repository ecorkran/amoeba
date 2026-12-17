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
reviewedSha: dcca389ff289d1d11d977b374000c276883930d5
reviewedBlob: cb0e50457d1b9311bd3acb1d20239450d1860822
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 67
injected:
  - key: input
    path: "project-documents/user/slices/381-slice.session-report.md"
    chars: 29357
    sha256: b3a52893f858ba3f43c3f2b78f3a3335260649fb584306dea6cebfb6923c295c
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 31672
    sha256: 42cc9a54d564a1b29030b5994e6e0eed354409ca45ad0b3618df0543cf2ee5a4
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/operations/processes.py"
  - "src/amoeba/cli/day_log.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/operations/steps/models.py"
  - "src/amoeba/operations/steps/models_session.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/upstream/squadron/launch.py"
  - "src/amoeba/upstream/__init__.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/mcp/presence.py"
  - "src/amoeba/mcp/tools.py"
  - "src/amoeba/mcp/server.py"
  - "tests/test_import_boundaries.py"
  - "tests/mcp_server/test_instructions.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/cli/hub_init_command.py"
  - "docs/hub-setup.md"
  - "src/amoeba/config/starter.py"
  - "tests/mcp_server/test_tools.py"
  - "tests/mcp_server/test_stdio_smoke.py"
  - "src/amoeba/operations/prune.py"
  - "tests/test_json_unchanged_269.py"
  - "tests/cli/test_claude_hooks.py"
  - "src/amoeba/config/home.py"
  - "project-documents/user/architecture/380-slices.hub-view.md"
searches:
  - "list_files **/*.py in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files **/schema/*.sql in ."
  - "grep DOOR_VERSION|TICK_TIMES|MAX_TICK_SECONDS|MAX_GAP_SECONDS|SESSION_CALLS|LIVE_SESSION|STORE_TABLES|HUB_EMPTIED|COPY_RUNTIME_TABLES|AMOEBA_STAND_IN_CHILD|HARNESS_BLOCK|RETIRED_EVENTS|WANTED_ENTRIES in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION|TICK_TIMES|MAX_TICK_SECONDS|MAX_GAP_SECONDS|SESSION_CALLS|LIVE_SESSION|STORE_TABLES|HUB_EMPTIED|COPY_RUNTIME_TABLES|AMOEBA_STAND_IN_CHILD|HARNESS_BLOCK|RETIRED_EVENTS|WANTED_ENTRIES in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def hands_off|def start_child|def append_day_line|def read_day|def .*day.*\\(|def last_day|def recent|def warn|def .*warning|record-said|record_said|RECORD_SAID_COMMAND\\s*[:=]|def reason_for|class Verdict|SETTLED|read_verdict\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def steps_for|STEP_CALLS|def call_result|SESSION_TICK|SESSION_END|SAID_RECORD|SESSION_STEP|keeps_result|writes=|class StepSpec|class StepName|def tick|client_process|def write_behind_session|def record_said|stdin|DEVNULL in /Users/manta/source/repos/manta/amoeba/src"
  - "grep OperationName|TOOLS\\b|every tool|instructions in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION|STEP_CALLS|STEP_MODELS|WANTED_ENTRIES|RETIRED_EVENTS|STORE_TABLES|COPY_RUNTIME_TABLES|SESSION_CALLS|stale_events|wanted_commands|OperationName|INSTRUCTIONS|report-turn|record-said|RECORD_SAID|DEFAULT_CONFIG|starter|session_stale_seconds|prune_after_days in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep SCHEMA_VERSION|sweep_due|def delete_expired_said|prune_after_days|said_keep_days|started_at|def upsert_session|machine_removal|HUB_EMPTIED|wanted_commands in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files project-documents/user/slices/38* in /Users/manta/source/repos/manta/amoeba"
  - "grep 019|migration|schema|list sessions|\\blist\\b.*sessions|page/|StateMarker|first page|session_silent|fixture in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep QUOTED_DATA_NOTICE|notice|def .*missing|added|add_missing|def add_keys|said_keep_days in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep DELETE FROM sessions|DELETE FROM|def close_machine_work|def remove_machine|def delete_machine in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep fill_missing_keys|def write_starter|def starter_values|def starter_text in /Users/manta/source/repos/manta/amoeba/src"
  - "grep stored there|what he types|what you type|prune_after_days|said|types in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep config|starter|hub\\.yaml|outcome in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init.py"
  - "grep CHILD_LOG_DIR_NAME|children|STDOUT_LOG_SUFFIX|def prune_logs|logs_dir\\(\\) / |MAX_TICK_SECONDS|MAX_GAP_SECONDS|def test_.*operation_name|every tool|OperationName\\) in /Users/manta/source/repos/manta/amoeba"
  - "grep def |logs_dir|said|children|answering_dir|glob\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/prune.py"
  - "grep sessions|live|def test_|before_269 in /Users/manta/source/repos/manta/amoeba/tests/test_json_unchanged_269.py"
  - "grep \"sessions\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269/status.json"
  - "grep wanted_commands|stale_events|WANTED_ENTRIES|RETIRED_EVENTS|PRETOOL|PreToolUse in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep Last beat|Live sessions|Directory|SESSION_HEADERS|sessions_section in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def claude_settings_path|def config_home|AMOEBA_HOME|\\.claude|CLAUDE_CONFIG_DIR|def logs_dir|ppid|ps -axo|HANDOFF_PATTERN\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files project-documents/**/*380-slices* in /Users/manta/source/repos/manta/amoeba"
  - "grep 381|session report|session-report|session_report in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture"
  - "grep said_record|SAID_RECORD|session_tick|def _dispatch|DISPATCH|STEP_FUNCTIONS|_HANDLERS in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/dispatch.py"
  - "grep STEP_CALLS|STEP_MODELS|SESSION_CALLS in /Users/manta/source/repos/manta/amoeba/tests"
sectionsInDocument: 41
sectionsCovered: 41
effort: xhigh
turns: 68
promptTokens: 5189465
cachedTokens: 4907904
cacheWriteTokens: 281505
completionTokens: 146782
durationSeconds: 660.5
costUsd: 0.761795
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: fail
    category: uncategorized
    summary: "Reports outlive their session row, against the architecture's \"every report ends\" rule"
    location: "project-documents/user/slices/381-slice.session-report.md:258"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F002
    severity: concern
    category: uncategorized
    summary: "Age pruning deletes the newest row of a session that is still waiting"
    location: "project-documents/user/slices/381-slice.session-report.md:260"
  - id: F003
    severity: concern
    category: uncategorized
    summary: "Permission prompts are excluded from the list the architecture says must hold every waiting session"
    location: "project-documents/user/slices/381-slice.session-report.md:60"
  - id: F004
    severity: concern
    category: uncategorized
    summary: "An `idle` call at every turn end goes beyond the two moments the architecture and plan set"
    location: "project-documents/user/slices/381-slice.session-report.md:244"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F005
    severity: concern
    category: uncategorized
    summary: "The hook's stdin hand-off cannot pass through the kept spawn as written"
    location: "src/amoeba/upstream/squadron/launch.py:204"
  - id: F006
    severity: concern
    category: uncategorized
    summary: "The process-tie skip list is matched against `comm`, which is not a plain name"
    location: "project-documents/user/slices/381-slice.session-report.md:156"
  - id: F007
    severity: concern
    category: uncategorized
    summary: "The installer's one-entry-per-event shape has consumers the design does not change"
    location: "src/amoeba/cli/claude_hooks.py:71-78"
  - id: F008
    severity: concern
    category: uncategorized
    summary: "The step's registration points are not named"
    location: "src/amoeba/wire/protocol.py:63"
  - id: F009
    severity: concern
    category: uncategorized
    summary: "The MCP tool has no path into the published list or into dispatch"
    location: "src/amoeba/mcp/server.py:200-208"
  - id: F010
    severity: concern
    category: uncategorized
    summary: "`status -j` is compared byte for byte, and the new session key changes it"
    location: "tests/test_json_unchanged_269.py:62-64"
  - id: F011
    severity: concern
    category: uncategorized
    summary: "Existing count and list pins that the change breaks are not named"
    location: "tests/wire/test_protocol.py:132"
  - id: F012
    severity: concern
    category: uncategorized
    summary: "The tie was not checked for the terminal client's MCP server"
    location: "project-documents/user/slices/381-slice.session-report.md:162-165"
  - id: F013
    severity: concern
    category: uncategorized
    summary: "The exit code for `report-turn` contradicts the design's own failure claim"
    location: "project-documents/user/slices/381-slice.session-report.md:439"
  - id: F014
    severity: concern
    category: uncategorized
    summary: "Verification walkthrough step 3 cannot be run as written"
    location: "project-documents/user/slices/381-slice.session-report.md:390"
  - id: F015
    severity: concern
    category: uncategorized
    summary: "The walkthrough and the test lists repeat the same behaviours; the design is over-weight"
    location: "project-documents/user/slices/381-slice.session-report.md:343-428"
  - id: F016
    severity: note
    category: uncategorized
    summary: "`hook_order` is a client clock reading, and a backward step drops reports"
    location: "project-documents/user/slices/381-slice.session-report.md:191"
  - id: F017
    severity: note
    category: uncategorized
    summary: "D2 says the architecture was amended, but the history sentence is stale"
    location: "project-documents/user/slices/381-slice.session-report.md:160"
  - id: F018
    severity: note
    category: uncategorized
    summary: "\"The last line that hands something over\" has no function, and the Stop report's placement is unstated"
    location: "project-documents/user/slices/381-slice.session-report.md:206"
  - id: F019
    severity: note
    category: uncategorized
    summary: "The `status` notice rule reverses a documented rule"
    location: "project-documents/user/slices/381-slice.session-report.md:282"
  - id: F020
    severity: note
    category: uncategorized
    summary: "The `report` tool's rule for a blank line is not stated after cleaning"
    location: "project-documents/user/slices/381-slice.session-report.md:237"
  - id: F021
    severity: note
    category: uncategorized
    summary: "\"What is stored\" understates what the hub already keeps"
    location: "project-documents/user/slices/381-slice.session-report.md:479"
  - id: F022
    severity: pass
    category: uncategorized
    summary: "Layering and dependency directions hold"
    location: "project-documents/user/slices/381-slice.session-report.md:83-97"
  - id: F023
    severity: pass
    category: uncategorized
    summary: "The record-said pattern, day log, and adoption tables are used correctly"
    location: "project-documents/user/slices/381-slice.session-report.md:172-182"
  - id: F024
    severity: pass
    category: uncategorized
    summary: "Migration numbering, the one-attempt child, and the 380 dependency are consistent"
    location: "project-documents/user/slices/381-slice.session-report.md:178"
  - id: F025
    severity: pass
    category: uncategorized
    summary: "Adding `session_reports` to `SESSION_CALLS` does what D1 says"
    location: "project-documents/user/slices/381-slice.session-report.md:149"
---

# Review: slice — slice 381

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Reports outlive their session row, against the architecture's "every report ends" rule

D9 says `session_reports` has no foreign key to `sessions`, that "reports outlive the session's row", and that a sleeping laptop's "state comes back with it" (also the test at line 417). The architecture says the opposite: "Every report ends. Reports belong to their session row. When the row goes, … the session leaves the board. Nothing waits on a person to clear it" (380-arch.hub-view.md:123). The design also contradicts itself. The state table says each state "ends when the session's row goes" (line 127). D8 says `waiting` and `idle` "stay true until something happens in the session" (line 251). Resolve this in the design, or amend the architecture first. Do not let the two documents disagree.

### [CONCERN] Age pruning deletes the newest row of a session that is still waiting

D9 deletes every row older than `prune_after_days` (default 30, `src/amoeba/config/starter_config.yaml:12`), with no exception for a session's newest row. A session left open on a question for 30 days keeps its heartbeat, so its only report is pruned and it reads "no report". It then drops out of 383's needs-you list. Fix: the prune must keep each session's newest report, and add a test case that a session waiting past `prune_after_days` still shows `waiting`.

### [CONCERN] Permission prompts are excluded from the list the architecture says must hold every waiting session

The architecture's first goal is that "every session … that waits on him is in one list" (380-arch.hub-view.md:36), and the problem it names is "a session that stopped to ask him something is nowhere" (line 74). The exclusion rests on the cost of a hook per tool call. The design does not say whether Claude Code's `Notification` hook, which it sends when it waits for permission, was checked as a cheaper signal. Check it, include the case, or narrow the goal in the architecture.

### [CONCERN] An `idle` call at every turn end goes beyond the two moments the architecture and plan set

The instruction asks for `working` at start, `waiting` before a question, and `idle` "when you end a turn with nothing to ask", which is a third call every turn. The architecture asks for the tool "at those two moments and not at every step" because each call costs a tool call and a write (380-arch.hub-view.md:119). The plan's item 381 says the same (380-slices.hub-view.md:61). Either amend the architecture and the cost argument, or drop `idle`. Without `idle`, a client with no hooks stays `working` until silence, so the choice has to be made.

### [CONCERN] The hook's stdin hand-off cannot pass through the kept spawn as written

D3 says `operations/processes.py` "gains that form of `start_child`" (line 176). `start_child` wraps the kept `spawn`, which passes `stdin=subprocess.DEVNULL` (launch.py:204), and `processes.py:4` says "no stdin". The `WaitableChild` protocol has no `stdin` member (processes.py:33-45). Either the kept `spawn` gets a stdin parameter (a change to kept upstream code that the design does not list), or the popen wrapper rewrites the keyword. The design must say which, and that the parent writes and closes the pipe before it exits.

### [CONCERN] The process-tie skip list is matched against `comm`, which is not a plain name

D2 skips "`sh`, `bash`, `dash`, `zsh`, `fish`, `uv`" from `ps -axo pid=,ppid=,comm=`. On macOS `comm` is the executable's path (for example `/bin/sh`), and on Linux it is truncated to 15 characters. A literal comparison misses `/bin/sh`. Then the hook's "nearest" process is its own shell, which matches no session, and every hook report becomes `no_session`. The design should match on the basename, handle the Linux truncation, and test the walk against captured `ps` output.

### [CONCERN] The installer's one-entry-per-event shape has consumers the design does not change

D6 changes `WANTED_ENTRIES` to a list per event and names `RETIRED_EVENTS`, but not the functions that read the single entry. `wanted_commands()` reads `entry["hooks"]` for each value (claude_hooks.py:71-78), and `amoeba init` prints its result (`init_command.py:112`), so `init` fails on a list. `stale_events()` compares each event against `[WANTED_ENTRIES[event]]` (claude_hooks.py:142-151), and `_changed()` appends one wanted entry (claude_hooks.py:126-131). `tests/cli/test_claude_hooks.py:80-85`, `:147` and `:183` pin the one-entry shape. Name each change.

### [CONCERN] The step's registration points are not named

A step is served only when it appears in four places. They are `STEP_MODELS` (`operations/steps/models.py:77-100`), `STEP_FUNCTIONS` (`operations/steps/dispatch.py:37`), `STEP_CALLS` (`wire/protocol.py:63-83`; the hub refuses an unlisted step as `NOT_SERVED` at `hub/calls.py:186-191`), and `SESSION_CALLS` (`hub/call_sessions.py:36`, which D1 does name). The design names only the step's modules (line 88) and `SESSION_CALLS` (line 149). Tests assert the first three match (`tests/wire/test_protocol.py:131`, `tests/operations/test_step_machinery.py:58`). Also set `needs_config`, because pruning reads `prune_after_days`, as `SESSION_TICK` does (`models_session.py:103-112`).

### [CONCERN] The MCP tool has no path into the published list or into dispatch

Every `TOOLS` row needs an `OperationName` (`mcp/tools.py:48-50`). `build_server` publishes only `TOOLS` (`server.py:200-208`), `_spec_named` looks up only `TOOLS` (`server.py:146-147`), and `call_tool` returns "unknown tool" for anything else (`server.py:173-175`). D7 says `call_tool` "sends it to the step" (line 229) but not how the tool is listed or routed. Name the branch in `call_tool` and the entry in `on_list_tools`.

### [CONCERN] `status -j` is compared byte for byte, and the new session key changes it

`test_the_document_is_what_it_was` rebuilds `status` and `list` JSON and compares it exactly with `tests/fixtures/before_269/status.json`, which has session entries (lines 23 and 77). The new `report` key on each session (D10, lines 275-280) breaks it unless the baseline is recaptured. The design does not name the test or say the baseline is recaptured in the same change.

### [CONCERN] Existing count and list pins that the change breaks are not named

Technical Requirements (line 356) say the pinned tests are "updated", but name none. As written these fail: `len(STEP_CALLS) == 19` (`tests/wire/test_protocol.py:132`); `len(schema) == 23` tables (`tests/test_contract_docs.py:125`, which also requires every table, column and config key to be named in the store and config contracts); the published tool set equal to `OperationName` and of the same length (`tests/mcp_server/test_stdio_smoke.py:70-71`; `tests/live/mcp/test_mcp_walkthrough_live.py:171`); and the hook event list and shape in `tests/cli/test_claude_hooks.py:80-85`. Name them in the task breakdown.

### [CONCERN] The tie was not checked for the terminal client's MCP server

The design records the VS Code extension's MCP chain (nine processes, each a direct child of `claude`) and the terminal client 2.1.325's hook chain (`claude → /bin/sh → command`). It does not record the terminal client's MCP chain. The tie needs both to reach the same `claude`. The plan asks 381 to re-read the tie "on each client the PM uses" (380-slices.hub-view.md:184), and the architecture asks the slice to check the real trees before relying on them (380-arch.hub-view.md:189). Record the terminal client's MCP chain, or narrow the claim.

### [CONCERN] The exit code for `report-turn` contradicts the design's own failure claim

Mitigation says "Every error in it ends in a log line and exit 0" (line 439). The command section says "Exit 0, or 1 with one line on stderr when the failure could not be logged" (line 296), and D3 says it "exits 0, also after a failure it could log" (line 174). Pick one. If it exits 1 when the log cannot be written, the mitigation must say so, because a failing hook is shown on every turn it fails.

### [CONCERN] Verification walkthrough step 3 cannot be run as written

Step 1 works: with `AMOEBA_HOME` set, the settings go to `claude-settings.json` in the config home (`src/amoeba/config/home.py:336-337`). Step 3 asks to start Claude Code "with the settings file from step 1, whose hook command is pointed at this checkout's `amoeba`". `amoeba init` writes the hook command as `"$HOME/.local/bin/amoeba"` (`src/amoeba/cli/claude_hooks.py:27` and `:43`), the installed program, not the checkout's. The design does not say how Claude Code is pointed at `claude-settings.json`, which is not its default. An operator cannot run step 3 without hand-editing a file the design does not describe.

### [CONCERN] The walkthrough and the test lists repeat the same behaviours; the design is over-weight

The same behaviours appear in Functional Requirements (lines 345-352), the Verification Walkthrough (372-409), the Test Cases (413-428), and the Operator table (462-473). Data Flow (101-113) restates D1 and D3. The D2 history (160-167) records checks and an architecture note. Special Considerations (480) restates the architecture's principle. Cut: keep the Test Cases as the single list of behaviours; reduce Functional Requirements to one line per requirement; reduce the Verification Walkthrough to steps 1, 2, 3, 7 and 9, which the test list does not cover; remove the Operator table (the architecture's walkthrough already covers it); remove Data Flow; move the D2 history to the commit message.

### [NOTE] `hook_order` is a client clock reading, and a backward step drops reports

The step models rule says "the hub stamps every time with its own clock" (`operations/steps/models.py:5-6`). The design says 263's rule "holds" because the number is compared only with the same session's numbers. State that this is an exception. A backward clock step drops every hook report below the session's highest number until the clock passes it, so the state can stay wrong for the size of the step. A monotonic clock avoids this. Also say that "the highest the session already has" counts only hook reports, not tool reports (which are null).

### [NOTE] D2 says the architecture was amended, but the history sentence is stale

The design says "The architecture said a hook sends them all … The architecture is amended to match." The architecture already says "the nearest process above it" (380-arch.hub-view.md:122), so the amendment is done. Delete the sentence and the laptop counts at lines 162-165. The architecture cites seven processes from 20261215; the design cites nine from 20261217.

### [NOTE] "The last line that hands something over" has no function, and the Stop report's placement is unstated

`hands_off` returns one boolean for a whole message (`src/amoeba/operations/stand_in.py:136-138`), and `HANDOFF_PATTERN` is not line-based (`stand_in.py:36-44`). Name the function that finds the line. Also say where the report goes in `run_stand_in`: `judge()` returns `None` early when `stop_hook_active` (`stand_in_command.py:198-199`) and when the PM asked nothing (`:206-207`), and `run_stand_in` exits early on `StandInError` (`:256-265`). The report must run on all of those paths.

### [NOTE] The `status` notice rule reverses a documented rule

`cli/render/sessions.py:6-7` says sessions "set no notice and do not change `Nothing needs you.`". D10 and line 282 make `status` set the notice when a session shows a line. Update that docstring and say so in the contract.

### [NOTE] The `report` tool's rule for a blank line is not stated after cleaning

The tool rejects a blank `line` (row at line 237). The step makes a line that is empty after cleaning null (line 147). A line of only control characters passes the tool's check and then becomes null. State which rule applies and add it to the test list.

### [NOTE] "What is stored" understates what the hub already keeps

The section says the hub stores "the first line of prompts and closing messages … for `prune_after_days`". Line 215 notes that 271's records already keep the whole prompt, and `docs/hub-setup.md:31` says said records are kept for `said_keep_days`. Say both, so the PM reads the full storage picture.

### [PASS] Layering and dependency directions hold

The new packages sit in their layers. The store imports no config, operations or cli (`tests/test_import_boundaries.py`). The step imports only store vocabulary. The `ps` lookup in `operations/client_process.py` runs no `cf`, `git` or `sq`, so the step rule (`RUNS_EXTERNAL_TOOLS`, line 342-346 of the test) is not broken, provided the step does not import it.

### [PASS] The record-said pattern, day log, and adoption tables are used correctly

The detached child, the day log (`src/amoeba/cli/day_log.py:27-40`), the `AMOEBA_STAND_IN_CHILD` guard (`record_said_command.py:115-116`; `stand_in_command.py:249-250`), and the `status` warning (`src/amoeba/cli/commands.py:224-240`) all match the design. `session_reports` as `HUB_EMPTIED` and in `COPY_RUNTIME_TABLES` (`src/amoeba/store/adoption.py:57-59`, `:104`) is consistent, because the adoption emptiness check counts only RECORD tables (`:65-66`).

### [PASS] Migration numbering, the one-attempt child, and the 380 dependency are consistent

`EXPECTED_SCHEMA_VERSION` is 18 (`src/amoeba/store/migrations.py:25`), and 380 creates `019_view_sign_ins.sql` (380-slice.browser-door.md:107), so 020 follows. `TICK_TIMES` has no retry (`src/amoeba/wire/times.py:45-48`), so "one attempt" holds. `hub init` adds the new key (`src/amoeba/hub/init.py:186-194`). `amoeba init` adds it only on a machine with no hub, since a joined machine reads the hub's config (`init_command.py:71-80`), which the design should say.

### [PASS] Adding `session_reports` to `SESSION_CALLS` does what D1 says

`hub/calls.py:309` passes `keep_versions=is_session_call(request.name)`, so an old server's report does not overwrite the machine's version, as D1 says.

### Run Digest

- Response length: 25563 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 5189465 / 4907904 / 281505 / 146782 / not computed
- Duration: 660.5 s
- Cost: $0.76 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 25
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 25
- Finding-shaped matches — surviving validation: 25
