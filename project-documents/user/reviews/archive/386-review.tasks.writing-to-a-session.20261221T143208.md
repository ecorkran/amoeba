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
reviewedSha: b1a89974bd8ae62da91f90d41c8cdea9c1e44587
reviewedBlob: 4faed415121a47462a0e283d389b1834401f6828
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 79
injected:
  - key: input
    path: "project-documents/user/tasks/386-tasks.writing-to-a-session.md"
    chars: 43820
    sha256: 3eca9460ef30a297eaf6eac345258013097c25f708a2e397709692a50975de9a
    whole: true
  - key: against
    path: "project-documents/user/slices/386-slice.writing-to-a-session.md"
    chars: 42320
    sha256: e83dd38fe35e82611ec1c5b4bedef27094dfb57e47048c6b8f179f2d7a94ef84
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/operations/message_models.py"
  - "src/amoeba/cli/render/messages.py"
  - "tests/load/test_door_load.py"
  - "src/amoeba/store/push_reads.py"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/message_transitions.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/sql_local_work.py"
  - "src/amoeba/store/sql_wakes.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/hub/adoption_load.py"
  - "src/amoeba/store/adoption.py"
  - "tests/live/channels/world.py"
  - "src/amoeba/store/deliveries.py"
  - "src/amoeba/cli/registration_messages.py"
  - "src/amoeba/store/migrations.py"
  - "tests/test_ci_gates_load.py"
  - "tests/operations/session_steps_rig.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/operations/inbox.py"
  - "src/amoeba/operations/reply.py"
  - "src/amoeba/operations/served_runners.py"
  - "src/amoeba/operations/release_fields.py"
  - "project-documents/user/tasks/382-tasks.agents-board.md"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*=|_TERMINAL\\s*=|^def get_message\\b|^def sweep\\b|^def sweep_due\\b|^def remove_machine\\b|^def rm_machine\\b|^def write_behind_session\\b|^def render_reply\\b|DELETE_COPY_RUNTIME\\s*=|SELECT_PUSH_ROWS_AFTER\\s*=|^LIVE_SESSION\\s*=|RENAME_SAID_MACHINE\\s*=|^SESSION_CA\u2026 in src"
  - "list_files {tests/browser,tests/load,tests/operations/session_steps_rig.py,tests/operations/message_placed.py,tests/hub_mcp.py,tests/hub_fixture.py,tests/process_containment.py,tests/live/channels/world.py,tests/test_ci_gates_load.py,tests/test_json_unchanged_269.py,tests/test_page_fixtures.py,tests/store/test\u2026 in ."
  - "grep playwright|Playwright in ."
  - "grep DOOR_VERSION|SCHEMA_VERSION|_TERMINAL|LIVE_SESSION\\b|RENAME_SAID_MACHINE|DELETE_COPY_RUNTIME|SELECT_PUSH_ROWS_AFTER|def push_rows_after|def close_|def session_tick|def session_end|def _refresh|def prune_oldest_finished_from|def cancel_member_requests|def user_said|def record_said\\b in src"
  - "list_files {tests/browser/*.py,tests/load/*.py,tests/browser,tests/load} in ."
  - "grep playwright in ."
  - "grep said_entry_uuid|entry_uuid in src/amoeba/store"
  - "grep [Pp]laywright|WebKit|webkit in project-documents/user"
  - "grep _ALLOWED_FROM|_RESULT\\b|ReplyAction\\. in src/amoeba"
  - "grep session_stale_seconds|request_open_ttl_hours|said_keep_days|prune_after_days|needs_config in src/amoeba"
  - "grep remove_machine\\(|push_rows_after\\(|member_high_seq\\(|deliveries_since\\(|write_delivery\\(|TickEntry\\(|PushRow\\(|record_said\\(|SaidRecordView\\(|AttachedRecord\\(|SaidRecord\\(|EventRow|counterparty in src/amoeba"
  - "list_files tests/{store/test_push_reads.py,store/test_deliveries.py,store/test_message_sweep.py,store/test_machines.py,store/test_vocabulary_pinning.py,operations/test_session_steps.py,operations/test_set_up_remove.py,operations/test_needs_you.py,operations/test_said.py,operations/test_send_said.py,operations/\u2026 in ."
  - "grep Tests|pytest|--ignore|load in .github/workflows/ci.yml"
  - "grep counterparty|remove_machine\\(|sweep\\(|sweep_due\\(|push_rows_after\\(|member_high_seq\\(|deliveries_since\\(|PushRow\\(|TickEntry\\(|SaidRecord\\(|SaidRecordView\\(|AttachedRecord\\(|write_delivery\\(|EXPECTED_SCHEMA_VERSION|DOOR_VERSION|MessageKind|ReplyAction|tick_rig|session_steps_rig in tests"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in tests/load/door_load_support.py"
  - "grep load in project-documents/user/tasks/385-tasks.what-amoeba-knows.md"
  - "grep counterparty|push_rows_after\\(|member_high_seq\\(|deliveries_since\\(|sweep_due\\(|[^_]sweep\\(|remove_machine\\(|PushRow\\(|TickEntry\\(|EventRow|SaidRecordView\\(|AttachedRecord\\(|SaidRecord\\( in tests"
  - "grep MessageKind\\b|ReplyAction|RequestState\\b.*for|UserMessage|\\bkind\\b.*\\bnote\\b in tests"
  - "grep no counterparty|counterparty is None|raises|pytest.raises|ValueError|refus in tests/store/test_push_reads.py"
  - "grep pytest.raises|raises in tests/mcp_server/test_channel_event.py"
  - "grep CREATE TABLE|CREATE TRIGGER|CREATE INDEX|CREATE UNIQUE INDEX|AUTOINCREMENT|machine_rules in src/amoeba/store/schema"
  - "grep source|IN \\(|CHECK|def _ in tests/store/test_vocabulary_pinning.py"
  - "grep ALTER TABLE (messages|deliveries|said_records)|CHECK in src/amoeba/store/schema"
  - "grep (FROM|JOIN|UPDATE|INTO) (messages|deliveries)\\b in src/amoeba"
  - "grep inbox|Inbox|session_id|ClientValues\\(|here=|here: in src/amoeba/operations/served.py"
  - "grep session_id|PresenceState|def run_in_process|def _invoke_logged|def invoke\\b|def route\\b|def _dispatch|def place_served|here in src/amoeba"
  - "grep . in src/amoeba/mcp/server.py"
  - "grep PresenceState|session_id|def run_in_process|def _invoke_logged|def invoke|def route|def _dispatch|def place_served|ClientValues in src/amoeba"
  - "grep def serve_mcp|def mcp|class ClientHome|def two_machine_hub|def set_hub_timings in tests"
  - "grep Go back a version|restore|pre-migration|update_live in ."
  - "list_files {docs/store-contract.md,docs/cli-contract.md,docs/mcp-server.md,docs/hub-setup.md,tests/test_contract_docs.py,tests/store/test_migration_025.py,tests/hub/test_schema_24_start.py,tests/store/test_said.py,tests/operations/test_reply.py,tests/store/test_migrations.py} in ."
  - "grep def _prepare|def _load|DELETE_COPY_RUNTIME|close_|sessions in src/amoeba/hub/adoption_load.py"
  - "grep no-open|\\\"--kind\\\"|'--kind' in src/amoeba/cli"
  - "grep choices=|MessageKind in src/amoeba/cli"
  - "grep MessageKind|ReplyAction|kind|action in src/amoeba/mcp/message_tools.py"
  - "grep client_values_from_body|BODY_HERE|\"here\"|\"session\"|SESSION_KEY|BODY_SESSION|HERE_KEY|def body_keys|malformed_call|MALFORMED_CALL in src"
  - "grep message_from_row\\(|get_message\\(|SELECT_MESSAGE\\b|SELECT_LIVE_REQUESTS_OF|SELECT_REQUESTS_OF|SELECT_DUE_REQUESTS in src/amoeba"
  - "grep DOOR_VERSION|== 9|== 7|needs_you|_expected|Tests|ci\\.yml in tests"
  - "grep def differs_from_hub|write_behind_session\\(|DELETE_MACHINE_SESSIONS\\s*=|PushRow|TickEntry|deliver in src/amoeba"
  - "grep differs_from_hub|is_behind_the_hub|def is_ahead_of_hub in src/amoeba"
  - "grep calling|acting_machine|machine_id|token in src/amoeba/operations/served_runners.py"
  - "grep def run_reply|def run_inbox|def _caller\\b|reply\\(|inbox\\( in src/amoeba/operations/served_runners.py"
  - "grep machine in src/amoeba/operations/steps/context.py"
  - "grep complete slice|merge.*slice in .git/logs/HEAD"
  - "grep complete slice 2[67][0-9] in project-documents/user/tasks"
  - "grep raises|ValidationError|must have|is required|machine is None|machine=None in tests"
  - "grep text_cut|question_cut|MAX_SAID|MAX_RECORD|SAID_TEXT|_LIMIT\\b.*=|MAX_QUESTION|MAX_TEXT in src/amoeba"
  - "grep MAX_RESULT_LENGTH|MAX_BODY_LENGTH|MAX_SUBJECT_LENGTH|def bounded_text|MAX_REASON_LENGTH\\s*[:=] in src/amoeba"
  - "grep needs_config|needs config|config in project-documents/user/tasks/382-tasks.agents-board.md"
  - "grep needs_config|needs config in project-documents/user/slices"
  - "grep messages\\.|said_records|RequestState|MessageKind|def test_|PINS|: [A-Z][A-Za-z]+,?$ in tests/store/test_vocabulary_pinning.py"
