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
reviewedSha: bd89e5f0573c71e44f1a131542ba7816fb8ae88c
reviewedBlob: b4d7f2bfd5875c2563f82b8bd76a8dd1462cb899
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 91
injected:
  - key: input
    path: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md"
    chars: 34305
    sha256: 119200aaa29d1f7a20db2b6e56d4005e9a9b18f80aaf15b9221140d50809442b
    whole: true
  - key: against
    path: "project-documents/user/slices/385-slice.what-amoeba-knows.md"
    chars: 31166
    sha256: 9b86a310ea2a0cfad1b90fb56dfb266f9ced02cd9e77b2d64eef52cee0901041
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/wiring.py"
  - "src/amoeba/operations/errors.py"
  - "src/amoeba/operations/steps/dispatch.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/store/machines.py"
  - "tests/wire/test_protocol.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/wire/times.py"
  - "tests/operations/test_session_end_steps.py"
  - "src/amoeba/operations/steps/models_session.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/store/checkouts.py"
  - "tests/test_ci_gates_load.py"
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/answering/rule_entries.py"
  - "src/amoeba/answering/settings.py"
  - "src/amoeba/answering/import_follow.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/upstream/context_forge/cli_call.py"
  - "src/amoeba/upstream/context_forge/target_read.py"
  - "tests/test_import_boundaries.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/store/vocabulary.py"
  - "tests/load/test_door_load.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "project-documents/user/tasks/383-tasks.needs-you.md"
  - "tests/answering/test_source_reads.py"
  - "tests/cli/test_list_cli.py"
  - "src/amoeba/hub/app.py"
  - "tests/store/test_acting_machine.py"
