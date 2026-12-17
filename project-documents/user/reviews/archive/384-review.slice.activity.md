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
reviewedSha: 105ac20f83e6f431b14cc772437b930a9766bc81
reviewedBlob: 68b9b58930403f852c23840a47b8c56a19338ab5
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 92
injected:
  - key: input
    path: "project-documents/user/slices/384-slice.activity.md"
    chars: 33372
    sha256: 791f4e312e0ca1b2814cbe87248e38efd9fab11c56d3ab7d3dee1b46f4353b8b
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
  - "src/amoeba/operations/mark_read.py"
  - "src/amoeba/store/decisions.py"
  - "src/amoeba/operations/decisions.py"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/schema/013_local_work.sql"
  - "src/amoeba/store/schema/010_standing_answers.sql"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/caller.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/names.py"
  - "src/amoeba/operations/reject_codes.py"
  - "src/amoeba/operations/release_notes.py"
  - "src/amoeba/cli/registration_messages.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/operations/message_results.py"
  - "src/amoeba/operations/report_release_models.py"
  - "src/amoeba/operations/said_models.py"
  - "src/amoeba/operations/set_up_models.py"
  - "project-documents/user/slices/381-slice.session-report.md"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "tests/test_contract_docs.py"
  - "tests/store/test_migration_018.py"
  - "tests/store/test_migration_017.py"
  - "src/amoeba/store/sql.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/store/row_values.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/operations/set_up_remove.py"
