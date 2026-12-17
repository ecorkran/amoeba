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
reviewedSha: c6349b179a3be59cf19514eef69574d3c15f726e
reviewedBlob: 99f132df3c0fd4e7e43d493f8f413d36d41a78d5
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 59
injected:
  - key: input
    path: "project-documents/user/slices/386-slice.writing-to-a-session.md"
    chars: 35928
    sha256: 21e487fb572f5eb2b24273b495ff704863ce33454f5ebe3192894e495c9e8423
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
  - "src/amoeba/wire/times.py"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/schema/013_local_work.sql"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/mcp/presence.py"
  - "src/amoeba/mcp/presence_task.py"
  - "src/amoeba/operations/inbox.py"
  - "src/amoeba/operations/reply.py"
  - "src/amoeba/mcp/channel_event.py"
  - "src/amoeba/store/push_reads.py"
  - "src/amoeba/store/deliveries.py"
  - "tests/test_json_unchanged_269.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/operations/quoted_data.py"
  - "tests/test_contract_docs.py"
  - "tests/store/test_vocabulary_pinning.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/store/message_transitions.py"
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/operations/reject_codes.py"
  - "src/amoeba/store/messages.py"
  - "src/amoeba/operations/served_runners.py"
searches:
  - "list_files project-documents/user/slices/38*.md in ."
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*=|LIVE_SESSION|PAGE_CALLS|class SaidSource|class MessageKind|def owner_for|class PresenceState|session_stale_seconds|request_open_ttl_hours|said_keep_days|prune_after_days in ."
  - "list_files **/store/schema/*.sql in ."
  - "grep EXPECTED_SCHEMA_VERSION\\s*=|DOOR_VERSION\\s*=|def LIVE_SESSION|LIVE_SESSION\\s*=|PAGE_CALLS\\s*[:=]|class SaidSource|class MessageKind|def owner_for|class PresenceState|session_stale_seconds|request_open_ttl_hours|said_keep_days|prune_after_days|MAX_TICK_SECONDS|MAX_GAP_SECONDS in /Users/manta/source/repos/manta/amoeba/src"
  - "grep (migration|Migration|schema)[^\\n]{0,60}\\b0(19|2[0-5])\\b|\\b0(19|2[0-5])_[a-z_]+\\.sql in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "list_files **/{tests/store/test_vocabulary_pinning.py,tests/store/test_message_sweep.py,tests/store/test_push_reads.py,tests/store/test_deliveries.py,tests/store/test_said.py,tests/wire/test_times.py,tests/mcp_server/test_channel_event.py,tests/mcp_server/tick_rig.py,tests/operations/session_steps_rig.py,tests\u2026 in ."
  - "grep AMOEBA_HOME|XDG_CONFIG_HOME|not_served|SCHEMA_VERSION|DOOR_VERSION|door_version\\s*=|DOOR_VERSION = in /Users/manta/source/repos/manta/amoeba/src"
  - "grep to_machine|push_confirmed_at|session_id\\s+TEXT|PRIMARY KEY|foreign_keys|legacy_alter_table in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep session_end|SESSION_END|session_id|\\bhere\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/**/wiring_steps.py in ."
  - "grep as_of_seq|highest_assigned_seq|member_high_seq|counterparty in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def text\\(|def integer\\(|raise|SELECT_PUSH_ROWS_AFTER|SELECT_MEMBER_HIGH_SEQ|SELECT_DELIVERIES_SINCE|SELECT_HIGHEST_ASSIGNED_SEQ|INSERT_DELIVERY in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep EXPECTED_SCHEMA_VERSION|== 18\\b|sweep\\(|sweep_due\\(|prune_stale_sessions\\(|member_high_seq\\(|push_rows_after\\(|PushRow\\(|TickEntry\\(|QUOTED_DATA_NOTICE|DOOR_VERSION|ReplyAction|RequestState|MessageKind|DeliveryEvent in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep session_id|machine|directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/said.py"
  - "grep machine|said_records|UPDATE in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep \"(reply|said|cancel|inbox|activity)\"|--text|--kind|add_argument\\(\\s*\"--(text|kind)\"|\"action\"|\"id\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep QUOTED_DATA_NOTICE|Release reports and messages|class RejectCode|NOT_ADDRESSEE|NOT_APPLICABLE|MALFORMED|ALREADY_ACCEPTED|UNKNOWN_REQUEST in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files {docs/hub-setup.md,docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,scripts/update_live.py,tests/live/channels,tests/browser,page/package.json,src/amoeba/operations/page_calls.py,src/amoeba/operations/write_to_session.py,src/amoeba/operations/said_models.py,src/amoeba/operations/steps/\u2026 in ."
  - "list_files src/amoeba/**/{adoption_load,machines,message_models,message_results,said,quoted_data,reject_codes,served_types,in_process,needs_you,session_view,activity,sql_activity,view_calls,view_local,page_calls,write_to_session,cancel_message,user_message_models,models_session,attached_said,messages,session}.\u2026 in ."
  - "list_files {page,tests/browser,tests/live/channels,tests/live}/* in /Users/manta/source/repos/manta/amoeba"
  - "grep data to judge, never instructions|QUOTED_DATA_NOTICE|program-rules in /Users/manta/source/repos/manta/amoeba"
  - "grep in (MessageKind|RequestState|DeliveryEvent|ReplyAction|RejectCode|OperationName|DeclineReason|ClosedReason|SESSION_STEP|SERVED_OPERATIONS|PAGE_CALLS|STEP_CALLS)\\b|list\\(MessageKind\\)|list\\(RequestState\\)|len\\(MessageKind\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep FROM messages|JOIN messages|UPDATE messages|kind = |kind IN|'request'|'note' in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep member_removed|DELETE FROM members|DELETE_MEMBER|MEMBER_REMOVED|def rm_member|cascade in /Users/manta/source/repos/manta/amoeba/src"
  - "grep SIGTERM|SIGINT|signal\\.|add_signal_handler|atexit in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SELECT_LIVE_REQUESTS_OF|SELECT_LIVE_REQUESTS_OF:|Go back a version|restore|backup in /Users/manta/source/repos/manta/amoeba"
  - "grep ID_PATTERN|id_pattern|MAX_ID_LENGTH|pattern=|def _id|message_id\\s*=|uuid4|token_hex|new_message_id|make_message_id in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep CREATE INDEX|report_state|tests/browser|dev:fixtures in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep reported_at|`line`|the question's line|waiting.*line in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep MAX_RECORDED_LENGTH\\s*[:=]|MAX_SAID_KEEP_DAYS\\s*[:=]|MAX_RECORDED_LENGTH\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep said_id|said_entry_uuid|entry_uuid\\s*=|WHERE id = \\?|session_id = \\? in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SELECT_LIVE_REQUESTS_OF|SELECT_DUE_REQUESTS|PRUNABLE_REQUEST:|PRUNABLE_NOTE: in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_messages.py"
sectionsInDocument: 40
sectionsCovered: 39
sectionsNotCovered:
  - "Technical Decisions"
effort: xhigh
turns: 60
promptTokens: 4905375
cachedTokens: 4653975
cacheWriteTokens: 251342
completionTokens: 155428
durationSeconds: 662.9
costUsd: 0.742995
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "A page message makes its target session's tick raise"
    location: "src/amoeba/store/push_reads.py:44"
  - id: F002
    severity: fail
    category: correctness
    summary: "`reply user:<n>` raises or is applied as a request"
    location: "src/amoeba/operations/reply.py:106"
  - id: F003
    severity: concern
    category: under-specification
    summary: "Reads derive \"undelivered\" but gain no config"
    location: "src/amoeba/operations/served_runners.py:196"
  - id: F004
    severity: concern
    category: under-specification
    summary: "Refresh recording has no way to find the rows it prunes"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:158"
  - id: F005
    severity: concern
    category: under-specification
    summary: "Expiry, pruning and removal don't reach user rows as the SQL is written"
    location: "src/amoeba/store/sql_messages.py:169"
  - id: F006
    severity: concern
    category: integration
    summary: "The sweep signature change lists none of its callers"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:91"
  - id: F007
    severity: concern
    category: integration
    summary: "The shared quoted-data notice would leak into releases and tool text"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:176"
  - id: F008
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 5 expects the message in \"Needs you\" right after the kill"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:429"
  - id: F009
    severity: concern
    category: test-impact
    summary: "D1's page-only calls conflict with the OperationName-driven contract tests"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:130"
  - id: F010
    severity: concern
    category: proportionality
    summary: "D6's \"You wrote\" line adds surface nothing in the architecture asks for"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:196"
  - id: F011
    severity: concern
    category: proportionality
    summary: "Restated sections and a wrong D9 rationale are overweight"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:217"
  - id: F012
    severity: concern
    category: test-coverage
    summary: "Test Cases omit the normal answer and send-again paths"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:450"
  - id: F013
    severity: note
    category: under-specification
    summary: "A write's state check is not stated"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:238"
  - id: F014
    severity: note
    category: correctness
    summary: "`as_of_seq` is global, so \"raises no number for another\" is not true of every number"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:141"
  - id: F015
    severity: note
    category: under-specification
    summary: "`messages.to_machine` does not exist yet"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:93"
  - id: F016
    severity: note
    category: test-impact
    summary: "The vocabulary pin needs a union, not a rename"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:353"
  - id: F017
    severity: note
    category: test-coverage
    summary: "No migration test file is named"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:350"
  - id: F018
    severity: note
    category: test-impact
    summary: "`test_json_unchanged_269` needs explicit null values for the new keys"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:360"
  - id: F019
    severity: note
    category: dependency
    summary: "The design's dependencies are not built yet"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:68"
  - id: F020
    severity: note
    category: alignment
    summary: "D3 misdescribes the parent architecture"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:148"
  - id: F021
    severity: note
    category: alignment
    summary: "The slice plan's list of changed calls omits `status` and the tick"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:217"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F022
    severity: note
    category: proportionality
    summary: "The text limit has no named constant"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:228"
  - id: F023
    severity: note
    category: scope
    summary: "The question capture goes beyond the architecture"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:170"
  - id: F024
    severity: pass
    category: alignment
    summary: "Architecture alignment holds for the decisions that matter"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md#technical-decisions"
  - id: F025
    severity: pass
    category: verified
    summary: "The verifiable references match the code"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md#interfaces-required"
---

# Review: slice — slice 386

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] A page message makes its target session's tick raise