searches:
  - "grep stderr_head|output_head|OUTPUT_HEAD_CHARS|TimeoutExpired in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def read_target|def read_committed_sources|class SourceFile|class SourcesProblem|class CommittedSources|READ_TIMEOUT_SECONDS|def _read_committed in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def run_cf|def rules_choice|class RulesChoice|class RulesFrom|def checkouts_on_machine|def checkout_listing|def cut_to_bound in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep STORE_TABLES|COPY_RUNTIME_TABLES|HUB_EMPTIED|def remove_machine in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep StepDocumentError|OPERATIONAL_ERRORS|CallRefused|not_served|WRITING_STEPS|keeps_result|needs_config|STEP_CALLS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep WRITING_STEPS|WRITING_CALLS|STEP_CALLS|DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|CALL_BOUND_SECONDS|MACHINE_REPORT_SECONDS|EXIT_ERROR\\s*[:=]|def report_due|def claim_report|def put_machine_runs|report_claim_id|report_claimed_at in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files **/{machine_runs,report_machine_command,work_start,work,list_registry,list_view,page_calls,served,served_types,list_rules,rules_document}.py in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files **/{schema_22,schema_23,test_schema_22_start,work_support,test_session_calls,test_door_load,test_door_steps_load,test_rm_machine_work,test_hub_empty,test_adopt,test_adoption_load,test_report_bound,test_work_waiting,test_claim_work,test_protocol,test_ci_gates_load,test_cf_ids_never_member_ids,test_im\u2026 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED|SUBJECT_ALIASES|class ListSubject|class ListOutcome|_LIST_VIEWS|class ServedResult|class OperationResult|def render_result|def members_view|def _member_row|def list_view|wake_command_of|first_checkout_on|NoActingMachineError|ActingOwner|def caller in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/store/schema/* in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/operations/test_list*.py,tests/cli/render/*.py,tests/cli/test_list*.py,tests/cli/test_report_machine*.py,tests/operations/test_list_members.py,tests/hub/test_view_calls.py,tests/hub/test_view_routes.py,tests/browser/**/*.py,tests/store/test_machine_runs*.py,tests/cli/test_status*.py,docs/*.md\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files {page/package.json,page/src/data/*,page/fixtures/*,page/src/**/*.ts,page/src/**/*.tsx,page/playwright.config.*,pyproject.toml,.github/workflows/ci.yml} in /Users/manta/source/repos/manta/amoeba"
  - "grep AUTOINCREMENT|CREATE TABLE checkouts|CREATE TABLE machine_runs|machine_runs_owner_required|CREATE TRIGGER in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep acting_machine_id|def _member_row|pre-migration|def read_machines in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep load|browser|pytest|Tests|addopts|testpaths|ignore|marker in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/{tasks,slices}/38*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep playwright|tests/browser|test_page_fixtures|dev:fixtures in /Users/manta/source/repos/manta/amoeba"
  - "grep claim_report|rules_claim_id|report_due|ReportMachineItem|report_claim_id|report_claimed_at|MACHINE_REPORT_SECONDS_MIN|machine_report_seconds|test_report_bound|steps_for|LastReply|gather_report_runs|MACHINE_REPORT\\b|CLAIM_CALL_BOUNDS|176 in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep ADDRESSES|useAddress|StateMarker|ListRow|Section|Age\\b|page/src/look|page/src/address|PAGE_CALLS|caller|ActingOwner|read-only|dev:fixtures|test_page_fixtures|full\\.json|empty\\.json|two_machine_hub|tests/browser in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep schema_22|test_schema_22_start|test_door_load|MAX_TICK_SECONDS|MAX_GAP_SECONDS|test_door_steps_load|list programs|with .all.|refus|--no-open|not_served|ActingOwner|PAGE_CALLS|ReportMachine in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep claim_report|rules_claim_id|report_due|ReportMachineItem|report_claim_id|report_claimed_at|MACHINE_REPORT_SECONDS_MIN|machine_report_seconds|test_report_bound|steps_for|LastReply|gather_report_runs|CLAIM_CALL_BOUNDS|176  in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep ADDRESSES|useAddress|StateMarker|ListRow|page/src/look|page/src/address|PAGE_CALLS|ActingOwner|caller|read-only|dev:fixtures|test_page_fixtures|full\\.json|two_machine_hub|tests/browser in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep schema_22|test_schema_22_start|test_door_load|MAX_TICK_SECONDS|MAX_GAP_SECONDS|test_door_steps_load|list programs|refus|--no-open|not_served|PAGE_CALLS|ReportMachine|Transaction|test_session_calls in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep HUB_SIDE_MODULES|CLIENT_PART_MODULES|STEP_IMPORTS|ALLOWED|answering|member_answering|pause_context|bounded_text|settings|operations\\.steps|upstream in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep PAUSE_PATH|def test_|Path\\(|glob|\\.py in /Users/manta/source/repos/manta/amoeba/tests/test_cf_ids_never_member_ids.py"
  - "grep ^from amoeba|^import amoeba|^    from amoeba in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/member_answering.py"
  - "grep COPY_RUNTIME_TABLES|COLUMN_REASONS|STORE_TABLES|EMPTIED_TABLES|RECORD_TABLES|machine_runs|presence|ownership|in_process_hub|two_machine_hub|def build_repo|class CountingRun in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep machine_runs|migration|highest|013|017|018|not carried|COPY|runtime in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep COPY_RUNTIME_TABLES|COLUMN_REASONS|STORE_TABLES|EMPTIED_TABLES|\"machine_runs\"|machine_runs in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep COLUMN_REASONS|len\\(STORE_TABLES\\)|== \\d+|assert .*TABLES in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep machine_runs|COPY_RUNTIME|STORE_TABLES|COLUMN_REASONS|RECORD_TABLES|EMPTIED|len\\(.*TABLES|== 2[0-9]\\b|== 1[0-9]\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep machine_runs in /Users/manta/source/repos/manta/amoeba"
  - "grep ServedResult\\b|OperationResult\\b|NAMED\\b|CONFIG_DEFAULT|MAX_TICK_SECONDS\\s*[:=]|MAX_GAP_SECONDS\\s*[:=]|def contained_popen|No members\\.|def cut_to_bound|control character|isprintable|\\\\x1b|escape in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/upstream/test_git_read.py,tests/upstream/*.py,tests/cli/test_list_cli.py,tests/operations/test_list_members.py,tests/operations/test_work_waiting.py,tests/operations/test_claim_work.py,tests/hub/in_process_hub.py,tests/process_containment.py,tests/store/test_machine_runs.py,tests/store/test_m\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep contained_popen|MAX_TICK_SECONDS|MAX_GAP_SECONDS|MAX_CALL_SECONDS|def contained in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep 176|146|CALL_BOUND|RULES_READ in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep \"--rules\"|\"--depends-on\"|\"--checkout\"|\"--no-open\"|\"--reason\"|\"--member\"|\"--text\"|\"--yes\"|\"--lite\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep complete slice|complete slice 26 in /Users/manta/source/repos/manta/amoeba/.git/logs"
  - "grep complete slice 3[0-9][0-9] in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "grep exited|stderr_head|output_head|returncode=1[0-9]|exit_code=|fatal: in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CompletedProcess\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"dependencies\"|ListSubject|\"standing\", \"machines\"|\\bsubjects\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep MAX_BODY|max_body|BODY_BYTES|content.length|CONTENT_LENGTH|max_request|MAX_REQUEST|MAX_PAYLOAD|request_bytes|REQUEST_MAX in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_CALL_BYTES|MAX_CALL_BYTES\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ADDRESSES|useAddress|posted .document|picks a reply|Machines section in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep def two_machine_hub|def test_no_step_request_model_has_a_date_or_time_field|FIRST\\s*[:=]|SECOND\\s*[:=] in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep re\\.compile|_PATTERN|MARKDOWN_SUFFIX\\s*[:=]|def rule_imports in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/rule_imports.py"
  - "grep [Cc]hangelog|plan tick|slice plan.*status|status.*slice plan in /Users/manta/source/repos/manta/amoeba/project-documents/ai-project-guide"
  - "list_files CHANGELOG* in /Users/manta/source/repos/manta/amoeba"
  - "grep behind in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep behind in /Users/manta/source/repos/manta/amoeba/src/amoeba"
