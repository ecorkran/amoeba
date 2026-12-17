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
reviewedSha: 9dab70c87e91238577f975416d2436e823e7e1a2
reviewedBlob: 81b2b6809f9f0ac83061ddfa26ea0ffa73258772
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 40
injected:
  - key: input
    path: "project-documents/user/slices/382-slice.agents-board.md"
    chars: 30339
    sha256: 8ff9141470d679daeb734d5b72993a60e801c07b6ddcfc720b8042d19cfe055c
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
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "project-documents/user/slices/381-slice.session-report.md"
  - "project-documents/user/slices/380-slice.browser-door.md"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/operations/steps/models_said.py"
  - "src/amoeba/store/schema/014_sessions_across_machines.sql"
  - "src/amoeba/store/schema/003_question_lifecycle.sql"
  - "src/amoeba/store/programs.py"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/config/home.py"
searches:
  - "list_files **/operations/{list_sessions,status_machines,names,served,served_runners,served_types,page_calls,same_checkout,session_view}.py in ."
  - "list_files **/store/{said,questions,sessions,checkouts,session_reports,migrations}.py in ."
  - "list_files **/store/schema/*.sql in ."
  - "list_files project-documents/user/slices/*.md in ."
  - "list_files **/cli/{stand_in_command,report_turn_command,parser,main}.py in ."
  - "list_files **/cli/render/{sessions,session,dispatch}.py in ."
  - "grep list_sessions|list sessions|def .*sessions in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*=|def machine_runs|def checkouts_on_machine|def _entry|def live_sessions|def get_member\\b|def said_record|session_id.*(re\\.|pattern|shape|_SHAPE|_ID) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep CREATE TABLE (IF NOT EXISTS )?(questions|machine_runs|checkouts|sessions)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep claude-settings|say_keep|said_keep_days|prune_after_days|session_stale_seconds|notice in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION\\b|EXPECTED_SCHEMA_VERSION\\b|claude-settings|prune_after_days|said_keep_days|session_stale_seconds in /Users/manta/source/repos/manta/amoeba/src"
  - "grep sweep|hide_input_in_errors in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep machine_id|machines in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/013_local_work.sql"
  - "list_files {docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/hub-setup.md,scripts/update_live.py,tests/cli/test_parser_names.py,tests/mcp_server/test_tools.py,tests/operations/test_served.py,tests/wire/test_protocol.py,tests/test_contract_docs.py,tests/test_json_unchanged_269.py,tests/load/*\u2026 in ."
  - "grep def sweep\\b|sweep\\(|CALL_RESULT_LIFETIME|DELETE FROM call_results|SELECT_MEMBER\\b\\s*[:=]|removed_at IS NULL in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep --text|\"answer\"|add_parser\\(\"answer\"|add_parser\\(\"said\"|add_parser\\(\"list\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep Go back a version|restore in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep local/bin/amoeba|def delete_expired|DELETE_EXPIRED\\b|checkout=|\"session\"|OperationName\\.|SESSION_TICK\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep local/bin/amoeba|SESSION_TICK|SESSION\\b|SAID\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep checkout in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/questions.py"
  - "grep def restore|restore in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep command|which|argv|\\.local|bin/amoeba in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/claude_hooks.py"
  - "grep checkout=|checkout:|\\.checkout\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep SAID_TEXT_MAX_CHARS\\s*[:=]|extra\\s*=\\s*['\"]forbid|resolve\\(\\)|os\\.getcwd|Path\\.cwd\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/mcp/{tools,session_tools,presence}.py in ."
  - "grep class StepModel|extra=|session_id in /Users/manta/source/repos/manta/amoeba/src/amoeba"
sectionsInDocument: 36
sectionsCovered: 33
sectionsNotCovered:
  - "Architecture"
  - "Technical Decisions"
  - "D4 \u2014 Every list has a length, and says when there is more"
