---
docType: review
layer: project
reviewType: tasks
slice: activity
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/384-tasks.activity.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261221
dateUpdated: 20261221
reviewedSha: 224bf2bbf0187b940c1cf6b722d0ae19189074a1
reviewedBlob: 54fa87aa23d45132fd3f26169e81182eb4310d4e
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 86
injected:
  - key: input
    path: "project-documents/user/tasks/384-tasks.activity.md"
    chars: 38295
    sha256: a68a1e71949b86f476fa707db350929d6e51f4dfd8ccd15945a38a965f362c32
    whole: true
  - key: against
    path: "project-documents/user/slices/384-slice.activity.md"
    chars: 36847
    sha256: 61985ffce146a05d86a2cb08baed4c70dc6e68b4a597e3efb7712b12eeb6f160
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/store/row_values.py"
  - "src/amoeba/operations/since.py"
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/operations/reject_codes.py"
  - "src/amoeba/operations/caller.py"
  - "tests/load/door_load_support.py"
  - "tests/test_ci_gates_load.py"
  - "src/amoeba/store/schema/010_standing_answers.sql"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "tests/store/test_migration_009.py"
  - "tests/store/test_migration_006.py"
  - "tests/store/test_migration_007.py"
  - "tests/store/test_migration_008.py"
  - "tests/store/test_message_sweep.py"
  - "tests/store/test_call_results.py"
  - "src/amoeba/store/machines.py"
  - "tests/store/test_members_queried_in_one_place.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/store/vocabulary.py"
  - "tests/store/test_vocabulary_pinning.py"
  - "src/amoeba/operations/said.py"
  - "src/amoeba/store/sql_standing.py"
  - "src/amoeba/operations/said_models.py"
  - "src/amoeba/operations/quoted_data.py"
  - "src/amoeba/store/messages.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/store/models.py"
