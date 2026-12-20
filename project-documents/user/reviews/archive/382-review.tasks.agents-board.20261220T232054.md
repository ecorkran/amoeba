---
docType: review
layer: project
reviewType: tasks
slice: agents-board
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/382-tasks.agents-board.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261220
dateUpdated: 20261220
reviewedSha: b5a85e51cc4a36a8b7f1ba14ae2ec42094ffdefc
reviewedBlob: 6bc754d7c97d7d1e8532b55b4af46a72c5ed4e38
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 73
injected:
  - key: input
    path: "project-documents/user/tasks/382-tasks.agents-board.md"
    chars: 33891
    sha256: f787e002d433716555a008345aa7bffa5daf0b27a3ce55ae208c1ec96d1947ea
    whole: true
  - key: against
    path: "project-documents/user/slices/382-slice.agents-board.md"
    chars: 31858
    sha256: 818d8cc1cf43923fa934609e83c3fcc447a7a5eee54b59e3f620932820d6d196
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - ".github/workflows/ci.yml"
  - "tests/load/test_door_load.py"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/store/models.py"
  - "src/amoeba/store/checkouts.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/store/programs.py"
searches:
  - "list_files src/amoeba/store/schema/* in ."
  - "grep EXPECTED_SCHEMA_VERSION|pre-migration|DOOR_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba"
  - "list_files .github/workflows/* in ."
  - "list_files tests/{load,browser,live}/** in ."
  - "grep ^def test_|^async def test_|MAX_TICK_SECONDS|MAX_GAP_SECONDS|SAID_TEXT_MAX_CHARS|SAID_QUESTION_MAX_CHARS in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_load.py"
  - "grep SAID_TEXT_MAX_CHARS|SAID_QUESTION_MAX_CHARS|MAX_TICK_SECONDS\\s*=|MAX_GAP_SECONDS\\s*= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\bsaid\\b|SAID in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\[tool\\.pytest|testpaths|addopts|norecursedirs|ignore|markers|collect_ignore in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep OperationResult|rejected|def |OperationName\\. in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_results.py"
  - "grep def _document_for|def render_result|OperationName\\.ANSWER|cli_name in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files project-documents/user/{tasks,slices}/38[01]-*.md in ."
  - "grep ci\\.yml|playwright install|skip|CI\\b|browsers? (are|is) (not )?installed|pytest\\.mark|tests/browser in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep session_reports|REFERENCES|INDEX|machine_id|prune|state_at|silent|idle|no report in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep session_reports|REFERENCES|INDEX|CREATE TABLE|machine_id|prune_reports|newest_reports|add_report|start_report_child|REPORT_ENV_VAR|report_turn_end|schema_19|019_|020_ in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep ^(def |class |[A-Z_]+ *(: Final)? *=|    [A-Z_]+ *=) in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_said.py"
  - "grep def |^class |^[A-Z_]+ *(: *\\w+ *)?= in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/said.py"
  - "grep is_entry_id|hide_input_in_errors|session_id|class |conversation in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/models_said.py"
  - "grep def is_entry_id|def is_session_id|SESSION_ID_PATTERN|ENTRY_ID|def from_record|SAID_NOTICE|QUOTED_DATA_NOTICE|class SaidRecordView|class ReportView in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _SESSION_COLUMNS|UPSERT_SESSION|machine_id|def session_machine_names|^class Session\\b|^class Session\\(|door_version in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def select_member_questions|SELECT_MEMBER_QUESTIONS|def member_questions|def latest_answer|def checkouts_on_machine|def get_machine_runs|def get_member_any|class QuestionRecord|class QuestionState|class MachineRuns|class RunsDocument|class MachineRunLine|class MachineRunRecord in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/store/{sessions,questions,session_reports,said}.py in ."
  - "grep def _entry|def validation_problems|validation_problems|def _open_run|def _facts_of|working_directory|def reported|RunsDocument|MachineRuns\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _SESSION_COLUMNS|UPSERT_SESSION|machine_id|session_machine_names|working_directory|directory|resolve\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_sessions.py"
  - "grep \\.resolve\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class Session\\b|class Session\\(|class SessionRecord|door_version:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/models.py"
  - "grep getcwd|cwd\\(\\)|checkout=|directory=str|str\\(directory|\\.resolve\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/{wire/test_times.py,wire/test_protocol.py,test_json_unchanged_269.py,cli/test_parser_names.py,mcp_server/test_tools.py,operations/test_served.py,test_contract_docs.py,store/test_schema_holds_no_mirrored_state.py,operations/test_run_gather.py,process_containment.py,test_page_fixtures.py,cli/tes\u2026 in ."
  - "list_files {docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/hub-setup.md,src/amoeba/store/adoption.py,src/amoeba/store/session_reports.py,src/amoeba/operations/page_calls.py,src/amoeba/operations/list_sessions.py,src/amoeba/cli/render/sessions.py,src/amoeba/cli/render/session.py,src/amoeba/\u2026 in ."
  - "grep SESSION_HEADERS|def session_cells|session_cells|render_sessions|sessions import|from amoeba.cli.render.sessions in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {page/*,page/src/*,page/fixtures/*} in ."
  - "grep def |^[A-Z_]+ *(: *\\w+ *)?= in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sessions.py"
  - "grep sessions_section|render_waiting|def .*waiting|\"waiting\"|OperationName\\.(STATUS|WAITING|LIST) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep cli/render/sessions|session_cells|SESSION_HEADERS|list sessions.*(text|render|column)|render.*list sessions|Session\\` column|ListSubject\\.SESSIONS in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep ListSubject|def render_list|SESSIONS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep EXPECTED_SCHEMA_VERSION\\s*[:=]|^DOOR_VERSION|DOOR_VERSION\\s*[:=]\\s*\\d in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep /tmp|/repos/|working_directory=|str\\(tmp_path|symlink|resolve in /Users/manta/source/repos/manta/amoeba/tests/operations/test_run_gather.py"
  - "grep DOOR_VERSION|def test_ in /Users/manta/source/repos/manta/amoeba/tests/wire/test_times.py"
  - "grep working_directory|\\\"directory\\\"|directory= in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep Path\\([\"'](/tmp|/var|/repos|/home|/Users)|[\"'](/tmp|/var/folders)[/\"'] in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep working_directory|workdir|cwd=|directory= in /Users/manta/source/repos/manta/amoeba/tests/operations"
  - "grep Go back a version|^## |^### .*[Bb]ack in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep claude/projects|session_id|projects/ in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "list_files project-documents/ai-project-guide/project-guides/rules/{react,typescript}.md in ."
  - "grep view/call|\"document\"|\\{\"document\"|document\\)|_call_body|request body|posts in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep not_served|NotServed|ambiguous|PAGE_CALLS|run_page_call in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep clean(up| up)|remove.*projects|projects/\\*|Claude Code project in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep def said_record|def session_tick|def session_report|def two_machine_hub in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep said_record|session_report\\(|session_tick|project director|cleanup rule|by its session in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep said_record|def session_tick|session_tick\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep uuid4|hex in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/presence.py"
  - "grep test_view_calls|test_view_routes|session_report\\b.*report_state|report_state in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep complete slice|docs: complete in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "grep integration_branch in /Users/manta/source/repos/manta/amoeba"
  - "grep SessionRow|started_at|programs|\"machine\"|machine:|behind|door_version in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep class ReportView|reported_at|silent|state:|class SessionReport|machine:|member_id in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep SessionRow|removed|get_member\\b|started_at|programs in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep def test_|key|column|Why each column|cli-contract|mcp-server in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep ^#+ .*(Why each column|column)|^#+ .*[Mm]igration in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep Said|said in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep malformed|MALFORMED|ValidationError|model_validate in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep FORBIDDEN|ALLOWED|must not import|may not import|def test_|store|operations|wire|cli in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