effort: xhigh
turns: 41
promptTokens: 1698989
cachedTokens: 1503112
cacheWriteTokens: 195853
completionTokens: 132801
durationSeconds: 594.2
costUsd: 0.511147
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: architecture-alignment
    summary: "Board arrangement is computed only in the page"
    location: "project-documents/user/slices/382-slice.agents-board.md:96"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F002
    severity: concern
    category: under-specification
    summary: "`session` on the machine door writes, so \"writes nothing\" holds only on the page path"
    location: "project-documents/user/slices/382-slice.agents-board.md:154"
  - id: F003
    severity: concern
    category: under-specification
    summary: "A conversation's words can disappear after `rows` reports"
    location: "project-documents/user/slices/382-slice.agents-board.md:136"
  - id: F004
    severity: concern
    category: integration
    summary: "`session` shows no runs for a session on the calling machine"
    location: "project-documents/user/slices/382-slice.agents-board.md:241"
  - id: F005
    severity: concern
    category: security-scope
    summary: "Any machine caller can read any session's words, questions and runs"
    location: "project-documents/user/slices/382-slice.agents-board.md:51"
  - id: F006
    severity: concern
    category: integration
    summary: "The hook child's `session_id` is not in 381's payload"
    location: "project-documents/user/slices/382-slice.agents-board.md:134"
  - id: F007
    severity: concern
    category: operator-walkthrough
    summary: "The operator walkthrough says \"Nothing to do\" for sessions open before the upgrade"
    location: "project-documents/user/slices/382-slice.agents-board.md:495"
  - id: F008
    severity: concern
    category: proportionality
    summary: "D4's paging is heavier than the requirement"
    location: "project-documents/user/slices/382-slice.agents-board.md:173"
  - id: F009
    severity: note
    category: integration
    summary: "Frontmatter omits 384 as an interface"
    location: "project-documents/user/slices/382-slice.agents-board.md:9"
  - id: F010
    severity: note
    category: under-specification
    summary: "The refusal that must not quote `conversation` needs a config the design does not name"
    location: "project-documents/user/slices/382-slice.agents-board.md:134"
  - id: F011
    severity: note
    category: under-specification
    summary: "Question field names and \"open\" and \"settled\" do not match the schema"
    location: "project-documents/user/slices/382-slice.agents-board.md:240"
  - id: F012
    severity: note
    category: under-specification
    summary: "The `Session` column's length and placement are unstated"
    location: "project-documents/user/slices/382-slice.agents-board.md:53"
  - id: F013
    severity: note
    category: edge-case
    summary: "First-prompt words depend on a report that can be lost"
    location: "project-documents/user/slices/382-slice.agents-board.md:140"
  - id: F014
    severity: note
    category: edge-case
    summary: "Resumed-conversation identity is assumed"
    location: "project-documents/user/slices/382-slice.agents-board.md:139"
  - id: F015
    severity: note
    category: under-specification
    summary: "Path matching depends on both sides being stored resolved"
    location: "project-documents/user/slices/382-slice.agents-board.md:161"
  - id: F016
    severity: note
    category: architecture-alignment
    summary: "Old waiting reports are not marked old, against the parent's rule"
    location: "project-documents/user/slices/382-slice.agents-board.md:119"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F017
    severity: note
    category: operator-walkthrough
    summary: "Going back a version with machines still on this release"
    location: "project-documents/user/slices/382-slice.agents-board.md:504"
  - id: F018
    severity: note
    category: ui-accuracy
    summary: "The page says \"ended\" for a session whose heartbeat has lapsed"
    location: "project-documents/user/slices/382-slice.agents-board.md:321"
  - id: F019
    severity: note
    category: under-specification
    summary: "A removed member's session loses its member name"
    location: "project-documents/user/slices/382-slice.agents-board.md:237"
  - id: F020
    severity: note
    category: test-coverage
    summary: "Test Cases miss two edges"
    location: "project-documents/user/slices/382-slice.agents-board.md:449"
  - id: F021
    severity: note
    category: proportionality
    summary: "The walkthrough and card states restate 381, and the sign-in row restates 380"
    location: "project-documents/user/slices/382-slice.agents-board.md:395"
---

# Review: slice — slice 382

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Board arrangement is computed only in the page

Line 96 makes the grouping, the order and the address plain functions in the page, and D6 (lines 199–204) defines the card order there. The parent says "Nothing is computed only in the page," and that whatever the page shows is an operation that the CLI gives the same result for (380-arch.hub-view.md:57). A CLI user gets no arrangement, and no operation can be tested for the board's order. Fix: have the operation return the cards in D6's order, with the page doing only layout. The address (D5) is UI state and can stay in the page, or the parent can be amended to exempt presentation order.

### [CONCERN] `session` on the machine door writes, so "writes nothing" holds only on the page path

D2 (line 154) and Technical Requirements (line 360) say `session` runs on the read-only connection, writes nothing, sweep included, and that a test finds an expired word still stored. That holds for the page's call. The CLI and MCP `session` go through the machine door, and every machine call runs `delete_expired_said` inside its write scope before the operation (src/amoeba/hub/calls.py:328–330). So `amoeba session` deletes expired words, and the test at line 360 fails if it goes through `/call/`. Fix: say the machine path uses the normal write scope and its sweep as every call does, and scope the read-only and expired-word requirements to the page's call and its test.

