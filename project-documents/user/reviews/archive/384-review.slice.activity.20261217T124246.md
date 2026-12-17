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
reviewedSha: 9fc1a7bb7e5964ba7cc219a0ae9cdec0415e43a5
reviewedBlob: c09ae0a4034a9b3820c3df0c2e992eec0cded164
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 86
injected:
  - key: input
    path: "project-documents/user/slices/384-slice.activity.md"
    chars: 31738
    sha256: 398ef3bdcdb3198c69c43286ab352196849fbd1911d9fb1c5ef4e42ca4af10ad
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
  - "project-documents/user/slices/381-slice.session-report.md"
  - "src/amoeba/store/row_values.py"
  - "src/amoeba/operations/mark_read.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/store/sql_machines.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/operations/caller.py"
  - "src/amoeba/operations/decisions.py"
  - "src/amoeba/operations/message_results.py"
  - "src/amoeba/cli/registration_messages.py"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "src/amoeba/store/sql_held.py"
  - "src/amoeba/store/decisions.py"
  - "tests/test_contract_docs.py"
  - "docs/cli-contract.md"
  - "project-documents/user/architecture/380-slices.hub-view.md"
searches:
  - "list_files project-documents/user/**/*380* in ."
  - "list_files project-documents/user/slices/*.md in ."
  - "list_files **/store/schema/*.sql in ."
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*=|PAGE_CALLS\\s*=|prune_after_days|said_keep_days in ."
  - "grep 384|activity|Activity in project-documents/user/architecture/380-slices.hub-view.md"
  - "grep ^#+ |migration|0(19|20|21|22)_|schema|DOOR_VERSION|door version|index in project-documents/user/slices/381-slice.session-report.md"
  - "grep ^#+ |migration|0(19|20|21|22)_|schema|DOOR_VERSION|door version|index|conversation_id in project-documents/user/slices/382-slice.agents-board.md"
  - "grep ^#+ |migration|0(19|20|21|22)_|schema|DOOR_VERSION|door version|index|MAX_TICK|MAX_GAP|every second|seconds in project-documents/user/slices/383-slice.needs-you.md"
  - "grep five seconds|every second|every 5|poll|seconds\\)|refresh in project-documents/user/slices"
  - "grep CREATE (TABLE|INDEX|UNIQUE INDEX)|PRIMARY KEY|AUTOINCREMENT in src/amoeba/store/schema"
  - "grep state_changed_at|claimed_at|closed_at|recorded_at|reported_at|versioned_at|given_at|written_at|started_at|created_at|expires_at|withdrawn_at|paused_at in src/amoeba/store/schema"
  - "grep CURRENT_TIMESTAMP|datetime\\(|strftime\\(|julianday|isoformat\\(|def now|def _now|def utc_now|def hub_now in src/amoeba"
  - "grep (created_at|state_changed_at|claimed_at|closed_at|recorded_at|reported_at|versioned_at|given_at|written_at|started_at)\\s*[,=)]|:(created_at|state_changed_at|claimed_at|closed_at|recorded_at|reported_at|versioned_at|given_at|written_at|started_at)\\b in src/amoeba/store"
  - "grep class (RequestView|NoteView|DecisionsRecord|ReleaseReport|StandingRow|SaidRecordView)\\b|def (find_member_for_removal|read_marker|advance_marker|mark_read|decisions)\\b|def build_decisions_record|def standing_row|def _decisions_record|def _standing_row|mark[-_]read in src"
  - "grep MessageState|QuestionState|AnsweredBy|answered_by|ANSWERED_BY|class .*Door|DOOR_VERSION|NotServed|PAGE_CALLS|SERVED_OPERATIONS|READ_TOOLS in src/amoeba"
  - "grep DOOR_VERSION\\s*[:=]|^SERVED_OPERATIONS|^WRITING|^READ|^[A-Z_]+\\s*(:[^=]+)?=\\s*(frozenset|\\(|\\[|\\{)|_OPERATIONS in src/amoeba/wire"
  - "grep ^def |^class |^[A-Z_]+: Final|^[A-Z_]+ =  in src/amoeba/operations/list_registry.py"
  - "grep ^def |^class |^    def  in src/amoeba/operations/decisions.py"
  - "grep 018_said_records|EXPECTED_SCHEMA_VERSION|SERVED_OPERATIONS|READ_TOOLS|WRITING_CALLS|DOOR_VERSION|PAGE_CALLS|cli-contract|mcp-server\\.md|store-contract in tests"
  - "list_files tests/**/{test_parser_names,test_tools,test_served,test_protocol,test_times}.py in ."
  - "grep READ_TOOLS|018_said|017_memberships|schema_meta.*18|== 18\\b|EXPECTED_SCHEMA_VERSION\\s*==|\"said\"|WRITING_CALLS|OperationName|tools_listed|len\\(.*TOOLS|mark_read in tests"
  - "grep DELETE FROM|prune_after|def sweep|PRUNE|per_sender|sender.*200|200\\b in src/amoeba"
  - "grep class (RequestState|QuestionState|ClosedReason|ResumeOutcome|AnsweredBy)\\b|^    [A-Z_]+ = \"[a-z_]+\" in src"
  - "grep PRUNABLE_NOTE|PRUNABLE_REQUEST|MAX_REQUESTS|MAX_NOTES|ended|OVER in src/amoeba/store/sql_messages.py"
  - "grep def terminal|class RequestState|class QuestionState|class DeliveryEvent|REFERENCES machines|machine_id\\s+INTEGER|ON DELETE in src/amoeba/store"
  - "grep UPDATE wakes|wakes SET|machine_id = NULL|SET machine_id|foreign_keys|def terminal|CLOSED = |DECLINED = |CANCELLED = |EXPIRED =  in src/amoeba"
  - "grep \"--(note|commit|changed|touched|since|member|text|body|subject|to|id|kind|program|machine|before|unread)\"|\"report-release\"|\"standing\"|\"reply\"|\"send\"|\"decisions\"|PRAGMA in src/amoeba"
  - "grep machine_id|INSERT INTO wakes|machine in src/amoeba/store/sql_wakes.py"
  - "grep wakes|removed_at|rm_machine|remove_machine|DELETE_MACHINE\\b in src/amoeba/operations"
  - "grep DELETE_MACHINE\\b|DELETE_MACHINE_SESSIONS|DELETE_MACHINE_RESULTS|DELETE_MACHINE_RUNS|DELETE_CHECKOUTS_ON_MACHINE|UPDATE wakes|wakes_machine in src/amoeba"
  - "grep def close_machine_work|machine_id|wake|UPDATE in src/amoeba/store/machine_removal.py"
  - "grep AMOEBA_HOME|XDG_STATE_HOME|XDG_CONFIG_HOME|AMOEBA_STATE|AMOEBA_CONFIG|ID_PATTERN|MESSAGE_ID|message_id.*(re|pattern|match)|_ID_RE|id_pattern in src/amoeba"
  - "list_files {scripts/update_live.py,docs/hub-setup.md,tests/browser/**/*.py,page/package.json,docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md} in ."
  - "grep Go back a version|^## |^### restore|restore in docs/hub-setup.md"
  - "grep QUOTED_DATA_NOTICE|NOTICE in src/amoeba/mcp/tools.py"
  - "grep seconds|five|5 s|every \\d|refresh|interval|timer in project-documents/user/slices/380-slice.browser-door.md"
  - "grep every second|every five|every 5|poll|timer|MAX_TICK_SECONDS|MAX_GAP_SECONDS in project-documents/user/slices/382-slice.agents-board.md"
  - "grep program|PROGRAM in src/amoeba/operations/add_member.py"
  - "grep delete_memberships|memberships_of_member|DELETE_MEMBERSHIPS|remove_member|def remove|removed_at in src/amoeba"
  - "grep MAX_BODY|MAX_TEXT|MAX_WORDS|MAX_LENGTH|4000|4_000|MAX_LINE|LINE_LIMIT|max_length= in src/amoeba"
  - "grep 200|characters|MAX_REPORT|LINE_MAX|REPORT_LINE in project-documents/user/slices/381-slice.session-report.md"
  - "grep claimed_at = \\?|recorded_at = \\?|closed_at = \\?|given_at = \\?|started_at = \\?|written_at = \\?|reported_at = \\? in src/amoeba/store"
  - "grep CLAIM_HELD|claim_held|def hold|HOLD_QUESTION|WAITING_ON_REQUEST|ON_REQUEST in src/amoeba/store"
  - "grep ^def |JOIN questions|ORDER BY|LIMIT|seq > \\? in src/amoeba/store/decisions.py"
  - "grep def read\\(|def write\\(|BEGIN|query_only|mode=ro|immutable|read_only|def connect in src/amoeba/store/store.py"
  - "grep ANSWERS_SINCE|SELECT_ANSWERS|answers_since|JOIN questions in src/amoeba/store"
  - "grep view/call|PAGE_CALLS|read-only|read only|mark_read|MAX_TICK_SECONDS|MAX_GAP_SECONDS|fixture set|full in project-documents/user/slices/380-slice.browser-door.md"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in project-documents"
  - "grep clock\\(\\)|\\bnow\\s*=|CALL_ORDER|with .*lock|def handle_call|def _run|store\\.write\\(|call_scope\\( in src/amoeba/hub"
  - "grep clock|CALL_ORDER|call_lock|_lock\\b|acquire|with .*:$ in src/amoeba/hub/calls.py"
  - "grep glob|iterdir|\\.sql|MIGRATION|schema in src/amoeba/store/migrations.py"
  - "grep schema|\\.sql|package-data|include in pyproject.toml"
  - "grep restore|def main|add_parser|argparse|subcommand in scripts/update_live.py"
  - "grep sqlite_master|CREATE INDEX|PRAGMA index|index_list|indexes|only adds|ADD COLUMN|CREATE TABLE only in tests"
  - "grep ^def test_|docs/|\\.md|OperationName|EXPECTED|migration|store-contract|cli-contract|mcp-server in tests/test_contract_docs.py"
  - "grep ^def test_|EXPECTED|018|index|PRAGMA in tests/store/test_migration_018.py"
  - "grep _OPERATION_ADVICE|OPERATION_ADVICE|def operation_advice|UNKNOWN_ADVICE\\[ in src"
  - "grep said_notice|NOT_SERVED|\"not_served\" in src/amoeba"
  - "grep NOTICE in src/amoeba/operations"
  - "grep HereKind|CALLER|caller's member|your member|checkout's|only the|other members|hub-wide|every member in src/amoeba/operations/said.py"
  - "grep ^## .*said|said.*(your|this) (member|checkout)|said.*only|recorded words.*(member|checkout) in docs/cli-contract.md"
  - "grep HereKind|class HereKind|CALLER|ANY|def said|checkout|caller in src/amoeba/operations/said_models.py"
  - "grep NOTE|note|send_note|insert_note|write_note in src/amoeba/operations/report_release.py"
  - "grep def write_release_notes|recipient|consum|depend|pairs|provider|program|NOTE_OUTCOMES\\s*= in src/amoeba/operations/release_notes.py"
  - "grep now = deps\\.clock\\(\\)|now = clock\\(\\)|with store\\.write\\(\\)|with .*\\.write\\(\\) in src/amoeba/operations/send_note.py"
  - "grep clock\\(\\)|now = |def send\\(|def run_send|write_note\\(|send_note\\( in src/amoeba/operations"
