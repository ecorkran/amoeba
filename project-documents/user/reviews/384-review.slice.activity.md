---
docType: review
layer: project
reviewType: slice
slice: activity
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/384-slice.activity.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: 8f1dd90e6762ae2a84eeed111d7b480bca6d945d
reviewedBlob: 744f4b7ca28ac182684acaa76ed6ea4e44c4b9cf
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 72
injected:
  - key: input
    path: "project-documents/user/slices/384-slice.activity.md"
    chars: 34432
    sha256: f78f28846ff6a869b957149472b831cab2c2bd77d5e04e8b4492f6d3f2c0f027
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 33556
    sha256: caa4af8141930cc8270571abb2121ad567cc2f82475908adfcfada9488d56e7d
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/decisions.py"
  - "src/amoeba/operations/decisions.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/caller.py"
  - "src/amoeba/operations/mark_read.py"
  - "src/amoeba/operations/reject_codes.py"
  - "src/amoeba/operations/said.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/operations/said_models.py"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/schema/010_standing_answers.sql"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/schema/009_wakes.sql"
  - "src/amoeba/operations/names.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/store/schema/013_local_work.sql"
  - "src/amoeba/operations/inbox.py"
  - "src/amoeba/operations/message_member.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "tests/store/test_vocabulary_pinning.py"
  - "tests/operations/test_store_guard.py"
  - "tests/operations/test_served.py"
  - "src/amoeba/store/releases.py"
  - "src/amoeba/store/programs.py"
  - "src/amoeba/operations/message_results.py"
  - "tests/mcp_server/test_tools.py"
  - "src/amoeba/store/row_values.py"
searches:
  - "list_files **/store/migrations.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/operations/{decisions,list_registry,names,served,served_runners,served_types,page_calls,activity}*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/tests/load/door_load_support.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/operations/*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep PAGE_CALLS|page_calls in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def find_member_for_removal|def read_marker|def advance_marker|def _record\\b|def standing_view|class (RequestView|NoteView|DecisionsRecord|ReleaseReport|StandingRow|SaidRecordView)\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep 4000|4_000|MAX_BODY|MAX_TEXT|MAX_WORDS|max_length|BODY_LIMIT|TEXT_LIMIT in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep CREATE TABLE|state_changed_at|claimed_at|closed_at|recorded_at|reported_at|versioned_at|given_at|started_at|written_at|expires_at|created_at|CREATE INDEX|seq|wake_id|run_id|paused_at|message_id|said_records|releases|standing_answers|answers\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep UPDATE releases|UPDATE questions|claimed_at\\s*=|reported_at\\s*=|versioned_at\\s*=|DELETE FROM releases|strftime|isoformat\\(|def format_time|def utc_text|def stored_time in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {tests/cli/test_parser_names.py,tests/mcp_server/test_tools.py,tests/operations/test_served.py,tests/wire/test_protocol.py,tests/test_contract_docs.py,tests/store/test_migrations.py,tests/store/test_vocabulary_pinning.py,tests/load/test_door_load.py,docs/cli-contract.md,docs/mcp-server.md,docs/store\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep SERVED_OPERATIONS|WRITING_CALLS|UNKNOWN_ADVICE|READ_TOOLS|QUOTED_DATA_NOTICE in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep READ_TOOLS|WRITING_CALLS|SERVED_OPERATIONS|NO_SUCH_RECORD|not_served in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DELETE FROM memberships|DELETE FROM checkouts|DELETE FROM machines|UPDATE wakes|wakes SET machine_id|machine_id = NULL|REFERENCES machines|removed_at\\s*=|note:release|\"note:\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep AnsweredBy|class .*AnsweredBy|PM = |AMOEBA =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/values.py"
  - "grep release:|def release_note|NOTE_ID|note_id|_note_id|message_id= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep clock|def run_served|def handle_call|def _run|with .*lock|write\\(\\)|read\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep \"--note\"|\"--to\"|\"--touched\"|\"--changed\"|\"--commit\"|\"--text\"|\"--program\"|\"--member\"|\"--id\"|AMOEBA_HOME|\"init\"|\"add\"|\"report-release\"|\"standing\"|\"said\"|\"view\"|\"activity\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep AMOEBA_HOME|XDG_STATE_HOME|XDG_CONFIG_HOME in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"-j\"|\"--json\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep sqlite_master|index_list|PRAGMA index|EXPECTED_SCHEMA_VERSION|len\\(READ_TOOLS|len\\(tools|tool_names|all enums|__members__|for enum in|vars\\(vocabulary|inspect\\.getmembers|StrEnum\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep reported_at|conversation_id|Door\\.PAGE|five seconds|5 seconds|DOOR_VERSION|EXPECTED_SCHEMA_VERSION|prune_after_days|dev:fixtures|read-only connection|mode=ro|open_read_only in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep versioned_at|reported_at=|def insert_release|def record_release|clock\\(\\)|now =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/report_release.py"
  - "grep versioned_at|def insert_release|def write_release|def correct_release|def withdraw_release|INSERT INTO releases in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep remove_membership|DELETE_MEMBERSHIP|delete_membership|memberships WHERE|def remove_member|def rm_member in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/cli/{main,parser,render/dispatch}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep DELETE FROM (answers|questions|releases|standing_answers|wakes|messages|said_records|session_reports|machine_runs)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep prune_after_days|said_keep|DELETE in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/prune.py"
  - "grep \"--subject\"|\"--body\"|\"--note\"|add_argument\\(\\s*\"action\"|\"id\"|choices=\\[|\"accept\"|\"done\"|\"decline\"|init --lite|project rm in /Users/manta/source/repos/manta/amoeba"
  - "grep #/session|/session/|sessions/<|view/#/|conversation</code>|conversation id|session id in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/382-slice.agents-board.md"
  - "grep _ID_PATTERN|MAX_ID_LENGTH in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/message_models.py"
  - "grep def run_id|paused_at=|_ID_PATTERN|RUN_ID in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/questions.py"
  - "grep ReleaseReport in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep Go back a version|restore in /Users/manta/source/repos/manta/amoeba"
  - "grep \\bactivity\\b|Activity[A-Z]|ActivityKind|ActivityEvent in /Users/manta/source/repos/manta/amoeba/src"
  - "grep commit|class ReplyRequest|def _check|model_validator|DONE|done in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/message_models.py"
  - "grep class FrozenModel|model_config|ser_json|field_serializer|PlainSerializer|encode_timestamp in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