### [CONCERN] A conversation's words can disappear after `rows` reports

Line 136 says a session's words are the records of "any conversation its reports name." D4 (line 173) limits the reports shown to `rows`, and the design never says the conversation set is read from every kept report. If the set comes from the shown rows, then after `/clear` the earlier conversation's words drop from the page once the newer one has written 20 reports, about ten turns, since a turn writes a working and an idle report. That happens in normal use, and no test catches it. Fix: take the distinct `conversation_id`s from all the session's kept reports, which the `(session_id, report_id)` index covers, and add the test "more reports than `rows` after `/clear`: the earlier words still show" (after line 451). State also that an older conversation's words go with its reports at `prune_after_days`, even when `said_keep_days` is longer, and that this is intended.

### [CONCERN] `session` shows no runs for a session on the calling machine

Line 241 takes the runs "as `status` gives them for another machine." `read_machines` gives the calling machine no stored report (src/amoeba/operations/status_machines.py:75 passes `None` for the calling machine, and line 90 sets `calling=reports is None`), so `_entry` returns no run lines. `amoeba session ID` on the session's own machine, which is what walkthrough step 3 (lines 417–424) does in no-hub mode, shows no runs. The page shows them for the same session. That breaks the parent's rule that the CLI gives the same result (380-arch.hub-view.md:57). Fix: say how a session on the calling machine gets its runs, from the stored report as the page does, and add a test.

### [CONCERN] Any machine caller can read any session's words, questions and runs

The design makes `session` an MCP tool and a machine-door call, and says nothing about the caller's scope. The parent's current state says `status` shows questions and runs "for the caller's member or, with none, for every program" (380-arch.hub-view.md:73), and the earlier rule scopes an operation's caller to "the member whose checkout the call came from" (380-arch.hub-view.md:47). Under this design, an agent on any joined machine can read another program's questions, runs and words by session id. The PM's words are already readable through `amoeba said` (line 510), so the new exposure is other members' questions and runs and any session's reports. Fix: decide the scope for machine callers, owner-only or the caller's own member, and state it here.

### [CONCERN] The hook child's `session_id` is not in 381's payload

Line 134 says the hook child sends "the `session_id` from the hook's input, which 381's child already has for its log." 381's D3 lists the child's environment payload as state, line, client process and `hook_order` (381-slice.session-report.md:162). It says the child's log carries the `session_id` (line 166) without saying how the child gets it. The conversation tie needs the id in the child, so 381's payload has to gain it. Fix: name that change in 382, and add it to 381's test list, since 381 is built first.

### [CONCERN] The operator walkthrough says "Nothing to do" for sessions open before the upgrade

Row 495 says sessions open before the upgrade show cards and words "after the next hook report," with "Nothing to do." But 381 says a session whose server predates the upgrade has no client process, so its hook reports are `no_session`, and it is listed as behind (381-slice.session-report.md:270). Row 494 says to restart open sessions, and D7's card (line 209) asks for a restart. Line 209 also says a behind session's "hooks and tool do not reach the hub." That is wrong: its hooks reach the hub and come back `no_session`. Fix: row 495 should say "Restart the session; until then it is behind and has no words," and line 209 should say the hooks reach the hub and find no session.

### [CONCERN] D4's paging is heavier than the requirement

The requirement is that every list has a length and says when there is more. D4 adds a `rows` argument from 1 to 200 on the CLI, the MCP tool and the page (lines 173 and 220), a "Show more" control that asks for 20 more each time, an "older ones are not shown" message at 200, and a default of 20 that three places repeat. Cut it to a fixed cap held in one constant beside the request model. Keep the `more` flag, which test line 463 depends on. Drop the `--rows` option, "Show more" and the 200 ceiling.

### [NOTE] Frontmatter omits 384 as an interface

The frontmatter lists 383 and 386. The design's own Integration Points name 384 (line 337), and the plan says 382 provides "the conversation on a session report, which 384 can use" (380-slices.hub-view.md:94). Add 384 so the dependency is tracked.

### [NOTE] The refusal that must not quote `conversation` needs a config the design does not name

The design names "the same shape check as `said_record`'s `session_id`." The validator alone does not keep input out of a refusal. `SaidRecordRequest` has `hide_input_in_errors=True` (src/amoeba/operations/steps/models_said.py:44). Name the same config on `session_report`'s request model, which 381 defines, or test line 456 fails.

