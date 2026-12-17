---
docType: review
layer: project
reviewType: slice
slice: writing-to-a-session
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/386-slice.writing-to-a-session.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: ac9d28c431d5c8de0015367924706c37990f0502
reviewedBlob: c336388e54f564e4f46682be6e3b5ba5eeb7e63c
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 80
injected:
  - key: input
    path: "project-documents/user/slices/386-slice.writing-to-a-session.md"
    chars: 37946
    sha256: 599b9034b4750d859abeeed0931c8aa0e14e716b02a8cd2a67269065552404f2
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 34385
    sha256: 7fd13c27e15f9f3b6b3e1fa09e26cfb4a69dd0122aab7548836db574ec34bdd7
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/operations/steps/begin.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/store/push_reads.py"
  - "src/amoeba/mcp/channel_event.py"
  - "src/amoeba/store/message_transitions.py"
  - "src/amoeba/store/said.py"
  - "tests/test_json_unchanged_269.py"
  - "src/amoeba/operations/inbox.py"
  - "src/amoeba/mcp/tools.py"
  - "src/amoeba/operations/said.py"
  - "src/amoeba/wire/times.py"
  - "project-documents/user/slices/380-slice.browser-door.md"
  - "project-documents/user/slices/381-slice.session-report.md"
  - "project-documents/user/slices/384-slice.activity.md"
  - "tests/test_contract_docs.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "project-documents/user/slices/383-slice.needs-you.md"
  - "src/amoeba/operations/message_models.py"
  - "src/amoeba/operations/reply.py"