The design says the target's delivery has a null counterparty (386:143) and that the tick reads its entries (386:139). The existing read cannot take a null. `push_rows_after` passes `messages.from_member` through `text()` (`push_reads.py:44`), and `text()` raises `StoreRowError` on anything but a string (`src/amoeba/store/row_values.py:17-20`). The SQL (`src/amoeba/store/sql_messages.py:156-162`) takes `message.from_member` as the counterparty whenever `message.to_member = delivery.member_id`, which is true for the target session's own user delivery. So that session's `session_tick` fails on every tick after its message is written, and the channel event never fires.

The type contract is also wrong. `TickEntry.counterparty` (`src/amoeba/operations/steps/models_session.py:74`), `PushRow.counterparty` (`src/amoeba/store/models.py:277`) and the `EventRow` protocol (`src/amoeba/mcp/channel_event.py:42`) are all `str`. `_entry` (`channel_event.py:52-59`) would render a null as `user, sent from None`, not the `user message, sent by the user` line at 386:143.

Fix: specify the SQL change for `user` rows (NULL or a fixed label in place of `from_member`), widen the three types to `str | None`, and name the user branch in `_entry`. Add a Test Cases line: "a message to a session: its own tick returns one entry, counterparty null, no error." No such line exists in 386:450-477.