### [NOTE] Question field names and "open" and "settled" do not match the schema

The result names `asked_at` and `changed_at`. The questions table has `claimed_at` and `updated_at` (src/amoeba/store/schema/003_question_lifecycle.sql:25–26), and `slice_label` does exist (line 27). Name the mapping. D4 (line 177) and test line 462 use "open" and "settled" without defining them. The states are `claimed`, `answered`, `waiting_on_pm` and `closed` (003 line 22), and `operations/list_view.py` already has a `SettledQuestion`. Point to its definition.

### [NOTE] The `Session` column's length and placement are unstated

Line 53 says the column holds "the start of the id." The id rule (line 220) needs eight characters, so the column must show at least eight. The text comes from `sessions_section`, which `status` shares (src/amoeba/cli/render/sessions.py:27–35, 63). The column would therefore also change `status` text unless the design says otherwise. Say whether `status` changes and where the column sits beside 381's State and Doing columns.

### [NOTE] First-prompt words depend on a report that can be lost

D1 says the first prompt's words show because "the tie is made when reading." The tie exists only where a kept report names the conversation. 381 stops after its retries (381-slice.session-report.md:164), so a first-prompt report refused every time leaves its words untied. The retries cover about 15 seconds, so this is rare, but the limit should be stated.

### [NOTE] Resumed-conversation identity is assumed

Line 139 asserts that a resumed conversation keeps its id, and test line 453 expects the earlier words. Neither 381 nor 382 checks this on a live client; 381 checks process trees and dialog events. If two windows resume one conversation at once, both pages show the same words, which contradicts line 132's rule. Check resume on a live client, or state the outcome.

### [NOTE] Path matching depends on both sides being stored resolved

D3 compares path text and never says how paths are normalized. The sources differ: `operations/here.py:99` resolves a path, but `mcp/presence_task.py:47` stores `Path.cwd()` as the session's directory. The rule works only if all four sources (checkouts, sessions, questions, runs) are stored resolved. Say so in D3, and add a test with a symlinked checkout.

### [NOTE] Old waiting reports are not marked old, against the parent's rule

The parent says "a report older than its limit is shown as old" (380-arch.hub-view.md:61). 381 D8 (381-slice.session-report.md:252) exempts `waiting` and `idle` from silence, so a question left for days reads "Waiting on you" with an age and no mark. 382 inherits this in the card table at line 119. Either the parent's rule or 381's decision should govern, and the design should say which.

### [NOTE] Going back a version with machines still on this release

The going-back row covers the store and config only. A machine still on this release sends `conversation` and calls `session` to a restored older hub, which refuses both, because step models forbid unknown fields (src/amoeba/operations/steps/model_base.py:18). Reports are lost and the page's `session` call fails until the machines go back too. That is not a dead end, but the row should say so.

### [NOTE] The page says "ended" for a session whose heartbeat has lapsed

The state reads "This session has ended," and a sleeping laptop shows that until its next tick (test line 465), after which the same id comes back. Use wording that does not claim the session is over, such as "Not running now."

### [NOTE] A removed member's session loses its member name

The `ended` object takes the member's name, but `session_reports` stores only `member_id` (381-slice.session-report.md:309). `get_member` hides removed members (src/amoeba/store/programs.py:97, via `ACTIVE_MEMBER` in src/amoeba/store/sql.py:67–68), so the name cannot be read for a removed member, and test line 466 cannot pass as written. Use `get_member_any` (src/amoeba/store/programs.py:102), or drop the name for a removed member.

### [NOTE] Test Cases miss two edges

(a) A `rows` of 0 or 201 should give `malformed`. The range is stated at line 173 but has no test. (b) A `session` call from the session's own machine should show its runs; see the calling-machine finding above. Add both lines.

### [NOTE] The walkthrough and card states restate 381, and the sign-in row restates 380

Step 2's client script (lines 395–408) repeats 381's walkthrough script (381-slice.session-report.md:397–410). The card-state table (lines 117–123) restates 381's state table (381-slice.session-report.md:107–113). The `/view/#code=...` row (line 188) restates 380's sign-in. Cut each to a reference.

### Run Digest

- Response length: 21268 chars
- Response is newline-free: no
- Tool calls made: 40
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 41
- Tokens — prompt / cached / cache write / completion / reasoning: 1698989 / 1503112 / 195853 / 132801 / not computed
- Duration: 594.2 s
- Cost: $0.51 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