sectionsInDocument: 16
sectionsCovered: 16
effort: xhigh
turns: 74
promptTokens: 4014628
cachedTokens: 3807349
cacheWriteTokens: 207223
completionTokens: 145568
durationSeconds: 574.5
costUsd: 0.608129
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: contract
    summary: "11.1 posts the wrong request body to `/view/call/session`"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:219"
  - id: F002
    severity: concern
    category: ci-gating
    summary: "The load case's CI gate is not stated"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:236"
  - id: F003
    severity: concern
    category: existing-code
    summary: "8.2 would change `status` if the `Session` column goes into the shared header tuple"
    location: "src/amoeba/cli/render/sessions.py:27"
  - id: F004
    severity: concern
    category: granularity
    summary: "6.2 bundles too much into one item"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:138-143"
  - id: F005
    severity: concern
    category: dry
    summary: "The board's state order is defined twice, in Python and TypeScript"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:198"
  - id: F006
    severity: note
    category: sequencing
    summary: "The session-reply Zod schema is in the board section but only the session page reads it"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:206"
  - id: F007
    severity: note
    category: commit-markers
    summary: "Migration 021 has no commit marker of its own"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:74-82"
  - id: F008
    severity: note
    category: coverage
    summary: "The removed-member Test Case is covered only by 380's test, which no 382 task cites"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:153"
  - id: F009
    severity: note
    category: completeness
    summary: "Trailing slash and root have no expected results"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:118-120"
  - id: F010
    severity: note
    category: redundancy
    summary: "`DOOR_VERSION` is already pinned, so 7.6's bullet adds nothing"
    location: "tests/wire/test_times.py:19"
  - id: F011
    severity: note
    category: granularity
    summary: "13.2 repeats doc checks that other items already own"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:243-244"
  - id: F012
    severity: note
    category: granularity
    summary: "Sections 4 and 5 are too small to stand alone"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:115-128"
  - id: F013
    severity: note
    category: granularity
    summary: "7.4's renderer carries the whole text contract in one item"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:164-168"
  - id: F014
    severity: note
    category: existing-code
    summary: "2.2 leaves the conversation key as a choice that 381 may already settle"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:90-91"
  - id: F015
    severity: note
    category: completeness
    summary: "The \"through the door\" test names no file"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:96"
  - id: F016
    severity: note
    category: completeness
    summary: "7.6 names two route-test files and leaves the choice open"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:172"
  - id: F017
    severity: note
    category: completeness
    summary: "11.2's `not_served` fixture set has no file name"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:222"
  - id: F018
    severity: note
    category: wording
    summary: "7.4's notice wording can be read as a change to `status`"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:167"
  - id: F019
    severity: note
    category: coverage
    summary: "The first-prompt test does not exercise the design's case"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:146"
  - id: F020
    severity: note
    category: coverage
    summary: "Several UI specification items have no test"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:208"
  - id: F021
    severity: note
    category: verification
    summary: "Names from 380 and 381 are checked against their documents, not code"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:43"