searches:
  - "grep def encode_timestamp|def parse_since|CURRENT_TIMESTAMP|datetime\\('now'|DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/store/schema/* in /Users/manta/source/repos/manta/amoeba"
  - "grep _TERMINAL|messages_state_expires|wakes_member_started|wakes_started|said_records_place|session_reports in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def terminal|EXPECTED_SCHEMA|DOOR_VERSION: |DOOR_VERSION =|CLOSED = |class QuestionState|class RequestState in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def get_member_any|def programs_of|def get_wake|def get_said|def machine_name|def machine_id_by_name|def get_message|def get_question|def get_answer|def answers_of|RELEASE_COLUMNS|class Release\\b|class ReleaseReport|def release_|def get_standing|def get_report|def standing_row|def decisions_record|d\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def answers_since|def read_marker|def advance_marker|class DecisionRow|_SELECT_DECISIONS|def standing_view|class StandingRow|def programs_view|def attached_said|def effective_state|LIVE_WAKE\\s*[:=]|def find_member_for_removal|def unknown_program_problem|def validation_problems|class RejectCode|def r\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SELECT_STANDING_REACHING|WRITING_CALLS|class ServedOperation|takes_directory|READ_ADVICE|QUOTED_DATA_NOTICE|SAID_NOTICE|CALL_ORDER|beyond_last_record|PAGE_CALLS|def run_page_write|ADDRESSES|INSTRUCTIONS\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep SELECT_STANDING_REACHING|WRITING_CALLS|class ServedOperation|takes_directory|READ_ADVICE|QUOTED_DATA_NOTICE\\s*[:=]|SAID_NOTICE\\s*[:=]|CALL_ORDER|beyond_last_record|PAGE_CALLS|def run_page_write|INSTRUCTIONS\\s*[:=]|class ToolSpec in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|MAX_CALL_SECONDS|def seed_answers|seqs|since|2020|mark_read|decisions in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "list_files tests/**/{test_ci_gates_load.py,door_load_support.py,process_containment.py,test_vocabulary_pinning.py,test_members_queried_in_one_place.py,test_contract_docs.py,test_page_fixtures.py,test_served.py,test_protocol.py,test_parser_names.py,test_instructions.py,test_tools.py,schema_21.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep Tests|pytest|name: in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep \\[tool\\.pytest|testpaths|addopts|norecursedirs|markers|ignore|browser in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "list_files {tests/browser/**/*.py,page/src/address/**/*,page/src/data/**/*,page/fixtures/**/*,page/package.json,page/src/activity/**/*} in /Users/manta/source/repos/manta/amoeba"
  - "grep two_machine_hub|webkit|WebKit|chromium in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def contained_popen|def run|^def |^class  in /Users/manta/source/repos/manta/amoeba/tests/process_containment.py"
  - "grep webkit|WebKit|playwright|chromium in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/browser/** in /Users/manta/source/repos/manta/amoeba"
  - "list_files page/src/*/** in /Users/manta/source/repos/manta/amoeba"
  - "list_files page/*.json in /Users/manta/source/repos/manta/amoeba"
  - "grep PAGE_CALLS|run_page_write|ADDRESSES|page/src/address|alias|schema_21|schema_20|webkit|WebKit|tests/browser|two_machine_hub|page/fixtures|full\\.json|test_page_fixtures|test_view_calls|test_view_routes|not_served|list programs|list_programs in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "list_files project-documents/user/tasks/38[0-4]-*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep PAGE_CALLS|run_page_write|ADDRESSES|alias|schema_21|schema_20|webkit|WebKit|two_machine_hub|page/fixtures|full\\.json|test_page_fixtures|test_view_calls|test_view_routes|not_served|list programs|page_calls\\.py|report_id|wake_id|conversation_id in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep PAGE_CALLS|run_page_write|ADDRESSES|alias|schema_21|schema_20|page_calls\\.py|report_id|conversation_id|reported_at|machine|wake_id|CREATE TABLE session_reports|session_reports in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep wake_id|report_id|standing_answers|CREATE TABLE said_records|CREATE TABLE releases|seq INTEGER|CREATE TABLE answers|conversation_id|CREATE TABLE wakes|message_id TEXT|  id INTEGER in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep report_id|conversation_id|session_reports in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep PAGE_CALLS|run_page_write|schema_21|Door\\.PAGE|ADDRESSES|conversation_id|ServedOperation|session_reports in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep class ListSubject|PROGRAMS|alias|ALIAS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep QUERY PLAN|EXPLAIN|sqlite_master|no index|index_list|PRAGMA index in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep --through|--no-open|--touched|--note|\\\"--member\\\"|--changed|\\\"--text\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep SERVED|OperationName|\\bsession\\b|needs.you|\"said\"|SAID in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/main.py"
  - "grep DELETE FROM|UPDATE wakes SET machine_id|machine_id = NULL in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep no index|index on .questions.|questions.*index in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep CREATE TABLE machines|name\\s+TEXT.*UNIQUE|UNIQUE \\(machine_id, cf_project_id\\)|CREATE TABLE checkouts|CREATE TABLE memberships in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep SET_WAKES_MACHINE|DELETE_RELEASE|delete_release|set_wakes_machine in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class RequestView|class NoteView|class SaidRecordView|class DecisionsRecord|SERVED_OPERATIONS|needs_config|def attached_said|def _names_for|release: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files docs/*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep no-open|no_open|--no-open in /Users/manta/source/repos/manta/amoeba"
  - "grep beta|BETA|\"alpha\"|FIRST\\s*[:=]|SECOND\\s*[:=] in /Users/manta/source/repos/manta/amoeba/tests/hub_fixture.py"
  - "grep AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Go back a version|^## |^###  in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep def _document_for|def document_for|_document_for in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep READ_TOOLS|QUOTED|takes_directory|notice in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/test_tools.py"
  - "grep \\.isoformat\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep claimed_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep closed_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep ENUM_FOR_COLUMN|def test_ in /Users/manta/source/repos/manta/amoeba/tests/store/test_vocabulary_pinning.py"
  - "list_files src/amoeba/{operations/names.py,wire/protocol.py,operations/served.py,operations/served_runners.py,operations/served_types.py,hub/wiring.py,wiring_results.py,mcp/tools.py,cli/parser.py,cli/commands.py,cli/render/dispatch.py,mcp/server.py,store/standing.py,store/session_reports.py,store/releases.py,s\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep complete slice in /Users/manta/source/repos/manta/amoeba/.git/logs"
  - "grep def active_member_by_name|NOCASE|lower\\(|casefold|\\.lower\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "list_files src/amoeba/store/machine_removal.py in /Users/manta/source/repos/manta/amoeba"
  - "grep direction in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/message_results.py"
  - "list_files project-documents/ai-project-guide/project-guides/rules/{react,typescript}.md in /Users/manta/source/repos/manta/amoeba"
  - "grep TanStack|tanstack|react-query|@tanstack in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep SERVED_OPERATIONS\\s*[:=]|def _dispatch|member_id|RELEASE_COLUMNS: Final|^class Release|UPDATE wakes SET machine_id = NULL|SET_WAKES_NULL|WAKES_OFF_MACHINE in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^SERVED_OPERATIONS|def _dispatch|match name|OperationName\\.SESSION in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _TERMINAL|_names_for|operations\\.decisions import|from amoeba\\.operations\\.decisions|list_registry import|standing_view|sql_messages\\._ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep question_cut|question_text|question=None|question: str \\| None in /Users/manta/source/repos/manta/amoeba/src/amoeba"
sectionsInDocument: 16
sectionsCovered: 0
sectionsNotCovered:
  - "Context Summary"
  - "Rules for every task"
  - "1. Migration `023` (Database / Storage Schema; effort 2)"
  - "2. The vocabulary, the ids and the position (D1, D2; effort 2)"
  - "3. Twelve sources and the merged read (D1, D2; effort 4)"
  - "3B. The recorded words, and how lines move (D1, D3, D5; effort 3)"
  - "4. The filters (D3; effort 3)"
  - "5. The operation: the list (API Contracts; effort 3)"
  - "6. The unread answers (D4; effort 2)"
  - "7. One record (D5, API Contracts; effort 3)"
  - "8. The command, the tool and the text (API Contracts, D7; effort 3)"
  - "9. The page calls (D4, D7; effort 2)"
  - "10. The page: the list (D6, UI Specifications; effort 4)"
  - "11. The page: filters, unread answers and one record (D4, D5, UI Specifications; effort 4)"
  - "12. Browser tests and the load case (Success Criteria, Technical Requirements; effort 4)"
  - "13. Walkthrough and final validation (effort 3)"
effort: xhigh
turns: 87
promptTokens: 5355476
cachedTokens: 5089137
cacheWriteTokens: 266273
completionTokens: 176049
durationSeconds: 720.9
costUsd: 0.809536
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "2.4 and 3.3 disagree on what `seed_every_event` expects for `user_said` before 3B"
    location: "project-documents/user/tasks/384-tasks.activity.md:107-111"
  - id: F002
    severity: concern
    category: error-handling
    summary: "A `user_said` line's `about` is null when the words have no preceding agent text, and the plan does not say so"
    location: "src/amoeba/cli/record_said_command.py:261"
  - id: F003
    severity: concern
    category: limits
    summary: "The load-bound fallback has no defined outcome, and it is not a checkbox"
    location: "project-documents/user/tasks/384-tasks.activity.md:286"
  - id: F004
    severity: note
    category: clarity
    summary: "9.1 leaves the `programs` alias unnamed"
    location: "project-documents/user/tasks/384-tasks.activity.md:242"
  - id: F005
    severity: note
    category: coverage
    summary: "7.1 says each by-id read has its own test but names no test file"
    location: "project-documents/user/tasks/384-tasks.activity.md:206"
  - id: F006
    severity: note
    category: coverage
    summary: "4.3 covers the standing-answer Test Case only in part"
    location: "project-documents/user/tasks/384-tasks.activity.md:165"
  - id: F007
    severity: note
    category: coverage
    summary: "7.4 does not test the 301-character record text"
    location: "project-documents/user/tasks/384-tasks.activity.md:216"
  - id: F008
    severity: note
    category: clarity
    summary: "5.3 says `session` follows \"the design's tables\", but they do not define it for most events"
    location: "project-documents/user/tasks/384-tasks.activity.md:183"
  - id: F009
    severity: note
    category: structure
    summary: "3.1's source module and 3.2's read module are each likely past the file-length guide"
    location: "project-documents/user/tasks/384-tasks.activity.md:117"
  - id: F010
    severity: note
    category: proportionality
    summary: "12.1 adds a 390-pixel width check in two browsers that no Success Criterion or Test Case asks for"
    location: "project-documents/user/tasks/384-tasks.activity.md:281"
  - id: F011
    severity: note
    category: proportionality
    summary: "13.1 repeats two doc checks already in 1.3 and 8.5"
    location: "project-documents/user/tasks/384-tasks.activity.md:293"
  - id: F012
    severity: note
    category: verification
    summary: "13.2 says \"not changed\" for two state homes with no baseline"
    location: "project-documents/user/tasks/384-tasks.activity.md:297"
  - id: F013
    severity: note
    category: existing-tests
    summary: "Two existing plan tests could change under 023, and the task names neither"
    location: "tests/store/test_message_sweep.py:253"
  - id: F014
    severity: note
    category: parsing
    summary: "Section 2.2's number keys accept leading zeros"
    location: "project-documents/user/tasks/384-tasks.activity.md:97"
  - id: F015
    severity: note
    category: design-vs-code
    summary: "8.1 omits `cli/main.py`, which the design's Registration row lists"
    location: "src/amoeba/cli/main.py:99"
  - id: F016
    severity: pass
    category: coverage
    summary: "Success Criteria and Test Cases are each traced to a task"
    location: "project-documents/user/tasks/384-tasks.activity.md:127"
  - id: F017
    severity: pass
    category: ci
    summary: "Load-case CI gating is explicit and pinned"
    location: ".github/workflows/ci.yml:39"
  - id: F018
    severity: pass
    category: existing-code
    summary: "The plan's code facts hold against main"
    location: "project-documents/user/tasks/384-tasks.activity.md:46"
---

# Review: tasks — slice 384

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] 2.4 and 3.3 disagree on what `seed_every_event` expects for `user_said` before 3B

Line 108 makes the list "the lines the store should give", and line 111 requires every `ActivityEvent` to be in it at the 2.4 commit (line 113). But the `user_said` source is not added until 3.6 (line 141), so at 2.4 the store cannot give those lines. Line 127 then says "Here and below the expected lines leave out user_said until 3B", with no mechanism: no filter argument, no named set, no helper. An implementer either fails the 2.4 success check or feeds 3.3 to 3.5 lines the store cannot produce. Name the mechanism. For example, `seed_every_event` returns all thirteen and 3.3 to 3.5 test against the events that have a source, or the `said_records` rows are left out of the seed until 3.7.

### [CONCERN] A `user_said` line's `about` is null when the words have no preceding agent text, and the plan does not say so

The writer stores `question=None` when no agent text precedes the words (`None if question is None else question[-SAID_QUESTION_MAX_CHARS:]`), and migration 018 allows NULL (`src/amoeba/store/schema/018_said_records.sql:20`). The first words of a session are normal use, so this happens routinely. Task 3.6 (line 143) cuts with `substr(question, -301)`, and 5.2 (line 180) sets `text_cut` from the cut texts. Neither says what `about` is when the question is NULL, and a Python `len()` on it would fail. State that `about` is null and `text_cut` is false for it. Add that case to 5.3's tests (line 185), since no design Test Case covers it.

### [CONCERN] The load-bound fallback has no defined outcome, and it is not a checkbox

Line 286 says that when a bound fails, the implementer should "time each source's statements on this store and lower the cost there". Line 284 fixes the bounds at 2.0 s and 3.0 s, and D2's 5,000 rows stay as they are. Nothing says what happens if lowering the cost does not bring the store under the bounds: stop, report the measured timings, leave 12.2 unchecked. Every limit needs a defined outcome when it is hit. The line is also unchecked prose inside 12.2. Make it a checkbox that names the timing step and the outcome.

### [NOTE] 9.1 leaves the `programs` alias unnamed

The alias is `program` (`SUBJECT_ALIASES` in `src/amoeba/operations/list_view.py:63-64`). Name it so the implementer does not have to search for it.

### [NOTE] 7.1 says each by-id read has its own test but names no test file

Every other test bullet names its file. Name one for `release_by_seq`, `get_standing`, `get_report` and `decision_of`. Section 7.4 (lines 213-217) tests records through the operation, not these reads on their own.

### [NOTE] 4.3 covers the standing-answer Test Case only in part

Design line 493 has a negative case: a program's standing answer is not listed under another program that one of its members is also in. Line 165 names only the positive cases. Add the negative. `plain_filter` from 2.4 makes it cheap to check.

### [NOTE] 7.4 does not test the 301-character record text

Design line 511 says a 301-character text is cut in the line and "whole in its record". Line 185 tests the cut line, and line 216 tests a 4,000-character body. Add one assertion at 301 characters.

### [NOTE] 5.3 says `session` follows "the design's tables", but they do not define it for most events

The line table (design line 259) gives only "a session's id; null where there is none", and the event table (design lines 264-276) has no session column. The plan's sources do define it for `session_reported` (the report's `session_id`) and `user_said` (3.6, line 142), and null for the rest. Say so under 5.2 or 5.3.