searches:
  - "list_files **/store/schema/*.sql in ."
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*= in ."
  - "grep LIVE_SESSION|PAGE_CALLS|page_calls|class OperationName|SERVED_OPERATIONS\\s*=|STEP_CALLS\\s*= in ."
  - "list_files project-documents/user/slices/38*.md in ."
  - "grep LIVE_SESSION\\b|def sweep|def sweep_due|class SaidRecord|owner_for|needs_config|not_served|QUOTED_DATA_NOTICE|MAX_TICK_SECONDS|MAX_GAP_SECONDS|session_stale_seconds|said_keep_days|prune_after_days|request_open_ttl_hours in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION|MAX_TICK_SECONDS|MAX_GAP_SECONDS|PAGE_CALLS|LIVE_SESSION|sweep_due|OperationName in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep LIVE_SESSION|def prune_stale_sessions|def sweep_due|DOOR_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep to_machine|ON messages|messages_owner|TRIGGER .*messages|ALTER TABLE messages|ALTER TABLE deliveries|CREATE TABLE sessions|ALTER TABLE sessions|push_confirmed in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def _entry|MessageKind\\.|counterparty|class EventRow|class PushRow|class TickEntry|def push_rows_after|None in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/channel_event.py"
  - "grep class PushRow|class TickEntry|class EventRow|counterparty|class SessionTickRequest|here: in /Users/manta/source/repos/manta/amoeba"
  - "grep sweep_messages|expires_at|def effective|def _state_now|expired_at_read in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep SELECT_PUSH_ROWS_AFTER|SELECT_MEMBER_HIGH_SEQ|SELECT_DUE_REQUESTS|SELECT_SWEEP_DUE|DELETE_PRUNABLE_REQUESTS in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_messages.py"
  - "grep class PushRow|class TickEntry|class SessionTickRequest|here: |session_id: str|class SessionEndRequest in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep INBOX|SAID|NEEDS_YOU|SESSION|ACTIVITY|CANCEL|REPLY in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served.py"
  - "grep FROM messages|UPDATE messages|JOIN messages|messages WHERE|messages\\b.*to_member|from messages in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^(LIVE_REQUEST|PRUNABLE_REQUEST|PRUNABLE_NOTE|_NOTE|_TERMINAL|_MESSAGE_COLUMNS)\\b.* in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_messages.py"
  - "grep def cancel_member_requests|def close_|def prune_stale|cancel_member_requests\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/**/{needs_you*,session_view*,page_calls*,user_message*,write_to_session*,cancel_message*,activity*,said.py,sql_said.py,said_models.py,wiring_steps.py,adoption.py,message_models.py,message_results.py,registration_messages.py,message_tools.py,in_process.py,served_runners.py,served_types.py,\u2026 in ."
  - "list_files {tests/store/test_vocabulary_pinning.py,tests/store/test_message_sweep.py,tests/operations/test_inbox.py,tests/operations/test_request_state_exits.py,tests/live/waking/test_waking_live.py,tests/store/test_push_reads.py,tests/store/test_deliveries.py,tests/store/test_said.py,tests/wire/test_times.py,\u2026 in ."
  - "grep DELETE FROM sessions|delete_session|sessions WHERE|machine_id = \\? in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep DELETE_SESSIONS_OF_MACHINE|DELETE FROM sessions WHERE machine_id|SELECT_MACHINE_NAME|sql_machines\\.[A-Z_]+|^[A-Z_]+: Final = \\(?$ in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep class (MessageKind|DeliveryEvent|RequestState|SaidSource|MessageRejection|RejectCode)|NOTE = |REQUEST = |OPEN =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/vocabulary.py"
  - "grep DELETE_MACHINE_SESSIONS|def effective_state|def remove_machine|def delete_machine in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep here|session_id|arguments|\\*\\* in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/in_process.py"
  - "grep session_id|here|def call_tool|def _body|arguments in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/server.py"
  - "grep baseline|needs_you|BASELINE_DIR\\s*= in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def prepare_arguments|def input_schema|extra=|forbid|setdefault|\\*\\*arguments|dict\\(arguments|pop\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep BASELINE_DIR\\s*=|BASELINE_DIR:|needs_you in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep needs|session|messages in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269"
  - "grep def open_store|def read|def acting|owner_for|def owner in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep class .*Action|ACCEPT|DECLINE|DONE|\\bANSWER\\b|action:|action:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/message_models.py"
  - "grep machine|directory|project_id|session_id|class SaidRecordView|class .*View in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/said_models.py"
  - "grep messages|said_records|to_machine|machine in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep AMOEBA_HOME|\"amoeba-mcp\"|amoeba-mcp\\s*=|amoeba = |scripts in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {scripts/update_live.py,docs/hub-setup.md,docs/store-contract.md,docs/mcp-server.md,docs/cli-contract.md,page/package.json,page/src/message,tests/live/channels,tests/browser} in /Users/manta/source/repos/manta/amoeba"
  - "grep report_state|reported_at|PAGE_CALLS|owner_for|dev:fixtures|MAX_TICK_SECONDS|MAX_GAP_SECONDS|undelivered_message|PresenceState|needs_config|user_said|two indexes|024_|023_|025_|020_|021_|022_|019_ in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep order|needs_you.*kind|kind.*order|session.*then|ranked in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/383-slice.needs-you.md"
  - "grep session_end|SESSION_END|exit call|on_exit|EOF|finally in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep messages_|idx_|INDEX|index_list|sqlite_master in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep \\\"add\\\"|ADD\\b|add_parser|def add|\\\"init\\\"|INIT\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep pattern=|Field\\(|_ID_|id_problem|ID_PATTERN|VALID_ID|re\\.compile|colon|\":\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep session_id|gather_caller_always|def gather_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_steps.py"
  - "grep amoeba-request in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _ReplyText\\s*=|SAID_TEXT_MAX_CHARS\\s*[:=]|SAID_QUESTION_MAX_CHARS\\s*[:=]|def gather_caller_always|restore|Go back a version|project rm|DOOR_VERSION in /Users/manta/source/repos/manta/amoeba"
  - "grep --text|ReplyAction|add_reply|reply_parser|REPLY in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/registration_arguments.py"
  - "grep \"--text\"|\"--commit\"|REPLY\\.cli_name|ReplyAction in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep OperationName\\.(SAID|STATUS|SESSION|NEEDS_YOU|ACTIVITY|LIST)\\b|_SAID|\"said\"|\"status\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tools.py"
  - "grep class PresenceState|session_id: |client_process|identity in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/presence.py"
  - "grep class FrozenModel|extra=|model_validate|def reply\\(|def run_reply|def _caller|find_caller|get_message in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep class FrozenModel in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\bsweep\\(|\\bsweep_due\\(|import sweep|sweep_due in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files tests/live/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep \\bsweep\\(|\\bsweep_due\\(|sweep_messages|import .*sweep in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {src/amoeba/hub/adoption_load.py,src/amoeba/cli/render/attached_said.py,src/amoeba/cli/render/messages.py,src/amoeba/store/deliveries.py,src/amoeba/wiring_door.py,src/amoeba/wiring_gather.py,src/amoeba/store/notes.py,src/amoeba/store/machines.py,src/amoeba/operations/served.py,src/amoeba/operations/\u2026 in /Users/manta/source/repos/manta/amoeba"
