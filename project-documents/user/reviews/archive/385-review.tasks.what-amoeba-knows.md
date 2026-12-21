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
reviewedSha: 8ea22a408e3af18d75c07811e5060b7ffa5ff8c1
reviewedBlob: 4421c314e0f6dd52d3222118a8e0cc56792f9bcd
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 110
injected:
  - key: input
    path: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md"
    chars: 33433
    sha256: 1c8f876ff9dee05a6e75ad65a0d56d97c5ff88e28fb77a535e4971c2c6c8ce8d
    whole: true
  - key: against
    path: "project-documents/user/slices/385-slice.what-amoeba-knows.md"
    chars: 31158
    sha256: 7077d0f77b17849e580117b91c74614d6cbd658810dd4ead3a01b17d61ac8a09
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/upstream/context_forge/cli_call.py"
  - "src/amoeba/answering/import_follow.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/list_registry.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/operations/member_answering.py"
  - "src/amoeba/answering/settings.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/operations/pause_context.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "project-documents/user/tasks/383-tasks.needs-you.md"
  - "project-documents/user/slices/383-slice.needs-you.md"
  - "src/amoeba/operations/runs_document.py"
  - ".github/workflows/ci.yml"
searches:
  - "grep def _result|stderr_head|output_head|OUTPUT_HEAD_CHARS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def read_target|def read_committed_sources|class SourceFile|class SourcesProblem|class CommittedSources|class ReadFailure in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep READ_TIMEOUT_SECONDS|def _read_committed in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def run_cf|TimeoutExpired|OSError in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep def cut_to_bound|def rules_choice|class RulesChoice|class RulesFrom|NAMED in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep missing|not found|line|MARKDOWN_SUFFIX|def follow_imports|def _import in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering"
  - "grep def |detail|SourcesProblem\\(|f\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/rule_imports.py"
  - "grep STORE_TABLES|COPY_RUNTIME_TABLES|HUB_EMPTIED|HUB_KEPT|class TableKind|machine_runs|machines in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep def remove_machine|DELETE|def |import in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/machines.py"
  - "grep checkouts_on_machine|def checkout_listing|AUTOINCREMENT|def members_of in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DELETE FROM machine|machine_id|DELETE in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_machines.py"
  - "grep WRITING_STEPS|keeps_result|STEP_CALLS|needs_config|class StepDocumentError|StepDocumentError|OPERATIONAL_ERRORS|class CallRefused in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep HUB_SIDE_MODULES|CLIENT_PART_MODULES|PAUSE_PATH|bounded_text|answering.settings in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/store/schema/* in /Users/manta/source/repos/manta/amoeba"
  - "grep WRITING_STEPS\\b.*[:=]|WRITING_CALLS\\b.*[:=]|STEP_CALLS\\b.*[:=]|keeps_result|class StepSpec|writes:|needs_config: bool|STEP_MODELS\\b.*[:=]|STEP_FUNCTIONS\\b.*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep WRITING_STEPS|keeps_result|\\.writes\\b|writes=|STEP_MODELS|test_no_step_request_model_has_a_date_or_time_field|def test_.*writ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep import|HUB_SIDE|CLIENT_PART in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/member_answering.py"
  - "grep def test_|ANSWERING_ALLOWED|UPSTREAM_ALLOWED|steps in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep WRITING_STEPS|\\.writes\\b|STEP_CALLS|STEP_MODELS|keeps_result in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def test_no_step_request_model|date|datetime|time in /Users/manta/source/repos/manta/amoeba/tests/operations/test_step_machinery.py"
  - "grep MAX_CALL_BYTES|MAX_BODY|too_large|TOO_LARGE|Content-Length|content_length in /Users/manta/source/repos/manta/amoeba/src"
  - "grep OPERATIONAL_ERRORS\\s*[:=]|OPERATIONAL_ERRORS: Final|^from amoeba.operations.errors|StepDocumentError in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "list_files tests/{upstream/test_git_read.py,store/seed_all.py,laptop_home.py,hub/test_adopt.py,hub/test_adoption_load.py,hub/test_hub_empty.py,hub/test_rm_machine_work.py,store/test_store_tables.py,test_contract_docs.py,store/test_schema.py,store/test_schema_holds_no_mirrored_state.py,operations/test_list_view\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files {docs/store-contract.md,docs/cli-contract.md,docs/mcp-server.md,docs/hub-setup.md,page/fixtures/full.json,page/fixtures/empty.json,page/src/data/*.ts,page/src/address/*,page/src/look/*,.github/workflows/ci.yml,src/amoeba/operations/page_calls.py,src/amoeba/operations/list_view.py,src/amoeba/operatio\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files page/**/*.{ts,tsx,json} in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/{test_page_fixtures,test_view_calls,test_view_routes,test_report_bound,test_report_machine}*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/{browser,cli/render,cli}/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |^[A-Z_]+ *(:|=) in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/machine_runs.py"
  - "list_files page/* in /Users/manta/source/repos/manta/amoeba"
  - "grep def parse_runs|def parse_|parse_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files project-documents/user/{tasks,slices}/38[0-5]-*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep report_due|claim_report|steps_for|LastReply|CALL_BOUND_SECONDS|MACHINE_REPORT_SECONDS_MIN|machine_report_seconds|test_report_bound|test_ci_gates_load|two_machine_hub|MAX_TICK_SECONDS|test_page_fixtures|test_view_calls|tests/browser|schema_22|test_schema_22_start|pre-migration|--no-open|report_claim_\u2026 in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep CALL_BOUND_SECONDS|MACHINE_REPORT_SECONDS_MIN|LastReply|steps_for|report_due|claim_report|two_machine_hub|test_report_bound|ReportMachineItem|report_claimed_at in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep CALL_BOUND|176|report_bound|output file|stderr|out file|logs/report-machine|REPORT_MACHINE_LOG in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep CALL_BOUND|176|report_bound|output file|stderr|report-machine|43 s|43 seconds|MACHINE_REPORT_SECONDS_MIN in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/383-slice.needs-you.md"
  - "grep test_page_fixtures|test_view_calls|test_view_routes|--no-open|page_calls|PAGE_CALLS|tests/browser|page/fixtures|src/data|ProgramsView|MachinesView|test_ci_gates|ci.yml|MAX_TICK_SECONDS in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep schema_22|test_schema_22_start|list programs|PAGE_CALLS|all.*refus|refus.*all|withdraw|schema_23|pre-migration|machine_report_seconds in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/384-tasks.activity.md"
  - "grep class ListSubject|SUBJECT_ALIASES|ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED|class ListOutcome|def list_view|case ListSubject|ListSubject\\. in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def members_view|def _member_row|def wake_command_of|def first_checkout_on|for .* in |NoActingMachineError|caller|ActingOwner|class ActingOwner|def caller in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep class ActingOwner|class Transaction|def caller|NoActingMachineError|class NoActingMachine|def acting\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep RULES|rules|\\bLIST\\b|ListOutcome|list_view|_LIST_VIEWS|ServedResult|DefaultListView in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/dispatch.py"
  - "grep ListOutcome|_LIST_VIEWS|class ServedResult|ServedResult\\b.*=|OperationResult\\b.*=|class OperationResult in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep caller|ActingOwner|act_as_owner|PAGE_CALLS|Door\\.PAGE|wake_command_of|first_checkout_on|in_context_forge in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep ListSubject|SUBJECT_ALIASES|ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED|\"members\", \"standing\"|\\\"machines\\\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep COLUMN_REASONS|HUB_EMPTIED|COPY_RUNTIME_TABLES|STORE_TABLES|machine_runs|presence|ownership in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep pre-migration|def wake_command_of|def first_checkout_on|def render_result|def _escape|control|\\\\x1b|isprintable in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep COLUMN_REASONS|def test_|presence|ownership in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep COLUMN_REASONS in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_|machine_runs|EMPTIED|HUB_EMPTIED|range|for table in in /Users/manta/source/repos/manta/amoeba/tests/store/test_store_tables.py"
  - "grep --checkout|\"--rules\"|--rules|--depends-on|withdraw|--member|--text in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep \"--checkout\"|\"--rules\"|\"--depends-on\"|\"--reason\"|\"--member\"|\"--text\"|\"--program\"|unknown_program|UNKNOWN_PROGRAM in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Go back a version|## |## Go back|restore in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep ^#+ |migration|\\*\\*presence\\*\\*|\\*\\*ownership\\*\\*|highest in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep default_rules_paths in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep ^#+ |list|members|adopt in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep def test_|CONTRACT|\\.md|subject|ListSubject|tool in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep list|subject in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tools.py"
  - "grep 43|CALL_BOUND|timeout|TIMEOUT_SECONDS in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/times.py"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|MAX_CALL_SECONDS|def test_fifty_ticking|def test_door_load|def test_ in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep ^[^\\n]* in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep 176|CALL_BOUND|report_bound|43 seconds|43 s\\b|bound in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/383-slice.needs-you.md"
  - "grep [^ ]{0,60}(176|report_bound|CALL_BOUND|MACHINE_REPORT_SECONDS_MIN|machine_report_seconds)[^ ]{0,60} in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep [^ ]{0,60}(176|report_bound|CALL_BOUND|machine_report_seconds)[^ ]{0,60} in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/383-slice.needs-you.md"
  - "grep ^def (contained_popen|two_machine_hub|build_repo|make_repo|commit_at|commit|repo|init_repo|dated_commit)\\b|^class CountingRun|^def .*dated|^def .*commit in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def select_rules|if not .*entries|for entry in|return \\(\\)|optional in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/rule_entries.py"
  - "grep append_day_line|calls_log|CALLS_LOG|logs/calls|\"calls\"|def .*calls in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def contained_popen|^def |^class  in /Users/manta/source/repos/manta/amoeba/tests/process_containment.py"
  - "grep stderr_head|exited 1|exited 128|exited \\{|\\.exited|detail.*stdout|stdout.*detail in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep exited|returncode=1[0-9]{2}|returncode=1,|stdout=.*fatal|stdout=.*error|fatal: in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep stderr_head|output_head|stdout|def _git_exiting|CompletedProcess\\(.*, (128|1), \" in /Users/manta/source/repos/manta/amoeba/tests/upstream/test_git_read.py"
  - "grep def _git_exiting|CompletedProcess\\(|SECRET|assert .*in .*detail|assert .*in .*output in /Users/manta/source/repos/manta/amoeba/tests/operations/test_here.py"
  - "grep CompletedProcess\\([^)]*, (128|1|2), [\"'f]|CompletedProcess\\([^)]*, [0-9]+, \"[^\"]+\", \"[^\"]*\"\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"dependencies\"|dependencies, |programs, members|\"programs\", \"members\"|\\{\"programs\"|subject.*enum|enum.*subject in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep dependencies|subject in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/commands.py"
  - "grep TRIGGER\\s+\\w*owner_required in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep complete slice in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "grep [^ ]{0,80}(due|not due)[^ ]{0,80} in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep Test|test_|tests/ in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/383-tasks.needs-you.md"
  - "grep Dispatch|dispatch|Test|tests/|ci.yml|Tests in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep StateMarker|ListRow|useAddress|ADDRESSES|gather_report_runs|MACHINE_REPORT\\b|REPORT_MACHINE_COMMAND in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep def commit_file|date|def make_repo in /Users/manta/source/repos/manta/amoeba/tests/git_repo.py"
  - "grep DELETE FROM checkouts|delete_checkouts|checkouts.*removed|def remove_member|def rm_member|removed_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep HELLO_CALL|def steps_for|def _hello|hello\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep [^ ]{0,80}176[^ ]{0,80}|[^ ]{0,60}\\b90\\b[^ ]{0,60} in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/383-slice.needs-you.md"
  - "grep def steps_for|hello|HELLO|def _door|Door in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_door.py"
  - "grep passages_max_chars\\s*:|writer|Writer|who writes|not carried|are not carried|machine_runs in /Users/manta/source/repos/manta/amoeba"
  - "grep len\\(ListSubject\\)|len\\(SUBJECT_ALIASES\\)|len\\(ALL_NOT_ACCEPTED\\)|== \\{\"programs\", \"members\", \"dependencies\", \"standing\", \"machines\"\\} in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^from|^import|work_support|put_machine_runs|def test_ in /Users/manta/source/repos/manta/amoeba/tests/operations/test_work_waiting.py"
  - "grep ^from|^import|work_support|put_machine_runs|def test_ in /Users/manta/source/repos/manta/amoeba/tests/operations/test_claim_work.py"
  - "grep machine_runs|call_results|checkouts, its|its runs|hub rm|hub empty in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep addopts|testpaths|ignore|norecursedirs|\\[tool\\.pytest in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
sectionsInDocument: 15
sectionsCovered: 13
sectionsNotCovered:
  - "Context Summary"
  - "Rules for every task"
effort: xhigh
turns: 111
promptTokens: 11224168
cachedTokens: 10787668
cacheWriteTokens: 436416
completionTokens: 226278
durationSeconds: 895.9
costUsd: 1.396001
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: plan-completeness
    summary: "7.6 names four registration points; the code requires nine"
    location: "src/amoeba/operations/served.py:257"
  - id: F002
    severity: concern
    category: error-handling
    summary: "6.4 leaves the unexpected-exception path unspecified against the exception rule"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:170"
  - id: F003
    severity: note
    category: task-completeness
    summary: "RULES_TO_READ omits the required `keeps_result` field"
    location: "src/amoeba/operations/steps/model_base.py:33"
  - id: F004
    severity: note
    category: design-consistency
    summary: "The design and the task disagree on `commit` when a checkout has a problem"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:209"
  - id: F005
    severity: note
    category: design-consistency
    summary: "Failures are \"on stderr\" in the task and \"in the output file\" in the design"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:170"
  - id: F006
    severity: note
    category: commit-cadence
    summary: "Sections 3 to 5 share one commit"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:113"
  - id: F007
    severity: note
    category: file-size
    summary: "`list_registry.py` is already 306 lines, and 7.1 and 8.1 both edit it"
    location: "src/amoeba/operations/list_registry.py:196"
  - id: F008
    severity: note
    category: citation
    summary: "The sign-in refusal is cited to UI Specifications; it is in Technical Requirements"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:65"
  - id: F009
    severity: note
    category: walkthrough
    summary: "The walkthrough says \"run as written\" but changes step 2"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:264"
  - id: F010
    severity: note
    category: spec-precision
    summary: "Which JSON is limited to 512 KiB is not stated"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:117"
  - id: F011
    severity: note
    category: limits
    summary: "No outcome is given when the reasons alone exceed the limit"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:118"
  - id: F012
    severity: note
    category: error-handling
    summary: "A non-UTF-8 directory listing raises out of the gather"
    location: "src/amoeba/answering/source_reads.py:137"
  - id: F013
    severity: note
    category: error-handling
    summary: "`_refuse_option` raises ValueError, which the gather does not catch"
    location: "src/amoeba/upstream/git_read.py:67"
  - id: F014
    severity: note
    category: wording
    summary: "A reason can say \"timed out after 43.0s\" for a call that got no time"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:131"
  - id: F015
    severity: note
    category: docs
    summary: "2.9 misses the `hub rm` prose that lists the machine's deleted tables"
    location: "docs/store-contract.md:750"
  - id: F016
    severity: note
    category: spec-precision
    summary: "Some names are left for the implementer to find"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:91"
  - id: F017
    severity: note
    category: format
    summary: "The 12.2 Success line has no checkbox"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:256"
  - id: F018
    severity: note
    category: precondition
    summary: "The precondition's exact count of five is brittle"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:41"
  - id: F019
    severity: note
    category: verification
    summary: "13.3 asks for a Test Case mapping that the design does not provide"
    location: "project-documents/user/tasks/385-tasks.what-amoeba-knows.md:269"
  - id: F020
    severity: pass
    category: existing-tests
    summary: "The stderr-only change in D4 breaks no existing test"
    location: "tests/answering/rules_reads_support.py:84"
  - id: F021
    severity: pass
    category: existing-tests
    summary: "383's due-time assertions run through the rig that 6.2 changes"
    location: "tests/operations/test_work_waiting.py:16"
  - id: F022
    severity: pass
    category: ci
    summary: "The load gate and both bounds already exist"
    location: ".github/workflows/ci.yml:39"
  - id: F023
    severity: pass
    category: timing
    summary: "The 146-second budget is the sum the task gives"
    location: "src/amoeba/wire/times.py:23"
  - id: F024
    severity: pass
    category: no-text
    summary: "The missing-import reason quotes only the import word"
    location: "src/amoeba/answering/import_follow.py:105"
---

# Review: tasks — slice 385

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] 7.6 names four registration points; the code requires nine

Task 7.6 (line 195) says "Registration at every place the code facts list", then names only `ListSubject.RULES`, the alias, `ALL_NOT_ACCEPTED`, `PROGRAM_NOT_ACCEPTED` and the MCP description. The code facts (line 56) list nine places a list subject is registered. Five are not named in the task: `ListOutcome` (src/amoeba/operations/list_view.py:126), the `match` in `list_view()` (list_view.py:182-191), `_LIST_VIEWS` (served.py:257-262), `ServedResult` (src/amoeba/operations/served_types.py:48), and `OperationResult` (src/amoeba/wiring_results.py:52). `render_result` (src/amoeba/cli/render/dispatch.py:63) is a sixth. `served.py:272` indexes `_LIST_VIEWS[subject]` with no default, so a missing `RULES` entry raises `KeyError` on every joined `list rules`. 7.7 would catch that, but the junior should not have to find it that way. Name each place in 7.6.

### [CONCERN] 6.4 leaves the unexpected-exception path unspecified against the exception rule

Line 170 says "an unexpected exception is that part's traceback", then "otherwise 383's code for an operational error". The repo rule requires each `try`/`except` to re-raise after `logger.exception` at ERROR, to handle one named exception with a comment, or to be a process-boundary handler. The task does not say the thread wrapper is a process boundary, and it does not say `logger.exception` is used. The exit-code wording also means a bug in the rules part exits with the same code as an unreachable hub, so the PM cannot tell them apart. State the logging call and give the unexpected case its own exit code.

### [NOTE] RULES_TO_READ omits the required `keeps_result` field

Task 5.1 (line 145) gives `RULES_TO_READ (writes=False, needs_config=True)`. `Step` requires `writes`, `keeps_result` and `needs_config` (model_base.py:30-37), so the module fails at import until `keeps_result=False` is added. `tests/wire/test_protocol.py:130-135` also ties `keeps_result` to `WRITING_STEPS`. 5.3 gives all three flags for MACHINE_RULES; 5.1 should too.

### [NOTE] The design and the task disagree on `commit` when a checkout has a problem

The design (line 209) says `commit` is set "whenever there is a `problem`". Task line 116 says a problem means no `commit` and no files. The task is right: `SourcesProblem` has only `kind` and `detail` (src/amoeba/answering/passages.py:102-106). The design text still says the opposite, and the small-conflict rule requires the design to be updated and the change noted under the task.

### [NOTE] Failures are "on stderr" in the task and "in the output file" in the design

Lines 170 and 173-174 say the failure is on stderr. The design (lines 413-415) says it is in the output file. 383's child writes to one fixed pair of files under `<logs>/report-machine/` (383 slice line 245), so in production stderr lands there. Say so in 6.4, so the tests assert what the design describes.

### [NOTE] Sections 3 to 5 share one commit

Sections 3 and 4 each have a "Success: checks pass" line and work on their own. The markers skip them, so one commit holds about 36 lines and three new modules. A marker after section 4 would give a reviewable point. Optional.

### [NOTE] `list_registry.py` is already 306 lines, and 7.1 and 8.1 both edit it

The general rule is about 300 lines per file. 7.1 moves the members loop out of `members_view` and 8.1 adds a branch to `_member_row`. The task does not say where the shared loop goes. Put it in its own module so this file does not grow.

### [NOTE] The sign-in refusal is cited to UI Specifications; it is in Technical Requirements

Line 65 allows a test change for "UI Specifications (names a sign-in is refused; `list programs` with `all`)". The sign-in refusal is in Technical Requirements (design line 311). UI Specifications (design line 267) covers only `list programs` with `all`. Fix the citation, so the 380 walk change is covered by the named exception.

### [NOTE] The walkthrough says "run as written" but changes step 2

13.2 runs the design "as written", but replaces step 2's `amo view` (design line 349) with `amoeba view --no-open` and keeps it running through step 5. The change is sensible, but the design should be updated to match and the change noted under 13.2.

### [NOTE] Which JSON is limited to 512 KiB is not stated

"`RulesDocument` refuses to validate when its JSON is longer" does not say which JSON: the re-serialised model (`model_dump_json`) or the request body. The door's cap is 1 MiB (src/amoeba/wire/protocol.py:122), so the two differ only by the envelope. Name the measure, so the tests in 3.2 and 5.4 use the same one.

### [NOTE] No outcome is given when the reasons alone exceed the limit

3.1 keeps room "for every checkout with the too-large reason", but does not say what happens if the reasons alone do not fit. Then the document fails validation at every report, the rules are never stored, and the claim repeats each interval. This needs thousands of checkouts on one machine, so it is unlikely. The design rule still says every limit states its outcome. Say what happens.

### [NOTE] A non-UTF-8 directory listing raises out of the gather

`read_file` catches `UnicodeDecodeError` for a blob (source_reads.py:315-320). `Listings.of` runs `git show <commit>:<dir>` through the same text decoder (line 137, then `run_cf` with `text=True`) and does not catch it. One directory with a non-UTF-8 name would end the whole rules part, so the other checkouts get no reason. Unlikely in normal use. Say what 4.1 does for that checkout.

### [NOTE] `_refuse_option` raises ValueError, which the gather does not catch

`resolve_commit_args(target)` calls `_refuse_option(target)`, which raises `ValueError` for a target beginning with `-`. The target comes from `cf config get git.integration_branch`, and AGENTS.md says cf rejects invalid values, so this should not occur. If it did, the error would end the rules part rather than give that checkout a reason.

### [NOTE] A reason can say "timed out after 43.0s" for a call that got no time

`run_cf` reports the timeout it was called with (src/amoeba/upstream/context_forge/cli_call.py:54), not the lowered one. A call the wrapper refused at once therefore reads "timed out after 43.0s" under "the 60 seconds for all checkouts ran out". The design accepts this, but the 4.4 test should assert the text the PM will read.

### [NOTE] 2.9 misses the `hub rm` prose that lists the machine's deleted tables

2.9 updates the writers' table (store-contract.md:716-737) and the new table's own section. The prose at lines 750-752 says `amoeba hub rm` deletes a machine's rows and names `machine_runs`. With this slice it also deletes `machine_rules`. Name these lines in 2.9.

### [NOTE] Some names are left for the implementer to find

(a) 2.2 gives `EXPECTED_SCHEMA_VERSION` 24 but not its file, `src/amoeba/store/migrations.py:25`. (b) 6.1 says "`seconds` old"; that parameter is 383's `report_due(..., seconds)`, which the caller fills with `config.machine_report_seconds` (383 tasks line 113). (c) 5.1 registers into `STEP_CALLS`, which lives in `src/amoeba/wire/protocol.py:63`.

### [NOTE] The 12.2 Success line has no checkbox

"- Success: `uv run pytest tests/browser` and `uv run pytest tests/load` pass" has no `[ ]`. Every other item and subitem does, and the document conventions require one. The checker cannot tick it. Add it.

### [NOTE] The precondition's exact count of five is brittle

The check expects "five lines" from `git log main | grep "complete slice 38(0|1|2|3|4)"`. The reflog shows the convention "docs: complete slice NNN ..." (for example `.git/logs/HEAD`), but a slice can have more than one such commit, as the rebase entries show. Check each slice from 380 to 384 instead of a count.

### [NOTE] 13.3 asks for a Test Case mapping that the design does not provide

13.3 asks to confirm "each Success Criterion and Test Case of the design has the test its section names". The design's Test Cases (design lines 394-425) name no tests, so there is nothing to check the names against. I mapped every Test Case to a task myself (see Coverage). Put the mapping in 13.3, or have the checker produce one.

### [PASS] The stderr-only change in D4 breaks no existing test

The existing fakes that exit 128 put their text on stderr (rules_reads_support.py:84; `tests/operations/test_pause_context_gather.py:221`; `tests/operations/test_program_sources.py:291`), or print nothing (`tests/answering/test_source_reads.py:269`). 1.2 is the only test that changes.

### [PASS] 383's due-time assertions run through the rig that 6.2 changes

`test_work_waiting.py` (line 16) and `test_claim_work.py` (line 27) build their stores through `operations/work_support.py`. 6.2 makes that rig store fresh rules as well, so 383's "not due" cases hold with no changed assertion. Only the new cases in 6.3 are needed.

### [PASS] The load gate and both bounds already exist

The `Tests` step runs bare `uv run pytest` (ci.yml:40). `pyproject.toml` ignores only `tests/live` (line 72), so `tests/load` is collected. `MAX_TICK_SECONDS` (2.0) and `MAX_GAP_SECONDS` (3.0) are in `tests/load/door_load_support.py:242-243`. 12.2 needs no separate CI task.

### [PASS] The 146-second budget is the sum the task gives

`CALL_BOUND_SECONDS` = 30 + 3 + 10 = 43, and 43 + 60 + 43 = 146, under 383's 176 and under `MACHINE_REPORT_SECONDS_MIN` (180). A joined machine's `steps_for` returns a bare `DoorSteps` with no hello (src/amoeba/wiring_door.py:96-97), so the part makes two door calls and nothing else.

### [PASS] The missing-import reason quotes only the import word

The message is `import @… in <importer> matches no file`, so 6.6's "the line around a missing import" case matches the current code. The stderr-only fix (1.1) covers the git-failure case.

### Run Digest

- Response length: 32534 chars
- Response is newline-free: no
- Tool calls made: 110
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 111
- Tokens — prompt / cached / cache write / completion / reasoning: 11224168 / 10787668 / 436416 / 226278 / not computed
- Duration: 895.9 s
- Cost: $1.40 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24