sectionsInDocument: 15
sectionsCovered: 15
effort: xhigh
turns: 92
promptTokens: 8645764
cachedTokens: 8320538
cacheWriteTokens: 325148
completionTokens: 195413
durationSeconds: 812.1
costUsd: 1.114337
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "5.4 tests claim cases that no earlier task can create"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:153"
  - id: F002
    severity: concern
    category: requirement-gap
    summary: "The gather never bounds the document, so an over-limit report is refused every time"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:128"
  - id: F003
    severity: concern
    category: verification
    summary: "The page check in \"Rules for every task\" does not run four checks"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:64"
  - id: F004
    severity: concern
    category: walkthrough
    summary: "The walkthrough waits for reports without naming anything that triggers them"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:268"
  - id: F005
    severity: note
    category: step-model
    summary: "RULES_TO_READ leaves out the required `keeps_result` field"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:146"
  - id: F006
    severity: note
    category: code-structure
    summary: "\"No members.\" repeats a constant that already exists"
    location: "src/amoeba/cli/render/registry.py:42"
  - id: F007
    severity: note
    category: code-structure
    summary: "list_registry.py is already over 300 lines, and 7.1 and 8.1 add to it"
    location: "src/amoeba/operations/list_registry.py:196"
  - id: F008
    severity: note
    category: process
    summary: "Section 1's commit is a `fix:` on the slice branch, and the import it needs is not named"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:80"
  - id: F009
    severity: note
    category: error-message
    summary: "A timed-out call's detail quotes the timeout it was called with, not the budget left"
    location: "src/amoeba/upstream/context_forge/cli_call.py:54"
  - id: F010
    severity: note
    category: design-fidelity
    summary: "`list rules --all` exits 2 in the task, but the design's Test Case says `malformed`"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:201"
  - id: F011
    severity: note
    category: file-list
    summary: "`remove_machine`'s new delete belongs in `sql_machines.py`, which 2.4 does not name"
    location: "src/amoeba/store/machines.py:297"
  - id: F012
    severity: note
    category: wiring
    summary: "The rules part's claim id source is not stated"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:169"
  - id: F013
    severity: note
    category: testability
    summary: "6.5 says the cf hang is \"shortened in the test\", but `gather_rules` has no budget parameter"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:173"
  - id: F014
    severity: note
    category: commit-cadence
    summary: "One commit covers sections 3 to 5, which the design's own order splits"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:113"
  - id: F015
    severity: note
    category: test-level
    summary: "The `status` Success Criterion is tested only at the work-function level"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:166"
  - id: F016
    severity: note
    category: prerequisites
    summary: "The precondition requires 381, but the frontmatter and the design do not"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:41"
  - id: F017
    severity: note
    category: fixture
    summary: "A \"behind\" machine in the browser fixture needs a named mechanism"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:257"
  - id: F018
    severity: pass
    category: ci-gate
    summary: "The load tier is gated by an existing CI step"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:258"
  - id: F019
    severity: pass
    category: existing-code
    summary: "Section 1's claims hold on main"
    location: "src/amoeba/upstream/git_read.py:149"
  - id: F020
    severity: pass
    category: existing-code
    summary: "The WRITING_STEPS pin fits `machine_rules`"
    location: "tests/wire/test_protocol.py:133"
  - id: F021
    severity: pass
    category: existing-code
    summary: "The error boundaries in 6.4 match the code"
    location: "src/amoeba/wiring.py:108"
  - id: F022
    severity: pass
    category: existing-code
    summary: "The 1 MiB call cap clears a 512 KiB document"
    location: "src/amoeba/wire/protocol.py:122"
  - id: F023
    severity: pass
    category: existing-code
    summary: "The count and table pins are named"
    location: "tests/test_contract_docs.py:125"
  - id: F024
    severity: pass
    category: coverage
    summary: "Every design Test Case and Success Criterion has a task"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md"
