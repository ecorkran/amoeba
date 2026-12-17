---
docType: review
layer: project
reviewType: slice
slice: writing-to-a-session
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/386-slice.writing-to-a-session.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: 2f54bd9ab849e9e10a19799886f039e11ac9dbff
reviewedBlob: ba361ebc7690110f5d2f1fe1d122da8c16de7c83
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 91
injected:
  - key: input
    path: "project-documents/user/slices/386-slice.writing-to-a-session.md"
    chars: 39690
    sha256: 18f8ddbd75beea26f27878f18849926621864dc9cd624087f805064d7e65e445
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 34579
    sha256: 93f1afa2e065f3769a6d7f948a94c81050b56d2732b48833cd1ac51ab3930deb
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/wire/times.py"
  - "src/amoeba/store/migrations.py"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/schema/013_local_work.sql"
  - "src/amoeba/store/schema/014_sessions_across_machines.sql"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/store/push_reads.py"
  - "src/amoeba/mcp/channel_event.py"
  - "src/amoeba/operations/message_models.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/store/message_transitions.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/store/sql_local_work.py"
  - "src/amoeba/store/said.py"
  - "src/amoeba/operations/steps/said.py"
  - "tests/store/test_vocabulary_pinning.py"
  - "src/amoeba/operations/reject_codes.py"
  - "src/amoeba/operations/message_results.py"
  - "src/amoeba/store/deliveries.py"
  - "tests/test_json_unchanged_269.py"
  - "src/amoeba/mcp/presence_task.py"
  - "src/amoeba/operations/steps/begin.py"
  - "src/amoeba/operations/add.py"
  - "src/amoeba/cli/commands.py"