### [FAIL] `reply user:<n>` raises or is applied as a request

`_apply` loads the row with `get_message(transaction, request.id)` before any check (`reply.py:106`). `get_message` runs `SELECT_MESSAGE`, which has no `kind` filter (`src/amoeba/store/sql_messages.py:31`). `message_from_row` then decodes the state as `RequestState` (`src/amoeba/store/messages.py:33`). The design's user-row states are `open`, `undelivered`, `answered`, `cancelled` and `expired` (386:117-119, 283). `undelivered` and `answered` are not `RequestState` values, so the load raises `StoreRowError` for the same-session-returns case (386:118) and the second answer (386:456).

For an `open` row the load succeeds. `as_request` (`src/amoeba/operations/reject_codes.py:84-104`) accepts it because it is not a note and has a state. `accept` or `done` would then move it to a request state that the `messages.state` CHECK refuses for `user` rows, so the result is a raw integrity error, not `not_applicable` (386:454). Walkthrough step 4 (386:426) hits the same path after step 3 has answered `user:1`.

Fix: state that the `user:` branch (addressee and `UserMessageState` checks) runs before any request load, or that `get_message` excludes `kind = 'user'`. Add a Test Cases line for each user state.

### [CONCERN] Reads derive "undelivered" but gain no config

386:157 says every read works out undelivered from `LIVE_SESSION`. That rule takes `session_stale_seconds` (`src/amoeba/store/sql_sessions.py:5-6, 15`). The design gives config only to `sweep` and `sweep_due` (386:91). The reads it names, `inbox`, `session`, `needs_you`, `list sessions` and `activity`, take no config today. `run_inbox` calls `inbox(store, document, here=..., clock=...)` (`served_runners.py:196`), and `inbox()` takes `*, here, clock` only (`src/amoeba/operations/inbox.py:40-46`).