---

# Review: tasks — slice 385

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] 5.4 tests claim cases that no earlier task can create

5.4 expects `superseded` for "an older claim id after a newer claim" and expects "the current claim id: stored, the claim cleared". Nothing before 6.1 sets `machines.rules_claim_id`. 2.4 gives `rules_claim_of` (a read) and `put_machine_rules` (a clear), and 383's `claim_report` sets only the runs' columns until 6.1 (line 162) changes it. As ordered, 5.4 passes only if the test writes the column with raw SQL, which the file does not say. Move the claim-dependent cases after 6.1, or name the seeding helper in 5.4.

### [CONCERN] The gather never bounds the document, so an over-limit report is refused every time

4.1 says `gather_rules(...) -> RulesDocument` but never says it calls `build_rules_document` (3.1, line 118). 5.3 validates the step through `RulesDocument` (line 150), which refuses anything over 512 KiB as `malformed_call`. 6.5 then keeps the last report. D5 (design line 178) says an oversize checkout is sent with its reason instead. Without the build call, a machine whose rules pass 512 KiB keeps its last report indefinitely. 3.2 tests the build function alone, and no task runs a gather over oversize checkouts through the step. Name the call in 4.1 and add a test that gathers over-limit checkouts and gets a stored document.

### [CONCERN] The page check in "Rules for every task" does not run four checks

`pnpm lint typecheck test build` runs the `lint` script with `typecheck test build` as extra arguments, because pnpm takes one script per invocation. The lint step then receives three bogus file names, and typecheck, test and build never run. 13.3 (line 273) lists the four commands correctly, but the page sections (10 to 12, commit markers at lines 239, 253, 263) rely on this line. Replace it with four invocations: `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build`.

### [CONCERN] The walkthrough waits for reports without naming anything that triggers them

13.2 runs design steps 1 to 7. Step 2 expects every checkout reported "within a little over three minutes" (design line 352), and step 3 expects `RULES.md` listed "after the next report". A machine reports only when a session or an `amoeba` command runs there (design line 449). The walkthrough's `amo view` is a server, and the Playwright reads do not trigger work. As written, steps 2 to 4 show "Not reported yet" with no step that makes a report happen. Name the command to run once per `machine_report_seconds` (383 sets the minimum at 180), or say up front that these waits are "not observed".

### [NOTE] RULES_TO_READ leaves out the required `keeps_result` field

`Step` (src/amoeba/operations/steps/model_base.py:21-37) has three required fields: `writes`, `keeps_result` and `needs_config`. 5.1 gives two. Set `keeps_result=False`. A read step with `keeps_result` true would enter `WRITING_STEPS`, which tests/wire/test_protocol.py:133-135 pins to `keeps_result`.

### [NOTE] "No members." repeats a constant that already exists

7.4 says to print `No members.` when there are no rows. That text is already the `NO_MEMBERS` constant. The new renderer should import it, not restate the literal.

### [NOTE] list_registry.py is already over 300 lines, and 7.1 and 8.1 add to it

The file is 306 lines. 7.1 turns the loop in `members_view` into a shared public function, and 8.1 changes `_member_row`, both in this file. The task does not say where the shared function goes. Put it in a new module so the file stops growing.

### [NOTE] Section 1's commit is a `fix:` on the slice branch, and the import it needs is not named