searches:
  - "list_files **/sql_sessions.py in ."
  - "list_files **/store/schema/*.sql in ."
  - "list_files project-documents/user/architecture/* in ."
  - "list_files project-documents/user/slices/* in ."
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*= in ."
  - "grep 386|writing-to-a-session|writing to a session in project-documents/user/architecture/380-slices.hub-view.md"
  - "grep AMOEBA_HOME|AMOEBA_STORE_DIR|XDG_STATE_HOME in src"
  - "grep def sweep|def sweep_due|LIVE_SESSION\\b|def cancel_member_requests|def get_message|def push_rows_after|SELECT_PUSH_ROWS_AFTER\\s*=|PAGE_CALLS\\b|PAGE_ONLY|needs_config|RENAME_SAID_MACHINE|def owner_for|session_stale_seconds|request_open_ttl_hours|prune_after_days|said_keep_days|class PresenceState|clas\u2026 in src"
  - "grep door_version|DOOR_VERSION in src/amoeba"
  - "grep ALTER TABLE messages|messages\\s*\\(|ALTER TABLE deliveries|ALTER TABLE said_records in src/amoeba/store/schema"
  - "grep high_seq|seq_after|highest in src/amoeba"
  - "grep session_id|session id|here\\b in src/amoeba/wiring_steps.py"
  - "grep class PresenceState|session_id|class ReplyRequest|class InboxRequest|id: |def _reply_id|ID_PATTERN|uuid in src/amoeba/mcp/presence.py"
  - "grep class ReplyRequest|class InboxRequest|class AnswerRequest|id: |ACTIONS|class ReplyAction|class ReplyKind in src/amoeba/operations"
  - "grep session in src/amoeba/wiring_steps.py"
  - "grep class Here\\b|class SessionIdentity|HEADER_SESSION|SESSION_.*HEADER|identity=|def gather_caller_always|gather_caller_always\\s*=|def gather_caller in src/amoeba"
  - "grep ^MAX_\\w+_LENGTH|^MAX_BODY|^MAX_RESULT|^MAX_ID_LENGTH|^MAX_REASON in src/amoeba/operations"
  - "grep def is_session_call|SESSION_TICK\\b.*=|SESSION_END\\b.*=|keep_versions|def touch_machine in src"
  - "grep SESSION_CALLS|def run_inbox|def run_session|def run_activity|def run_needs_you|run_inbox|run_session\\b|run_activity|run_needs_you|run_said|SERVED_OPERATIONS\\s*[:=]|STEP_CALLS\\s*[:=]|class OperationName in src/amoeba"
  - "list_files {tests/browser/session_client.py,tests/live/channels/*.py,tests/operations/session_steps_rig.py,tests/mcp_server/tick_rig.py,tests/mcp_server/test_channel_event.py,tests/test_json_unchanged_269.py,tests/test_contract_docs.py,tests/store/test_vocabulary_pinning.py,tests/store/test_message_sweep.py,te\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep OperationName|SERVED_OPERATIONS|STEP_CALLS|DOOR_VERSION|EXPECTED_SCHEMA_VERSION in tests"
  - "list_files tests/browser/**/* in /Users/manta/source/repos/manta/amoeba"
  - "grep DELETE FROM sessions|PRUNE_STALE_SESSIONS|prune_stale_sessions|delete_session|def remove_machine|def rm_machine|hub rm|def remove_member_session in src/amoeba"
  - "grep SELECT_DUE_REQUESTS|DELETE_PRUNABLE_REQUESTS|DELETE_PRUNABLE_DELIVERIES|SELECT_SWEEP_DUE|SELECT_LIVE_REQUESTS_OF|SELECT_PUSH_ROWS_AFTER|SELECT_MEMBER_HIGH_SEQ|DELETE_OLD_REJECTIONS in src/amoeba/store/sql_messages.py"
  - "grep FROM messages|JOIN messages|UPDATE messages|messages\\b.*WHERE|PRUNABLE_REQUEST\\s*[:=]|PRUNABLE_NOTE\\s*[:=]|LIVE_REQUEST\\s*[:=]|_TERMINAL\\s*[:=] in src/amoeba"
  - "grep entry_uuid|sqlite_sequence|said_records\\b in src/amoeba/store/sql_said.py"
  - "grep ^class (MessageKind|RequestState|DeliveryEvent|RefusalCode|SaidSource|ReplyAction)\\b|^class \\w+\\(StrEnum\\) in src/amoeba/store/vocabulary.py"
  - "grep CREATE INDEX\\s+\\w*messages\\w*|messages_owner_required|CREATE TRIGGER\\s+\\w*messages\\w*|CREATE INDEX\\s+\\w*deliveries\\w*|CREATE INDEX\\s+\\w*said\\w* in src/amoeba/store/schema"
  - "grep not_addressee|not_applicable|no_such_session|session_behind|not_undelivered|other_member|no_such_message|NOT_SERVED|not_served|no_such_request|malformed in src/amoeba"
  - "grep \\bsweep\\(|\\bsweep_due\\( in tests"
  - "grep PAGE_CALLS|owner_for|PAGE_ONLY|page_calls|MAX_TICK_SECONDS|MAX_GAP_SECONDS|request_ended|message_ended|user_said|REQUEST_ENDED_KIND|`0(19|2[0-5])_|0(19|2[0-5])_\\w+\\.sql|migration 0\\d\\d|door version 9|DOOR_VERSION = 9|door 9|Origin in project-documents/user/architecture"
  - "grep PAGE_CALLS|owner_for|PAGE_ONLY|page_calls|MAX_TICK_SECONDS|MAX_GAP_SECONDS|request_ended|message_ended|user_said|migration|door version|DOOR_VERSION|needs_config|waiting|writing|undelivered in project-documents/user/slices/380-slice.browser-door.md"
  - "grep PAGE_CALLS|owner_for|needs_config|MAX_TICK_SECONDS|MAX_GAP_SECONDS|request_ended|message_ended|user_said|migration `?0\\d\\d|`02[0-5]_|DOOR_VERSION|door version|undelivered|writing|`session`|needs_you\\b.*kind|kind.*undelivered|2\\.0 seconds|3\\.0 seconds|_expected|test_json_unchanged in project-documents/user/slices/383-slice.needs-you.md"
  - "grep PAGE_CALLS|owner_for|needs_config|MAX_TICK_SECONDS|MAX_GAP_SECONDS|request_ended|message_ended|user_said|migration `?0\\d\\d|`02[0-5]_|DOOR_VERSION|door version|undelivered|message\\b.*kind|`message`|2\\.0 seconds|3\\.0 seconds|_expected|test_json_unchanged|said_keep|source in project-documents/user/slices/384-slice.activity.md"
  - "grep PAGE_CALLS|owner_for|needs_config|migration|DOOR_VERSION|door version|session_stale|waiting|200|said_keep|`025|`024|`023 in project-documents/user/slices/381-slice.session-report.md"
  - "grep session_view|session_models|`session`|migration|`024|024_|DOOR_VERSION|door version|PAGE_CALLS|messages|deliveries|said_records|LIVE_SESSION|waiting|writing in project-documents/user/slices/385-slice.what-amoeba-knows.md"
  - "grep session_view|session_models|cli/render/session|`session`|PAGE_CALLS|LIVE_SESSION|needs_config|messages|writing|`writing`|_expected|test_json|waiting_since|silent in project-documents/user/slices/382-slice.agents-board.md"
  - "grep said_entry_uuid|said_id\\b in src/amoeba"
  - "grep session_end|SESSION_END|atexit|def _end|stdin|on_close|finally in src/amoeba/mcp"
  - "grep \"said\"|\"reply\"|\"inbox\"|\"view\"|\"init\"|\"add\"|\"activity\"|add_argument\\(\\s*[\"']--text|\"--text\"|\"--kind\"|\"--reason\" in src/amoeba/cli"
  - "grep Go back a version|restore in docs/hub-setup.md"
  - "grep restore|add_parser|def main|subcommand|argparse in scripts/update_live.py"
  - "grep 263 D6|session headers|headers on|carry the session in project-documents/user/slices/263-slice.sessions-across-machines.md"
  - "grep def run_served|LOCAL_MACHINE_NAME\\s*[:=]|def load_client_file|token in src/amoeba"
  - "grep add_parser\\(\"add\"|add_parser\\(\"said\"|\"said\"|\"inbox\"|\"activity\" in src/amoeba/cli"
  - "grep session_client|session client|tests/browser/ in project-documents/user"
  - "grep def run_served|class SaidRequest|class AddRequest|SAID:|ADD:|positional|add_argument\\(\"number\"|add_argument\\(\"id\" in src"
  - "list_files src/amoeba/**/render/said.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/render/attached_said.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/{server,in_process,wiring_door}.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/{render/messages,message_tools}.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/{sql_activity,activity,needs_you,needs_you_models,activity_record,activity_models,session_view,session_models,page_calls,view_calls,view_local}.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/{quoted_data,wiring_gather,said_models,message_models}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep order|kinds? (are|in)|^\\s*\\d\\. \\*\\*|`session`.*waiting|refused resume|unrecorded in project-documents/user/slices/383-slice.needs-you.md"
  - "list_files tests/operations/test_said*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep def |DELETE|sessions|cancel_member_requests|UPDATE in src/amoeba/store/machine_removal.py"
  - "grep deliveries|as_of_seq|class InboxResult in src/amoeba/operations/message_results.py"
  - "grep close_machine_work|remove_machine\\(|rm_machine\\( in src"
  - "grep sweep_messages\\(|message_sweep import|from amoeba.operations.message_sweep in src"
  - "grep amoeba-mcp|^\\[project.scripts\\]|amoeba = in pyproject.toml"
  - "grep ^def text\\(|^def optional_text\\(|raise .*None|isinstance\\(value, str\\) in src/amoeba/store/row_values.py"
