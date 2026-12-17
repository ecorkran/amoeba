---
docType: review
layer: project
reviewType: slice
slice: agents-board
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/382-slice.agents-board.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: a5d767142bb155eac39ab738ead3a20fe2099370
reviewedBlob: a725d1fe66fb72b5d657819f96a7ecba40ed9db2
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 77
injected:
  - key: input
    path: "project-documents/user/slices/382-slice.agents-board.md"
    chars: 31736
    sha256: 23b34819a6af18dcca7b436e3a9ebb31c8301be9086f4ab571427345631a2525
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 32402
    sha256: a83bdb2d9caf1f6136159344ff6a17805a886b83b7acdfb846a97c8f6e8b8f15
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/operations/names.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/store/sessions.py"
  - "src/amoeba/operations/steps/models_said.py"
  - "src/amoeba/store/said.py"
  - "src/amoeba/store/sql_said.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "src/amoeba/operations/said.py"
  - "src/amoeba/operations/runs_document.py"
  - "src/amoeba/operations/served.py"
  - "tests/operations/test_served.py"
  - "tests/cli/test_parser_names.py"
  - "src/amoeba/mcp/tools.py"
  - "src/amoeba/wire/protocol.py"
  - "project-documents/user/slices/380-slice.browser-door.md"
  - "src/amoeba/store/checkouts.py"
  - "project-documents/user/slices/381-slice.session-report.md"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "tests/hub/test_sessions_clock.py"
