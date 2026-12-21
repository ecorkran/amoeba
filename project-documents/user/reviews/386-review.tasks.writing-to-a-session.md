---
docType: review
layer: project
reviewType: tasks
slice: writing-to-a-session
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/386-tasks.writing-to-a-session.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261221
dateUpdated: 20261221
reviewedSha: 5460bd2e118b9f95777127840c7d9e1138d40e03
reviewedBlob: d96006c02efd19e837361a08273ddc9a41468944
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 98
injected:
  - key: input
    path: "project-documents/user/tasks/386-tasks.writing-to-a-session.md"
    chars: 47391
    sha256: 72283b6f4ddc3be2f8e4d9ff52f22c4cd38882c7bc62d0bdba984ff658d121c4
    whole: true
  - key: against
    path: "project-documents/user/slices/386-slice.writing-to-a-session.md"
    chars: 42418
    sha256: 2e74087250ff43dc336daff5571fe77b9abea62ad3755f8bc1b6b67fe29e166e
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/schema/013_local_work.sql"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/store/sql_local_work.py"
  - "src/amoeba/store/sql_wakes.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/store/messages.py"
  - "src/amoeba/operations/message_models.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/store/push_reads.py"
  - "src/amoeba/store/deliveries.py"
  - "src/amoeba/store/said.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/hub/admin.py"
  - "src/amoeba/hub/adoption_load.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/store/adoption.py"
  - "tests/test_ci_gates_load.py"
  - ".github/workflows/ci.yml"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/reply.py"
  - "src/amoeba/cli/render/messages.py"
  - "src/amoeba/operations/steps/models_session.py"
  - "src/amoeba/store/message_transitions.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/operations/release_fields.py"
  - "tests/operations/test_message_models.py"
  - "tests/hub/test_door_faults.py"