sectionsInDocument: 38
sectionsCovered: 38
effort: xhigh
turns: 92
promptTokens: 7090177
cachedTokens: 6784872
cacheWriteTokens: 305229
completionTokens: 199516
durationSeconds: 899.8
costUsd: 1.015772
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The key lookup and the unique index on `said_entry_uuid` also match requests that name the same record"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:258"
  - id: F002
    severity: concern
    category: correctness
    summary: "Expiry is never worked out on a read, so an expired message reads as open until something writes"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:156"
  - id: F003
    severity: concern
    category: data-retention
    summary: "The question is stored only with the said record, which expires before an undelivered message does"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:192"
  - id: F004
    severity: concern
    category: correctness
    summary: "A session that turns behind stays live, so its open messages never become undelivered"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:152"
  - id: F005
    severity: concern
    category: integration
    summary: "The session id's transport contradicts the 263 D6 rule, and the touch points are missing"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:143"
  - id: F006
    severity: concern
    category: security-claim
    summary: "\"An agent cannot give one\" holds only at the tool surface, not against a shell"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:357"
  - id: F007
    severity: concern
    category: walkthrough
    summary: "The walkthrough runs a client script that no slice creates"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:394"
  - id: F008
    severity: concern
    category: test-breakage
    summary: "The vocabulary pin requires `messages.state` to equal `RequestState`, which the new states break"
    location: "tests/store/test_vocabulary_pinning.py:60"
  - id: F009
    severity: concern
    category: integration
    summary: "Page-only writes have no stated path to config"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:123"
  - id: F010
    severity: concern
    category: proportionality
    summary: "Proportionality: a second dispatch table and prose that repeats the test list"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md"
  - id: F011
    severity: note
    category: under-specification
    summary: "Error codes added by the design have no stated home"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:249"
  - id: F012
    severity: note
    category: limits
    summary: "The question limit says nothing when it is exceeded"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:241"
  - id: F013
    severity: note
    category: correctness
    summary: "`close_undelivered` matches session and member but not machine"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:157"
  - id: F014
    severity: note
    category: walkthrough
    summary: "The second terminal in step 4 needs the variables set again"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:410"
  - id: F015
    severity: note
    category: under-specification
    summary: "A page message's machine conflicts with the architecture's wording"
    location: "project-documents/user/slices/386-slice.writing-to-a-session.md:297"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