The marker says `fix:`. AGENTS.md's Fixes rules send a `fix:` commit to the target, not the slice branch. D4 is listed as slice scope (design line 52), so this is slice work. Use a non-fix prefix or state the choice. Separately, 1.1 says to cut to `OUTPUT_HEAD_CHARS`, but `src/amoeba/upstream/git_read.py` imports only `output_head` (line 23). "The unused import goes" does not say that a new import is needed.

### [NOTE] A timed-out call's detail quotes the timeout it was called with, not the budget left

`run_cf` writes "timed out after {timeout_seconds}s" from the value it was passed. The gather's wrapper lowers that value, so a call cut off after 12 seconds of the 60-second budget reports "timed out after 30.0s". 4.1 (line 131) and 4.4 (line 140) want that call named after the budget reason. Accept the wording and say so, or make the reason state the remaining budget.

### [NOTE] `list rules --all` exits 2 in the task, but the design's Test Case says `malformed`

7.7 says `--all` exits 2. That matches the CLI refusal (src/amoeba/cli/registration_arguments.py:266), and tests/cli/test_list_cli.py:249-252 asserts `EXIT_USAGE` for the other subjects. The design's Test Case (design line 421) says `malformed`. The small-conflict rule says to update the design and note it under the task. Neither is done.

### [NOTE] `remove_machine`'s new delete belongs in `sql_machines.py`, which 2.4 does not name

`remove_machine` runs named constants from `sql_machines.py` (lines 296-299; `DELETE_MACHINE_RUNS` is at `sql_machines.py:68`). 2.4 (line 97) says to delete the `machine_rules` row before the machine but does not name a constant in `sql_machines.py`, as the design's component table does (design line 87).

### [NOTE] The rules part's claim id source is not stated

6.4 has the rules thread run `MACHINE_RULES`, which needs a claim id (5.3), but does not say which one. 383's command takes the claim id as its argument (383 task, 8.1). The rules part should send that same id, and the task should say so.

### [NOTE] 6.5 says the cf hang is "shortened in the test", but `gather_rules` has no budget parameter

4.1 gives `gather_rules` the signature `(checkouts, passages_max_chars, run, monotonic)`, and `RULES_READ_SECONDS` is a module constant. The test has to patch that constant, and the gather has to read it at call time, not as a default argument, for the patch to take effect. Say so in 6.5 or 4.1.

### [NOTE] One commit covers sections 3 to 5, which the design's own order splits

That commit holds 27 items. The design's Development Approach (design line 434) makes the document and gather a working step of their own. Add a marker after section 4, where the document and gather tests pass without the steps.

### [NOTE] The `status` Success Criterion is tested only at the work-function level

The criterion (design line 297) is about the `amoeba status` command run more often than `machine_report_seconds`. 6.3 describes "`status` stores the runs" without saying whether a test calls the `status` operation. Name the test.

### [NOTE] The precondition requires 381, but the frontmatter and the design do not

The precondition requires slices 380 to 384 to be merged. The frontmatter (lines 6-10) and the design's prerequisites (design lines 65-71) list 380, 382, 383 and 384, not 381. Add 381 to the design, or drop it from the precondition with a note.

### [NOTE] A "behind" machine in the browser fixture needs a named mechanism

12.1 needs a machine that is behind in the two-machine fixture, and the task does not say how to get one. Main already marks a machine behind from its door version (`admin.is_behind(row.door_version)`, src/amoeba/cli/hub_commands.py:248). Say to store that machine's door version as an older one, as the session tests do with an old version.

### [PASS] The load tier is gated by an existing CI step

CI's `Tests` step is a bare `uv run pytest` (.github/workflows/ci.yml:39-40), and `addopts` ignores only `tests/live` (pyproject.toml:72). `tests/test_ci_gates_load.py` pins both. 12.2 names that gate, so no new CI wiring is needed.

### [PASS] Section 1's claims hold on main

`_result` fills `stderr_head` from `output_head`, which prefers stdout (cli_call.py:36). `GitReads.read` is the only reader (answering/source_reads.py:111). The existing git fakes already put errors on stderr (tests/answering/rules_reads_support.py:84, tests/answering/test_source_reads.py:115), so no existing test pins a stdout-first detail.

### [PASS] The WRITING_STEPS pin fits `machine_rules`