searches:
  - "list_files src/amoeba/store/schema/* in ."
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep _TERMINAL|SELECT_HELD_WORK|SET_WAKE_MARK|prune_oldest_finished_from in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def get_message|get_message\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep owner_for|def acting|owner_required in /Users/manta/source/repos/manta/amoeba"
  - "grep messages in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep foreign_key|foreign_keys|EXPECTED_SCHEMA_VERSION|BEGIN|pre-migration|backup in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep pre-migration|schema_18|schema_17|test_schema_1[78] in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION|door_version in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire"
  - "grep MessageKind|RequestState\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep FROM messages|JOIN messages|UPDATE messages|DELETE FROM messages|message_from_row in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class SendRequest|class CancelRequest|class ReplyRequest|class ReplyAction|class RequestId|RequestId\\b.*=|pattern in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def (session_end|session_tick|_refresh|write_behind_session|remove_machine|rm_machine|_prepare|push_rows_after|member_high_seq|deliveries_since|write_delivery|record_said|_record)\\b|DELETE_COPY_RUNTIME|differs_from_hub|LIVE_SESSION\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep transaction\\.acting|def acting|def owner_for in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep write_behind_session|DOOR_VERSION|refus in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps"
  - "grep write_behind_session|differs_from_hub\\(|refused for|ProtocolRefusal|door_version_refused in /Users/manta/source/repos/manta/amoeba"
  - "grep remove_machine\\(|rm_machine\\(|delete_session\\(|prune_stale_sessions\\( in /Users/manta/source/repos/manta"
  - "list_files tests/{store/schema_17.py,store/test_migration_018.py,hub/test_schema_17_start.py,hub/test_backups.py,store/test_vocabulary_pinning.py,store/test_message_sweep.py,store/test_push_reads.py,store/test_deliveries.py,store/test_said.py,store/test_machines.py,store/test_sessions.py,wire/test_times.py,tes\u2026 in ."
  - "list_files tests/{operations/message_placed.py,operations/test_inbox.py,operations/test_request_state_exits.py,operations/test_work_waiting.py,operations/test_set_up_remove.py,operations/test_session_steps.py,operations/session_steps_rig.py,operations/test_reply.py,operations/test_said.py,operations/test_send_\u2026 in ."
  - "list_files tests/{mcp_server/test_channel_event.py,mcp_server/tick_rig.py,mcp_server/test_call_tool.py,mcp_server/test_message_tools.py,mcp_server/test_server_main.py,cli/render/test_said.py,cli/render/test_attached_said.py,cli/render/test_message_results.py,cli/test_session_cli.py,live/channels/world.py,live/\u2026 in ."
  - "grep test_page_only_calls|test_view_calls|test_view_routes|test_page_fixtures|PAGE_CALLS|sql_activity\\.py|store/sql_activity|user_said|LIVE_SESSION|close_undelivered|owner_for in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep page_only|sql_activity|activity_record|session_view|needs_you_models|message_sweep|user_message|schema_23|test_schema_23_start|seed_every_event|key_from_text|SESSION_LIST_LIMIT|MAX_TICK_SECONDS|MAX_GAP_SECONDS|test_door_load in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|test_door_load|test_ci_gates_load|\\.github/workflows/ci.yml in /Users/manta/source/repos/manta/amoeba"
  - "grep name:\\s*Tests|uv run pytest|run: in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep page_only in /Users/manta/source/repos/manta/amoeba/project-documents"
  - "grep addopts|markers|testpaths|playwright|norecursedirs|ignore in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep playwright|selenium|vitest|\"test\"|\"typecheck\"|\"lint\"|\"build\" in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/process_containment.py,tests/hub_mcp.py,tests/hub_fixture.py,scripts/update_live.py,docs/store-contract.md,docs/cli-contract.md,docs/mcp-server.md,docs/hub-setup.md,src/amoeba/cli/render/messages.py,src/amoeba/cli/render/said.py,src/amoeba/cli/render/attached_said.py,src/amoeba/operations/sai\u2026 in ."
  - "list_files {page/package.json,pyproject.toml,page/vitest.config.*,page/src/data/*.ts,page/fixtures/*.json} in ."
  - "grep dependencies|devDependencies|playwright|pytest in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep [Pp]laywright|WebKit|Chromium|tests/browser|browser test in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep class EventRow|class TickEntry|class PushRow|counterparty|def sweep\\b|def sweep_due|def _entry|def channel_entry|class PresenceState|session_id: |def run_in_process|def _invoke_logged|def invoke\\b|def route\\b|def _dispatch|def place_served|def client_values_from_body|class ClientValues|SESSION_CALLS\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\bsweep\\(|\\bsweep_due\\(|needs_config|NEEDS_CONFIG in /Users/manta/source/repos/manta/amoeba"
  - "grep request_open_ttl_hours|session_stale_seconds|said_keep_days|prune_after_days|session_heartbeat_seconds|notify_poll_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep _fields|_ALLOWED_FROM|_RESULT\\b|def _problem|AssertionError|def render_reply|class ReplyResult|request: |not_applicable|not_addressee|unknown_request in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\broute\\(|HERE_KEY\\s*=|HEADER_HERE|\"here\"|def serve_mcp|def mcp\\b|def contained_popen|def two_machine_hub|def message_placed|machine_rules|class TickEntry|kind: MessageKind|class ClientValues|class PresenceState|session_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_pause.py"
  - "grep HERE_KEY|BODY_HERE|body key|\"here\"|\"runs\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def serve_mcp|def mcp\\(|def contained_popen|def two_machine_hub|def message_placed|machine_rules|class ClientHome in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep machine_rules|class TickEntry|def render_reply|choices=|ReplyAction|STORE_TABLES: Final|\\(\"sessions\"|\\(\"messages\"|\\(\"deliveries\"|\\(\"said_records\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep machine_rules in /Users/manta/source/repos/manta/amoeba"
  - "grep CHECK|IN \\(|def _check|re\\.|def test_ in /Users/manta/source/repos/manta/amoeba/tests/store/test_vocabulary_pinning.py"
  - "grep def text\\(|def optional_text\\(|raise in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/row_values.py"
  - "grep write_to_session|write to a session|user message|page call|PAGE_CALLS|exception|kinds with a machine|machine filter in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture"
  - "grep send_pending|wake_wanted|SET_WAKE_MARK|set_wake_mark|def mark_wake in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/wakes.py"
  - "grep member_high_seq\\(|push_rows_after\\(|deliveries_since\\(|highest_assigned_seq\\(|received_notes\\(|write_delivery\\(|insert_request\\(|insert_note\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep restore|backup|pre-migration|def main|add_parser|subparsers in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep SAID_NOTICE|QUOTED_DATA_NOTICE|def is_session_id|SESSION_LIST_LIMIT|REQUEST_ID_PATTERN|bounded_text\\(|def bounded_text in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SAID_NOTICE\\b.*=|SAID_NOTICE: Final|NonBlankText\\s*= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep mirrored|REASON|every column|COLUMN_REASONS|column_reason in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep test_schema_holds_no_mirrored_state|no_mirrored in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep HERE_BODY_KEY|HERE_KEY|RUNS_BODY_KEY|RUNS_KEY in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep inbox|allowed|ALLOWED|tools|list in /Users/manta/source/repos/manta/amoeba/tests/live/channels/world.py"
  - "grep \"[a-z]+:[0-9a-z]+\"|user:|colon|RequestId|malformed in /Users/manta/source/repos/manta/amoeba/tests/operations"
  - "grep def test_.*(said|kind|note|request).* in /Users/manta/source/repos/manta/amoeba/tests/operations/test_message_models.py"
  - "list_files src/amoeba/{operations/attached_said*.py,store/sql_said.py,store/sql_sessions.py,operations/served_runners.py,operations/page_calls.py,hub/view_calls.py,cli/view_local.py,operations/steps/models_said.py,store/sessions.py,mcp/presence.py,mcp/tick.py,operations/caller.py,hub/call_sessions.py,operation\u2026 in ."
  - "grep attached_said in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep test_session_cli|test_session_view|test_needs_you\\.py|test_activity|seed_every_event|test_inbox_user|test_user_message in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep def attached_said in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/said.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"answer\"|'answer'|action.*malformed|not_a_valid|invalid.*action|ReplyAction in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep set_wake_mark\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep inbox in /Users/manta/source/repos/manta/amoeba/tests/hub"
  - "grep no config|without config|missing config|config.yaml|needs_config|load_config in /Users/manta/source/repos/manta/amoeba/tests/hub"
  - "grep no config|without config|missing config|config\\.yaml.*(missing|absent|not)|(missing|absent|no) config in /Users/manta/source/repos/manta/amoeba/tests/hub"