sectionsInDocument: 34
sectionsCovered: 34
effort: xhigh
turns: 87
promptTokens: 9465041
cachedTokens: 9161233
cacheWriteTokens: 303714
completionTokens: 169446
durationSeconds: 722.0
costUsd: 1.043118
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: index
    summary: "Wakes have no index that orders ties by id"
    location: "project-documents/user/slices/384-slice.activity.md:310"
  - id: F002
    severity: concern
    category: contract
    summary: "A held question's line time is rewritten when it is claimed again"
    location: "project-documents/user/slices/384-slice.activity.md:141"
  - id: F003
    severity: concern
    category: contract
    summary: "Session reports are pruned without the live-session exception the architecture sets"
    location: "project-documents/user/slices/384-slice.activity.md:112"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F004
    severity: concern
    category: contract
    summary: "A report's line has no record it links to"
    location: "project-documents/user/slices/384-slice.activity.md:205"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F005
    severity: concern
    category: reuse
    summary: "The shared-view claim is wrong for StandingRow"
    location: "project-documents/user/slices/384-slice.activity.md:93"
  - id: F006
    severity: concern
    category: agent-facing
    summary: "The MCP tool's description carries no quoted-data notice"
    location: "project-documents/user/slices/384-slice.activity.md:253"
  - id: F007
    severity: concern
    category: contract
    summary: "Release notes are unaddressed, and withdrawal contradicts its test"
    location: "project-documents/user/slices/384-slice.activity.md:469"
  - id: F008
    severity: concern
    category: under-specification
    summary: "Most kinds' ids are not defined"
    location: "project-documents/user/slices/384-slice.activity.md:264"
  - id: F009
    severity: concern
    category: proportionality
    summary: "Proportionality: `choices` duplicates `list`, and `said_notice` duplicates `notice`"
    location: "project-documents/user/slices/384-slice.activity.md:257"
  - id: F010
    severity: note
    category: ordering
    summary: "Local stores take their time before the write lock"
    location: "project-documents/user/slices/384-slice.activity.md:158"
  - id: F011
    severity: note
    category: under-specification
    summary: "`read_through` is not tied to the rows the list covers"
    location: "project-documents/user/slices/384-slice.activity.md:188"
  - id: F012
    severity: note
    category: under-specification
    summary: "Tie direction at equal time is unstated"
    location: "project-documents/user/slices/384-slice.activity.md:148"
  - id: F013
    severity: note
    category: parsing
    summary: "A typed `before` is compared as stored text with no check"
    location: "project-documents/user/slices/384-slice.activity.md:160"
  - id: F014
    severity: note
    category: contract
    summary: "\"A line exists as long as its record does\" is wrong for superseded lines"
    location: "project-documents/user/slices/384-slice.activity.md:112"
  - id: F015
    severity: note
    category: test
    summary: "The test list omits two pinned contract tests"
    location: "project-documents/user/slices/384-slice.activity.md:388"
  - id: F016
    severity: note
    category: security
    summary: "Any joined machine can read every project's recorded words in one list"
    location: "project-documents/user/slices/384-slice.activity.md:226"
  - id: F017
    severity: note
    category: dependency
    summary: "The plan's dependency list for 384 omits 382"
    location: "project-documents/user/slices/384-slice.activity.md:6-10"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