searches:
  - "list_files **/{list_sessions,status_machines,same_checkout,session_report_view,served,served_runners,served_types,names,page_calls}.py in ."
  - "list_files **/{said,questions,sessions,checkouts,session_reports,migrations}.py in ."
  - "list_files **/schema/*.sql in ."
  - "list_files **/{parser,main,dispatch,sessions,session}.py in ."
  - "list_files **/{protocol,tools}.py in ."
  - "list_files **/{test_parser_names,test_tools,test_served,test_protocol}.py in ."
  - "grep list_sessions|list sessions|\"sessions\" in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/operations/**/*.py in ."
  - "grep sessions in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep class SessionEntry|class MachineRunLine|class MachineEntry|class SessionRow|session_id in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def |checkouts_on_machine|directory|working_directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/checkouts.py"
  - "grep DOOR_VERSION|extra\\s*=|forbid|def is_entry_id|def is_session_id|SESSION_SHOWN_CHARS\\s*[:=]|class StepModel|class FrozenModel|class _Model in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class SaidRequest|session|member|program|scope in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/said_models.py"
  - "grep directory|machine|working_directory|member_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/003_question_lifecycle.sql"
  - "grep directory|working_directory|cwd|machine in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/questions.py"
  - "grep working_directory|class OpenRun|class RunsDocument|open_runs|checkpoint in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/runs_document.py"
  - "grep SAID_LIST_LIMIT\\s*[:=]|RUNS_LIMIT|MAX|max_|LIMIT in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep machine|checkout|ADD COLUMN|CREATE TABLE questions|CREATE TABLE machine_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep SAID_LIST_LIMIT|SAID_NOTICE\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/said_models.py"
  - "grep claimed_at|updated_at|answered_by|recorded_at|answer\\s+TEXT|CREATE TABLE answers|state\\s+TEXT|'waiting'|'answered'|'closed' in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep class QuestionState|WAITING|ANSWERED|CLOSED|class Q|state =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/vocabulary.py"
  - "grep session_silent|session_heartbeat|session_stale|prune_after_days|said_keep_days|notify_poll_seconds|session_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep SERVED_OPERATIONS|WRITING_CALLS|UNKNOWN_ADVICE|SESSION_TICK|SAID_RECORD|\"said\"|CHANNEL in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "grep report.turn|report_turn|stand.in|stand_in_command|record.said|claude-settings in /Users/manta/source/repos/manta/amoeba"
  - "list_files {docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/hub-setup.md,scripts/update_live.py,pyproject.toml} in /Users/manta/source/repos/manta/amoeba"
  - "grep claude-settings|\\.local/bin|\"init\"|\"add\"|amoeba-mcp|report_state|Go back a version|def.*restore|\"restore\" in /Users/manta/source/repos/manta/amoeba"
  - "grep Go back a version|restore|##  in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep 382|agents.board|agents board|list sessions|Session column|By state|by state in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep list sessions|sessions subject|PAGE_CALLS|read-only|read only|silent|session_silent|Card|StateMarker|ListRow|Section|Age|conversation|DOOR_VERSION|door version|021|020|019|migration|EXPECTED_SCHEMA_VERSION|session_report in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep list sessions|sessions subject|silent|session_silent|conversation|DOOR_VERSION|door version|migration|0[12][0-9]_|EXPECTED_SCHEMA_VERSION|session_report|behind|prune_after_days|report-turn|report_turn|say|stand-in|stand_in|Session column|Live sessions in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep warn|session_id|session id|failed report|refus|ended|prune in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep ^def |^    def read|^class  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/machine_runs.py"
  - "grep ^def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/questions.py"
  - "grep SAID_TEXT_MAX_CHARS\\s*[:=]|SAID_QUESTION_MAX_CHARS\\s*[:=]|def is_entry_id|def is_session_id in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep resolve_scope|def decisions|member|program|caller in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/decisions.py"
  - "grep def resolve_scope|def _scope|ScopeRejected\\(|NOT_IN|no program|program is None|member|caller in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status.py"
  - "grep EXPECTED_SCHEMA_VERSION|== 18|== 19|schema_version|\\b18\\b|tests/.*migrations in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {page/**/*.{ts,tsx,json,html},tests/hub/test_schema_*.py,tests/store/test_migrations.py,tests/wire/test_times.py,tests/cli/test_claude_hooks.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep SERVED_OPERATIONS|WRITING_CALLS|UNKNOWN_ADVICE|OperationName|TOOLS|tool names|== \\{ in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/test_tools.py"
  - "grep SERVED_OPERATIONS|WRITING_CALLS|UNKNOWN_ADVICE|\"said\"|DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "list_files tests/hub/test_schema_*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files page/**/* in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_|18|schema in /Users/manta/source/repos/manta/amoeba/tests/store/test_migrations.py"
  - "grep five seconds|every five|every second|load|ten pages|\\bfull\\b|fixture set in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep PRUNE_STALE_SESSIONS|SELECT_LIVE_SESSIONS|LIVE_SESSION in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_sessions.py"
  - "grep started_at in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep runs|rules files|machine.*report|report.*machine|383|384|385|386 in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep AMOEBA_HOME|def config_home|SANDBOX_CLAUDE_SETTINGS_NAME in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep Live sessions|SESSION_HEADERS|Last beat|Directory in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep sessions_section|SESSION_HEADERS|def _session_cells in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep list|sessions in /Users/manta/source/repos/manta/amoeba/tests/operations/test_status_sessions.py"