The test pins `WRITING_STEPS` to the steps whose `keeps_result` is true. `session_tick` and `session_end` are `writes=True, keeps_result=False` (src/amoeba/operations/steps/models_session.py:105-120), so `machine_rules` with the same flags fits. The step count pinned at line 132 (19) is named in 5.5.

### [PASS] The error boundaries in 6.4 match the code

`OPERATIONAL_ERRORS` does not include `StepDocumentError`, so the task's by-name catch is needed and correct. The CLI entry point has no generic `except`, so an unexpected exception exits 1 with a traceback, as 6.4 says (src/amoeba/cli/main.py:137-152). The bound 43 + 60 + 43 = 146 is below 383's 176 (test_report_bound) and its minimum of 180 (383 task, 3.1).

### [PASS] The 1 MiB call cap clears a 512 KiB document

`MAX_CALL_BYTES` is 1 MiB. The hub refuses a larger body before reading it (src/amoeba/hub/app.py:82) and checks again in `handle_call` (src/amoeba/hub/calls.py:175). A `RULES_DOCUMENT_MAX_BYTES` document therefore reaches the step's own validation, which is where 5.4 tests the refusal.

### [PASS] The count and table pins are named

The table count is pinned at `tests/test_contract_docs.py:125` (23) and in `tests/store/test_store_tables.py:55` and `:60-64` (the count and the `EMPTIED_TABLES` set). `tests/store/test_schema_holds_no_mirrored_state.py:23` pins `COLUMN_REASONS`. 2.8 names each of these files, and the mechanical-update rule covers the counts.

### [PASS] Every design Test Case and Success Criterion has a task

I checked all 30 Test Cases (design lines 396 to 425) and all six Success Criteria against the tasks. Each maps to a named test. The one reversal, `list programs` with `all` (384's test), is noted under 9.2 as the rule requires.

### Run Digest

- Response length: 31146 chars
- Response is newline-free: no
- Tool calls made: 91
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 92
- Tokens — prompt / cached / cache write / completion / reasoning: 8645764 / 8320538 / 325148 / 195413 / not computed
- Duration: 812.1 s
- Cost: $1.11 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24

## Resolution

- Finding 1: changed. 2.4 now has `claim_report` set `rules_claim_id`, moved from 6.1, with its test in 2.5. 5.4 makes its claims with it.
- Finding 2: changed. 4.1 now builds its result with `build_rules_document`, and 5.4 sends a gather over the limit through the step and expects `stored`.
- Finding 3: changed. The rule now names the four `pnpm` commands, each run on its own.
- Finding 4: rejected. `amoeba view` on a machine with no hub runs the after-step every `notify_poll_seconds` while it serves (383, D8 and task 15.1), and that claims and starts the report. The walkthrough has no hub and keeps `amoeba view` running from step 2 through step 5.
- Finding 5: changed. 5.1 gives `keeps_result=False`.
- Finding 6: no change. The text is right; importing the constant is covered by the repo's rule against duplicates.
- Finding 7: no change. About 300 lines is a guide, 7.1 moves a loop within the file, and 8.1 adds one branch.
- Finding 8: no change. The marker describes the change: a wrong quote is corrected as part of this slice's own work. Importing the constant 1.1 names needs no instruction.
- Finding 9: no change. The code facts already say that the text gives the call's own timeout, and the reason begins with the 60 seconds that ran out.
- Finding 10: changed. The design's Test Case now gives both results: `malformed` for the operation and exit 2 for the flag.
- Finding 11: no change. The code facts say that `remove_machine` takes its SQL from `sql_machines.py`, and the design's component table names the file.
- Finding 12: no change. The command has one claim id, its argument (code facts), and 2.4 stores that same id for the rules.
- Finding 13: no change. How the test shortens the limit is the implementer's choice; the constant is named.
- Finding 14: no change. One commit for sections 3 to 5 is allowed, and the tree works at its marker.
- Finding 15: no change. 6.3 tests the due time, which is what the criterion turns on; `status` storing the runs is 383's tested behavior.
- Finding 16: no change. 381 is needed only through 383 and 384, which depend on it. The precondition checks that the whole chain is merged.
- Finding 17: no change. How the fixture makes a machine behind is the implementer's choice, and the finding itself names an existing way.
- Findings 18 to 24: no change needed (pass).