sectionsInDocument: 17
sectionsCovered: 17
effort: xhigh
turns: 80
promptTokens: 7992242
cachedTokens: 7673043
cacheWriteTokens: 319125
completionTokens: 196036
durationSeconds: 824.9
costUsd: 1.069443
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Held-question query reads user rows as requests"
    location: "src/amoeba/store/sql_local_work.py:95-106"
  - id: F002
    severity: concern
    category: contracts
    summary: "The existing helper strips the page's text"
    location: "src/amoeba/operations/release_fields.py:23-25"
  - id: F003
    severity: concern
    category: correctness
    summary: "`render_reply` branches on the wrong field"
    location: "src/amoeba/cli/render/messages.py:166-171"
  - id: F004
    severity: concern
    category: coverage
    summary: "`ANSWER` and the id type are not wired into `reply`"
    location: "src/amoeba/operations/reply.py:56-66"
  - id: F005
    severity: concern
    category: contracts
    summary: "`UserMessage` and the effective state disagree"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:128-131"
  - id: F006
    severity: concern
    category: coverage
    summary: "No test for the page's no-repeat rule"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:304-309"
  - id: F007
    severity: concern
    category: proportionality
    summary: "A width check cites a criterion it does not trace to"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:323"
  - id: F008
    severity: concern
    category: proportionality
    summary: "Section 12 is too large for one commit"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:295-315"
  - id: F009
    severity: concern
    category: proportionality
    summary: "Section 5 is too large for one commit"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:162-184"
  - id: F010
    severity: note
    category: proportionality
    summary: "Section 7 is large but coherent"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:200-227"
  - id: F011
    severity: note
    category: existing-code
    summary: "The `send` command has no `kind` choices"
    location: "src/amoeba/cli/registration_messages.py:48-54"
  - id: F012
    severity: note
    category: coverage
    summary: "The session test rig cannot write a session-named delivery"
    location: "tests/operations/session_steps_rig.py:77-93"
  - id: F013
    severity: note
    category: contracts
    summary: "The 200-character question limit is not in the tasks"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:232-235"
  - id: F014
    severity: note
    category: correctness
    summary: "\"Both inserts\" in 2.1 names one insert"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:108"
  - id: F015
    severity: note
    category: sequencing
    summary: "The calling machine's source is not named for `reply`"
    location: "src/amoeba/operations/steps/session.py:90"
  - id: F016
    severity: note
    category: contracts
    summary: "`session`'s `needs_config` is not stated in the task"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:272-273"
  - id: F017
    severity: note
    category: contracts
    summary: "The `user` statements' module is inconsistent"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:164"
  - id: F018
    severity: note
    category: coverage
    summary: "The pinning test maps one enum per column"
    location: "tests/store/test_vocabulary_pinning.py:59-60"
  - id: F019
    severity: note
    category: sequencing
    summary: "Signed-in page calls from tests are not described"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:324"
  - id: F020
    severity: pass
    category: coverage
    summary: "The load gate is already wired"
    location: ".github/workflows/ci.yml:39-40"
  - id: F021
    severity: pass
    category: correctness
    summary: "Main matches the task file's facts about the store and callers"
    location: "src/amoeba/store/migrations.py:25"
  - id: F022
    severity: pass
    category: sequencing
    summary: "Test placement and commit markers"
    location: "project-documents/user/tasks/386-tasks.writing-to-a-session.md:82-104"