sectionsInDocument: 36
sectionsCovered: 36
effort: xhigh
turns: 78
promptTokens: 5474978
cachedTokens: 5180845
cacheWriteTokens: 294069
completionTokens: 168607
durationSeconds: 762.6
costUsd: 0.839338
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: internal-contradiction
    summary: "Waiting cards are sorted oldest first, which contradicts the success criterion that a newly waiting session is first"
    location: "project-documents/user/slices/382-slice.agents-board.md:346"
  - id: F002
    severity: concern
    category: design-vs-code
    summary: "The words read is not the query 271 already has"
    location: "src/amoeba/store/sql_said.py:33"
  - id: F003
    severity: concern
    category: design-vs-code
    summary: "A run without a working directory appears on no checkout's page, and nothing says so"
    location: "src/amoeba/operations/runs_document.py:98"
  - id: F004
    severity: concern
    category: architecture
    summary: "The board's arrangement is computed only in the page, which the architecture forbids"
    location: "project-documents/user/slices/382-slice.agents-board.md:98"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "Adding the `Session` column to the shared renderer breaks two pinned status tests"
    location: "tests/cli/test_readable_walkthrough.py:100"
  - id: F006
    severity: concern
    category: proportionality
    summary: "Proportionality: restated and implementation material can be cut"
    location: "project-documents/user/slices/382-slice.agents-board.md:207-210"
  - id: F007
    severity: note
    category: contract
    summary: "The run list is cut by the report's size limit, with no \"more\""
    location: "project-documents/user/slices/382-slice.agents-board.md:172"
  - id: F008
    severity: note
    category: under-specification
    summary: "The checkout test and the 50 cap are not ordered"
    location: "project-documents/user/slices/382-slice.agents-board.md:167"
  - id: F009
    severity: note
    category: dependency
    summary: "`list sessions` does not exist in this code yet"
    location: "project-documents/user/slices/382-slice.agents-board.md:40"
  - id: F010
    severity: note
    category: dependency
    summary: "`session` needs config and must be in the pinned set"
    location: "project-documents/user/slices/382-slice.agents-board.md:232"
  - id: F011
    severity: note
    category: dependency
    summary: "\"Stays 8\" and the migration number depend on 380 and 381"
    location: "src/amoeba/wire/times.py:13"
  - id: F012
    severity: note
    category: under-specification
    summary: "\"How long the session has been up\" resets after a laptop sleeps"
    location: "project-documents/user/slices/382-slice.agents-board.md:308"
  - id: F013
    severity: note
    category: under-specification
    summary: "The first prompt's words depend on a later accepted report, not on reading"
    location: "project-documents/user/slices/382-slice.agents-board.md:132"
  - id: F014
    severity: note
    category: under-specification
    summary: "A resumed conversation shows the new window's words on the old, ended session's page"
    location: "project-documents/user/slices/382-slice.agents-board.md:131"
  - id: F015
    severity: note
    category: error-handling
    summary: "A malformed conversation id refuses the whole report, losing the state"
    location: "project-documents/user/slices/382-slice.agents-board.md:453"
  - id: F016
    severity: note
    category: failure-mode
    summary: "Release order is the only guard for an old hub"
    location: "project-documents/user/slices/382-slice.agents-board.md:210"
  - id: F017
    severity: note
    category: error-handling
    summary: "Hand-typed addresses reach outcomes the page does not handle"
    location: "project-documents/user/slices/382-slice.agents-board.md:314"
  - id: F018
    severity: note
    category: test-coverage
    summary: "The tests that pin the new operation need their flags stated"
    location: "project-documents/user/slices/382-slice.agents-board.md:358"
  - id: F019
    severity: note
    category: test-coverage
    summary: "The migration's no-row-change requirement has no named test"
    location: "project-documents/user/slices/382-slice.agents-board.md:357"
  - id: F020
    severity: note
    category: code-structure
    summary: "The number 8 appears in several places without one constant"
    location: "project-documents/user/slices/382-slice.agents-board.md:216"
  - id: F021
    severity: note
    category: under-specification
    summary: "Words are capped at 50 here and at 20 in `said`"
    location: "project-documents/user/slices/382-slice.agents-board.md:167"
  - id: F022
    severity: note
    category: under-specification
    summary: "The operator walkthrough describes \"silent\" wrongly"
    location: "project-documents/user/slices/382-slice.agents-board.md:497"
  - id: F023
    severity: note
    category: unverified
    summary: "The verification walkthrough depends on tools outside this repo"
    location: "project-documents/user/slices/382-slice.agents-board.md:389"
  - id: F024
    severity: pass
    category: uncategorized
    summary: "The Component Structure paths and store reads match the code"
    location: "project-documents/user/slices/382-slice.agents-board.md:85"
  - id: F025
    severity: pass
    category: uncategorized
    summary: "The D2 access claim matches what `said` and `status` already allow"
    location: "project-documents/user/slices/382-slice.agents-board.md:148"