searches:
  - "list_files src/**/store/**/*.py in ."
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION|PAGE_CALLS in ."
  - "list_files **/store/schema/*.sql in ."
  - "list_files project-documents/user/slices/38*.md in ."
  - "list_files project-documents/user/architecture/380*.md in ."
  - "grep 019|020|021|022|023|migration in project-documents/user/slices"
  - "grep 384|activity|Activity in project-documents/user/architecture/380-slices.hub-view.md"
  - "grep PAGE_CALLS|read-only|read_only|mode=ro|immutable|Door\\.PAGE|DOOR_VERSION|door version in project-documents/user/slices/380-slice.browser-door.md"
  - "grep def read_marker|def advance_marker|marker in src/amoeba"
  - "grep class (RequestView|NoteView|DecisionsRecord|ReleaseReport|StandingRow|SaidRecordView)\\b|def find_member_for_removal|def mark_read|def standing_view|def _record\\b|def decisions\\b in src/amoeba"
  - "grep beyond_last_record|no_such_record|malformed|unknown_program|unknown_member|unknown_machine|not_served|text_cut|read_through|unread in src/amoeba"
  - "grep CREATE TABLE|PRIMARY KEY|AUTOINCREMENT|WITHOUT ROWID|created_at|state_changed_at|claimed_at|closed_at|recorded_at|reported_at|versioned_at|given_at|started_at|written_at|updated_at|expires_at|\\bseq\\b|wake_id|message_id in src/amoeba/store/schema"
  - "grep claimed_at|closed_at|reported_at|versioned_at|state_changed_at in src/amoeba"
  - "grep DOOR_VERSION|EXPECTED_SCHEMA_VERSION|SAID_TEXT_MAX_CHARS\\s*[:=]|MESSAGE_BODY|BODY_MAX|MAX_CHARS\\s*[:=]|max_length|MAX_LENGTH in src"
  - "grep ^(DOOR_VERSION|EXPECTED_SCHEMA_VERSION|SAID_TEXT_MAX_CHARS|SAID_QUESTION_MAX_CHARS|MAX_BODY|MAX_TEXT|MESSAGE_\\w*MAX\\w*|\\w*_MAX_CHARS|\\w*MAX_LENGTH\\w*)\\s*[:=]|DOOR_VERSION: Final|4_000|4000 in src"
  - "grep mark_read|mark-read|MARK_READ|\"activity\"|list programs|PAGE_CALLS|page_calls|SERVED_OPERATIONS in src"
  - "grep not_served|NOT_SERVED in src"
  - "grep READ_TOOLS|notice|QUOTED|def test_|len\\(|== \\d+ in tests/mcp_server/test_tools.py"
  - "grep SERVED_OPERATIONS|WRITING_CALLS|UNKNOWN_ADVICE|STEP_CALLS|CALL_ORDER in src/amoeba/wire/protocol.py"
  - "grep SERVED_OPERATIONS|WRITING_CALLS|UNKNOWN_ADVICE|len\\(|== \\d+|def test_ in tests"
  - "grep add_parser\\(|\"--(note|id|to|subject|body|text|member|program|machine|kind|since|before|through|commit|changed|touched|version|read-through|read_through|unread|record|json|-j|sign-out-all|dry)\"|\"(init|view|mark-read|decisions|activity|said|standing|report-release|reply|send|add|status|inbox|list)\" in src/amoeba/cli/parser.py"
  - "grep def run_said|def said\\b|number|record_number|SaidRequest|class SaidRequest|list_form|def _list|def _record_form in src/amoeba/operations"
  - "grep --note|\"--id\"|\"--to\"|\"--body\"|\"--subject\"|\"init\"|\"view\"|\"activity\"|\"mark-read\"|\"report-release\"|\"--touched\"|\"--commit\"|\"accept\"|\"done\" in src/amoeba/cli"
  - "list_files {scripts/update_live.py,docs/hub-setup.md,docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,tests/test_contract_docs.py,tests/browser,page/package.json} in ."
  - "grep Go back a version|restore|update_live|backup in docs/hub-setup.md"
  - "grep def encode_timestamp|def decode_timestamp|isoformat|strftime|timespec|%f|microsecond in src"
  - "grep clock|\\bnow\\b\\s*=|now\\(\\)|utcnow|def _now|edges\\.now|ServedEdges\\( in src/amoeba/hub"
  - "grep DOOR_VERSION|door version in project-documents/user/slices"
  - "grep ReleaseReport\\b|class ChangesResult|class ChangeRow|class ReportRelease in src/amoeba"
  - "grep class FrozenModel|extra=|class _Model in src/amoeba/operations"
  - "grep class (Program|ListRequest|ListSubject)\\b|PROGRAMS\\s*=|MEMBERS\\s*=|MACHINES\\s*=|class DefaultListView|def document in src/amoeba/operations"
  - "grep NOTICE\\b.*=|_NOTICE: Final|len\\(RejectCode\\)|list\\(RejectCode\\)|for code in RejectCode|RejectCode\\)\\s*== in src"
  - "grep len\\(RejectCode|RejectCode\\)|list\\(RejectCode|set\\(RejectCode|RejectCode\\)\\. in tests"
  - "grep def test_|EXPECTED_SCHEMA_VERSION|migration|RejectCode|SERVED|served|\\.md|len\\(|== \\d+ in tests/test_contract_docs.py"
  - "grep report_id|reported_at|CREATE INDEX|PRIMARY KEY|conversation_id in project-documents/user/slices/381-slice.session-report.md"
  - "grep Migration|migration|schema|index|Index|list programs|PAGE|mark_read|mark-read in project-documents/user/slices/383-slice.needs-you.md"
  - "grep call_results|kept|keep\\(|retry|repeat|call_id|idempot in project-documents/user/slices/383-slice.needs-you.md"
  - "grep call_results|kept|keep\\(|repeat|call_id|idempot|owner_for in project-documents/user/slices/380-slice.browser-door.md"
  - "grep DELETE FROM (memberships|checkouts|members)|removed_at\\s*=|UPDATE members SET removed_at|def remove_member|def rm_member|def mark_removed in src/amoeba/store"
  - "grep def programs_of|def members_of|removed_at|memberships in src/amoeba/store/memberships.py"
  - "grep DELETE_CHECKOUTS_OF_MEMBER|delete_checkouts_of_member|remove_checkouts in src/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|== 18\\b|schema_18|018_|\\b18\\b.*migration|migration.*\\b18\\b in tests"
  - "grep == 18\\b|== 17\\b|EXPECTED_SCHEMA_VERSION|schema_version.*==|\\b18\\)|, 18\\b in tests"
  - "grep sqlite_master|type = 'index'|type='index'|PRAGMA index_list|index_list|CREATE INDEX|indexes in tests"
  - "grep messages_state_expires|wakes_started|wakes_member_started|call_results_recorded_at|index in src/amoeba/store"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in project-documents"
  - "grep DELETE FROM checkouts|checkouts.*removed|removed.*checkouts|withdraw.*DELETE|DELETE FROM releases in src/amoeba"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in tests"
  - "grep closed|CLOSED|not_waiting|NOT_WAITING|ANSWERABLE|answerable|WAITING_STATES|ALLOWED in src/amoeba/operations"
  - "grep state|QuestionState|NOT_APPLICABLE|not_applicable|waiting_on_pm|WAITING_ON_PM in src/amoeba/operations/answer.py"
  - "grep inbox in docs"
  - "grep -j|\"--json\" in src/amoeba/cli/parser.py"
  - "grep dev:fixtures|tests/browser|fixture set|\\bfull\\b|pnpm|scripts/update_live|restore in project-documents/user/slices/380-slice.browser-door.md"
  - "grep def main|restore|add_parser|\"restore\"|'restore' in scripts/update_live.py"
  - "grep register_adapter|detect_types|PARSE_DECLTYPES|PARSE_COLNAMES|default_adapter in src/amoeba"
  - "grep ^class \\w+(Wake|Waking|Run|Question|Waiting|Session)\\w*\\(|^class \\w*Waking\\w*|^class \\w*Question\\w*\\( in src/amoeba/operations"
  - "grep CALL_ORDER|def call_scope|def write\\(|BEGIN IMMEDIATE in src"
  - "grep _ID_PATTERN\\s*[:=]|MAX_ID_LENGTH\\s*[:=]|run_id.*pattern|RUN_ID_PATTERN|WAKE_ID|wake_id.*= in src/amoeba"
  - "grep ended|no longer|gone|removed|not live|no live session|session's page|/view/#/sessions in project-documents/user/slices/382-slice.agents-board.md"
  - "list_files src/amoeba/cli/{main.py,render/dispatch.py,render/activity.py,operations/activity.py} in ."