---

# Review: tasks — slice 386

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Held-question query reads user rows as requests

`SELECT_HELD_WORK` decides whether a held question is due by looking up `questions.request_id` in `messages` with no `kind = 'request'` filter (lines 101-105). A question with `amoeba-request: user:<n>` finds the user row, so it is never treated as unknown. An undelivered or answered user row is not in the ended-state list, so such a question is never due. That breaks the design's Test Case (design line 462) and the rule that every state has an exit. Task 3.3 (line 132) changes only `get_message`, and 3.4 (line 137) tests only `get_message`. Line 54's claim that every request query has `kind = 'request'` is wrong for this one. Add the filter here and list the query under 3.3. `SET_WAKE_MARK` (src/amoeba/store/sql_wakes.py:98-100) also has no kind filter. It is safe only while callers pass request ids, so say so or add the filter.

### [CONCERN] The existing helper strips the page's text

`bounded_text` is `StringConstraints(strip_whitespace=True, min_length=1, ...)`. The design says the page's `text` is "kept as typed" (design line 253). Tasks 8.2 (lines 232-235) and 8.3 (line 237) do not say so. `reply`'s answer already uses this helper (message_models.py:65). If `write_to_session` reuses it, leading and trailing whitespace is lost, and a 4,000-character text is stored shorter than typed. Say in 8.2 that the text is not stripped and that blank means whitespace only.