---

# Review: tasks — slice 382

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] 11.1 posts the wrong request body to `/view/call/session`

11.1 says the page posts `{"session": "<id>"}`. The 382 design (slice line 107) says `{"document": {"session": "<id>"}}`. 380's design uses the `document` wrapper for every page call (380 design line 131 for `/view/call/list`, and its curl examples at lines 514–515). A body in the wrong shape would be refused as malformed. 11.2's fixture server is keyed on "the id in the posted document", so it would be built to the wrong shape too. Use the design's shape in 11.1 and name it in 11.2.

### [CONCERN] The load case's CI gate is not stated

12.2 changes the load test in `tests/load/test_door_load.py` and says nothing about gating. The gate exists: `.github/workflows/ci.yml:39-40` runs a bare `uv run pytest`, `pyproject.toml:72` ignores only `tests/live`, and `tests/test_ci_gates_load.py` already pins that step on main. The review rule is that CI gating is named, not implied, and 381's 12.1 names its gate the same way (381 task line 264). Add one sentence to 12.2 naming the `Tests` step and `tests/test_ci_gates_load.py`. No new CI task is needed.

### [CONCERN] 8.2 would change `status` if the `Session` column goes into the shared header tuple

`SESSION_HEADERS` (line 27) and `_session_cells` (line 72) render the "Live sessions" section of `status`. `sessions_section` (lines 40–63) builds its headers from `SESSION_HEADERS`, and `render_waiting` calls it (`src/amoeba/cli/render/waiting.py:175`). 8.2 asks for a `Session` column in the `list sessions` renderer and says `status`' headers and cells do not change, but it does not say where the column goes. Adding it to `SESSION_HEADERS` would change `status` and break the status render tests that 8.3 says must pass unchanged. 380's task (line 182) gives the list renderer its own header set. Say that the column is prepended only in that set, and that `SESSION_HEADERS` is not edited.

### [CONCERN] 6.2 bundles too much into one item

6.2 splits 380's `list_sessions` row builder into a transaction-level `session_rows`, resolves a short id, decides `ended` against `no_such_session`, reads reports and words, reads questions with their latest answers, reads runs with the problem text, and sets two notices. Its tests in 6.3 are about twenty items. The `list_sessions` split is a refactor of 380's code with its own existing tests, and the questions-and-runs part is a separate concern. Split 6.2 into the row split with lookup, ended, reports and words, and questions and runs, each with the 6.3 tests it needs.

### [CONCERN] The board's state order is defined twice, in Python and TypeScript

9.2 puts the page's state list in a TypeScript constant "in the order of `BOARD_STATE_ORDER`" (8.1, Python). That order is a lookup key for the page's columns, and the project rules say such a value is defined once. Nothing in 9.3 or 10.4 fails if the two copies diverge. Add a test that compares the TypeScript order with `BOARD_STATE_ORDER`, for example in `tests/test_page_fixtures.py`.