sectionsInDocument: 34
sectionsCovered: 30
sectionsNotCovered:
  - "Technical Decisions"
  - "Implementation Details"
  - "Integration Points"
  - "Success Criteria"
effort: xhigh
turns: 93
promptTokens: 8468551
cachedTokens: 8178424
cacheWriteTokens: 290033
completionTokens: 162495
durationSeconds: 700.7
costUsd: 0.979597
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: contract
    summary: "A release record needs a member that `ReleaseReport` does not have, and adding it changes results older clients refuse"
    location: "src/amoeba/operations/report_release_models.py:120"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F002
    severity: concern
    category: consistency
    summary: "A removed member's recorded words lose their member and programs"
    location: "project-documents/user/slices/384-slice.activity.md:176-179"
  - id: F003
    severity: concern
    category: under-specification
    summary: "A standing answer's member reach is undefined, and it conflicts with the program-note rule"
    location: "project-documents/user/slices/384-slice.activity.md:172-178"
  - id: F004
    severity: concern
    category: testing
    summary: "The moved-line rule breaks the \"exactly once\" criterion"
    location: "project-documents/user/slices/384-slice.activity.md:386"
  - id: F005
    severity: concern
    category: data-integrity
    summary: "A release correction silently removes its `release_versioned` line"
    location: "project-documents/user/slices/384-slice.activity.md:132-141"
  - id: F006
    severity: concern
    category: performance
    summary: "Filtered reads from the CLI and MCP hold the call lock, not just the page"
    location: "src/amoeba/hub/calls.py:404"
  - id: F007
    severity: concern
    category: performance
    summary: "The load-test target is named but not stated"
    location: "project-documents/user/slices/384-slice.activity.md:396"
  - id: F008
    severity: concern
    category: visibility
    summary: "Cross-repo message bodies become readable by any agent, and the design does not decide this"
    location: "project-documents/user/slices/384-slice.activity.md:221"
  - id: F009
    severity: concern
    category: consistency
    summary: "Three rejection codes the design names do not exist, and the contract test that pins them is not in the test list"
    location: "src/amoeba/operations/reject_codes.py:21"
  - id: F010
    severity: concern
    category: proportionality
    summary: "The design is heavier than its plan entry (effort 3); name the cuts"
    location: "project-documents/user/slices/384-slice.activity.md#data-flow"
  - id: F011
    severity: note
    category: testing
    summary: "The migration test convention is not followed in the design"
    location: "project-documents/user/slices/384-slice.activity.md:397"
  - id: F012
    severity: note
    category: under-specification
    summary: "The member filter menu omits members in no program"
    location: "project-documents/user/slices/384-slice.activity.md:352"
  - id: F013
    severity: note
    category: consistency
    summary: "An expired word and a never-issued word get the same outcome, unlike `said`"
    location: "project-documents/user/slices/384-slice.activity.md:205"
  - id: F014
    severity: note
    category: testing
    summary: "The dismissed-then-answered test line omits the question's own line"
    location: "project-documents/user/slices/384-slice.activity.md:485"
  - id: F015
    severity: note
    category: documentation
    summary: "\"Five lines\" holds only because the two repos have no consumer"
    location: "project-documents/user/slices/384-slice.activity.md:442"
  - id: F016
    severity: note
    category: documentation
    summary: "The 386 rebuild example cites a design that is not in the repo"
    location: "project-documents/user/slices/384-slice.activity.md:374"
  - id: F017
    severity: note
    category: architecture
    summary: "Activity kinds are placed in the store vocabulary, but they are never stored"
    location: "project-documents/user/slices/384-slice.activity.md:88"
  - id: F018
    severity: note
    category: under-specification
    summary: "The timestamp writer is not named, though D2's ordering depends on it"
    location: "project-documents/user/slices/384-slice.activity.md:158"
  - id: F019
    severity: note
    category: under-specification
    summary: "The cut-text marker is not specified"
    location: "project-documents/user/slices/384-slice.activity.md:539"
  - id: F020
    severity: note
    category: under-specification
    summary: "`read_through` must come from the whole unread set, not the first page"
    location: "project-documents/user/slices/384-slice.activity.md:190"
  - id: F021
    severity: note
    category: consistency
    summary: "A question's record shows a machine, but its line does not"
    location: "project-documents/user/slices/384-slice.activity.md:171"
  - id: F022
    severity: note
    category: contract
    summary: "`mark_read` from the page needs the rule that page writes keep no result"
    location: "project-documents/user/slices/384-slice.activity.md:194"
  - id: F023
    severity: note
    category: consistency
    summary: "\"New rows never disturb an open list\" also depends on the hub clock not going back"
    location: "project-documents/user/slices/384-slice.activity.md:160"
  - id: F024
    severity: note
    category: proportionality
    summary: "`wakes` already has an index that the new one makes redundant"
    location: "project-documents/user/slices/384-slice.activity.md:317"