### [NOTE] 3.1's source module and 3.2's read module are each likely past the file-length guide

`store/sql_activity.py` (3.1, lines 117-120) holds twelve sources, each with a table, key columns, a condition, a select list, two statements and a literal-`IN` rule. `store/activity.py` holds the merge (3.2), the filters (4.1), `machine_is_known` (4.2), the line model, and the member, machine and session rules that 7.3 (line 211) reuses. Both will probably pass the roughly 300-line guide in AGENTS.md. Name a split, for example `store/activity_filters.py` for 4.1 and 4.2, and `store/activity_rules.py` for the rules shared with 7.3.

### [NOTE] 12.1 adds a 390-pixel width check in two browsers that no Success Criterion or Test Case asks for

The UI Specifications say a line stacks at a phone's width (design line 351). No Test Case asks for a width test, and the walkthrough checks width by eye (design line 413). The check is cheap on 380's WebKit setup, so keep it or cut it to Chromium.

### [NOTE] 13.1 repeats two doc checks already in 1.3 and 8.5

Lines 88 and 234 already require the contract docs to hold what their sections add. Line 293 should keep only the `docs/hub-setup.md` text and the upgrade order.

### [NOTE] 13.2 says "not changed" for two state homes with no baseline

Nothing records the state before step 1, so "were not changed" cannot be checked at step 6. List `~/.config/amoeba` and `~/.local/state/amoeba` before step 1 and compare after. `AMOEBA_HOME` redirects both (`src/amoeba/config/home.py:175`), so the walkthrough itself should leave them alone.