### [CONCERN] `render_reply` branches on the wrong field

Task 7.7 (line 220) says `render_reply` "uses it for a null `request`". On main, a null `request` is the rejection path (lines 168-169). A user-message answer also has a null `request` (design line 290: `user_message`, null for a request). Written as the task says, a successful answer prints as a rejection, or a rejection renders as a message. Branch on `user_message` first and keep the rejection path.

### [CONCERN] `ANSWER` and the id type are not wired into `reply`

Task 7.4 (line 211) adds `ReplyAction.ANSWER` and says `ReplyRequest.id` "also takes `user:<n>`", without saying how. `RequestId` forbids a colon (message_models.py:57-62), and `ReplyRequest.id` uses it (line 169). The request path indexes `_ALLOWED_FROM` (reply.py:56-60) and `_RESULT` (62-66) by action. `_problem` reads `_ALLOWED_FROM[request.action]` at line 171, and `_fields` (141-153) is a `match` with no default. Name the three places, the new id type, and the point where `answer` on a request returns `not_applicable`, which must come before line 171.

### [CONCERN] `UserMessage` and the effective state disagree

Task 3.1 defines `UserMessage` as "the columns a user row uses", with no session-liveness or heartbeat field. Task 3.2 says each read also takes whether the session is live and that row's last heartbeat, and `user_state(message, now)` needs both. Task 7.1 (line 202) builds `UserMessageView` "from a UserMessage and now". Name where the two fields live, on `UserMessage` or on a wrapper that 3.2 returns, so 7.1 and 9.1 share one type.

### [CONCERN] No test for the page's no-repeat rule

The Success Criterion "Nothing is sent again by itself" (design line 369) has a server half and a page half. The server half is covered by 5.3, since an undelivered message gets no delivery. The page half is stated but not tested. Task 12.4 says "The page never repeats a call by itself" (line 305), and 12.5 (lines 307-309) tests Send only after a press. Add a fake-timer test that leaves the page idle well past 15 seconds after a call with no reply, and asserts exactly one `fetch`.

### [CONCERN] A width check cites a criterion it does not trace to

The third bullet of 13.2 says "(Success Criterion)" and then requires Chromium and WebKit at 390 px. The design has no width criterion or Test Case. Its only mention is walkthrough step 1, "Narrow the window to a phone's width" (design line 405), which is a by-eye check. Either cut the browser width test, or cite the walkthrough and drop the criterion label.

### [CONCERN] Section 12 is too large for one commit

Section 12 has eight subitems covering fixtures, the message component, the send box and its rules, the session page, the needs-you form, activity, and three Vitest files, all in one commit. Split after 12.6. Make 12.1–12.6, with their tests, one commit, and 12.7–12.8 the next.

### [CONCERN] Section 5 is too large for one commit

Section 5 has eleven subitems over the sweep, the session-row removal sites (src/amoeba/operations/steps/session.py:53-146, src/amoeba/hub/call_sessions.py:88-106), `hub rm` (src/amoeba/store/machines.py:284-300) and adoption (src/amoeba/hub/adoption_load.py:108-142). Split into 5.1–5.5, 5.6–5.9 and 5.10–5.11, each with a commit marker after its tests.

### [NOTE] Section 7 is large but coherent

Section 7 has eleven subitems and fits one commit. If it grows during implementation, the reply path (7.4–7.6) is the natural cut.

### [NOTE] The `send` command has no `kind` choices