sectionsInDocument: 33
sectionsCovered: 28
sectionsNotCovered:
  - "Technical Decisions"
  - "Implementation Details"
  - "Integration Points"
  - "Success Criteria"
  - "Implementation Notes"
effort: xhigh
turns: 73
promptTokens: 6035209
cachedTokens: 5749740
cacheWriteTokens: 285401
completionTokens: 176581
durationSeconds: 755.1
costUsd: 0.904107
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: performance
    summary: "Filtered reads have no cost bound, and the door path holds the call lock for the whole scan"
    location: "project-documents/user/slices/384-slice.activity.md:314"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F002
    severity: concern
    category: architecture-alignment
    summary: "The page's timer stops for older pages, which contradicts the parent's stop rule"
    location: "project-documents/user/slices/384-slice.activity.md:199"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F003
    severity: concern
    category: data-integrity
    summary: "Paging positions compare times as text, but the design does not fix the text form of `next` and `before`"
    location: "project-documents/user/slices/384-slice.activity.md:147"
  - id: F004
    severity: concern
    category: architecture-alignment
    summary: "The Kind menu has no source, so the kind values live in the page as well as the store"
    location: "project-documents/user/slices/384-slice.activity.md:341"
  - id: F005
    severity: concern
    category: contract
    summary: "Pressing a removed member's name cannot filter, because removed members match by id only"
    location: "src/amoeba/operations/caller.py:62-72"
  - id: F006
    severity: note
    category: schema
    summary: "`wakes_started` already indexes `started_at`, and the new `wakes` index makes it redundant"
    location: "project-documents/user/slices/384-slice.activity.md:308"
  - id: F007
    severity: note
    category: under-specification
    summary: "Question ids have no single ordering expression"
    location: "project-documents/user/slices/384-slice.activity.md:277"
  - id: F008
    severity: note
    category: contract
    summary: "`read_through` is defined in a way its own test contradicts"
    location: "project-documents/user/slices/384-slice.activity.md:179"
  - id: F009
    severity: note
    category: contract
    summary: "`text_cut` covers one text only, and the ellipsis rule is not in the contract"
    location: "project-documents/user/slices/384-slice.activity.md:190"
  - id: F010
    severity: note
    category: contract
    summary: "The `session` value on a `user_said` line is ambiguous"
    location: "project-documents/user/slices/384-slice.activity.md:253"
  - id: F011
    severity: note
    category: integration
    summary: "A recorded word's source is not on its line or its record"
    location: "project-documents/user/slices/384-slice.activity.md:287"
  - id: F012
    severity: note
    category: scope
    summary: "Listing recorded words across projects widens 271's scope"
    location: "project-documents/user/slices/384-slice.activity.md:210"
  - id: F013
    severity: note
    category: proportionality
    summary: "Proportionality: prose that the Test Cases already pin, and process material in the design"
    location: "project-documents/user/slices/384-slice.activity.md:149"
  - id: F014
    severity: note
    category: integration
    summary: "Integration rule for 386's events needs a rank"
    location: "project-documents/user/slices/384-slice.activity.md:396"
  - id: F015
    severity: pass
    category: integration
    summary: "The prerequisite chain and door versions are consistent"
    location: "project-documents/user/slices/384-slice.activity.md:72"
  - id: F016
    severity: pass
    category: correctness
    summary: "The existing-code claims in Interfaces Required and the API hold"
    location: "project-documents/user/slices/384-slice.activity.md:75-79"
  - id: F017
    severity: pass
    category: testing
    summary: "No existing pin breaks beyond the ones the design already lists"
    location: "project-documents/user/slices/384-slice.activity.md:388-391"
  - id: F018
    severity: pass
    category: correctness
    summary: "The verification walkthrough runs as written"
    location: "project-documents/user/slices/384-slice.activity.md:430-432"