---

# Review: slice — slice 382

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Waiting cards are sorted oldest first, which contradicts the success criterion that a newly waiting session is first

Success criterion 346 says a session that reports `waiting` "is first at the next read". D6 (line 195) says waiting cards are oldest first, and Test Case 466 expects the longer-waiting session first. Operator row 495 says "the card is first". Only one of these can hold when two sessions wait. The plan's 382 entry (`380-slices.hub-view.md:88`) says "moves to the first column", which is what D6 does. "Oldest" is also undefined: it could mean `started_at`, which `list sessions` already orders by (380 slice line 329), or the time of the waiting report. "Whoever has waited longest" needs the report time, and it must be the start of the current run of waiting reports, not the newest one, or each repeated report restarts the clock. Fix: change line 346 to "moves to the first column", and define the sort key.

### [CONCERN] The words read is not the query 271 already has

D2 (line 146) says expired words are left out "by the query that 271 already uses". That query, `SELECT_SAID_OF_SESSION`, takes one `session_id` and filters only on `expires_at > ?` (`sql_said.py:33-36`; `store/said.py:107-115`). D1 (lines 128-133) needs the words of every conversation named by any kept report of the session, and a word must leave when its last naming report is pruned, even while `said_keep_days` keeps it. Neither is in that query. An implementer who reuses it loses the words of every earlier conversation after `/clear`, which is normal use. Fix: state a new read: the session's conversations from its kept reports as a subquery, `session_id IN (SELECT conversation_id FROM session_reports WHERE session_id = ? AND conversation_id IS NOT NULL)`, plus the `expires_at` filter, newest first, cut to 50 with a `more` check.

### [CONCERN] A run without a working directory appears on no checkout's page, and nothing says so

D3 (line 155) says runs hold their working directory, and the checkout rule (157-158) is text-only. The code says otherwise: `OpenRun.working_directory` is `str | None`, and the repo has a fixture for a schema-5 run file with no working directory (`tests/fixtures/squadron/run_file_schema5_no_working_directory.json`). A null directory matches no checkout, so the run is silently dropped from every session page. Fix: decide where such runs go, for example a count on the machine's section ("N runs have no directory and are not placed"), and add a Test Cases line.

### [CONCERN] The board's arrangement is computed only in the page, which the architecture forbids

The architecture says "Nothing is computed only in the page" (`380-arch.hub-view.md:57`) and that whatever the page shows is an operation's document. Line 98 gives the page the placement: it puts each row under its program and machine headings, and it makes a second card for a member in two programs (line 197). Those placements are data: the CLI and the tool cannot reproduce them, so "the CLI, the tool and the page agree" (D6) does not hold for the arrangement. Fix: have the operation return each row's placements (program, machine, state column), so the page only draws them. Otherwise amend the architecture to call the arrangement presentation.

### [CONCERN] Adding the `Session` column to the shared renderer breaks two pinned status tests

Slice line 95 puts the `Session` column in `cli/render/sessions.py`. That module's `SESSION_HEADERS` (`sessions.py:27-35`) is also the renderer of `status`'s Live sessions table (`sessions.py:62`, called from `cli/render/waiting.py:175`). A new column changes `status` text, which `test_readable_walkthrough.py:100` pins exactly and `tests/cli/render/test_status_sessions.py:117-120` pins by column. The test list at lines 358-362 names only 380's `list sessions` tests. 381 also changes this header (State and Doing, 381 slice lines 285-290), so the two slices must agree on the final header. Fix: say the `Session` column belongs to the `list sessions` text only, with its own header list, or list both status tests as changed.

### [CONCERN] Proportionality: restated and implementation material can be cut

- D8 (207-210) restates the door rule from the plan (`380-slices.hub-view.md:28`) and 381's refusal text. Two sentences referring to 381 and the plan would do.
- The data-flow "tie" (line 110) repeats D1 (124-133).
- State Management (line 117) restates 381's end rule.
- The Verification Walkthrough's 14-line client program (391-404) is implementation code and belongs in the task file.
- Operator rows 492-503 that repeat 381's states can point to 381.