### [NOTE] Two existing plan tests could change under 023, and the task names neither

`test_the_due_check_searches_an_index_and_never_scans_messages` (line 253), and `test_the_expiry_delete_uses_the_time_index` in `tests/store/test_call_results.py:76`, pin query plans that 023's indexes could affect. The whole-suite run at each commit marker (line 64) would catch a change. Line 65 allows a changed assertion only where a design decision reverses it, so a failure there has no permitted fix except changing the index set, which the design fixes. Name both in 1.3 and say what a failure means.

### [NOTE] Section 2.2's number keys accept leading zeros

"A number is decimal digits, 1 to 2^63 - 1" accepts `007`, so `…,amoeba_answered,007` parses, and the `next` it later gives reads `7`. Nothing breaks, but the position text is no longer canonical. Say whether leading zeros are refused, and add the case to 2.3 (line 100).

### [NOTE] 8.1 omits `cli/main.py`, which the design's Registration row lists

Design line 94 lists `cli/main.py`. Task 8.1 follows the code-facts list, which leaves it out. `cli/main.py` has no per-operation list. Its only operation-specific branches are HANDLE_PAUSE and record-said (lines 104-150). The design row is stale: drop it or say why it is needed.

### [PASS] Success Criteria and Test Cases are each traced to a task

