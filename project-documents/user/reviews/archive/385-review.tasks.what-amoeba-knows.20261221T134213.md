---
docType: review
layer: project
reviewType: tasks
slice: what-amoeba-knows
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/385-tasks.what-amoeba-knows.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261221
dateUpdated: 20261221
reviewedSha: 52184c8ea63ddb12e899cd98789b4757f333fa96
reviewedBlob: ec98feebdfec2dce86486644e4c090f1be8d4329
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 70
injected:
  - key: input
    path: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md"
    chars: 32873
    sha256: b051c7bd60cf8cdc395200106ae6a65787767b8d8c3412f3b54dbb2a02323e62
    whole: true
  - key: against
    path: "project-documents/user/slices/385-slice.what-amoeba-knows.md"
    chars: 31126
    sha256: 7eab9a55b2faca094f7d63628dd4cb2d13ed981201bdcc161273a9ac6fed9134
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/operations/member_answering.py"
  - "src/amoeba/answering/rule_entries.py"
  - "src/amoeba/answering/settings.py"
  - "tests/wire/test_protocol.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/sql_machines.py"
  - "tests/test_import_boundaries.py"
  - "tests/test_cf_ids_never_member_ids.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/list_view.py"
  - "/Users/manta/.claude/projects/-Users-manta-source-repos-manta-amoeba/2dcf4e10-107b-4b15-afb7-b00cb2b8bfd2/tool-results/toolu_018jdE2LqTdU8YhAdxh1adQk.txt"
  - "tests/cli/test_list_cli.py"
  - "src/amoeba/upstream/context_forge/cli_call.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/operations/pause_context.py"
  - "project-documents/user/tasks/383-tasks.needs-you.md"
  - "src/amoeba/cli/parser.py"
  - "docs/cli-contract.md"