---

# Review: slice — slice 384

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Wakes have no index that orders ties by id

`wakes.wake_id` is `TEXT PRIMARY KEY` (`src/amoeba/store/schema/013_local_work.sql:83`; `009_wakes.sql:18`). The existing `wakes_started` index on `started_at` alone (`013_local_work.sql:119`) therefore holds the rowid, not the id. Line 310 says the existing index gives "the order within one time" because the key is an integer. That holds for `session_reports`, `answers`, `releases`, `standing_answers` and `said_records`, not for wakes, and the table at 296–308 leaves wakes out. The wake source's `ORDER BY started_at, wake_id` would need a temporary sort of every wake at or before the position on each page. The EXPLAIN criterion at 384 and the 0.1 ms figure at 312 (measured on questions and answers only) do not cover it. Fix: add `wakes (started_at, wake_id)` to 023 and correct line 310.

### [CONCERN] A held question's line time is rewritten when it is claimed again

D1 uses `questions.claimed_at` as the time a question was asked (line 126). Line 141 lists only releases and re-closed questions as moving. But `CLAIM_HELD` sets `claimed_at = ?` to the claim time when a held question leaves `waiting_on_request` for `claimed` (`src/amoeba/store/sql_held.py:36-40`, called from `store/held_questions.py:69`). `SETTLE_HELD_WAITING` keeps the hold time (`sql_held.py:41-47`), so the test at 473 holds on the request-declined path. A held question that a request's result re-claims, and that is declined afterwards, goes to `waiting_on_pm` with the re-claim time, and no code restores the first one. Fix: state which time such a line shows, add it to 141's list of moving times, and correct 139 or 473.