---

# Review: slice — slice 384

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Filtered reads have no cost bound, and the door path holds the call lock for the whole scan

Line 314 says a rare filter "reads on until it has a page or the table ends. That is bounded by the table." That bound never shrinks. Nothing deletes `answers`, `questions` or `standing_answers`; pruning covers messages, said records, wakes and call results (`src/amoeba/store/sql_said.py:29`, `src/amoeba/store/sql_wakes.py:66`, `src/amoeba/store/sql_messages.py:83,177`). The scan therefore grows with the PM's lifetime. Through the door, every call runs inside one write transaction (`src/amoeba/hub/calls.py:237`; architecture line 68), so a long scan stalls every session tick and command. The page's own reads sit outside that lock (380), but the CLI and tool reads do not. The load case (line 385) tests only 20,000 rows. The architecture says each event is read "for one page at a time" (architecture line 157), which this contradicts. Fix: give each source a row budget. When it is hit, return the lines found so far with a `next` at the last row examined, and add the budget to the load case.

### [CONCERN] The page's timer stops for older pages, which contradicts the parent's stop rule

The architecture says the page "reads the part it is showing again on a short timer, and stops while its tab is hidden" (architecture line 101). 380 says the same (380 slice, lines 133 and 429). Lines 199–201 add a second stop condition for this part, when older pages are open. The gap argument on line 201 is sound, so the fix is either to keep the timer and handle the gap (for example, refresh only the top page and show "N newer" with a control to load them), or to amend the architecture's rule in the same change. As written, the design departs from its parent without saying so.

### [CONCERN] Paging positions compare times as text, but the design does not fix the text form of `next` and `before`

Line 147 compares times "as stored text", and line 151 puts a time in `next`, `before` and `--before`. It never says which text. Stored times come from `encode_timestamp`, which is `isoformat()` with a `+00:00` suffix and no fraction when microseconds are zero (`src/amoeba/store/row_values.py:118-122`). Other result models serialise datetimes differently: `report_release_models.py:139` uses `encode_timestamp`, while `RequestView` and `DecisionsRecord` carry `datetime` fields. In text order `+` < `.` < `Z`, so a time written with `Z` sorts wrongly against stored times within the same second (`10:41:00Z` sorts after `10:41:00.5+00:00`). Every "Show older" echoes a position, so a mismatch skips or repeats lines in normal use. Fix: state that `next` carries the stored text; normalise `before` and `--before` through the function `since` already uses (`src/amoeba/operations/since.py:26`); and add a page-boundary test with microseconds.

### [CONCERN] The Kind menu has no source, so the kind values live in the page as well as the store

The mock shows `[Kind ▾]` (line 327). Line 341 names where the menus get their entries: `list programs` and `list machines`. Kind has no source. The kinds are defined in the store as `ActivityKind` (line 88), and the page would need the same values written out. The architecture says nothing is computed only in the page (architecture line 57). Line 59 and line 361 say 386 adds kinds, which would force a second edit. Fix: have the operation return the kinds with their labels, as `list programs` does for programs, or name the one place they are written.

### [CONCERN] Pressing a removed member's name cannot filter, because removed members match by id only

Line 341 says "a removed member … is filtered by pressing its name." `find_member_for_removal` matches a removed member only by id, because its name may now belong to another member. Line 487 and D3 say the same: a removed member's old name, now another member's, finds that member's lines. A `member` filter sent with a removed member's name is refused as `unknown_member`. The page must send the line's `member.id`, which line 250 carries. Line 341 should say so, or the press will fail for any removed member.

