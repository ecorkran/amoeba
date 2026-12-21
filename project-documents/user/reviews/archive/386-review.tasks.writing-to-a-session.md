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
reviewedSha: fe502ea7c5593a4a8403fb9dd3dd3af8da3afe91
reviewedBlob: 28a65964fefde9c23b4d13b7c503f49af01d7e23
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 82
injected:
  - key: input
    path: "project-documents/user/tasks/386-tasks.writing-to-a-session.md"
    chars: 45988
    sha256: 11e1786d17395072fbb9c7e1778af8d11c6eef14f3e1d3abe77aefa7f7149235
    whole: true
  - key: against
    path: "project-documents/user/slices/386-slice.writing-to-a-session.md"
    chars: 42400
    sha256: 197774a314a0cbe6d635502877e2e0af891fa91e4675a0a0568529c1ea74e309
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/store/messages.py"
  - "src/amoeba/store/sql_local_work.py"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/sql_wakes.py"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/operations/reply.py"
  - "src/amoeba/operations/message_models.py"
  - "src/amoeba/cli/render/messages.py"
  - "src/amoeba/store/said.py"
  - "src/amoeba/operations/said_models.py"
  - "src/amoeba/operations/release_fields.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/adoption_load.py"
  - "src/amoeba/hub/admin.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/store/push_reads.py"
  - "src/amoeba/mcp/channel_event.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/store/message_transitions.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/wiring.py"