Each functional Success Criterion (design lines 379-384) and each Test Case (design lines 469-512) maps to a named test in 3.3 to 13.3. The coverage list below records where the only partial mappings are.

### [PASS] Load-case CI gating is explicit and pinned

The `Tests` step runs a bare `uv run pytest` (line 40). `addopts` ignores only `tests/live` (`pyproject.toml:72`). `tests/test_ci_gates_load.py` pins both. So the 12.2 load case is gated without a new CI task.

### [PASS] The plan's code facts hold against main

Checked: `encode_timestamp` writes UTC `isoformat()` (`src/amoeba/store/row_values.py:118-122`). `_TERMINAL` spells the four ended states sorted (`src/amoeba/store/sql_messages.py:40`). No DELETE touches `questions` or `answers` (`src/amoeba/store`). `machines.name` is UNIQUE. `Release` has no member field (`src/amoeba/store/models.py:92-102`). `find_member_for_removal` finds an active member case-insensitively, then a removed one by id. `session_reports.report_id` is an integer (381), so `report` is a number kind. No test imports the private names that 7.2 renames.

### Run Digest

- Response length: 22643 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 5355476 / 5089137 / 266273 / 176049 / not computed
- Duration: 720.9 s
- Cost: $0.81 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18

## Resolution

- Finding 1: changed. 2.4 says the list holds every event, `user_said` included. Until 3B, 3.3 to 3.5 keep only the expected lines whose event has a `Source`, by one named helper. 3.7 removes the helper and asserts that every event has exactly one source.
- Finding 2: changed. 5.2 says a text the row does not have stays null and counts as not cut, and names words with no agent's text before them. 5.3 tests that case.
- Finding 3: changed. 12.2 now gives the outcome: when a bound still does not hold after the statements were made cheaper, the timings and a `BLOCKED:` line go under the task, 12.2 stays unchecked and the work stops, because only a change of behavior is left. It stays plain text and not a checkbox, as the task-breakdown guide requires of a fallback.
- Finding 4: no change. `SUBJECT_ALIASES` holds one alias for `programs`, so "its alias" has one meaning.
- Finding 5: no change. Each read is tested beside the store module 7.1 names for it, where that module's tests already are.
- Finding 6: no change. 4.3 compares every filter with `plain_filter`, which applies D3's rules, on a store with a member in two programs. A program's standing answer listed under the other program would fail that comparison.
- Finding 7: no change. 7.4 checks a 4,000-character body whole in its record, and the record is not cut at any length.
- Finding 8: no change. API Contracts gives `session` as null where there is none, D5 names the two events that have one, and 3.6 says how a word's is found.
- Finding 9: deferred to the implementation. The rule that new files stay under 300 lines is in "Rules for every task", and where to split is clearer once the code exists.
- Finding 10: no change. The page is made for a phone too (UI Specifications), and 380, 382 and 383 make the same check in the same two browsers.
- Finding 11: changed. 13.1 no longer repeats the checks of the three contract documents.
- Finding 12: changed. The clause on the two state homes is removed from 13.2: it had no baseline, and the walkthrough's `AMOEBA_HOME` keeps it out of both.
- Finding 13: no change. The due check's plan is the same with the two `messages` indexes of `023` (run on SQLite on 20261221), and `023` adds no index to `call_results`.
- Finding 14: no change. A number with leading zeros names the same record, and `next` always gives the plain form.
- Finding 15: changed in the design. The Registration row named `cli/main.py`, which holds no list of operations. It now names `cli/commands.py`, where the request document is built.
- Finding 16: pass, no change.
- Finding 17: pass, no change.
- Finding 18: pass, no change.