### [CONCERN] Session reports are pruned without the live-session exception the architecture sets

The architecture says report rows are pruned at `prune_after_days` "except a live session's newest one" (380-arch line 124). 381 D9 keeps that exception (`project-documents/user/slices/381-slice.session-report.md:261`). This design says "session reports go at `prune_after_days`" with no exception. Read as written, it gives the wrong rule, and 382's card would lose the newest report of a live session after the window. Fix: state the exception, or refer to 381 D9.

### [CONCERN] A report's line has no record it links to

Architecture line 159: "Every line links to the record it came from." This design gives reports no record form and links them to the session's page. The justification, that the text is at most 200 characters, does not address the link requirement. Fix: add a `report` record (one row, as 381 stores it), or record the change to the architecture as a decision.

### [CONCERN] The shared-view claim is wrong for StandingRow

The design says "the functions that build a `DecisionsRecord` and a `StandingRow` from a row become public." `DecisionsRecord` is built by the private `_record` (`src/amoeba/operations/decisions.py:137`). No function builds a `StandingRow` from a row. It is built inline inside `standing_view` (`src/amoeba/operations/list_registry.py:270-294`), with the member-name lookup. Fix: say that the row build is extracted from `standing_view` into a public function. Otherwise the activity record re-implements it.

### [CONCERN] The MCP tool's description carries no quoted-data notice