sectionsInDocument: 17
sectionsCovered: 17
effort: xhigh
turns: 99
promptTokens: 8791087
cachedTokens: 8483998
cacheWriteTokens: 306995
completionTokens: 173236
durationSeconds: 742.3
costUsd: 1.048294
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: convention
    summary: "Success line of 13.3 has no checkbox"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:357"
  - id: F002
    severity: concern
    category: verification
    summary: "Page fixtures and Zod schemas change in 9.3, 10.3 and 11.4, which the checks never validate"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:288-313"
  - id: F003
    severity: concern
    category: scope
    summary: "Section 12 is too large for one task"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:318"
  - id: F004
    severity: concern
    category: scope
    summary: "The file is overweight for one slice and restates the design"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md"
  - id: F005
    severity: note
    category: coverage
    summary: "Two new test files are named as if they already exist"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:270"
  - id: F006
    severity: note
    category: spec-clarity
    summary: "Inbox's message limit is not specified"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:129"
  - id: F007
    severity: note
    category: coverage
    summary: "`SET_WAKE_MARK` is a request query that 3.3 does not limit"
    location: "src/amoeba/store/sql_wakes.py:98"
  - id: F008
    severity: note
    category: coverage
    summary: "5.6's signature change reaches test callers the task does not name"
    location: "src/amoeba/store/machines.py:284"
  - id: F009
    severity: note
    category: coverage
    summary: "`test_schema_holds_no_mirrored_state.py` needs a reason for each new column and is not named"
    location: "tests/store/test_schema_holds_no_mirrored_state.py"
  - id: F010
    severity: note
    category: reference
    summary: "2.3 names `attached_said` as if it were a module"
    location: "src/amoeba/operations/said.py:99"
  - id: F011
    severity: note
    category: structure
    summary: "The near-300-line list omits `wiring.py`, which 6.1 touches"
    location: "src/amoeba/wiring.py"
  - id: F012
    severity: note
    category: vocabulary
    summary: "`Message.kind` still admits `user` after 1.2"
    location: "src/amoeba/store/messages.py:36"
  - id: F013
    severity: pass
    category: verification
    summary: "Migration rebuild procedure and the foreign-key handling match the code"
    location: "src/amoeba/store/migrations.py:121-156"
  - id: F014
    severity: pass
    category: ci
    summary: "The CI gate for the load test is explicit and pinned"
    location: ".github/workflows/ci.yml:39-40"