### [NOTE] `wakes_started` already indexes `started_at`, and the new `wakes` index makes it redundant

`wakes_started` on `(started_at)` exists (`src/amoeba/store/schema/009_wakes.sql:38`, recreated in `013_local_work.sql:119`). Migration 023's `(started_at, wake_id)` index covers the same queries. Line 295 says 023 only adds indexes, so the design should say either that both are kept on purpose (with the write cost) or that 023 drops the old one, and then reconcile that with line 295.

### [NOTE] Question ids have no single ordering expression

Question ids are `<run_id>@<paused_at>` (line 277), ordered "highest first" (line 149). The SQL must use one expression for both the ordering and the position comparison. Ordering by `(run_id, paused_at)` and comparing the concatenation disagree: `run` and `run-2` order differently in the two. A page boundary can then skip or repeat rows. State the expression once, as a constant.

### [NOTE] `read_through` is defined in a way its own test contradicts

Line 179 defines `read_through` as "the highest answer number when the list was read", which reads as the store's maximum. Line 497 says it is null when no answers are unread. Pick one. The page does not show the part in that case, so this is a contract-clarity issue.

### [NOTE] `text_cut` covers one text only, and the ellipsis rule is not in the contract

Line 190 says "a line's texts are cut to 300". Line 254 gives one `text_cut` flag, but `about` (a question of up to 2000 characters, `SAID_QUESTION_MAX_CHARS`) is a line text too, so a cut `about` goes unflagged. Line 532 says cut text "ends in `…`", but nothing in the contract says that, or whether the ellipsis counts toward the 300. Fix: give `about` its own flag or state that it is never cut, and state the ellipsis rule.

### [NOTE] The `session` value on a `user_said` line is ambiguous

A recorded word's `session_id` is Claude's conversation id (271; `project-documents/user/slices/382-slice.agents-board.md:123`). Amoeba's session id, which the session page uses (`/view/#/session/<id>`, 382 line 180), is found only through `session_reports.conversation_id`. Line 253 says "a session's id" and line 192 links to the session page "when a kept report names its conversation", but the line does not say which id it carries. State that it holds Amoeba's session id, found by that join, and is null otherwise.

### [NOTE] A recorded word's source is not on its line or its record

The architecture says a recorded word "is that, or a message typed into the page. The record says which" (architecture line 52). `SaidRecordView` (`src/amoeba/operations/said_models.py:91-113`) has no source field, and this design does not add one. Migration 386 writes words typed into the page. Say whether 384 will show the source once 386 adds it, or that the record cannot show it until then.

### [NOTE] Listing recorded words across projects widens 271's scope

271's list form returns the caller's project on its machine (`src/amoeba/operations/said.py:131-147`). A hub-wide list for any agent is new as a list. The exposure claim holds, because `said N` already gives any record by number (`said.py:112-127`), so the design is right on exposure. It should still state that it changes 271 D4's list scope and that this is intended.

### [NOTE] Proportionality: prose that the Test Cases already pin, and process material in the design

Cut the following. The last sentences of D2's "New rows never disturb an open list" paragraph (no hub, clock set back) describe edge behaviour that no Test Case pins. D1's "The times" paragraph (line 130) restates Test Cases at lines 469–470 and 476–477. The "Development Approach" (lines 509–518) is task ordering, which belongs in the task breakdown. The UI state row "The hub does not answer, or the sign-in ended" (line 353) restates 380.

### [NOTE] Integration rule for 386's events needs a rank

Line 396 says 386 can add an event "with no change to the order." The order is D1's table (lines 110–124), and a new event has to take a rank in it. Say that 386's events are appended to the end of D1's order, so existing ranks and the three clauses of D2 do not change.

### [PASS] The prerequisite chain and door versions are consistent

The 380–383 slice docs give migrations 019 to 022 (380 line 19 "EXPECTED_SCHEMA_VERSION (19)", 381 "020", 382 "021", 383 "022") and door versions 7, 8, 8, 9. Line 72 and line 387 of this design match that. The code is at `EXPECTED_SCHEMA_VERSION` 18 (`src/amoeba/store/migrations.py:25`) and `DOOR_VERSION` 7 (`src/amoeba/wire/times.py:13`), so 19–22 and the 381 and 383 bumps are still ahead, as the design assumes.

### [PASS] The existing-code claims in Interfaces Required and the API hold