The activity tool shows other repos' subjects, bodies, report lines and recorded words. The repo convention puts `QUOTED_DATA_NOTICE` in the description of such read tools (`src/amoeba/mcp/tools.py:97, 111, 196`), and `tests/mcp_server/test_tools.py:201` pins it for `changes`. Line 253 puts the notice only in the result. 381 says the MCP list tool's description already carries the same notice (381 line 283). Fix: the activity tool's description includes the notice, and the test list says so.

### [CONCERN] Release notes are unaddressed, and withdrawal contradicts its test

`report_release` writes a note to each consumer that can see a release, and writes them on withdrawal too (`src/amoeba/operations/report_release.py:146-153`; `src/amoeba/operations/release_notes.py:4`). These are `messages` notes, so D1's `note_sent`, which reads `messages.created_at` (line 125), lists them. In normal use, a release with consumers gives a release line plus one note line per consumer, and a withdrawal adds note lines. That contradicts "A release that is withdrawn: its lines go" (469). The walkthrough's five lines hold only because its fixture has no dependency pairs. Fix: decide whether release notes are listed. If they are, say so and add test lines. If not, say how they are excluded.

### [CONCERN] Most kinds' ids are not defined

The position's third part and the `<kind>:<id>` record address both need each kind's id. The design gives only the question's: `<run id>@<paused at>`. The stored keys are `releases.seq`, `answers.seq`, `standing_answers.id`, `said_records.id`, `session_reports.report_id` (381), `wakes.wake_id` (text), and `messages.message_id` (text, pattern at `src/amoeba/operations/message_models.py:57`). Questions are keyed by `(run_id, paused_at)`. Fix: a table of id per kind, with `request:ask-1` as the worked example.

### [CONCERN] Proportionality: `choices` duplicates `list`, and `said_notice` duplicates `notice`