---

# Review: tasks — slice 386

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Success line of 13.3 has no checkbox

Every other item and sub-item in the task sections is a `- [ ]` checkbox. Line 357 is a bare `- Success: ...` bullet under 13.3. The process checks off only checkbox items, so this success gate would never be checked off.

### [CONCERN] Page fixtures and Zod schemas change in 9.3, 10.3 and 11.4, which the checks never validate

The rule at line 68 requires a changed result's fixtures, Zod schema and contract doc to change in the same task. 9.3 (line 288), 10.3 (line 298) and 11.4 (line 313) each change `page/` fixtures and schemas. Their Success lines say only "checks pass". The Checks rule at line 66 adds the `pnpm` commands only "for page tasks", and these sections are not page tasks. A Zod break at the commits for sections 9, 10 and 11 would go unseen until section 12. Add the four `pnpm` commands to those three Success lines.

### [CONCERN] Section 12 is too large for one task

Section 12 has nine items at effort 4, covering the fixtures, one message component, a stateful send box, the session page, and the needs-you and activity pages, in two commits. 12.4 and 12.5 alone carry several behaviours: the send key, the in-memory draft kept per session, key regeneration when text changes, and the timed "may have been sent" state. Split 12.4 and 12.5 into their own section, and move 12.8 and 12.9 with the needs-you work in section 9.

### [CONCERN] The file is overweight for one slice and restates the design

The file has about 81 items in 15 sections and 21 `**Commit**` markers. Line 45 says tasks "point at [the design] and do not repeat it", but many items restate design decisions in full (for example 3.3, 5.1, 7.6, 8.2 and 12.4). Cuts that keep every success criterion and test case covered:
- Fold 1.2 (a single vocabulary line) into 1.3.
- Merge 9 and 10, which are each three items over the same `UserMessageView` readers.
- Move 14.2 (run the existing live tiers) into 15.3.
- Replace restated rules with decision references (D3, D4, D6) and keep only the non-obvious details: the check order in 7.7, the `replaces` rules in 8.2, and the no-strip text rule.

### [NOTE] Two new test files are named as if they already exist

`tests/test_page_only_calls.py` (8.7) and `tests/cli/test_session_cli.py` (10.3) are not on main, and no 380 to 385 task file creates them. Each should say "create".

### [NOTE] Inbox's message limit is not specified

3.1 gives `user_messages_of_session(transaction, session_id, limit)` a `limit`. 7.2 (line 212) says `inbox` shows "all that the store keeps". The task never says what `inbox` passes. Make `limit` optional and state that `inbox` passes none; `session` (10.1) passes `SESSION_LIST_LIMIT`.

### [NOTE] `SET_WAKE_MARK` is a request query that 3.3 does not limit

The design says every query on requests takes `kind = 'request'`. 3.3 changes only `SELECT_HELD_WORK`. `SET_WAKE_MARK` is safe today because both its callers, `send_write.py` lines 115 and 208, pass a request id. Say so in 3.3, or add the kind filter.

### [NOTE] 5.6's signature change reaches test callers the task does not name

`remove_machine` gains `now`. Its callers are `tests/store/test_machines.py:153,167`, `tests/store/test_machine_invites.py:160`, `tests/store/test_migration_014.py:187` and `tests/hub/test_handle_call.py:285`. The mechanical-update rule covers them, but 5.6 should name them.