---

# Review: slice — slice 384

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A release record needs a member that `ReleaseReport` does not have, and adding it changes results older clients refuse

The design's record list (384-slice.activity.md:296) says a `release` record is a `ReleaseReport` "with its member". `ReleaseReport` has no member field (`report_release_models.py:120-129`). It is also the shape that `changes` and `report_release` return (`changes_models.py:63`, `report_release_models.py:170`), and it inherits `FrozenModel`, which forbids extra keys (`set_up_models.py:64-67`). Adding `member` to it changes the `changes` and `report_release` documents, which older clients refuse. The parent (380-arch, Technical Considerations) says a new key in an existing result forces a door-version change. D7 (lines 216-221) and line 398 keep the door at 9 and list only `decisions`, `mark_read`, `said` and `status` as unchanged. Fix: wrap `ReleaseReport` in a new activity-only record and read the member from `releases.member_id`, or add `changes` and `report_release` to the unchanged list and move the door version.

### [CONCERN] A removed member's recorded words lose their member and programs

A `said` line's member is "the member whose checkout, on that machine, is the project" (line 176), so it depends on `checkouts`. Removing a member deletes its checkouts (`operations/set_up_remove.py:236-238`, `DELETE_CHECKOUTS_OF_MEMBER`), and `said_records` has no member column (`schema/018_said_records.sql:11-26`). After `rm`, the words show no member and no program. D3 says a removed member "counts by the memberships it kept" (line 178), and that rule does not reach these lines. The design does not state the case, and no test line covers it. Fix: state the rule ("after the member is removed, its words show no member") and add a test line. If the member should stay visible, that needs a stored member on the row, which is new state the design currently rules out.

### [CONCERN] A standing answer's member reach is undefined, and it conflicts with the program-note rule

D3 says a standing answer belongs to "every member it reaches" (line 172). A program standing answer stores only `program_id` (`schema/010_standing_answers.sql:13-15`), so reach can only come from current memberships. A member who joins later would then see the ruling in the member filter. D3's note rule (line 170) and test line 493 say a program note shows only for members it was delivered to. Removed members keep their memberships (`store/memberships.py:4`), and removal withdraws only member-reach answers (`set_up_remove.py:233-235`), so a removed member would also count as reached. Fix: state which membership counts (now, or at the time of the ruling, which needs stored state) and add test lines for the joined-later and removed cases.