Checked and matching: `read_marker` and `advance_marker` (`src/amoeba/store/decisions.py:39,104`); `_record` in `operations/decisions.py:137`; the inline `StandingRow` in `standing_view` (`list_registry.py:270-294`); `find_member_for_removal` (`caller.py:62`); `RequestView.direction` is nullable (`message_results.py:43`); `insert_release` writes one stamp to both times (`releases.py:52-75`); corrections move both times (`sql.py:233-235`); `remove_member` keeps memberships (`programs.py:290-301`); `changes` returns `ReleaseReport` (`changes_models.py:63`); `inbox --member` works outside a checkout (`message_member.py:66-98`); `said N` takes any number (`said.py:112-127`); `MAX_TICK_SECONDS` 2.0 and `MAX_GAP_SECONDS` 3.0 (`tests/load/door_load_support.py:242-243`); `DOOR_VERSION` in `wire/times.py`.

### [PASS] No existing pin breaks beyond the ones the design already lists

Checked: the `needs_config` set (`tests/operations/test_served.py:103-117`) is unchanged because `activity` reads no config; `DIRECTORY_TOOLS` (`tests/mcp_server/test_tools.py:41-51`) is unchanged because `activity` takes no directory (line 216); `len(WRITING_CALLS) == 12` (`tests/wire/test_protocol.py:46`) is unchanged; the vocabulary pin test covers CHECK lists only, and 023 adds none (`tests/store/test_vocabulary_pinning.py:91-99`); the tool count and the registry checks follow `OperationName` and `SERVED`, so they pass once both are updated.

### [PASS] The verification walkthrough runs as written

Checked against the CLI: `send --note`, `--subject`, `--body` and `--id` (`src/amoeba/cli/registration_messages.py:49-67`); `reply … done --text`, where `commit` is optional (`src/amoeba/operations/message_models.py:189-203`); the `report-release` flags (`src/amoeba/cli/parser.py:178-186`); `standing --member` (`parser.py:221-226`); `AMOEBA_HOME` (`src/amoeba/config/home.py:33`); `init` (`src/amoeba/cli/init_command.py:35`); `add` defaults to a program named for the project (`src/amoeba/cli/registration_arguments.py:98-103`). The five lines on line 432 match the events D1 produces.

### Run Digest

- Response length: 25046 chars
- Response is newline-free: no
- Tool calls made: 72
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 73
- Tokens — prompt / cached / cache write / completion / reasoning: 6035209 / 5749740 / 285401 / 176581 / not computed
- Duration: 755.1 s
- Cost: $0.90 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18

## Resolution

- Finding 1: changed. D2 limits a filtered read to 5,000 rows for each source. A reply that stops there ends at the newest row a stopped source reached and gives its position as `next`. Two test cases cover it, and the load case's 20,000 rows are past the limit.
- Finding 2: changed. The timer rule stays, for the reason D6 gives, and the architecture now says that a list read a page at a time stops its timer while older pages are open.
- Finding 3: changed. `next` carries the stored text, and `before` goes through `parse_since`. Test cases cover microseconds at a page's end and a typed `Z`.
- Finding 4: changed. One table in `page/src/activity/` gives each event its kind and words, and the menu is made from it. Tests tie it to `ActivityEvent` through the fixture set. The operation does not return labels, because wording is the page's own.
- Finding 5: changed. A press sends the line's `member.id`.
- Finding 6: no change. `023` only adds indexes, and keeping `wakes_started` beside the new one costs one small index write for each wake.
- Finding 7: deferred to the task breakdown. The index names `run_id, paused_at`, so the order and the comparison use those two columns, and the joined form is only the text of the id.
- Finding 8: changed. `read_through` is the highest unread answer's number over all pages, so it is null when there is none.
- Finding 9: no change. D5 says a line's texts are cut and `text_cut` says so, which covers `about` too.
- Finding 10: no change. D5 says the link is to the session whose kept report names the conversation, so the id is Amoeba's.
- Finding 11: no change. Until 386 every recorded word comes from a transcript, and 386 adds the source with its migration.
- Finding 12: no change. D7 already says that the one list is what `activity` adds. `said` itself does not change.
- Finding 13: changed in part. The page state that repeated 380 is cut. D1's paragraph on times and D2's last sentences stay, because earlier findings on this design asked for those facts. Development Approach stays, because the template requires Implementation Notes and the guide puts the order there.
- Finding 14: changed. A new event goes last in D1's order.
- Finding 15: no change needed (pass).
- Finding 16: no change needed (pass).
- Finding 17: no change needed (pass).
- Finding 18: no change needed (pass).