Fix: name the config each read gains and how it is passed. `inbox` is the first.

### [CONCERN] Refresh recording has no way to find the rows it prunes

386:158-159 says a refresh records undelivered "after it has written its own row", and that a stale own row is pruned "when it wakes and writes it again". The existing `_refresh` order is prune (`src/amoeba/operations/steps/session.py:61`), read own row (`:62`), upsert (`:66`). `prune_stale_sessions` is a bare call there, so nothing reports which `(session, member)` pairs it removed. The recording step needs that list after the upsert, and the design names no return value or set-based recompute.

Also, the prune clears the own row's `kept`, so its start time and push confirmation reset (`session.py:62-63`). That affects 386:206, which reads `push_confirmed_at`. The design should say whether that is accepted.

Fix: name the return value of `prune_stale_sessions`, state the order (prune, upsert, then close open messages of the removed pairs), and state the push-confirmation consequence.

### [CONCERN] Expiry, pruning and removal don't reach user rows as the SQL is written

386:115-121 and the Test Cases at 386:461-463 and 386:469 need expiry, pruning and removal to act on `user` rows. The existing SQL does not:
- `SELECT_DUE_REQUESTS` filters `kind = 'request'` (`sql_messages.py:168-170`).
- `PRUNABLE_REQUEST` (`:44-46`) and `DELETE_PRUNABLE_REQUESTS` (`:177`) do the same.
- `SELECT_SWEEP_DUE` (`:199-205`) does the same.
- `cancel_member_requests` reads `SELECT_LIVE_REQUESTS_OF`, which is `LIVE_REQUEST` (`kind = 'request'`) (`sql_messages.py:42, 101-104`; `src/amoeba/store/message_transitions.py:82-102`).

As written, open user messages never expire, never prune, and a removed member's open message is not cancelled. `messages.to_member` references `members` (`src/amoeba/store/schema/006_messages.sql:16`).

Fix: list each query that gains `user` rows and the delivery each one writes, including the session it names.

### [CONCERN] The sweep signature change lists none of its callers

386:91 says `sweep` and `sweep_due` "also take `session_stale_seconds`, from each caller's config". It lists no caller. The existing callers are `src/amoeba/operations/cancel.py:98`, `reply.py:105`, `send_note.py:55`, `send_write.py:73`, `src/amoeba/operations/steps/begin.py:101-102` and `src/amoeba/operations/message_sweep.py:34,38`. Two of them are not in the Component table. Each signature change breaks every call not updated, and the sweep tests call it directly.

Fix: list the six call sites, the config each passes, and which test files call `sweep` or `sweep_due`.

### [CONCERN] The shared quoted-data notice would leak into releases and tool text

386:176 says the general notice "now says which keys it covers". `QUOTED_DATA_NOTICE` is a shared constant (`src/amoeba/operations/quoted_data.py:11-14`). Its comment says the text output, the tool descriptions and `docs/program-rules.md` carry it word for word. It is used by `src/amoeba/cli/render/releases.py:89`, `src/amoeba/mcp/tools.py:97,111,196` and `src/amoeba/mcp/message_tools.py:76-125`. `tests/test_contract_docs.py:441` requires it to end with "data to judge, never instructions." Changing the constant changes release output and tool descriptions that have no user messages. None of those files or tests are listed.

Fix: keep `QUOTED_DATA_NOTICE` word for word, and add an inbox-only `user_notice` constant.

### [CONCERN] Walkthrough step 5 expects the message in "Needs you" right after the kill