### [CONCERN] The moved-line rule breaks the "exactly once" criterion

The criterion says each row present at the start is read exactly once while rows are added between pages. D1 (line 141) moves lines later: a corrected release, a question closed again, a question re-taken from a hold. A line that was below the open cursor and moves above it is never returned to that list, so it is read zero times. The plan's entry for 384 (`380-slices.hub-view.md:125`) says "repeats and skips nothing". Test line 479 says "no other line is skipped" and does not say what happens to the moved line. Fix: state that a moved line is a new row at its new time, which an open list may not reach until its next read, and make criterion 386 and line 479 say so.

### [CONCERN] A release correction silently removes its `release_versioned` line

`CORRECT_RELEASE` (`store/sql.py:232-237`) sets `reported_at` to the correction's time and, when the release has a version, sets `versioned_at` to that same time. After a correction of a release that was versioned later, `versioned_at = reported_at`, so D1's rule `versioned_at > reported_at` (line 132) drops the `release_versioned` line. The versioned event is lost, not moved. Line 141 says only that the reported line moves. Fix: state that a correction removes the versioned line, and add a test line: "a release versioned, then corrected: its line at the correction and no versioned line."

### [CONCERN] Filtered reads from the CLI and MCP hold the call lock, not just the page

Line 325 says a filter that matches little "runs outside the hub's call lock (380, D4)". That is true only for the page's read-only connection. A CLI or MCP `activity` call goes through the door, and every call runs under `CALL_ORDER` with a write scope (`hub/calls.py:404` `with CALL_ORDER, open_store()`; `store/store.py:197` `call_scope`). A filter that matches nothing scans its source to the end, and every other call and every session tick waits for that scan. The load criterion (line 396) covers page reads only. Fix: say that door reads hold the lock for their scan and give the bound, or read through the read-only connection the page uses, and add a door call to the load case.

### [CONCERN] The load-test target is named but not stated

Line 396 says the load case keeps ticks within `MAX_TICK_SECONDS` and gaps within `MAX_GAP_SECONDS`, without figures. The parent asks that no session's tick be slowed by an open page. The constants are 2.0 s and 3.0 s (`tests/load/door_load_support.py:242-243`). The restated NFR must carry the target. Fix: "each tick under 2.0 s and each gap under 3.0 s (`tests/load/door_load_support.py:242-243`)."

### [CONCERN] Cross-repo message bodies become readable by any agent, and the design does not decide this

D7 says any joined machine may read all of it, and the MCP tool is registered "as for every served read" (line 94). So any agent, through the CLI or MCP, can read every request and note between any two repos, including bodies and results. Today the message rule is member-scoped: `inbox` returns only what the member sent or received (`docs/cli-contract.md:1250`). `decisions` is hub-wide, but it lists the PM's answers, not other repos' messages. The design neither decides this nor mentions it. Fix: either limit a non-owner's `activity` to lines whose member is the caller, or state that agents may read all cross-repo traffic and why that is acceptable. Cutting the MCP tool does not settle it, because the CLI gives the same read.

### [CONCERN] Three rejection codes the design names do not exist, and the contract test that pins them is not in the test list

The outcome table (384-slice.activity.md:241) lists `unknown_member`, `unknown_machine` and `no_such_record` as rejections. `RejectCode` has none of them (`reject_codes.py:21-56`). `SaidRejection.NO_SUCH_RECORD` exists separately (`operations/said_models.py:87`). The design does not say where the values are defined. `tests/test_contract_docs.py:184` requires every `RejectCode` value to be named in `docs/cli-contract.md`, and line 375 requires each MCP tool to be named in `mcp-server.md`. The test list (lines 399-401) names four files and omits `test_contract_docs.py`, which these additions break until the docs are updated. Fix: name the three as new `RejectCode` members (or reuse `SaidRejection`), and add `test_contract_docs.py` to the list.

### [CONCERN] The design is heavier than its plan entry (effort 3); name the cuts

The plan's 384 entry asks for the list, its filters, the part set apart, and a link to each record. The design adds these beyond it:
- **The MCP tool** (line 94; `mcp/tools.py`, `READ_TOOLS`, the notice test in `tests/mcp_server/test_tools.py`, a `mcp-server.md` entry). Agents already have `inbox`, `decisions` and `status`. Cut it, unless the decision in line 221 is taken the other way.
- **The Data Flow section** (lines 99-108) restates D2 and the Test Cases. Cut it.
- **The timing paragraph** (line 323) records a benchmark, which is rationale. Keep the `EXPLAIN QUERY PLAN` test (line 395) and drop the figures.
- **The three new record shapes** (`report`, `question`, `wake`, line 296) are needed for the link rule. Keep them, but state their fields once.