---

# Review: slice — slice 386

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The key lookup and the unique index on `said_entry_uuid` also match requests that name the same record

Line 258 has the hub look for "a message with that key first", and line 299 adds "a unique one on `said_entry_uuid`" with "only for `user` rows" in prose and no partial clause. But `said_entry_uuid` is not user-only. `src/amoeba/operations/send_write.py:109` (and `send_note.py:74`) copy the named record's entry uuid onto every request or note that names it. So the page key is also on those rows. As written, an unqualified unique index rejects a second request that names an already-named record, which breaks `send` with `said`. An unfiltered key lookup can also return such a request when a page press is retried, answering `sent` with the wrong row. Fix: make the index `WHERE kind = 'user'`, filter the lookup to `kind = 'user'`, and add test lines for "a request naming the record does not block or answer for the key" and "a second request naming the same record is accepted."

### [CONCERN] Expiry is never worked out on a read, so an expired message reads as open until something writes

Line 156 says reads "work this out" for a message stored as open, but the rule covers only the undelivered case (lines 152–154). Expiry is recorded only by `sweep`, which runs from `steps/begin.py:101-102`, `reply.py:105`, `cancel.py:98`, `send_note.py:55`, `send_write.py:73`, `report_release.py:90` and `status.py:200`. `session_tick` (`operations/steps/session.py:82-108`), `inbox`, and the page reads do not sweep. So an open message past `expires_at` shows as open on the page, in `inbox` and in "Needs you" until some other command writes, and its session is not told. Operator row 513 ("expired, on the session's page") and test line 455 depend on a write. Fix: treat `expires_at <= now` as ended in the reads, as `effective_state` does for requests, and add a test line for an open message past expiry with no write since.

### [CONCERN] The question is stored only with the said record, which expires before an undelivered message does

The question is kept only in `said_records` (line 184; `src/amoeba/store/said.py:56`). Line 192 says the record ends at `said_keep_days` and that an undelivered message keeps its text longer. It says nothing about the question, and the `messages` columns (lines 295–298) have no question column. The record's expiry is `now + said_keep_days` (`operations/steps/said.py:37`; 30 days in `starter_config.yaml:13`), and expired records are deleted on every call (`hub/calls.py:330`). After that, `UserMessageView.question` (line 266) is null, and "Send it again" "takes the old record's question" (line 205), so it sends with none. Test line 456 checks the text only. Fix: add a `question` column to `user` rows in the 025 rebuild, and add a test line that an undelivered message past `said_keep_days` keeps its question through Send again.

### [CONCERN] A session that turns behind stays live, so its open messages never become undelivered

Line 152 makes a message undelivered "when no live session has its session id and its member. `LIVE_SESSION` decides." But `LIVE_SESSION` is `heartbeat_at > ? AND door_version IS NOT NULL` (`src/amoeba/store/sql_sessions.py:15`), so any door version counts. A refused tick writes the session's row as behind and refreshes its heartbeat (`src/amoeba/hub/calls.py:318-326`; `operations/steps/session.py:149-179`, `heartbeat_at=now`). After a door bump, an open message to a session still on the old door therefore stays `open` until the session ends or the message expires. Line 224 says that session "would never see a message," and the page shows it as behind beside the message, yet the message is not closed. Operator row 508 does not cover this. Fix: an open message is undelivered when its session is not live on the current door version. Add a test line: "an open message to a session whose refused ticks now show another door version reads as undelivered."