### [NOTE] The session-reply Zod schema is in the board section but only the session page reads it

10.1 adds "a Zod schema for the `session` reply". The board reads only `list sessions`; section 11 is the first reader. Move that bullet to 11.1.

### [NOTE] Migration 021 has no commit marker of its own

1.2 and 1.3 have no `**Commit**:` marker, so the migration and its tests ship inside section 2's commit (line 100), whose message is about the hook. The migration is a working, tested point. Add a marker after 1.3, or name the migration in the section 2 message.

### [NOTE] The removed-member Test Case is covered only by 380's test, which no 382 task cites

The design's Test Case has two halves: not on the board, and the page shows "not running". 6.3 covers the page half. The board half is covered by 380's `tests/operations/test_list_sessions.py` (380 task line 190: "a member removed while its session runs is not listed"). 14.2 requires every Test Case to be recorded under a task, so 6.3 or 8.3 should name that test.

### [NOTE] Trailing slash and root have no expected results

4.1 defines `checkout_of` as text only, and 4.2 lists "a trailing slash and the root `/`" without an expected result. The store strips trailing slashes from checkout paths (`src/amoeba/store/checkouts.py:175`, `path.rstrip("/")`). State how the two are normalized and what each returns.

### [NOTE] `DOOR_VERSION` is already pinned, so 7.6's bullet adds nothing

`test_the_version_and_the_times_equal_a_pinned_tuple` already pins `DOOR_VERSION`, and 381's bump updates it. The "DOOR_VERSION still 8" bullet at 382 task line 173 adds no test. Drop it, or fold it into 14.2.

### [NOTE] 13.2 repeats doc checks that other items already own

13.2 confirms the contract docs that 1.3, 2.3, 7.6 and 8.3 already name, and 14.2 repeats the checks. Merge section 13 into section 14.

### [NOTE] Sections 4 and 5 are too small to stand alone

Each has one module and effort 2, and both are committed with section 3 at line 130. Merge them into section 3.

### [NOTE] 7.4's renderer carries the whole text contract in one item

One item covers five display groups (shown, ended, the no-words and no-hooks lines, the runs line, and the notices), each with its own wording rule. Keeping it as one item is acceptable for one module, but the item should map its lines to the 7.6 tests.

### [NOTE] 2.2 leaves the conversation key as a choice that 381 may already settle

381's `start_report_child` already writes Claude Code's `session_id` into the JSON (381 task line 191), so the key the child reads exists. 2.2 says "reuse that key, or add `conversation` if the merged code differs", which leaves the choice to the implementer. Decide it: reuse `session_id`. The stand-in bullet may already be met by 381 for the same reason.

### [NOTE] The "through the door" test names no file

2.3's in-process hub test has no file. Name one.

### [NOTE] 7.6 names two route-test files and leaves the choice open

"tests/hub/test_view_calls.py or test_view_routes.py". 380 names `tests/hub/test_view_routes.py` (380 task line 257). Name that file.

### [NOTE] 11.2's `not_served` fixture set has no file name

"A set whose `session` reply is a `not_served` refusal" names no file. The sets are `page/fixtures/*.json`, selected by `?fixture=` (380 design line 395). Name the new file.

### [NOTE] 7.4's notice wording can be read as a change to `status`

"Both notices as `said` and `status` print them" can be read as requiring `status` text to change, which 8.2 and the Technical Requirements forbid. Say that the `session` text uses the wording `said` and `status` already print.

### [NOTE] The first-prompt test does not exercise the design's case

The design's Test Case says the first prompt is recorded before the session's first tick. 6.3 tests a word recorded before the session's first report, which can be after the first tick. Record the word before the session row exists.

### [NOTE] Several UI specification items have no test

10.2's two-line card cut and 11.1's long word opening in place are specified and have no test. They are not Test Cases, so this is not a gap against the design's test list. Add them to 10.4 or 11.3, or drop them from the spec.

### [NOTE] Names from 380 and 381 are checked against their documents, not code

The code facts marked (380) or (381) match their task and design files, but neither slice is built. Re-check them once both are merged, as line 43 asks. The precondition's commit pattern matches the repo's `docs: complete slice N` convention in the reflog.

### Run Digest

- Response length: 23342 chars
- Response is newline-free: no
- Tool calls made: 73
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 74
- Tokens — prompt / cached / cache write / completion / reasoning: 4014628 / 3807349 / 207223 / 145568 / not computed
- Duration: 574.5 s
- Cost: $0.61 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