`choices` (programs, active members and machines, on each first page) repeats data `list` already serves. Cut it. The page takes its menus from `list`, which needs one `PAGE_CALLS` entry per subject. 380 says a slice adds a read by adding an entry (380-slice line 408). Also cut `said_notice` (line 253). `said` already returns one `notice` whose text is chosen by content (`src/amoeba/operations/said.py:117, 153`). The plan rates 384 at effort 3 (380-slices line 133), and the design is far larger. Restated retention rules at 112, which 381 and 382 own, can also go to a reference.

### [NOTE] Local stores take their time before the write lock

D2's guarantee that a new row is later than every row already there relies on the time being taken inside the write transaction. The hub does that: `clock()` is read after `BEGIN IMMEDIATE` (`src/amoeba/hub/calls.py:302-306`). A local store with several writer processes does not: `send` reads `clock()` at `src/amoeba/operations/send.py:62`, and `write_note` opens its transaction at `send_note.py:54`. A row can then arrive earlier than rows an open list has passed. This matches the clock-skew case the design already states. Line 158 should say it covers local stores too.

### [NOTE] `read_through` is not tied to the rows the list covers

"The highest answer number when the list was read" could mean the highest among unread answers across all pages, or the highest on the first page. Only the first lets "Mark 340 read" mark them all (line 190). Say it is the highest over every unread answer, as `decisions` computes it over its whole list (`src/amoeba/store/decisions.py`, `answers_since`, no limit).

### [NOTE] Tie direction at equal time is unstated

"Ordered by event, in D1's order" does not say whether events at one time list in D1 order or the reverse. The table at 152–154 needs ascending D1 order at equal time, with ids descending. Say so.

### [NOTE] A typed `before` is compared as stored text with no check

Times are compared as stored text (line 156). A position typed by hand in another form of the time (a `Z` suffix, fewer digits) passes as valid and sorts wrongly, silently. Stored times are UTC `isoformat()` (`src/amoeba/store/row_values.py:122`). Either parse `before`'s time and write it back in stored form, or reject a non-canonical form as `malformed`, and add a test line.

### [NOTE] "A line exists as long as its record does" is wrong for superseded lines

D1 makes lines go when their record changes: a question's line gives way to its answer's (126, 139), a closed question's line goes when it is reopened (472), and a corrected release's versioned line goes (132). Reword 112 to say so.

### [NOTE] The test list omits two pinned contract tests

`tests/test_contract_docs.py` pins `cli-contract.md` to every `OperationName` and to each result value (`:174-205`), and `mcp-server.md` to every tool (`:375-382`). Both fail on `activity` until the docs name it and its outcomes, so add them to the list. Migration tests are one file per migration (`tests/store/test_migration_018.py`, with `test_it_only_adds` at line 48), so 023 needs `tests/store/test_migration_023.py`.

### [NOTE] Any joined machine can read every project's recorded words in one list

`said` with no argument lists only the caller's project (`docs/cli-contract.md:531`). `said NUMBER` and `said --session` already read hub-wide (`docs/cli-contract.md:529-530`), so there is precedent for D7. `activity` is broader: one call lists every project's words to an agent. Name that choice, or scope words to the caller's project as the no-argument `said` does.

### [NOTE] The plan's dependency list for 384 omits 382

The plan's entry for 384 lists dependencies [380, 381, 383] (380-slices line 130). This design also needs 382: `session_reports.conversation_id` (migration 021) and 382's session page. The design is right, and the plan's own implementation order already puts 382 before 384 (line 176). Correct the plan entry.

### Run Digest

- Response length: 27085 chars
- Response is newline-free: no
- Tool calls made: 86
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 87
- Tokens — prompt / cached / cache write / completion / reasoning: 9465041 / 9161233 / 303714 / 169446 / not computed
- Duration: 722.0 s
- Cost: $1.04 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 17
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 17
- Finding-shaped matches — surviving validation: 17