### [CONCERN] The session id's transport contradicts the 263 D6 rule, and the touch points are missing

Line 143 sends the session id "beside `here` in the body" and says it "is not a field of the request." Today the session identity travels as HTTP headers (`src/amoeba/wire/protocol.py:130-133`, `src/amoeba/client/call.py:107-109`), and only for tick and exit. `src/amoeba/wiring_steps.py:96-97` says "the two steps that carry the session headers, and no other (263 D6)." `src/amoeba/hub/call_sessions.py:36` defines `SESSION_CALLS` the same way, and it gates `touch_machine(keep_versions=…)` (`src/amoeba/hub/calls.py:309`, `src/amoeba/store/machines.py:225`). The component table (line 97) omits `wiring_steps.py`, `hub/call_sessions.py` and `client/call.py`. It also never says whether `inbox` and `reply` join `SESSION_CALLS`. If they do, `machines.door_version` stops updating from them, which contradicts the comment in `014_sessions_across_machines.sql:10`. Fix: choose the transport (headers as today, or the body with 263 D6 restated), name each touch point, and state the effect on `keep_versions`.

### [CONCERN] "An agent cannot give one" holds only at the tool surface, not against a shell

Line 143 says an agent cannot give a session id, and line 357 says "no command, tool or machine call can write to a session." The machine's token is in the client file, which is private to the user, not to the agent (`src/amoeba/client/client_file.py:52`, `:84`). An agent running as the same user can read it and call the door directly, naming any session on that machine. Today `here` in the body has the same property, so the honest claim is the tool surface, as for `here`. Fix: say that in D3 and in the success criterion, or bind the session to the calling client process.

### [CONCERN] The walkthrough runs a client script that no slice creates