Cut these. The decisions D1-D7 are needed as written.

### [NOTE] The run list is cut by the report's size limit, with no "more"

D4 says every list says when there is more. The runs bullet (172) says "all that the report holds", and the `session` result has no `runs_more`. `RunsDocument` can leave runs out at its byte limit (`runs_document.py:120-138`, `left_out`). Open runs are kept paused first, so this is rare. Add `runs_more` from `left_out`, with a Test Cases line.

### [NOTE] The checkout test and the 50 cap are not ordered

D3's checkout test runs in Python over text (157-158), and D4 cuts questions to 50 (167, 171). The design does not say the checkout test runs before the cut. A SQL cut over a member's questions on a machine can drop this checkout's open question when the member has more than 50 elsewhere, and `questions_more` would then be wrong. Say: read the member's questions on the machine, filter by checkout, then order and cut.

### [NOTE] `list sessions` does not exist in this code yet

The overview says `list sessions` "already carries it", and D6 changes its order. In this code `list` has no sessions subject (`src/amoeba/operations/list_view.py:52-59`), and sessions appear only in `status`. 380 creates the subject with `session_id` on each row (380 slice lines 110, 329). The design is accurate only after 380. Name 380 as the owner in Prerequisites (line 69).

### [NOTE] `session` needs config and must be in the pinned set

Each row of `session` is a `list sessions` row, and its `report` carries `silent` (381 slice lines 276-280), which needs `session_silent_seconds` (381 slice lines 250-252). So `session` reads config and must be served with `needs_config`. `tests/operations/test_served.py:103-117` pins the list of operations that read config, and a hub without `config.yaml` refuses them with `hub_error`. Name both.

### [NOTE] "Stays 8" and the migration number depend on 380 and 381

`DOOR_VERSION` is 7 in the code (`wire/times.py:13`), and `EXPECTED_SCHEMA_VERSION` is 18 (`store/migrations.py:25`). 380 keeps the door at 7 (380 slice line 441), and 381 takes it to 8 (381 slice line 355). Migration 021 holds only if 380 is `019` and 381 is `020`. The claims at 355 and 207 are true only after 381. Say so in Prerequisites (67-72).

### [NOTE] "How long the session has been up" resets after a laptop sleeps

After a sleep longer than the stale window, the next tick re-creates the row with `started_at` set to the wake time (`src/amoeba/operations/steps/session.py:61-73`; pinned by `tests/hub/test_sessions_clock.py:82-95`). The card's "up" therefore means "up since the last wake". That is 263's intended behaviour, but the card presents it as the session's age. Say so, and name it in the sleep test case (line 463).

### [NOTE] The first prompt's words depend on a later accepted report, not on reading

Line 132 says the first prompt's words show "because the tie is made when reading". The tie that matters is at write time: words show only when a kept report names their conversation, and a hook report is refused with `no_session` when no live session exists (381 slice lines 134, 155). So the Test Case at line 449 holds only if a later report of that conversation is accepted, usually the turn-end report. Say so.

### [NOTE] A resumed conversation shows the new window's words on the old, ended session's page

Because a session's words are those of every conversation its kept reports name (line 128), the old session's page shows words typed later in the new window. Success criterion 348 ("each one's page shows only its own") does not allow for this. State the rule for ended sessions.

### [NOTE] A malformed conversation id refuses the whole report, losing the state

The step refuses a report whose `conversation` is malformed (Test Case 453). That refusal also drops the state and line in the same request (381 slice lines 122-130). The tie to words is worth less than the state. Either the hook sends the report with `conversation` null and logs the bad id, or the design accepts the cost and says so.

### [NOTE] Release order is the only guard for an old hub