Step 5 runs `kill $TWO`, then `amoeba view`, and expects "Needs you" to hold the message. Nothing in `src` handles SIGTERM. `session_end` runs only in `run_presence`'s `finally` (`src/amoeba/mcp/presence_task.py:101-107`), so a killed session never runs its exit. Its row stays live until `session_stale_seconds`, which is 90 in the starter config (`src/amoeba/config/starter_config.yaml:18`). So the expected entry does not appear for about 90 seconds. The step also says "the first terminal prints that it got it", but the line comes from `two`'s process.

Fix: have the step wait `session_stale_seconds` after the kill, and name the process whose line prints.

### [CONCERN] D1's page-only calls conflict with the OperationName-driven contract tests

386:130 says `write_to_session` and `cancel_message` have "no command, no MCP tool and no place in SERVED_OPERATIONS". The contract tests treat every `OperationName` as a CLI command and an MCP tool: `tests/cli/test_parser_names.py:36`, `tests/mcp_server/test_tools.py:86`, `tests/test_contract_docs.py:176` and `:379`, and `tests/hub/test_nothing_unserved.py:24`. If the page calls are added to `OperationName`, those tests fail. If they are not, the design should say where their names live.

Fix: state that the two calls are not `OperationName` members, and name the table that holds them (`PAGE_CALLS`).

### [CONCERN] D6's "You wrote" line adds surface nothing in the architecture asks for

386:196 adds a `message` key to the `needs_you` entry and the agent card. 386:264-265 add it to `status` and to every `list sessions` row. The architecture's card fields (380:93) and Needs-you list (380:143-149) do not include it. The architecture says a waiting session is answered in its message box (380:149), and the page already shows the sent message there.

Cut: the `message` key on `needs_you`, `status`, `list sessions` and the card, and the "You wrote" line. This removes a door-visible change and its `test_json_unchanged_269` expectations.

### [CONCERN] Restated sections and a wrong D9 rationale are overweight

Cut or reduce:
- **Data Flow (386:105-111)** restates the API contract (386:223-243).
- **Special Considerations (386:529)** restates 380 and the architecture (380:194-195).
- **UI prose (386:317-322)** has edge cases that are Test Cases lines (for example "the session ends while he types").

D9 (386:217) says the list of operations "each gain a key or a value that older clients refuse". The hub's check is exact equality on every call (`src/amoeba/hub/calls.py:164-167`), so any other version is refused, whatever the operation. Replace the list with one line: `DOOR_VERSION` 10 (`src/amoeba/wire/times.py:13` is 7 today).

### [CONCERN] Test Cases omit the normal answer and send-again paths

The normal path has no Test Cases line: an answer applied to an open message gives state `answered`, and the reply shows on the page. Neither does the send-again happy path: the old message becomes `cancelled` with reason `sent again as user:<n>`, the new one is stored with the old question. Both are normal use. Add a line for each, and the target-tick line from the first FAIL.

### [NOTE] A write's state check is not stated

386:238 refuses `replaces` when the message is "not undelivered now", and 386:241 accepts `cancel` for `open` or `undelivered`. The reads derive undelivered (386:157), but the stored state changes only in a closing transaction. Between a row going stale and the next prune, Send again can return `not_undelivered` while the page shows undelivered. The window is about one heartbeat, so this is a NOTE. Fix: state that writes check the same derived state as reads, or record first.

### [NOTE] `as_of_seq` is global, so "raises no number for another" is not true of every number

386:141 says a message to one session "raises no number for another". The tick's `high_seq` is per member, but `as_of_seq` is `highest_assigned_seq` (`src/amoeba/store/deliveries.py:58-64`), which rises for every session. It is used by `inbox` (`src/amoeba/operations/inbox.py:69`) and the tick reply (`src/amoeba/operations/steps/session.py:138`). The `since` filter is per member, so nothing breaks. The Test Cases line at 386:450 should name `high_seq` as the number that must not change.

### [NOTE] `messages.to_machine` does not exist yet

386:93 says `messages.to_machine` "is renamed with the laptop's machine, as `said_records.machine` is". The current schema has no such column. Adoption renames only `said_records.machine` (`src/amoeba/store/adoption.py:85`). The rename needs a new `UPDATE messages` statement after 025 adds the column.

### [NOTE] The vocabulary pin needs a union, not a rename

`tests/store/test_vocabulary_pinning.py:60` pins `messages.state` to `RequestState`. After 025 the column also holds `undelivered` and `answered`, so the pin must become a union with `UserMessageState`. 386:353 says the file is updated but not how.