Steps 2, 3 and 6 use `tests/browser/session_client.py` (line 394; the `run` function at line 403). The design does not create or specify it: no argument contract, no waiting report, no output format. No slice plans it. 380 plans `tests/browser/` as Playwright tests (`project-documents/user/slices/380-slice.browser-door.md:278`), and the directory does not exist in the repo. As written, step 2 stops at `run one answer`. Fix: add the script to Technical Scope and the component table, with its argument contract, the waiting report it sends (381's tool), and its output lines.

### [CONCERN] The vocabulary pin requires `messages.state` to equal `RequestState`, which the new states break

`ENUM_FOR_COLUMN["messages.state"]` is `RequestState` (line 60), and `test_check_list_equals_enum_values` requires the CHECK list to equal the enum. Line 295 adds `answered` and `undelivered`, so the test fails. Line 367 lists this test as updated but does not say how. Adding the two states to `RequestState` would let requests take them and would change `RequestState.terminal()` callers. Fix: state that the pin checks the column against the union of `RequestState` and `UserMessageState`.

### [CONCERN] Page-only writes have no stated path to config

`write_to_session` needs `request_open_ttl_hours` and `session_stale_seconds`, and the rule needs `session_stale_seconds`. The hub loads config only for calls flagged `needs_config` (`src/amoeba/hub/calls.py:193`), and that flag lives on each `ServedOperation` keyed by `OperationName` (`src/amoeba/operations/served.py:111`). `PAGE_ONLY` (line 123) is a second table keyed by text, with no flag, and the design does not say whether 380's page route (`hub/view_calls.py`) loads config for it. Fix: give `PAGE_ONLY` entries the flag and state that the page route loads config for them.

### [CONCERN] Proportionality: a second dispatch table and prose that repeats the test list

Cuts, in order of weight:
1. `PAGE_ONLY` (line 123). 383 already gives each `PAGE_CALLS` entry a write flag (`project-documents/user/slices/383-slice.needs-you.md:207`), so the function can sit in that entry. Drop the second table.
2. Prose that Test Cases already covers: line 136 (high_seq) against test line 440; line 158 (refresh) and line 175 (laptop and hub) against test lines 452–453.
3. Risk Assessment (lines 477–483) restates lines 482–483 and D4.
4. Development Approach (lines 487–499) restates the plan's implementation order.

None of these removes scope the plan assigns to 386.

### [NOTE] Error codes added by the design have no stated home

Lines 249–254 use `no_such_session`, `session_behind`, `not_undelivered`, `other_member` and `no_such_message`. `RejectCode` (`src/amoeba/operations/reject_codes.py:21-56`) has none of them. `not_addressee` and `not_applicable` already exist (lines 46 and 50). Name the additions to the enum.

### [NOTE] The question limit says nothing when it is exceeded

Every other limit says what happens: text is refused and never cut. The question's "at most 200 characters" does not. The page's question comes from 381's 200-character line, so this rarely arises. Name the outcome (`malformed`) in one Test Cases line.

### [NOTE] `close_undelivered` matches session and member but not machine

Line 157 closes messages "whose session and member have no row in `sessions`." Lines 143 and 145 say a message names its machine and is shown only there. `src/amoeba/store/sql_sessions.py:43` deletes a session by session id and machine. Match all three keys.

### [NOTE] The second terminal in step 4 needs the variables set again

"With the same three variables" in a new terminal means exporting them again with the same values. Otherwise `amoeba said` reads a different store. Write the export line.

### [NOTE] A page message's machine conflicts with the architecture's wording

The architecture's change table says "a record written from the page has its owner and no machine" (line 46). This design gives page messages `to_machine` (line 297) and a `machine` in `UserMessageView` (line 265). Those fields name the addressee's machine, not the author's. Say so in the architecture or in the design.

### Run Digest

- Response length: 27395 chars
- Response is newline-free: no
- Tool calls made: 91
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 92
- Tokens — prompt / cached / cache write / completion / reasoning: 7090177 / 6784872 / 305229 / 199516 / not computed
- Duration: 899.8 s
- Cost: $1.02 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 15
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 15
- Finding-shaped matches — surviving validation: 15

## Resolution

- Finding 1: changed. The index is partial, `WHERE kind = 'user'`, and the key lookup is limited to `user` messages. One test line covers two requests that name the same record, and a repeated key beside them.
- Finding 2: changed. D4 now says that reads work out expiry as `effective_state` does, after the undelivered check, with a test line for a message past expiry with no write since.
- Finding 3: changed. `messages` gains a `question` column for `user` rows, Send it again takes the question from the old message, and the test line on an old undelivered message covers it.
- Finding 4: changed, by another fix than the one proposed. The refused tick that marks a session as behind also closes its open messages, in the same transaction, so `LIVE_SESSION` stays one rule and no read needs the door version. A test line and the operator walkthrough cover it.
- Finding 5: changed. D3 chooses a body key, `session`, beside `here`, and says why the headers stay with the tick and the exit call. `inbox` and `reply` do not join `SESSION_CALLS`, so they still update the machine's versions. `wiring_steps.py`, `hub/call_sessions.py` and `client/call.py` therefore do not change. `operations/served.py`, which parses the body keys, is added to the component table.
- Finding 6: changed. D3 and the success criterion now claim only the tool, the command and the door's calls, and D3 says that a program that reads the machine's token is not stopped, as with `here`.
- Finding 7: changed. The client script is in Technical Scope and the component table, with its arguments, its waiting report and its output.
- Finding 8: changed. The test list says that `messages.state` is checked against `RequestState` and `UserMessageState` together, and that `RequestState` gains nothing.
- Finding 9: changed. A `PAGE_CALLS` entry can say that it needs the config, and the page handler loads it first.
- Finding 10: changed in part. Cut: `PAGE_ONLY`, whose function now sits in the `PAGE_CALLS` entry; the sentence on `high_seq`; most of the prose on a laptop that sleeps; and the Risk Assessment. Kept: the order of a refresh, which an earlier finding asked for, and the Development Approach, which orders the steps inside this slice, while the plan orders the slices.
- Finding 11: no change. The outcome tables name every code and the call that gives it.
- Finding 12: no change. A question over the limit is not of the request's shape, which the table already gives as `malformed`.
- Finding 13: no change. A session id is a random UUID, and `upsert_session` refuses one that belongs to another machine, so an id names one row.
- Finding 14: no change. The step says which variables the second terminal needs. Their values come from `mktemp`, so there is no fixed line to write.
- Finding 15: no change. `to_machine` names where the message was sent, and the record of his words has no machine, as the architecture says.