### [NOTE] `test_schema_holds_no_mirrored_state.py` needs a reason for each new column and is not named

This test on main pins every `(table, column)` to a reason group. The new columns `messages.to_session`, `messages.to_machine`, `messages.question`, `said_records.source` and `deliveries.session_id` each need a group. 1.8 should name the test and the group.

### [NOTE] 2.3 names `attached_said` as if it were a module

`attached_said` is a function in `operations/said.py`. No `operations/attached_said*.py` exists.

### [NOTE] The near-300-line list omits `wiring.py`, which 6.1 touches

`wiring.py` is 304 lines already. 6.1 adds keyword parameters to `invoke`, `_dispatch` and `route` in it, and 6.2 touches `served.py` (252 lines). The rule's list names `mcp/server.py`, `send_write.py` and `cli/render/messages.py` only. Direct new code in 6.1 and 6.2 to a new module.

### [NOTE] `Message.kind` still admits `user` after 1.2

`message_from_row` reads `kind` through `MessageKind`, which gains `USER` in 1.2. 1.5 says `Message` keeps meaning a request or note, but nothing narrows the type. Narrow it, or state that `get_message` is the only guard.

### [PASS] Migration rebuild procedure and the foreign-key handling match the code

The rebuild in 1.3 and 1.4 follows `013` and `018`. `migrate` turns foreign keys off, runs `foreign_key_check` before commit, and turns them back on. `messages` has 22 columns at schema 18, as 1.3 and the Context Summary say. `said_records` has the constraints and indexes 1.4 carries.

### [PASS] The CI gate for the load test is explicit and pinned

The `Tests` step runs bare `uv run pytest`, and `tests/test_ci_gates_load.py` pins that step and `addopts`. 13.3's statement that CI gates the load test through this step is therefore accurate. No new CI task is needed.

### Run Digest

- Response length: 26875 chars
- Response is newline-free: no
- Tool calls made: 98
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 99
- Tokens — prompt / cached / cache write / completion / reasoning: 8791087 / 8483998 / 306995 / 173236 / not computed
- Duration: 742.3 s
- Cost: $1.05 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 14
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 14
- Finding-shaped matches — surviving validation: 14

## Resolution

- Finding 1: rejected. The line is `- [ ] Success: ...`, with a checkbox, in the reviewed file and now (15.3's section).
- Finding 2: changed. The Checks rule now asks for the four `pnpm` commands in every task that changes a file under `page/`, and names sections 2 and 9 to 11.
- Finding 3: changed in part. The page is now three sections, each with its own commit: one message (12), the box and the session's page (13), "Needs you" and Activity (14). Later sections moved up by two. The "Needs you" page work stays after section 13 and did not move to section 9, because it uses the message and the box built in 12 and 13.
- Finding 4: changed in part. 7.2, 8.5, 10.1, 11.2, 13.1 and 14.1 now point at the design where they repeated it, and the run of the existing live tests moved to 17.3. 1.2 stays apart from 1.3 (different files), and 9 stays apart from 10 (two operations, each with its own tests and contract). The file is 390 lines, under the guide's 450.
- Finding 5: no change. 382's task file creates `tests/cli/test_session_cli.py`. Nothing in 8.7 says `tests/test_page_only_calls.py` exists.
- Finding 6: changed. 3.1 says that `limit` none gives all of them, which is what `inbox` needs.
- Finding 7: no change. The code facts already say that `SET_WAKE_MARK` is only given a request's id.
- Finding 8: no change. The rule on existing tests covers callers of a changed signature.
- Finding 9: no change. The rule on existing tests covers pinned sets.
- Finding 10: no change. 2.3 names `attached_said` as the function it is, beside the module it names by path.
- Finding 11: changed. The rule's list now has `wiring.py`.
- Finding 12: no change. `get_message` leaves `user` rows out, and `message_from_row` refuses one in any case, since its sender is null.
- Finding 13: no change needed (pass).
- Finding 14: no change needed (pass).