searches:
  - "grep stderr_head|output_head|OUTPUT_HEAD_CHARS in /Users/manta/source/repos/manta/amoeba"
  - "grep def read_committed_sources|def read_target|class SourceFile|class CommittedSources|class SourcesProblem|READ_TIMEOUT_SECONDS|def _read_committed|def run_cf|TimeoutExpired|def rules_choice|class RulesChoice|class RulesFrom in /Users/manta/source/repos/manta/amoeba/src"
  - "grep WRITING_STEPS|STEP_CALLS|writes=|keeps_result|needs_config in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/tasks/38* in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep stderr_head|GitReadResult\\(|exited 128|fatal:|GitReads in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep optional in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep WRITING_STEPS|STEP_CALLS|StepDocumentError|OPERATIONAL_ERRORS in /Users/manta/source/repos/manta/amoeba"
  - "grep WRITING_STEPS|STEP_CALLS|HUB_SIDE_MODULES|CLIENT_PART_MODULES|PAUSE_PATH|HUB_EMPTIED|COPY_RUNTIME_TABLES|STORE_TABLES|_walk|step_count|len\\(STEP in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep HUB_EMPTIED|COPY_RUNTIME_TABLES|STORE_TABLES|def remove_machine|machine_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep steps|bounded_text|settings|ALLOWED|allowed|STEP_MODULE|def test_ in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep def test_no_step_request_model_has_a_date_or_time_field|datetime|date_or_time|def _walk|STEP_MODELS in /Users/manta/source/repos/manta/amoeba/tests/operations/test_step_machinery.py"
  - "grep class ListSubject|SUBJECT_ALIASES|ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED|class ListOutcome|def members_view|_LIST_VIEWS|class ServedResult|class OperationResult|def render_result|def list_view|NO_MEMBERS|No members\\. in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ListOutcome|ServedResult\\b|OperationResult\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def acting_machine_id|class NoActingMachineError|def first_checkout_on|def wake_command_of|class ActingOwner|def caller|def acting\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep claim_report|claim_work|report_claim_id|report_due|ReportMachineItem|steps_for|LastReply|gather_report_runs|MACHINE_REPORT in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep CALL_BOUND_SECONDS|MACHINE_REPORT_SECONDS|machine_report_seconds|176|test_report_bound|146 in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep test_ci_gates_load|tests/load|ci.yml|MAX_TICK_SECONDS|MAX_GAP_SECONDS|two_machine_hub|tests/browser|Chromium|WebKit|webkit in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep PAGE_CALLS|ActingOwner|\\.caller\\b|test_ci_gates_load|test_door_load|test_door_steps_load|schema_22|test_schema_22_start|two_machine_hub|ADDRESSES|useAddress|StateMarker|MAX_TICK_SECONDS|MAX_GAP_SECONDS|DOOR_VERSION\\s*=|test_page_fixtures|full\\.json|empty\\.json in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/38"
  - "list_files {tests/load/**/*.py,tests/test_ci_gates_load.py,tests/hub_fixture.py,tests/git_repo.py,tests/answering/rules_reads_support.py,tests/answering/sources_repo.py,tests/cf_stub.py,tests/process_containment.py,tests/laptop_home.py,tests/store/seed_all.py,tests/test_page_fixtures.py,tests/browser/*.py,test\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep Tests|pytest|addopts|ignore|testpaths in /Users/manta/source/repos/manta/amoeba"
  - "grep PAGE_CALLS|ActingOwner|caller|test_door_load|test_door_steps_load|schema_22|test_schema_22_start|two_machine_hub|ADDRESSES|useAddress|StateMarker|MAX_TICK_SECONDS|MAX_GAP_SECONDS|DOOR_VERSION|test_page_fixtures|tests/browser|full\\.json|CountingRun|pre-migration in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep CountingRun|class CountingRun|def build_repo in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep 023|schema_22|schema-22|DOOR_VERSION|door version|PAGE_CALLS|list programs|all true|with `all`|machine_runs|steps|Pins in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/384-tasks.activity.md"
  - "grep DOOR_VERSION|door version|EXPECTED_SCHEMA_VERSION|schema 2[0-9]|after 38[0-9] the store in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep CompletedProcess\\([^)]*,\\s*[1-9][0-9]*,\\s*\"[^\"]+\"|CompletedProcess\\([^)]*,\\s*[1-9][0-9]*,\\s*f\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ListSubject|\"dependencies\"|'dependencies'|SUBJECT_ALIASES|ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def withdraw|\"withdraw\"|--depends-on|\"--rules\"|--checkout|\"--no-open\"|\"empty\"|--text|--member in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep ^## |^### |withdraw|rm --checkout|hub empty|Go back a version|machine_runs|writers|migration list|Migrations|highest in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep def cut_to_bound|checkout_id INTEGER PRIMARY KEY|AUTOINCREMENT|COLUMN_REASONS|\"presence\"|\"ownership\"|presence|ownership in /Users/manta/source/repos/manta/amoeba"
  - "grep def checkout_listing|def checkouts_on_machine|def members_of|ORDER BY|def first_checkout_on in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep is_writing|WRITING_STEPS|WRITING_CALLS|writes\\b|keeps_result in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\.writes|writes:|keeps_result|needs_config|def run_step|def _validate|StepDocumentError\\(|transaction\\(|store\\.write|store\\.read|open_write|write\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps"
  - "grep \"--depends-on\"|\"--rules\"|\"--no-open\"|\"withdraw\"|\"--checkout\"|\"--text\"|\"--reason\"|\"--program\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|PASSAGES|passages_max_chars|default_rules_paths in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep DOOR_VERSION\\s*(:\\s*Final\\s*)?=|EXPECTED_SCHEMA_VERSION\\s*(:\\s*Final\\s*)?=|def two_machine_hub|match request\\.subject|case ListSubject|assert_never in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def two_machine_hub|def two_machine in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep 176|src/look|page/src/address|src/address/ in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep TanStack|tanstack|react-query|Zod|zod|useQuery|poll|every five seconds|5 seconds|5s in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "list_files page/{package.json,src/data/*.ts,src/known/**/*,fixtures/*.json} in /Users/manta/source/repos/manta/amoeba"
  - "grep complete slice \\d+|complete slice 2[0-9]{2} in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "grep \"--member\"|--member\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep LastReply|class .*Reply\\b.*:|def steps_for in /Users/manta/source/repos/manta/amoeba"
  - "grep hub rm|hub empty|machine_runs|runs and|checkouts, sessions in /Users/manta/source/repos/manta/amoeba/docs"
sectionsInDocument: 15
sectionsCovered: 2
sectionsNotCovered:
  - "1. A failed `git` quotes stderr only (D4; effort 1)"
  - "2. Migration `024` and the store (D3, D5, Database / Storage Schema; effort 3)"
  - "3. The document (D4, D5, API Contracts; effort 2)"
  - "4. The gather (D2; effort 3)"
  - "5. The two steps (D3, D7, API Contracts; effort 3)"
  - "6. Due, claimed and sent (D3; effort 3)"
  - "7. `amoeba list rules` (D1, API Contracts; effort 3)"
  - "8. `list members` for the owner (D6; effort 1)"
  - "9. The page calls (UI Specifications; effort 1)"
  - "10. The page: data and grouping (UI Specifications; effort 2)"
  - "11. The page: the part (UI Specifications; effort 3)"
  - "12. Browser test and the load case (Success Criteria, Technical Requirements; effort 3)"
  - "13. Walkthrough and final validation (effort 3)"
effort: xhigh
turns: 71
promptTokens: 6524011
cachedTokens: 6191518
cacheWriteTokens: 332427
completionTokens: 196782
durationSeconds: 794.8
costUsd: 0.987454
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Test tasks trail their implementation in sections 2, 5 and 7"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:89-102"
  - id: F002
    severity: concern
    category: scope
    summary: "Item 2.5 bundles three separate jobs"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:96-102"
  - id: F003
    severity: concern
    category: docs
    summary: "The CLI contract still says what an adoption leaves out"
    location: "docs/cli-contract.md:1582"
  - id: F004
    severity: note
    category: wording
    summary: "Design line 209 is elliptical about `commit` on a problem"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:209"
  - id: F005
    severity: note
    category: consistency
    summary: "Precondition requires 381, but frontmatter and the design omit it"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:6-10"
  - id: F006
    severity: note
    category: coverage
    summary: "Item 7.3 does not name the two dispatch points that fail silently"
    location: "src/amoeba/operations/list_view.py:181"
  - id: F007
    severity: note
    category: accuracy
    summary: "A timeout reason can report the wrong duration"
    location: "src/amoeba/upstream/context_forge/cli_call.py:54"
  - id: F008
    severity: note
    category: wording
    summary: "Item 6.5 says 146 \"today\""
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:169"
  - id: F009
    severity: note
    category: wording
    summary: "The document limit is 512 KiB in the task and 512 KB in the design"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:113"
  - id: F010
    severity: note
    category: consistency
    summary: "`claim_work` and `claim_report` are named differently in the design and the task"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:285"
  - id: F011
    severity: note
    category: error-handling
    summary: "Item 1.2 does not say what a failed git read reads when stderr is empty"
    location: "src/amoeba/answering/source_reads.py:109-112"
  - id: F012
    severity: note
    category: coverage
    summary: "Item 2.3 does not name the statement that deletes `machine_rules` with the machine"
    location: "src/amoeba/store/machines.py:296-299"
  - id: F013
    severity: note
    category: scope
    summary: "11.1 is one checkbox for a whole screen"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:230-233"
  - id: F014
    severity: note
    category: sequencing
    summary: "Sections 3 to 5 share one commit although 3 and 4 pass alone"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:109"
  - id: F015
    severity: note
    category: sequencing
    summary: "Item 2.1 is a commit for one fixture"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:84-87"
  - id: F016
    severity: note
    category: coverage
    summary: "11.2 does not test the design's words beside three states"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:235-237"
  - id: F017
    severity: note
    category: wording
    summary: "11.1's \"behind\" sentence reads as if `behind` has no word"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:232"
  - id: F018
    severity: note
    category: risk
    summary: "The load case multiplies the cost of `list rules`"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:245-247"
  - id: F019
    severity: pass
    category: coverage
    summary: "The design's criteria and test cases all map to a task"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:294-425"
  - id: F020
    severity: pass
    category: existing-tests
    summary: "No existing test pins the stdout fallback that D4 removes"
    location: "src/amoeba/upstream/git_read.py:149"
  - id: F021
    severity: pass
    category: error-handling
    summary: "A hanging git call ends as a problem, not an exception"
    location: "src/amoeba/upstream/git_read.py:137-141"
  - id: F022
    severity: pass
    category: consistency
    summary: "`machine_rules` is written and kept as the plan says"
    location: "src/amoeba/operations/steps/dispatch.py:102"
---

# Review: tasks — slice 385

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Test tasks trail their implementation in sections 2, 5 and 7

Items 2.2–2.4 (migration, store functions, table lists, lines 89–95) have no test until 2.5. Its migration and store tests (lines 97 and 99) run after three implementation items, so a junior AI cannot check 2.2 or 2.3 on its own. Section 5 has its tests at 5.4 (line 146), after 5.1–5.3 (lines 141–145). Section 7's tests (7.5–7.6, lines 184–191) come after four implementation items (lines 178–183). Section 6 is fine: 6.3 and 6.5 follow the items they test. Move each test bullet to directly follow the item it covers. The commit markers can stay where they are.

### [CONCERN] Item 2.5 bundles three separate jobs

2.5 has eight bullets: a migration test, a hub-start test, a store test, `hub rm`/`hub empty`/adoption behaviour tests, pins across about eight test files named by the design's Technical Requirements, the `seed_all.py` row, the `COPY_RUNTIME_TABLES` pins in three more files, and the store-contract rewrite. The first four are new behaviour; the rest are mechanical updates and docs. Split the pins and the docs into a 2.6 under the same commit marker, so the behaviour tests can be run and read alone. While splitting, add the CLI doc below.

### [CONCERN] The CLI contract still says what an adoption leaves out

Lines 1582–1584 state that the laptop's `sessions`, `machine_runs` and `call_results` are not carried by an adoption. After 385, `machine_rules` is also left out (D5, and task 2.4 puts it in `COPY_RUNTIME_TABLES`). The design lists `docs/cli-contract.md` as a contract this slice updates (line 53), but no task touches this sentence; 2.5 covers only the store contract. Add it to 2.5 or 2.6.

### [NOTE] Design line 209 is elliptical about `commit` on a problem

"`target` is null when it could not be read, and `commit` whenever there is a `problem`" most likely means "is null" in the second clause, which matches the code (`SourcesProblem` has no commit, `src/amoeba/answering/passages.py:102`) and 3.1 (line 112). Write "is null" out, so an implementer does not read it as "set".

### [NOTE] Precondition requires 381, but frontmatter and the design omit it

The precondition (line 41) requires 381, and the migration chain needs 381's `020` before 384's `023`. But `dependencies` (lines 6–10) and the design's Prerequisites (lines 67–71) list 380, 382, 383 and 384 only. Add 381 to both. The precondition check still stops an early run.

### [NOTE] Item 7.3 does not name the two dispatch points that fail silently

7.3 (line 182) names `ListSubject.RULES`, the alias, `ALL_NOT_ACCEPTED` and `PROGRAM_NOT_ACCEPTED`, then "every place the code facts list". The `match` at `list_view.py:181–191` has no default arm, so a missing `RULES` arm makes `list_view` return `None`. The type checker may flag that, but the task should say so. `_LIST_VIEWS` (`src/amoeba/operations/served.py:257`) is a dict read at `served.py:272`, and a missing `rules` key raises `KeyError`. Name both in 7.3.

### [NOTE] A timeout reason can report the wrong duration

`run_cf` formats "timed out after {timeout_seconds}s" from the timeout it was called with (line 54). The gather's wrapper (4.1, line 126) cuts that to the time left, so a call stopped at 3 seconds inside a 60-second budget can read "timed out after 30s". Context Summary line 50 records this as intended. It only happens on a hang, so it is a note. If the wording matters to the operator, the wrapper's raise should carry the cut value.

### [NOTE] Item 6.5 says 146 "today"

146 (43 + 60 + 43) is the new figure for the rules part, not today's. 383's figure for the runs is 176 (`project-documents/user/tasks/383-tasks.needs-you.md:140`), and the minimum is 180 (line 113). Replace "146 today" with "146, the rules part's figure".

### [NOTE] The document limit is 512 KiB in the task and 512 KB in the design

3.1 uses 512 KiB (524,288 bytes); the design says 512 KB (line 178) and its operator table uses KB. Pick one and make the other match.

### [NOTE] `claim_work` and `claim_report` are named differently in the design and the task

The design's Integration Points say `claim_work` "also sets `rules_claim_id`". In 383's plan, `claim_report` sets the claim columns (`383` task line 147) and `claim_work` calls it (line 149). So 6.1's "`claim_work` does not change" is right. Correct the design to name `claim_report`.

### [NOTE] Item 1.2 does not say what a failed git read reads when stderr is empty

With stderr-only quoting, a failed git call that writes nothing to stderr gives "`git …` exited 128: " with an empty tail. Git writes its errors to stderr, so this is rare, but 1.2 tests only that `stderr_head` is empty. Say what the reason should read in that case.

### [NOTE] Item 2.3 does not name the statement that deletes `machine_rules` with the machine

`remove_machine` deletes each dependent row with a named statement (lines 296–299, defined in `src/amoeba/store/sql_machines.py:67-70`). 2.3 says to delete the `machine_rules` row "before the machine" but does not say to add a `DELETE_MACHINE_RULES` constant beside `DELETE_MACHINE_RUNS`. The design's component table names that file (line 87). Add it to 2.3.

### [NOTE] 11.1 is one checkbox for a whole screen

11.1 covers the tree, the state words, the committed-files line, the five reads and the phone layout. Consider splitting it into the tree and words, and the read cadence and layout. Sections 6 (seven items, two components) and 7 (six items; 7.5 holds about fifteen cases) are also large but coherent; split only if a run stalls.

### [NOTE] Sections 3 to 5 share one commit although 3 and 4 pass alone

3.2 and 4.2–4.4 pass without section 5, so each could carry its own marker. The file's choice is allowed, but it leaves two finished top-level tasks uncommitted for the whole run.

### [NOTE] Item 2.1 is a commit for one fixture

The schema-23 fixture has its own commit and is used only by 2.5's migration test. It is a working point, but granular. Merge it into 2.5's commit or leave it.

### [NOTE] 11.2 does not test the design's words beside three states

The design says the page names `amoeba add` beside `no_checkout`, says a machine reports while a session or command runs beside `not_reported`, and says Amoeba declines questions until the cause is fixed beside `unreadable` (design line 273). 11.2 tests "nothing registered names `amoeba add`" and each state's word, not these three sentences.

### [NOTE] 11.1's "behind" sentence reads as if `behind` has no word

"Every state but `listed`, and `behind`, is a word beside a sign" can be read as leaving `behind` without a word. FR4 (design line 295) and 11.2 require one, and the design's sketch shows "▲ behind". Reword to say `behind` takes the board's mark and its word.

### [NOTE] The load case multiplies the cost of `list rules`

Every `list rules` read parses each stored report. The load case has ten page readers, each reading five times a second, and two 512 KB reports. That is about 50 parses of about 1 MB per second, which the 2.0-second tick bound may not absorb. 12.2 already says to time the parts first; do the timing before writing the load case, not after it fails.

### [PASS] The design's criteria and test cases all map to a task

Each functional and technical requirement and each of the 30 test cases (lines 396–425) maps to a task. For example: the file-equality criterion to 4.2 (line 129), the status-and-rules criterion to 6.3 (line 160), the no-text criterion to 6.6 (line 170), the `list rules -j` criterion to 7.6 (line 189), and the read-only connection to 9.2 (line 210). I found no gap.

### [PASS] No existing test pins the stdout fallback that D4 removes

The failing fakes I found put their text on stderr (`tests/answering/rules_reads_support.py:84`, `tests/operations/test_pause_context_gather.py:221`, `tests/operations/test_program_sources.py:291`). Item 1.1 breaks no test the file leaves unnamed.

### [PASS] A hanging git call ends as a problem, not an exception

`git_read` runs through `run_cf`, which turns `TimeoutExpired` and `OSError` into `CfCallFailed`. `git_read` returns `GitReadFailure`, and `GitReads.read` makes it `unreadable`. So a wrapper that raises `TimeoutExpired` at once makes one checkout a problem and does not crash the report.

### [PASS] `machine_rules` is written and kept as the plan says

`run_step` opens `store.write()` when `spec.writes` is set. `WRITING_STEPS` is pinned to `keeps_result` (`tests/wire/test_protocol.py:130-135`). So `writes=True, keeps_result=False` (5.1) gives a write transaction with no kept result, as 5.3 and D5 require.

### Run Digest

- Response length: 27881 chars
- Response is newline-free: no
- Tool calls made: 70
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 71
- Tokens — prompt / cached / cache write / completion / reasoning: 6524011 / 6191518 / 332427 / 196782 / not computed
- Duration: 794.8 s
- Cost: $0.99 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22