### [NOTE] The migration test convention is not followed in the design

Every migration has a `test_migration_0NN.py` with a `schema_NN.py` fixture at the prior version and an "only adds" check (`tests/store/test_migration_018.py`). Line 397 states the criterion but names neither a `test_migration_023.py` nor a schema-22 fixture. Name both, and build the fixture as the existing fixtures do (patch `EXPECTED_SCHEMA_VERSION`).

### [NOTE] The member filter menu omits members in no program

The menu is built from `list programs`, which lists active members of programs only (`operations/list_registry.py` `programs_view`). A member in no program, which the `full` fixture includes (`380-slice.browser-door.md:391`), is absent from the menu. Pressing its name on a line still filters, so the filter is reachable. Say so in the menu rule.

### [NOTE] An expired word and a never-issued word get the same outcome, unlike `said`

`said` answers an expired number as `expired` and a number never issued as not-found (`operations/said.py:121-122`). The design gives both `no_such_record` (line 205, test line 502). Keep them apart as `said` does, or say that the page's "no longer kept" covers both.

### [NOTE] The dismissed-then-answered test line omits the question's own line

Under D1 the question keeps its `question_asked` line, because Amoeba did not answer it. Line 485 names only the closing line and the PM's answer. State all three lines.

### [NOTE] "Five lines" holds only because the two repos have no consumer

`write_release_notes` writes nothing when a provider has no consumer (`operations/release_notes.py:161-184`), so the release adds no note lines in the walkthrough. Say that the walkthrough assumes no consumer.

### [NOTE] The 386 rebuild example cites a design that is not in the repo

"As 386's does for `messages`" refers to 386's design, which is not in the repo (only 380 to 384 exist). Say it is a planned fact, or drop the example.

### [NOTE] Activity kinds are placed in the store vocabulary, but they are never stored

`store/vocabulary.py` declares itself the store's closed vocabularies, each pinned to a schema `CHECK` (`vocabulary.py:1-4`). An activity kind is never stored. Put it in the operations layer with the event order the store needs, or say why the store owns it.

### [NOTE] The timestamp writer is not named, though D2's ordering depends on it

The claim holds: every stored time goes through `encode_timestamp` (`store/row_values.py:118-122`), which writes UTC `isoformat()`. Its output sorts correctly as text, including whole seconds. Name the function in D2.

### [NOTE] The cut-text marker is not specified

The walkthrough says a cut line "ends in `…`". The prose never says where the marker is added (server or page). Add it to the UI section.

### [NOTE] `read_through` must come from the whole unread set, not the first page

"The highest answer number when the list was read" must be a maximum over every unread answer in the same read, not the first page's last line. `decisions` takes it from the whole list (`operations/decisions.py:107`). Say so.

### [NOTE] A question's record shows a machine, but its line does not

A question's record includes its machine (`questions.machine_id`, `schema/013_local_work.sql:51`, design line 299). D3 gives question lines no machine. Say whether the line shows it.

### [NOTE] `mark_read` from the page needs the rule that page writes keep no result

The call path keeps a result keyed by machine (`hub/calls.py:263-272`), and a page write has no machine. 380 and 383 say page writes keep no result. Say that `mark_read`'s page entry keeps none.

### [NOTE] "New rows never disturb an open list" also depends on the hub clock not going back

The design excludes only the no-hub clock ("any clock can be set back"). The hub uses the same clock (`hub/calls.py:306`, `271`), and a step back breaks the same guarantee. Name it.

### [NOTE] `wakes` already has an index that the new one makes redundant

`wakes_started` on `(started_at)` exists (`schema/009_wakes.sql:38`, `schema/013_local_work.sql:119`). The new `(started_at, wake_id)` index supersedes it. Drop the old one in 023, or say why both stay. Dropping an index changes no row.

### Run Digest

- Response length: 28320 chars
- Response is newline-free: no
- Tool calls made: 92
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 93
- Tokens — prompt / cached / cache write / completion / reasoning: 8468551 / 8178424 / 290033 / 162495 / not computed
- Duration: 700.7 s
- Cost: $0.98 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24