sectionsInDocument: 38
sectionsCovered: 38
effort: xhigh
turns: 81
promptTokens: 5860621
cachedTokens: 5552907
cacheWriteTokens: 307654
completionTokens: 203320
durationSeconds: 864.0
costUsd: 0.966665
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: fail
    category: state-model
    summary: "Undelivered is defined as derived from the live session and also as sticky"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:150"
  - id: F002
    severity: concern
    category: integration
    summary: "The `reply` user branch fails validation before it runs"
    location: "src/amoeba/operations/reply.py:88"
  - id: F003
    severity: concern
    category: integration
    summary: "The page write cannot be recorded with the store as it stands"
    location: "src/amoeba/store/said.py:73"
  - id: F004
    severity: concern
    category: schema
    summary: "The migration rebuild leaves user rows unstorable"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:288"
  - id: F005
    severity: concern
    category: doc-accuracy
    summary: "`messages.to_machine` is described as an existing column"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:94"
  - id: F006
    severity: concern
    category: integration
    summary: "`answering` identifies the report by time, but reports have a `report_id`"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:180"
  - id: F007
    severity: concern
    category: integration
    summary: "`PAGE_CALLS` is defined differently from 380 and 383"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:123"
  - id: F008
    severity: concern
    category: boundary
    summary: "The page decides the send state itself"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:214"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F009
    severity: concern
    category: boundary
    summary: "Agents can read the PM's message text through more than `inbox`"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:125"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F010
    severity: concern
    category: integration
    summary: "Activity's filter rules are not met for `message`"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:209"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F011
    severity: concern
    category: failure-handling
    summary: "Sending again after no reply can send a second message"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:251"
  - id: F012
    severity: concern
    category: proportionality
    summary: "Overweight: three things to cut"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:180"
  - id: F013
    severity: note
    category: state-model
    summary: "Wake ordering decides whether test line 469 holds"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:469"
  - id: F014
    severity: note
    category: boundary
    summary: "Addressing omits the member check"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:143"
  - id: F015
    severity: note
    category: schema
    summary: "The machine id has no stored source"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:258"
  - id: F016
    severity: note
    category: failure-handling
    summary: "Closing runs in a separate step from row removal"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:153"
  - id: F017
    severity: note
    category: doc-accuracy
    summary: "Prerequisites omit the migration and door chain"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:72"
  - id: F018
    severity: note
    category: test-impact
    summary: "The captured-fixture change is misdescribed"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:367"
  - id: F019
    severity: note
    category: doc-accuracy
    summary: "The component table omits files and cites the wrong evidence"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:97"
  - id: F020
    severity: note
    category: doc-accuracy
    summary: "One text limit should be one constant"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:236"
  - id: F021
    severity: note
    category: doc-accuracy
    summary: "Walkthrough commands I could and could not confirm"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:374"
---

# Review: slice — slice 386

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Undelivered is defined as derived from the live session and also as sticky

Line 150 says a message "is undelivered exactly when its session leaves the board." Under that rule, a session that comes back is open again. Line 171 says the opposite: when a laptop wakes, "the message is not opened again," and the state table at lines 110–111 says undelivered ends only by cancel or by the same session answering. Line 152 offers reads of requests with expiry as the model, but expiry is one-way: `effective_state` (src/amoeba/store/messages.py:64) and the inbox docstring (src/amoeba/operations/inbox.py:4-5) only move a state forward. Stored undelivered is written only by the sweep (line 155) and by removal (line 153), so a read between a wake and the next tick or sweep can show `undelivered` or `open` depending on what ran first. Test line 469 ("still open") cannot hold under the derived rule. Decide one: (a) stored, set only by sweep and removal, and a returning session never reopens it, so line 150 changes; or (b) derived, with a stated rule for the return, so line 171 changes. Then align lines 197 (the `since` fallback) and 469 with that choice.

### [CONCERN] The `reply` user branch fails validation before it runs

Line 145 says an id starting with `user:` "is handled before any request is loaded." In `reply`, the document is validated at line 88, before `get_message` at line 106. `ReplyRequest.id` is `RequestId` (src/amoeba/operations/message_models.py:60-62, pattern at :57), which rejects `:`. So `reply user:1 answer` returns `malformed` at line 88 and never reaches the branch. Walkthrough step 4 and test line 462 depend on this path. Fix: state that the `user:` check runs before line 88, or give `reply`'s id a type that accepts `user:<n>`. Also `_action_rules` (message_models.py:189-204) must require text for `answer`, as line 269 says; today only decline and done do.

### [CONCERN] The page write cannot be recorded with the store as it stands