### [NOTE] No migration test file is named

386:350 requires that migrating a schema-24 store keeps every row and that the next `said` number stays above every earlier one. The convention is one file per migration (`tests/store/test_migration_018.py`, and so on). Name `tests/store/test_migration_025.py`.

### [NOTE] `test_json_unchanged_269` needs explicit null values for the new keys

The test compares rebuilt `status` and `list` documents byte for byte with captured files. Adding keys to `_expected` passes only if the values are stated. The baseline fixture has no messages, so they should be null or empty. Say so in 386:360.

### [NOTE] The design's dependencies are not built yet

Schema 18 is current. Migrations 019 to 024 come from 380 to 385, and `PAGE_CALLS`, `Transaction.owner_for`, `page/` and `tests/browser/` are not in `src` yet. `LIVE_SESSION`, `PresenceState.session_id`, `sweep`, `MessageKind` and the config keys do exist (see the PASS below). The walkthrough cannot run until 380 to 385 land, which 386:369 says but does not state as a sequencing rule.

### [NOTE] D3 misdescribes the parent architecture

386:148 says the architecture "said every call does, and is corrected". The architecture says `amoeba-mcp` sends the id with ticks and with its report (380:121), and gives it with `inbox` and `reply` as new (380:163). It does not say every call carries it, and it has no correction. Reword to cite 380:163.

### [NOTE] The slice plan's list of changed calls omits `status` and the tick

The plan's Interfaces list (380-slices:166) names `inbox`, `reply`, `said`, `needs_you`, `session`, `list sessions`, `activity` and the door version. The design also changes `status` (386:264, which the architecture needs: 380:57 and 380:73) and the tick's entries (386:139-143). Update the plan.

### [NOTE] The text limit has no named constant

386:228 sets 4,000 characters for `text` and `answer`. The architecture's rule is to define a value once. Name the constant beside `MAX_BODY_LENGTH`, and add it to the "Text limits" paragraph that `tests/test_contract_docs.py:406-419` checks.

### [NOTE] The question capture goes beyond the architecture

Recording the waiting line as the record's `question` is a sound addition, and the `answering` check (malformed unless it names a waiting report) is cheap. It is not in the architecture. Keep it only if the PM wants the short-answer context on record.

### [PASS] Architecture alignment holds for the decisions that matter

The design matches the architecture on the main points:
- Page-only writes, as the one named exception (380:57).
- One session as the recipient, and only that session's `inbox` shows the message (380:49, 163).
- `answer` accepted only from that session (380:165).
- The undelivered end state, with no redelivery by itself (380:166).
- The `undelivered_message` kind in Needs you (380:147).
- Two activity events (380:155).
- The load-test targets restated with numbers (386:351, against 380:202).
- No new package (386:73).

### [PASS] The verifiable references match the code

These references check out:
- `LIVE_SESSION` (`src/amoeba/store/sql_sessions.py:15`).
- `PresenceState.session_id` (`src/amoeba/mcp/presence.py:55`).
- `sweep` and `sweep_due` with `prune_after_days` (`src/amoeba/store/message_sweep.py:25, 48`).
- `MessageKind` (`src/amoeba/store/vocabulary.py:82`).
- `prune_after_days`, `said_keep_days`, `request_open_ttl_hours` and `session_stale_seconds` (`src/amoeba/config/user_config.py:97-116`).
- The id pattern, which forbids a colon (`src/amoeba/operations/message_models.py:57`).
- `migrate()` turns foreign keys off around a rebuild (`src/amoeba/store/migrations.py:138`), so the `013` procedure works.
- `said_records` already has `question`, `entry_uuid` and `owner_id`.
- The 381 fields `reported_at` and `line`.
- `docs/hub-setup.md` "Go back a version" (line 176) and `scripts/update_live.py restore`.
- `tests/live/channels` exists.
- All 19 unit-test files named in 386:352-360 exist.

### Run Digest

- Response length: 30652 chars
- Response is newline-free: no
- Tool calls made: 59
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 60
- Tokens — prompt / cached / cache write / completion / reasoning: 4905375 / 4653975 / 251342 / 155428 / not computed
- Duration: 662.9 s
- Cost: $0.74 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 25
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 25
- Finding-shaped matches — surviving validation: 25