searches:
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _TERMINAL\\b|SELECT_HELD_WORK|def get_message\\b|SET_WAKE_MARK in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION|EXPECTED_SCHEMA|SCHEMA_VERSION in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^(DOOR_VERSION|EXPECTED_SCHEMA_VERSION)\\b|EXPECTED_SCHEMA_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep (FROM|JOIN|UPDATE|INTO) messages\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/store/test_*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/operations/test_*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/{browser,load,hub,mcp_server,cli,live}/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|test_door_load|schema_23|test_schema_23_start|DOOR_VERSION|EXPECTED_SCHEMA_VERSION|024_|023_|022_ in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION|schema_23|test_schema_2[34]_start|MAX_TICK_SECONDS|test_door_load|024_|EXPECTED_SCHEMA|tests/browser|test_page_fixtures|test_page_only_calls|view_calls in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep DOOR_VERSION|schema_23|test_schema_2[34]_start|MAX_TICK_SECONDS|test_door_load|024_|EXPECTED_SCHEMA|tests/browser|test_page_fixtures|test_page_only_calls|view_calls in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep messages_owner_required|wake_wanted_at|ADD COLUMN|foreign_key|foreign_keys|foreign_key_check|sqlite_sequence in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep class ReplyAction|_ALLOWED_FROM|_RESULT\\b|def _fields|def _problem|def _action_rules|class ReplyRequest|class SendRequest|class CancelRequest|kind: MessageKind|RequestId\\b|def render_reply|AssertionError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def sweep\\b|def sweep_due\\b|prune_after_days|def sweep_|session_stale_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep message_sweep\\.(sweep|sweep_due)|\\bsweep_due\\(|\\bsweep\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_RESULT_LENGTH\\s*[:=]|MAX_REASON_LENGTH\\s*[:=]|def bounded_text|MAX_ID_LENGTH\\s*[:=]|def NonBlankText|NonBlankText\\s*=|SaidNumber\\s*=|SAID_NOTICE|QUOTED_DATA_NOTICE\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep INDEXED BY|request_ended|user_said|def .*sql_activity|ActivityKind|class Source|Source\\b.*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep INDEXED BY|no query solution|request_ended|message_ended|messages_|said_records_written|written_at|_TERMINAL|user_said|source = 'session'|PARTIAL|partial in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/384-tasks.activity.md"
  - "grep def push_rows_after|class PushRow|def member_high_seq|def deliveries_since|def write_delivery|def received_notes|class EventRow|class TickEntry|def _entry|def session_tick|def write_behind_session|def session_end|def _refresh|def remove_machine|def rm_machine|DELETE_COPY_RUNTIME|def acting\\b|def cal\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep remove_machine\\(|write_behind_row\\(|write_behind_session\\(|delete_session\\(|upsert_session\\(|prune_stale_sessions\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep def differs_from_hub|def LIVE_SESSION|LIVE_SESSION\\s*[:=]|SessionOfAnotherMachineError|def live_|def is_live in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class PresenceState|session_id\\b.*=|def run_in_process|def _invoke_logged|def invoke\\b|def route\\b|def _dispatch|def place_served|class ClientValues|def client_values_from_body|SESSION_CALLS\\s*[:=]|\"here\"|HERE_KEY|BODY_KEY_HERE|def gather in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/server.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/send_write.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/messages.py"
  - "grep INSTRUCTIONS|instructions= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep needs_config|NEEDS_CONFIG|SERVED\\s*[:=]|SERVED_OPERATIONS\\s*[:=]|OperationName\\.INBOX|\"inbox\"|INBOX\\b.*=|def gather_inbox|def inbox\\b|def _inbox in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep needs_config|needs config|session_stale_seconds in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep needs_config|OperationName\\.INBOX|\"inbox\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def cancel_member_requests|def prune_oldest_finished_from|RENAME_SAID_MACHINE\\s*[:=]|def remove_machine|CANCEL_MEMBER|SELECT_OPEN_FOR_MEMBER|def close_machine_work|LIVE_REQUEST\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep needs_config in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {tests/operations/message_placed.py,tests/operations/session_steps_rig.py,tests/wire/test_times.py,tests/hub/test_view_calls.py,tests/hub/test_view_routes.py,tests/test_page_only_calls.py,tests/store/schema_*.py,tests/hub/test_schema_2*_start.py,tests/live/channels/world.py,scripts/update_live.py,do\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep def serve_mcp|def mcp\\b|def contained_popen|ALLOWED|allowed_tools|allow.*inbox|\\\"list\\\"\\]|\\{\\\"inbox\\\", \\\"list\\\"\\}|frozenset\\(\\{\"inbox\"|\\\"inbox\\\", \\\"list\\\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep get_message\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\.machine\\b|\\.directory\\b|\\.project_id\\b|record\\.session_id|said\\.(machine|directory|project_id|session_id) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep said in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/send_write.py"
  - "grep DELETE FROM sessions|DELETE_SESSION\\b|DELETE_MACHINE_SESSIONS|DELETE_COPY_RUNTIME|PRUNE_STALE|prune_stale_sessions\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 200|question_cut|text_cut in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep MAX_WAITING|WAITING_MAX|waiting.*characters|waiting_line|SESSION_WAITING in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep messages|RequestState|said_records|def text\\(|def optional_text\\(|raise in /Users/manta/source/repos/manta/amoeba/tests/store/test_vocabulary_pinning.py"
  - "grep ^def text\\(|^def optional_text\\(|^def integer\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/row_values.py"
  - "grep def call_tool|def _run\\b|async def _run|route\\(|def run_page_write|run_page_write\\(name|def run_in_process in /Users/manta/source/repos/manta/amoeba"
  - "grep complete slice in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "grep slice (26[0-9]|27[01])\\b|merge.*slice in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "grep written_at in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep ^\\| `messages` \\||state_changed_at in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/384-slice.activity.md"
  - "grep \\.acting\\(|owner_for\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
sectionsInDocument: 17
sectionsCovered: 17
effort: xhigh
turns: 83
promptTokens: 7035260
cachedTokens: 6758012
cacheWriteTokens: 277164
completionTokens: 172878
durationSeconds: 733.7
costUsd: 0.930904
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: schema-migration
    summary: "Rebuilds omit the NOT NULL relaxations and the said_records owner trigger"
    location: "src/amoeba/store/schema/018_said_records.sql:13"
  - id: F002
    severity: concern
    category: wiring
    summary: "session is not marked needs_config"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:283"
  - id: F003
    severity: concern
    category: wiring
    summary: "Config flags for write_to_session and cancel_message are not stated"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:242"
  - id: F004
    severity: concern
    category: logic
    summary: "The refused-tick close has no stated condition"
    location: "src/amoeba/store/sql_sessions.py:15"
  - id: F005
    severity: concern
    category: authorization
    summary: "A refused tick from one machine can close another machine's messages"
    location: "src/amoeba/hub/call_sessions.py:103"
  - id: F006
    severity: concern
    category: validation
    summary: "The 200-character limit on question is not carried"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:243"
  - id: F007
    severity: concern
    category: task-size
    summary: "Section 7 is too large for one commit"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:208"
  - id: F008
    severity: note
    category: wiring
    summary: "Adoption's `_prepare` has no clock"
    location: "src/amoeba/hub/adoption_load.py:108"
  - id: F009
    severity: note
    category: consistency
    summary: "The design names the 384 load case; the task correctly uses 385's"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:378"
  - id: F010
    severity: note
    category: code-structure
    summary: "Where the new instructions paragraph goes is not named"
    location: "src/amoeba/mcp/server.py:58"
  - id: F011
    severity: note
    category: schema
    summary: "record_page_words must write both cut flags"
    location: "src/amoeba/store/schema/018_said_records.sql:19"
  - id: F012
    severity: note
    category: validation
    summary: "Answer text is stripped by the shared bounded_text helper"
    location: "src/amoeba/operations/message_models.py:65"
---

# Review: tasks — slice 386

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Rebuilds omit the NOT NULL relaxations and the said_records owner trigger

`018` declares `session_id`, `machine` and `directory` NOT NULL (lines 13, 15, 17). `006_messages.sql` declares `from_member` and `subject` NOT NULL (lines 15, 20). The design's Database section says these may be null for the new rows (design lines 308, 314). Task 1.3 (line 87) names "the wider kind and state" and 1.4 (line 89) names "source and its check", but neither says to drop the NOT NULLs. Followed literally, `record_page_words` (2.1, line 108) and `insert_user_message` (3.1, line 128) fail on their first insert, so the page-record and user-row tests in 1.6 and 2.2 cannot pass. Task 1.4 also does not name `said_records_owner_required` (018:28), which the design requires to be carried. Name the nullability changes and the trigger in 1.3 and 1.4.

### [CONCERN] session is not marked needs_config

Design line 166 says `inbox`, `session` and `activity` each become `needs_config`, and their runners receive the config. Task 7.2 (line 211) covers `inbox` and 11.2 (line 294) covers `activity`. Task 10.1 (lines 283–284) covers neither the flag nor the runner. The 381 and 382 task files mark no session operation `needs_config`. The `writing` value depends on `session_stale_seconds` through LIVE_SESSION, so without the flag the runner has no config, and the stale and expired cases in 10.3 cannot be met. Add the flag and the runner change to 10.1.

### [CONCERN] Config flags for write_to_session and cancel_message are not stated

Design D1 (line 127) says an entry can hold whether it needs the config, "and these two do". Task 8.1 (line 242) says the config loads "when the entry says so" but never says which entries say so. Tasks 8.2 and 8.5 do not mention config. Both calls read the effective state, which needs `session_stale_seconds` (3.2, line 131): `replaces` in 8.2 and the open-or-undelivered check in 8.5. An entry without the flag gives them no config. Name both entries as config-needing in 8.1.

### [CONCERN] The refused-tick close has no stated condition

`LIVE_SESSION` is `heartbeat_at > ? AND door_version IS NOT NULL`, so a behind row still counts as live. Task 5.1 (line 164) defines `close_undelivered_of(transaction, session_id, now)` with no condition, and 5.4 (line 170) says only "write_behind_session, by session id". Design line 168 says the refused tick closes its open messages by session id in the same transaction. If the implementer reuses `close_undelivered`'s rule (no row, or not live), a behind session's messages stay open and never reach "Needs you", which is the dead end D4 names. State the condition (every open message to that session id) and the placement (after the row is written, in the same transaction).

### [CONCERN] A refused tick from one machine can close another machine's messages

`write_behind_row` catches `SessionOfAnotherMachineError` and returns with nothing written (lines 103–106). A close "by session id" with no machine or member filter, placed before the upsert or in the caller, would close open messages of a session that belongs to another machine when this machine's tick is refused. No test covers it: 5.5 (lines 171–175) tests only the door-version case. Require the close to run only after the write succeeds for this machine and member, and add a test that another machine's refused tick leaves the messages open.

### [CONCERN] The 200-character limit on question is not carried

Design line 254 says `question` is "at most 200 characters (381's limit), or null". Task 8.2 (lines 243–246) gives only the `replaces` rule, and 8.3 (lines 247–250) has no 200-character case. 381's limit is a clean-and-cut rule for the waiting line (381 task file line 129: cut to 200 with `…`), not a refusal, and the design does not say which applies here. Decide refused (`malformed`) or cut, write the choice into 8.2, and test 200 and 201. Without a limit, a question of any length is stored in `messages.question` and `said_records.question`.

### [CONCERN] Section 7 is too large for one commit

Section 7 covers inbox reads, the reply answer and its user-message path, a new rendering module, the server instructions, DOOR_VERSION 10 and the contract docs. It touches inbox, reply, message models and results, rendering, tool descriptions and server instructions, and it has one commit marker at line 238. Split it into 7a (7.1–7.3, inbox) and 7b (7.4–7.6, reply), each with its own commit marker, so each commit is a working, tested point.

### [NOTE] Adoption's `_prepare` has no clock

Task 5.10 (line 187) says `_prepare` runs `close_undelivered` after the copy's sessions are deleted. `_prepare` takes `loaded_at: str` (line 114), not a clock, and `close_undelivered` takes `now` (5.1, line 164). Name which time it uses.

### [NOTE] The design names the 384 load case; the task correctly uses 385's

Design line 378 says "384's load case". Task 13.3 (line 342) builds on 385's case, which is correct because 385 extended it (385 task file line 260). Update the design line to match, per the small-conflict rule.

### [NOTE] Where the new instructions paragraph goes is not named

`INSTRUCTIONS` is at `mcp/server.py:58`, and the file is 298 lines. Task 6.1 (line 196) edits the file and 7.9 (line 233) adds a paragraph to the instructions. The rule at line 73 requires new code in a new module when a file is near 300, but 7.9 does not name one. Name the module.

### [NOTE] record_page_words must write both cut flags

`text_cut` and `question_cut` are NOT NULL with `CHECK (… IN (0, 1))` (lines 19, 21). Task 2.1 (line 108) does not list them for `record_page_words`. Page text is never cut and a question is at most 200 characters, so both are 0. Say so in 2.1.

### [NOTE] Answer text is stripped by the shared bounded_text helper

`_ReplyText` is `bounded_text(MAX_RESULT_LENGTH)` (line 65), and `bounded_text` strips whitespace (`release_fields.py:25`). Task 7.4 (line 221) says "1 to 4,000 characters and not blank" for an answer, and 8.2 keeps page text as typed. The design does not choose for answers. Pick one in 7.4; as written, an answer with leading spaces is stored stripped.

### Run Digest

- Response length: 25594 chars
- Response is newline-free: no
- Tool calls made: 82
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 83
- Tokens — prompt / cached / cache write / completion / reasoning: 7035260 / 6758012 / 277164 / 172878 / not computed
- Duration: 733.7 s
- Cost: $0.93 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 12
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 12
- Finding-shaped matches — surviving validation: 12