Task 1.5 (line 92) says `SendRequest.kind` accepts request and note "in ... the command's choices". The command has no choices list. `--note` is a `store_const` that sets `kind` to note, and the default is request. Only the model and the tool schema need changing. Drop "the command's choices" from 1.5.

### [NOTE] The session test rig cannot write a session-named delivery

The design lists this rig for the entry with no counterparty (design line 384). Task 4.4 (line 155) needs a delivery that names one of two sessions. `request_to` calls `write_delivery` with no session. Task 4.4 names only `test_session_steps.py`. Name the rig and give `request_to` a session argument.

### [NOTE] The 200-character question limit is not in the tasks

The design's API table gives `question` at most 200 characters (design line 254). Tasks 8.2 and 8.3 do not name the limit or its outcome. 8.3 covers "each other rule of the request" only generically.

### [NOTE] "Both inserts" in 2.1 names one insert

"Both inserts take the owner from `owner_for`" appears under `record_page_words`, which makes one insert. It probably means `record_said` and `record_page_words`. Say so.

### [NOTE] The calling machine's source is not named for `reply`

Task 7.2 (line 203) says inbox's runner passes "the calling machine". Task 7.5 (line 213) rejects a session on another machine, but names no source, and `reply` takes no machine argument today (src/amoeba/operations/served_runners.py:250-255). `session_tick` gets it from `acting_machine_id(transaction)` (session.py:90). Name that source in 7.2 and 7.5.

### [NOTE] `session`'s `needs_config` is not stated in the task

The design says this slice marks `session` `needs_config` and its runner passes the config on (design line 166). Task 10.1 says nothing about the flag or the stale seconds. Task 382 (line 138) already gives `session(store, document, config, ...)` a config argument, but neither file says whether its SERVED entry is `needs_config`. State it in 10.1 and check it when 382 merges.

### [NOTE] The `user` statements' module is inconsistent

Task 5.1 puts the statements in `store/user_messages.py`. The design's component table (line 90) and its statements paragraph (line 172) put the `user` SQL in `sql_user_messages.py`. The functions may stay in `user_messages.py`. The SQL belongs in `sql_user_messages.py`.

### [NOTE] The pinning test maps one enum per column

The test's dict maps `"messages.state"` to one enum (`RequestState`). Task 1.8 (line 101) says to pin it against `RequestState` and `UserMessageState` "together". State how the value becomes a union, or add the second pin the way the test structures it.

### [NOTE] Signed-in page calls from tests are not described

Task 13.3 (line 324) makes a page write every second, and 14.1 (line 334) writes "through a signed-in `amoeba view --no-open`, as the page does". Neither says how a test reaches a page call with a sign-in. That helper is 380's, and 380 is not on main. Name the helper or the 380 task that provides it.

### [PASS] The load gate is already wired

The `Tests` step runs bare `uv run pytest`. `tests/test_ci_gates_load.py:58-62` pins that, and `addopts` ignores only `tests/live` (line 71). A new `tests/load` case is gated without a CI task, so 13.3's statement (line 324) is accurate. 380 adds `tests/browser` to `addopts`, and its gate test changes with it.

### [PASS] Main matches the task file's facts about the store and callers

Checked on main: `EXPECTED_SCHEMA_VERSION` is 18, with migrations 001–018 (migrations.py:25). `DOOR_VERSION` is 7 (wire/times.py:13). `messages` has 22 columns, counted from 006 plus `owner_id` (011), `wake_wanted_at` (013), and `said_id` and `said_entry_uuid` (018). `messages_owner_required` exists (011:125). `sweep` and `sweep_due` have the six callers listed. `remove_machine(transaction, name)` takes no `now` (machines.py:284). `write_behind_session` runs in its own write transaction (call_sessions.py:88). `push_rows_after` reads the counterparty strictly (push_reads.py:44). `differs_from_hub` exists (status_machines.py:28). `PresenceState.session_id` exists (mcp/presence.py:55). `inbox` has no config (served.py:143).

### [PASS] Test placement and commit markers

Each section's test task follows its implementation (for example 2.2 after 2.1, 5.5 after 5.4, 7.6 after 7.4–7.5). Each commit marker closes a group whose tests are in that group, and 1.1 has its own commit for the fixture.

### Run Digest

- Response length: 29408 chars
- Response is newline-free: no
- Tool calls made: 79
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 80
- Tokens — prompt / cached / cache write / completion / reasoning: 7992242 / 7673043 / 319125 / 196036 / not computed
- Duration: 824.9 s
- Cost: $1.07 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22