`record_said` takes its owner from `transaction.acting("said_records")` (line 73) and its machine from `acting_machine_name` (line 79). 383's design says `Transaction.acting` still raises for an owner (project-documents/user/slices/383-slice.needs-you.md:226). `_record` reads machine and directory with `text()` (lines 144–146), so a null value raises when the record is read back. Design line 178 needs one said row and one messages row in one transaction, but line 90 names `owner_for` only for deliveries. Fix: state that `record_said` and the user-row insert take `owner_for`, that a page record has no machine, and that `NewSaid`, `SaidRecord`, `_record` and `SaidRecordView` (src/amoeba/operations/said_models.py:97–102) accept null session, machine and directory.

### [CONCERN] The migration rebuild leaves user rows unstorable

Lines 288–290 list `kind`, `from_member`, `subject` and a third check form. They omit three column rules in src/amoeba/store/schema/006_messages.sql. The `state` CHECK (lines 22–25) accepts only the six request states, so `undelivered` and `answered` must be added. `depth INTEGER NOT NULL CHECK (depth >= 1)` (line 19) needs a value for a user row, which has no parent. `body TEXT NOT NULL` (line 21) needs either the text or nullability. As written, the first user insert fails.

### [CONCERN] `messages.to_machine` is described as an existing column

The Adoption row says "`messages.to_machine` is renamed with the laptop's machine, as `said_records.machine` is." No migration 001–018 adds `to_machine` to `messages`, and `RENAME_SAID_MACHINE` (src/amoeba/store/adoption.py:85) renames only `said_records`. Line 289 says the column is new. So adoption needs a new `UPDATE messages SET to_machine ...` statement, which test line 485 depends on. Fix the row and name the statement.

### [CONCERN] `answering` identifies the report by time, but reports have a `report_id`

Lines 180, 237 and 243 send and check the report's `reported_at`. 381's table keys a report by `report_id`, an autoincrement integer (project-documents/user/slices/381-slice.session-report.md:307). Its sample stamps `reported_at` to the second (line 280). If two waiting reports share a second, as a hook's and the tool's at one turn end can, the question recorded for a short answer can be the wrong line. Fix: send and check `report_id`. The proportionality finding below proposes a simpler alternative.

### [CONCERN] `PAGE_CALLS` is defined differently from 380 and 383

Line 123 says `PAGE_CALLS` holds the names "each with its request model and function," and that these names are not `OperationName` members. 380 says `PAGE_CALLS` "maps an operation's name to a test of its document" (project-documents/user/slices/380-slice.browser-door.md:206), and its walk at line 435 tests names against it. 383 says each entry says whether it writes (project-documents/user/slices/383-slice.needs-you.md:207). Neither allows a key that is not an `OperationName`, and neither entry has a request model and function. Fix: state the key type for the two non-command names and the entry shape, consistent with 380 and 383.

### [CONCERN] The page decides the send state itself

D8 decides three cases in the page from `push_confirmed_at` and the door version. The parent says "Nothing is computed only in the page" (380-arch.hub-view.md:57). The `session` result (line 273) gives only `messages` and `messages_more`, so the page has no operation value for push or door version. Fix: have `session` return the send state as a value, and let the page draw it.

### [CONCERN] Agents can read the PM's message text through more than `inbox`

The parent says "only that session's inbox and push show the message" (380-arch.hub-view.md:163). D1 says these calls are "readable everywhere: session, needs-you, activity and said." `status` and `said` are MCP tools (src/amoeba/mcp/tools.py:103, :215), and 382–384 add MCP forms of `session`, `needs_you` and `activity`. So an agent in any repo can read any session's message text through them. The plan requires `said` from another repo (project-documents/user/architecture/380-slices.hub-view.md:161), so `said` follows the plan and still conflicts with the parent. The exposure through `status`, `session` and `activity` is not in the plan's criteria. Fix: decide it on purpose, either restricting agents' reads of other sessions' text to `said`, or amending the parent line.

### [CONCERN] Activity's filter rules are not met for `message`

Line 209 puts a message on the machine filter. The parent lists the kinds that happen on a machine as wakes, session reports and recorded words, and says the others are left out when a machine is chosen (380-arch.hub-view.md:156). It also requires each kind to say which members a row belongs to (same line), and D7 gives none for `message_sent` or `message_ended`. Fix: add messages to the parent's list or exclude them, and state member = `to_member`, with program taken from that member as 384's table does.

### [CONCERN] Sending again after no reply can send a second message

When no reply comes, line 251 keeps the text and says the message may have been sent. It does not say whether Send re-enables. Line 324 turns Send off only while sending. A second press then sends a second open message, which the agent acts on. There is no idempotency key and no stated timeout. A slow hub or a phone makes this normal use. Fix: keep Send off until the next read settles whether the first send happened, or send a client-made key that the hub stores and checks.