381 and 382 both leave the door at 8. `StepModel` is `extra="forbid"` (`src/amoeba/operations/steps/model_base.py:18`), so an old hub refuses the new field as malformed, not as a door-version mismatch, and the machine's version check cannot catch it. The plan accepts this (`380-slices.hub-view.md:28`). The "status there warns" claim holds only if 381's warning counts refused reports (381 slice line 100). Say so in the walkthrough row.

### [NOTE] Hand-typed addresses reach outcomes the page does not handle

`ambiguous_session` and `malformed` can reach the page. The address rule (D5, line 181) accepts any id after `#/session/`, and an 8-character id from the CLI's `Session` column may match two running sessions. The states table (314-322) has no row for either. Add a row: "That address does not name one session; the board's link works."

### [NOTE] The tests that pin the new operation need their flags stated

The new operation must join `READ_TOOLS` (`tests/mcp_server/test_tools.py:52-58`), which fixes its advice at lines 110-117. It must not join `DIRECTORY_TOOLS` (41-49, checked at line 100), so the tool needs `takes_directory=False`. `test_every_command_takes_json_after_its_name` (`tests/cli/test_parser_names.py:120-148`) needs a `session` entry. The design says "the new operation in their lists" (358-359). State the flags so the implementer does not guess.

### [NOTE] The migration's no-row-change requirement has no named test

"Migrating a store at schema 20 changes no existing row" is a requirement with no test case. The repo pins each start with `tests/hub/test_schema_16_start.py` and `_17_start.py`. Name the test that follows that pattern.

### [NOTE] The number 8 appears in several places without one constant

The short-id minimum (216, 224), the `Session` column (54), and `SESSION_SHOWN_CHARS = 8` in `src/amoeba/cli/render/said.py:25` all name the same eight characters. Use one constant, as the repo's rules require.

### [NOTE] Words are capped at 50 here and at 20 in `said`

`said --session` lists 20 records (`src/amoeba/operations/said_models.py:32`). The page would show up to 50 of the same session's words. Either reuse the constant or state why the page differs.

### [NOTE] The operator walkthrough describes "silent" wrongly

"It has not reported for `session_silent_seconds`" is not 381's rule. Silent means the newest report is `working` and older than the limit (381 slice lines 110, 252). An idle session that stopped reporting is not silent. Correct the row.

### [NOTE] The verification walkthrough depends on tools outside this repo

`cf init --lite` and `cf project rm` (389, 441), and the `claude` flags `--setting-sources` and `--strict-mcp-config` (428-429), are outside this repo and were not checked. The rest was checked: `report_state` and its fields match 381 (381 slice lines 49, 122-130), `amoeba init` and `amoeba add` exist, the `$HOME/.local/bin/amoeba` string the `sed` rewrites is in `src/amoeba/cli/claude_hooks.py:27`, and `docs/hub-setup.md` has "Go back a version" (line 176).

### [PASS] The Component Structure paths and store reads match the code

Checked: `checkouts_on_machine(transaction, machine_id)` (`store/checkouts.py:111`); `get_machine_runs` (`store/machine_runs.py:37`); `_entry` turns a stored report into run lines (`operations/status_machines.py:81-111`); the words' unique index starts with `session_id` (`store/schema/018_said_records.sql:25`); `is_entry_id` is the shape check `SaidRecordRequest` uses (`operations/steps/models_said.py:51-56`); `cli/stand_in_command.py:211` already reads `session_id`. The 380 and 381 files named there do not exist yet, which is expected.

### [PASS] The D2 access claim matches what `said` and `status` already allow

`said NUMBER` and `said --session` are not member-scoped (`operations/said.py:76-81`), and `status` resolves a named program without a caller check (`operations/status.py:118-131`). So "any joined machine may read any session" matches existing behaviour.

### Run Digest

- Response length: 28875 chars
- Response is newline-free: no
- Tool calls made: 77
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 78
- Tokens — prompt / cached / cache write / completion / reasoning: 5474978 / 5180845 / 294069 / 168607 / not computed
- Duration: 762.6 s
- Cost: $0.84 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 25
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 25
- Finding-shaped matches — surviving validation: 25