### [CONCERN] Overweight: three things to cut

(a) Replace `answering` with the question text the page already shows. That removes the report lookup, the `malformed` case at line 243 and test line 479, and the identity problem above. The recorded question is the same line. (b) Drop the new `(state_changed_at, message_id)` index at line 291. 384's migration already has a partial index on those columns (project-documents/user/slices/384-slice.activity.md:302). Widening its predicate in the rebuild gives one index instead of two. (c) The 25-line client in lines 395–419 is test code. Name its fixture file and keep the commands.

### [NOTE] Wake ordering decides whether test line 469 holds

A sweep records undelivered by `LIVE_SESSION` (line 155). It runs from `reply` (src/amoeba/operations/reply.py:105), `status` (src/amoeba/operations/status.py:200) and the sends, and from `handle-pause` (src/amoeba/operations/steps/begin.py:101). The laptop's own refresh runs only on a tick and only when due (src/amoeba/operations/steps/session.py:61). A command that runs between wake and the next tick closes its own message. The window is one tick interval, so it is narrow. State the ordering in D4, or accept the occasional false entry.

### [NOTE] Addressing omits the member check

Line 143 names the session and the machine. Test line 458 expects a caller with another member's directory to see none of the user's messages, which also needs the member. A session can change member: `_due` treats a member change as a refresh (src/amoeba/operations/steps/session.py:46). Add "and member" to the rule.

### [NOTE] The machine id has no stored source

`UserMessageView.machine` is `{id, name}` (line 258). `to_machine` is text (line 289), and a removed machine has no id. Say the id comes from the session row, or drop it.

### [NOTE] Closing runs in a separate step from row removal

Line 153 says `close_undelivered` "runs after the row is gone." It can share the removal's transaction: `remove_machine` runs in one caller transaction (src/amoeba/store/machines.py:284–300), and `_refresh` is one write inside the step (src/amoeba/operations/steps/session.py:53–79). State that. Otherwise a crash between the two leaves an open message with no row, and the `since` fallback at line 197 (the session's heartbeat) has nothing to read.

### [NOTE] Prerequisites omit the migration and door chain

The code is at migrations 001–018 and `DOOR_VERSION` 7 (src/amoeba/wire/times.py:13). This design needs 019–024 and door 8 (from 381), and door 9 (from 383), in that order (380-slices.hub-view.md:178). Line 72 names only 025 and "383's 9." The migration runner refuses gaps (project-documents/user/reviews/archive/383-review.slice.needs-you.md:249), so name the chain.

### [NOTE] The captured-fixture change is misdescribed

`_expected` (tests/test_json_unchanged_269.py:51–59) only rewrites door versions. The captured status (tests/fixtures/before_269/status.json) has no `needs_you` key, so "adds `message: null` to each `needs_you` entry" changes nothing for these captures. The real change to that test comes from 383 adding `needs_you` to status. State what 386 changes, if anything.

### [NOTE] The component table omits files and cites the wrong evidence

The table omits src/amoeba/operations/served.py, where `needs_config` is set per operation (lines 142–144 for `inbox`), and src/amoeba/operations/said.py. Line 141 cites `wiring_steps.py` for the session-id check, but that file contains no `session_id`. Cite where the gatherers are, or drop the citation.

### [NOTE] One text limit should be one constant

The 4,000 limit appears for `write_to_session` text (line 236) and for answer text (line 269). `MAX_BODY_LENGTH` and `MAX_RESULT_LENGTH` in src/amoeba/operations/message_models.py:32 and :34 are both 4000. Reuse one.

### [NOTE] Walkthrough commands I could and could not confirm

Confirmed: `AMOEBA_HOME` (src/amoeba/config/home.py), the `amoeba-mcp` entry point (pyproject.toml:20), bare `amoeba add` (registration_arguments.py:88–103), `reply --text` (registration_messages.py:108), and `reply`'s choices, which come from `ReplyAction`, so `answer` appears there once added. Not yet present, as the design says: `page/`, `tests/browser`, `dev:fixtures` (380) and `activity --kind` (384). Not confirmed: `cf project rm`, an external tool.

### Run Digest

- Response length: 26481 chars
- Response is newline-free: no
- Tool calls made: 80
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 81
- Tokens — prompt / cached / cache write / completion / reasoning: 5860621 / 5552907 / 307654 / 203320 / not computed
- Duration: 864.0 s
- Cost: $0.97 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
