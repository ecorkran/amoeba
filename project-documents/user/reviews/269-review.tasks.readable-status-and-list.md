---
docType: review
layer: project
reviewType: tasks
slice: readable-status-and-list
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/269-tasks.readable-status-and-list.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261130
dateUpdated: 20261130
reviewedSha: 6c39a96dfc39727dae8b64afd58dcad03c569724
reviewedBlob: 593739d4b1e95a8a270f3bc3314983e25aa3a622
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/269-tasks.readable-status-and-list.md"
    chars: 35126
    sha256: e34f5fc79ec506e0ebdbfb7393d124b12ec7a8266b61d94917ed0a737526663a
    whole: true
  - key: against
    path: "project-documents/user/slices/269-slice.readable-status-and-list.md"
    chars: 28372
    sha256: faceeff1ac354afc6a44306b7dcf06774988ca1031af301c11e8f10630a45903
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/served_runners.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/wiring_gather.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/wiring_results.py"
  - "src/amoeba/cli/render/dispatch.py"
  - "src/amoeba/operations/served_types.py"
  - "src/amoeba/cli/render/waiting.py"
  - "src/amoeba/cli/render/commands.py"
  - "src/amoeba/cli/render/machines.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/hub/calls.py"
  - "tests/hub/test_access.py"
  - "tests/hub/test_call.py"
  - "tests/test_after_step.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/operations/deps.py"
  - "src/amoeba/operations/here.py"
  - "src/amoeba/upstream/context_forge/project_of.py"
  - "tests/operations/status_placed.py"
  - "tests/operations/test_status_open_runs.py"
  - "project-documents/user/architecture/260-arch.the-hub.md"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/cli/render/style.py"
  - "tests/cli/render/test_style.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "tests/cli/test_inbox_cli.py"
  - "tests/test_message_timing.py"
  - "tests/hub/test_door_faults.py"
  - "tests/test_wiring.py"
  - "tests/test_contract_docs.py"
  - "tests/cli/test_wake_run_cli.py"
  - "src/amoeba/operations/status_models.py"
  - "src/amoeba/cli/render/messages.py"
  - "pyproject.toml"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/operations/steps/open_runs.py"
  - "src/amoeba/cli/render/text.py"
  - "docs/cli-contract.md"
  - "src/amoeba/hub/app.py"
  - "tests/cli/test_terminal_errors.py"
  - "tests/hub/test_door_operations.py"
  - "tests/hub/test_members_door.py"
  - "src/amoeba/mcp/tools.py"
  - "tests/hub/test_door_client.py"
searches:
  - "list_files src/amoeba/**/*.py in ."
  - "grep ListResult|pruned_list|list_view|needs_here|DefaultListView in ."
  - "grep DOOR_VERSION in ."
  - "grep ListResult|pruned_list|list_view|needs_here|DefaultListView in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def resolve_scope|def here_entry|class ScopeRejected|LISTED|class StatusOutcome|def status\\(|class HereEntry|class ProgramStatus|programs:|class StatusResult in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def members_view|def programs_view|def dependencies_view|def standing_view|class MemberRow|class MembersView|class ProgramRow|class ProgramsView|path|rules_paths in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep class SessionEntry|class MachineEntry|class MachineRunLine|calling|client_version|door_version|behind|machine: |    machine|runs_problem|runs_reported_at|class StatusOutcome|class HereKind|class UnplacedRunEntry|class RunEntry|class ProgramStatus|    program: in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep UPGRADE_COMMAND|AHEAD_OF_THE_HUB|UNKNOWN_ADVICE|WRITING_CALLS|def is_ahead_of_hub|def is_behind_the_hub in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files tests/**/{status_placed.py,test_list_view.py,test_served.py,test_list_standing.py,test_status_calls.py,test_status_names.py,test_wake_status.py,test_status_sessions.py,test_wiring.py,test_door_client.py,test_after_step.py,test_status_open_runs.py,test_machines.py,test_sessions_versions.py,test_wake_\u2026 in ."
  - "grep Upgrade this client|uv tool install|Behind the hub|behind_the_hub|Default rules|Runs on other machines|Live sessions|JSON_INDENT =|class FakeCf|def run_amoeba in /Users/manta/source/repos/manta/amoeba"
  - "grep \\(LIST, \\{\\}, False\\)|parametrize|OperationName.LIST|DOOR_VERSION|== 4|== \\(4|\\b4\\)|tone|TABLE|test_the_command_is_listed_in_help_as_internal|_option_flags|usage:|\"list\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep usage: in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep add_parser|ArgumentParser\\(|formatter_class|add_subparsers in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def gather_caller|def project_of|def here_from|def _conversion|def to_here|cf_run\\(|run\\(\\[|\\[\"get\"|\"get\"|ContextForgeError|class CfCallFailed|def cf_get|def _here in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep pruned_list|needs_here|ListResult|list_view|LIST\\b|\"list\"|OperationName.LIST|open_runs|door_version in /Users/manta/source/repos/manta/amoeba/tests/operations/test_list_view.py"
  - "grep ListResult|pruned_list|gather_list|open_runs_of|RUNS_GATHER_SECONDS|test_status_open_runs|\\\"list\\\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def run_after_step|OPEN_RUNS|open_runs|def _prune|prune\\(|sweep|def after_step|prunes in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_steps.py"
  - "grep ^COLUMNS|^ELLIPSIS|^def cut|^def was_cut|class Tone|^    [A-Z_]+ = |def _text_of|def build_parser|def _command|def _json_parent|def _option_flags|\"remove\"|alias|no table|ISO|list_command|Upgrade this client|amoeba list|`list` in /Users/manta/source/repos/manta/amoeba/src"
  - "grep Behind the hub|behind the hub|door version|list --all|amoeba list|`list` in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/architecture/260-*.md in ."
  - "grep list in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep Adoption|264 in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep ^COLUMNS|^ELLIPSIS|^def cut|^def was_cut|^class Tone|^    [A-Z_]+ = |^def indented|^SEPARATOR|^def prose_line|^def command_line|^def how_long|no table|^class Painter|^def painter_for|^def paint|\\bdef __call__ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep store/machine_runs|class MachineRuns|def all_machine_runs|machine_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def _text_of|def render_result|render_result\\(|_text_of\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep amoeba list|`list`|\"list\"|subject|the same result as|What needs the PM|what is registered in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep name=\"status\"|\"status\"|def status|STATUS|OperationName.LIST|def register_list|def _list_parser|add_argument\\(\\s*\"--all\"|\"--all\" in /Users/manta/source/repos/manta/amoeba/src"
  - "grep what needs you|Unplaced runs: |Unplaced runs|Other runs|Settled|Requests\\b|Rejected calls|No (programs|members|dependencies|standing)|Live sessions|Runs on other machines in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep Settled|Requests|Rejected calls|Live sessions|Runs on other machines|Unplaced runs|Waiting on you|amoeba list|\"list\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep message_sections|def render_inbox|Requests|Rejected calls|^def |^from|^import in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/messages.py"
  - "grep JSON_INDENT|def _print_json|ensure_ascii in /Users/manta/source/repos/manta/amoeba/src"
  - "grep result_from_document\\(|def result_of|\\.result_from_document in /Users/manta/source/repos/manta/amoeba/src"
  - "grep LIST|\"list\"|open_runs|calls\\b|count|runs=True|gather_needed in /Users/manta/source/repos/manta/amoeba/tests/hub/test_door_client.py"
  - "grep gather_needed|runs=True|LIST|Gather\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep _RUNS_VIEW_SECONDS|RUNS_VIEW_SECONDS|RUNS_GATHER_SECONDS|OTHER_START_WORST_CASE_SECONDS|worst_case|WORST in /Users/manta/source/repos/manta/amoeba"
  - "grep list_command\\(|render_waiting\\(|render_programs\\(|render_members\\(|render_dependencies\\(|render_standing_view\\(|behind_the_hub_section|sessions_section\\(|runs_on_other_machines_section\\(|message_sections\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep tests/load|pytest in /Users/manta/source/repos/manta/amoeba"
  - "grep aliases|\"remove\"|RM_ALIAS|REMOVE in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep RUN_POLL_TIMEOUT_SECONDS(: Final)? ?= in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files **/{list_view,wiring_gather,wiring_steps,wiring_results,served,served_types,served_runners,run_gather,here,status_placed}.py in ."
  - "list_files **/cli/render/*.py in ."
  - "grep ListResult in ."
  - "grep add_parser\\( in ."
  - "grep def prune|list_runs|def _prune|open_runs\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep open_runs|OPEN_RUNS|def test_|door_calls|count in /Users/manta/source/repos/manta/amoeba/tests/hub/test_door_client.py"
  - "grep list_command\\(|render_result\\(|render_waiting\\(|behind_the_hub_section|runs_on_other_machines_section in /Users/manta/source/repos/manta/amoeba"
  - "grep Behind the hub|Upgrade this client|UPGRADE_COMMAND|AHEAD_OF_THE_HUB|door_version.{0,20}== 4|DOOR_VERSION ==|== 4\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep test_the_command_is_listed_in_help_as_internal|def test_.*version_mismatch|Upgrade|mismatch in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep Changes to earlier decisions|bare .?list|amoeba list|\\`list\\` in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture"
  - "grep DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/tests/hub/test_access.py"
  - "grep DOOR_VERSION|HEADER_DOOR_VERSION|_refusal\\(|_version_mismatch\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep amoeba list|`list`|list --all|\\blist\\b.*(question|request|session|run) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/{fake_sq.py,cf_stub.py,operations/status_support.py,test_import_boundaries.py,test_contract_docs.py,test_after_step.py,wire/test_times.py,operations/test_run_gather.py,operations/test_status_open_runs.py,operations/test_list_view.py,operations/test_served.py,operations/test_list_standing.py,cl\u2026 in ."
  - "grep \"list\"|'list'|usage: in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep LIST|\"list\" in /Users/manta/source/repos/manta/amoeba/tests/test_after_step.py"
  - "grep \"list\"|'list'|list_command|\"list --|amoeba list|list tool in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class MemberRow|class HereEntry|class MachineEntry|class SessionEntry|behind|calling|def is_ahead_of_hub|class ProgramStatus|class MachineRunLine|class UnplacedRunEntry in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def is_ahead_of_hub|def is_behind|def _document_for|\"--all\"|--all|STATUS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep ^\\\"\\\"\\\"|table|no table|five|FIVE|MORE|more in|REJECTED_SHOWN|PER_MEMBER|Waiting on|Subject|Detail in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/registry.py"
  - "grep same result as|amoeba list|`list`|list --all in /Users/manta/source/repos/manta/amoeba"
  - "grep def is_ahead_of_hub|def is_behind in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_machines.py"
  - "grep name=\"|@mcp\\.tool|def (status|list|inbox)|Tool\\(|\"status\"|OperationName\\.STATUS in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep sweep_messages\\(|store_calling_runs\\(|sweep_scope\\(|handle_pause_in\\(|def write_session_tick|session_tick in /Users/manta/source/repos/manta/amoeba/src"
  - "grep sweep|store_calling|calling_runs|prune\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep pruned_list|needs_here|OperationName\\.LIST|LIST\\b|STATUS\\b in /Users/manta/source/repos/manta/amoeba/tests/operations"
  - "grep def |\\\"\\\"\\\"|Requests|Rejected|five|FIVE|\\[: in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/messages.py"
  - "list_files tests/{load,fixtures}/** in ."
  - "grep def test_|Upgrade|mismatch|DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/tests/hub/test_access.py"
  - "grep LIST|\"list\"|ListResult|list_view|pruned_list|needs_here|OPEN_RUNS|open_runs|DOOR_VERSION|== 4\\b in /Users/manta/source/repos/manta/amoeba/tests/load"
turns: 153
promptTokens: 12163946
cachedTokens: 11613486
cacheWriteTokens: 550316
completionTokens: 289786
durationSeconds: 1251.5
costUsd: 1.603096
runId: run-20261130-p5-d4e5fe9a
squadronVersion: 0.24.45
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Bare `list -j` would print `\"settled\": null`; the plan removes the only code that omits it"
    location: "src/amoeba/operations/served.py:268"
  - id: F002
    severity: concern
    category: coverage
    summary: "The architecture amendment is not done, and the plan says it is"
    location: "project-documents/user/architecture/260-arch.the-hub.md:123"
  - id: F003
    severity: concern
    category: tests
    summary: "`tests/test_message_timing.py` pins bare `list`'s worst case to the runs view, and no task names it"
    location: "tests/test_message_timing.py:66"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Task 7 precedes the tables it describes, and the per-row program is dropped before the sections see it"
    location: "src/amoeba/cli/render/waiting.py:126"
  - id: F005
    severity: concern
    category: coverage
    summary: "The parser help for bare `list` still describes the old behavior, and no task names it"
    location: "src/amoeba/cli/registration_arguments.py:218"
  - id: F006
    severity: concern
    category: edge-cases
    summary: "Bare `list` in a store with no programs or members is unspecified, and it is normal first-run use"
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:138"
  - id: F007
    severity: concern
    category: correctness
    summary: "The Task 8 behind line tells the reader to restart sessions even when only other machines are behind"
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:154"
  - id: F008
    severity: concern
    category: tests
    summary: "Three design test cases have no task test"
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:106"
  - id: F009
    severity: concern
    category: tests
    summary: "The functional requirement that one failing call does not stop the others has no test"
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:187"
  - id: F010
    severity: concern
    category: docs
    summary: "Two docs still tell readers that bare `list` shows what moves to `status`, and Task 14 does not list them"
    location: "docs/config-contract.md:43"
  - id: F011
    severity: concern
    category: scope
    summary: "Task 6 is too large for one task"
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:131"
  - id: F012
    severity: concern
    category: consistency
    summary: "Task 13 says two different things about the top-level usage line"
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:197"
  - id: F013
    severity: concern
    category: test-expectations
    summary: "Task 5's \"no open_runs step\" test conflicts with the after-step prune, and the door-count claim holds only by call order"
    location: "src/amoeba/operations/prune.py:224-226"
  - id: F014
    severity: concern
    category: design-gap
    summary: "Task 2 routes `_refusal` through the header helper, but its door_version branch can't see a version difference"
    location: "src/amoeba/client/call.py:213-217"
  - id: F015
    severity: concern
    category: coverage
    summary: "The CLI contract's `Behind the hub` paragraph is not in Task 14's list"
    location: "docs/cli-contract.md:764-775"
  - id: F016
    severity: concern
    category: nfr
    summary: "The parent's latency target has no `tests/load/` task, and the walkthrough bound differs from the design"
    location: "tests/load"
  - id: F017
    severity: concern
    category: sizing
    summary: "Tasks 5 and 6 share one commit covering about 25 files"
    location: "src/amoeba/operations/list_view.py"
  - id: F018
    severity: note
    category: correctness
    summary: "The `_refusal` path never reaches the \"below\" or \"above\" branches"
    location: "src/amoeba/client/call.py:75"
  - id: F019
    severity: note
    category: correctness
    summary: "A non-integer reply header is quoted raw, which can carry terminal escapes"
    location: "src/amoeba/client/call.py:86"
  - id: F020
    severity: note
    category: tests
    summary: "Two client-ahead tests pin the upgrade command, which D6 reverses"
    location: "tests/hub/test_call.py:141"
  - id: F021
    severity: note
    category: tests
    summary: "The timing check in Task 15 was loosened, and the design was not updated"
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:223"
  - id: F022
    severity: note
    category: edge-cases
    summary: "A failed working-directory `cf get` now waits for the `sq` listing to finish"
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:183"
  - id: F023
    severity: note
    category: consistency
    summary: "Three phrasings of \"the cut text is whole in\""
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:164"
  - id: F024
    severity: note
    category: correctness
    summary: "Several signature changes need arguments the plan does not pass"
    location: "src/amoeba/cli/commands.py:214"
  - id: F025
    severity: note
    category: tests
    summary: "`list --program nope -j` exit code is not asserted"
    location: "project-documents/user/tasks/269-tasks.readable-status-and-list.md:123"
  - id: F026
    severity: note
    category: tests
    summary: "Several unnamed tests will need mechanical updates the rule covers"
    location: "tests/hub/test_admin.py:381"
  - id: F027
    severity: note
    category: consistency
    summary: "Task 15 records into a \"Slice Notes\" section the design does not have"
    location: "unverified"
  - id: F028
    severity: note
    category: coverage
    summary: "Some tests that read bare `list` are not named, and the rule covers them only by inference"
    location: "tests/hub/test_members_door.py:280"
  - id: F029
    severity: note
    category: coverage
    summary: "Task 2 does not say that `test_access.py` line 119 must change"
    location: "tests/hub/test_access.py:119"
  - id: F030
    severity: note
    category: test-setup
    summary: "Task 2's \"below the hub\" test cannot be set up by the method given"
    location: "tests/hub/test_access.py:111"
  - id: F031
    severity: note
    category: docs
    summary: "Several docstrings that say bare `list` shows status sections are outside Task 6's rule"
    location: "src/amoeba/cli/render/machines.py:1"
  - id: F032
    severity: note
    category: state
    summary: "The plan's trigger list for the run report is wrong"
    location: "src/amoeba/operations/status.py:210"
  - id: F033
    severity: note
    category: coverage
    summary: "Only the renderer-level case covers the 300-character standing answer"
    location: "src/amoeba/cli/render/registry.py"
  - id: F034
    severity: note
    category: proportionality
    summary: "The contract-docs test in Task 14 is not required by any success criterion"
    location: "tests/test_contract_docs.py"
  - id: F035
    severity: note
    category: test-design
    summary: "Task 1's `-j` substitution must be by field path, not a text replacement"
    location: "unverified"
  - id: F036
    severity: pass
    category: verified
    summary: "The architecture amendment is already committed"
    location: "project-documents/user/architecture/260-arch.the-hub.md:55"
  - id: F037
    severity: pass
    category: verified
    summary: "Every `add_parser` call in `cli/` is covered by Task 13"
    location: "src/amoeba/cli/hub_commands.py:52"
---

# Review: tasks — slice 269

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $0.9654 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $0.6362 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 21 → 17 findings | $0.0015 |

## Findings

### [CONCERN] Bare `list -j` would print `"settled": null`; the plan removes the only code that omits it

Task 5 says a `None` `settled` "is left out of the document" (task file:116), but it also deletes the `ListResult` branch of `result_document` (served.py:270-271; the same branch in `wiring_results.py:76-77`). `DefaultListView` is a pydantic model, so it falls through to `model_dump(mode="json")` (served.py:272-273), which writes `"settled": null`. Using `exclude_none` would also drop `here.member` and `here.program` for non-member directories (`HereEntry`, status_models.py:284-290), changing the `here` shape the design says matches `status`. Walkthrough step 5 (task file:221; design:334) needs keys `here, members, outcome, programs`. The plan should name a `DefaultListView` document method that omits only `settled`, and say which branch keeps it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The architecture amendment is not done, and the plan says it is

The task file says the amendment named in design Technical Scope (design:51) is committed and that there is "no task here" (task file:39). Only the table row (arch:55) and the 269 section (arch:260-282) are there. Lines 123, 128 and 133 still say `list` shows sessions ("`list` and `status` show who is working where", "`list` shows every session on every machine", "`list` shows it as behind"), and line 125 says runs show in `list`. Design:51 requires those places to say `status`. No task changes them.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `tests/test_message_timing.py` pins bare `list`'s worst case to the runs view, and no task names it

`OperationName.LIST` is set to `_RUNS_VIEW_SECONDS + AFTER_STEP_BOUND_SECONDS` (lines 54-66), and lines 223-226 assert LIST equals STATUS. After D5 bare `list` runs no `sq` listing and no lookups (task file:117-118), so that assertion fails. D7 also overlaps the listing with the lookups, so the sum pinned at lines 216-222 is no longer the figure. No task names this file or states the new LIST and STATUS figures. Add it to Task 5 or Task 12.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 7 precedes the tables it describes, and the per-row program is dropped before the sections see it

Task 7 (task file:149-150) asks for a Program column in "each member table", but the member tables are created in Task 8 (sessions), Task 10 (requests, rejected calls) and Task 11 (other runs). `render_waiting` flattens `result.programs` into a bare member list (waiting.py:126), losing `ProgramStatus.program`, and `message_sections`, `sessions_section` and `_other_runs` take only members. Task 7 also does not list which sections get the `: program <id>` suffix (task file:148 says "a section about members"; design:143 gives only the Live sessions example). Fold Task 7 into Tasks 8, 10 and 11, or move it after them, and enumerate the sections.

Also raised in run 2: "Task 7 adds Program columns to status member tables before any of those tables exist" (src/amoeba/cli/render/messages.py:68-107)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The parser help for bare `list` still describes the old behavior, and no task names it

The `list` subparser's help says "what needs you (default), or what is registered" (line 218), and the SUBJECT help says "(default: what needs you)" (line 227). D5 makes bare `list` the members view. These strings are not in Task 6's text list (task file:135) and Task 13 only changes layout. Add them to Task 6. This is the dead end the design's operator walkthrough targets (design:341-342).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Bare `list` in a store with no programs or members is unspecified, and it is normal first-run use

With no programs, `resolve_scope` returns an empty tuple (status.py:132-139), so `programs` and `members` are empty. Task 6 (task file:137-138) gives the title for one program and for several, and says nothing for zero. Design:350 says a list view with none prints its `No ...` line. Specify the output (for example `No members`) and test it in Task 6.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The Task 8 behind line tells the reader to restart sessions even when only other machines are behind

Task 8 (task file:154) makes the line `Behind the hub's door <n>. Upgrade, then restart the sessions marked: <UPGRADE_COMMAND>`, shown under the last table with a marked row, which may be the machines table. Task 9 (task file:158) keeps a behind machine with no session. After a hub upgrade that case is normal, and the line then names sessions that are not marked. Specify a variant for machine rows (design:156 has the same text), for example "run it on the machines marked".

Reviewer: haiku-xhigh, run 1

### [CONCERN] Three design test cases have no task test

Design:362 (a joined client's `Default rules:` line comes from the reply) is not in Task 4's tests (task file:106-111). Design:358 (a program with no members beside one with members, titled `every program`) is covered only at the `programs` level in Task 5 (task file:124); no title is tested. Design:350 (a status section with no rows is left out) is stated in Task 11 (task file:169) with no test.

Also raised in run 2: "The design's joined-client `Default rules:` test case has no task" (src/amoeba/cli/render/registry.py)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The functional requirement that one failing call does not stop the others has no test

Design:314 requires that "a call that fails or times out is reported as it is today while the others still finish." Task 12's tests (task file:187-192) cover ordering, the budget and a failed working-directory lookup, but not a run-directory lookup that fails while the others succeed. Add that test.

Also raised in run 2: "A functional requirement has no test: one failing lookup must not stop the others" (src/amoeba/operations/run_gather.py:147-183)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Two docs still tell readers that bare `list` shows what moves to `status`, and Task 14 does not list them

`docs/config-contract.md:43` says `list` reports that waking is stopped. `docs/mcp-server.md:159-160` tells readers to run `amoeba list` in a shell to see the outcome of `status` and `list` calls. Task 14's own rule (task file:208) covers waking and status outcomes, but Task 14's file list (task file:209) omits `config-contract.md`, and its mcp-server item covers only the `list` row and "lines saying list shows sessions". Add both.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 6 is too large for one task

Task 6 (effort 3) covers: the `DefaultListView` and Settled renderers, moving three helpers, `status --all` and its `expand` plumbing, the pointer and command changes, the `UNKNOWN_ADVICE` and MCP texts, six docstrings, a test migration naming about 15 files plus a grep, the live files, and the full suite. Split it into (a) the bare-`list` renderer and Settled, (b) `status --all` and the pointers, and (c) the texts, docstrings and test migration. Keep the commit marker at the end of (c).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 13 says two different things about the top-level usage line

Task 13 (line 197) says every parser prints `Usage: amoeba <command> [options] ...`, and its test (line 202) asserts that `amoeba --help` starts `Usage: amoeba [options] [command]`. D8 (design:204) has the first form and the mock (design:281) has the second. Choose one for the top level, state it, and update the design.

Also raised in run 2: "Task 13 gives two different top-level usage lines" (src/amoeba/cli/parser.py)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 5's "no open_runs step" test conflicts with the after-step prune, and the door-count claim holds only by call order

`_pruned_recently` treats a missing walk marker as "never walked" (prune.py:194-195), so `prune()` calls `open_runs()` (prune.py:226). `wiring_steps._prune` (wiring_steps.py:255-263) passes `steps.run(OPEN_RUNS, ...)` into it. On a fresh home, a bare `list` therefore makes an `open_runs` step in the after-step. Task 5 says both that bare `list` "makes no `open_runs` step" (task L125) and that a due prune runs in the after-step (task L126). The first test fails as written unless it sets a recent walk marker. The `sq` half of L125 is fine, because `prune` never calls `sq`.

The door-count claim (task L128, `tests/hub/test_door_client.py:108-123`, 4 → 3) holds only because that test calls `status` first. `pruned_status` (wiring_gather.py:150-156) writes the marker, so the later `list` is not due. Run `list` alone and the count stays 4. Task 5 should state the marker precondition for L125 and say that L128's count depends on order. Design L97 says the prune "prunes in the after-step as every other call does", so the design accepts the call; the test expectations are what is wrong.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 2 routes `_refusal` through the header helper, but its door_version branch can't see a version difference

`call()` checks the reply's version header against the client's own version before it looks at the reply (call.py:213-214). `_version_mismatch` therefore covers every case where the two versions differ. The hub's own check (hub/calls.py:146-152) compares the sent header with its own version, and the response header carries the hub's version (hub/app.py:57). Both default to `DOOR_VERSION` (hub/app.py:64, hub/calls.py:364). So `_refusal`'s door_version branch (call.py:75-76) is reached only when the header equals the client's version. That is where "below" and "above" have no answer. Task 2 (task L77) does not say what that branch says, and its tests (L78) exercise only `_version_mismatch`. `_refusal` also has no header parameter today (`(client_file, reply)`), so its signature must change. The task should state the `_refusal` text or drop the branch.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The CLI contract's `Behind the hub` paragraph is not in Task 14's list

The `status` section of `docs/cli-contract.md` describes **Behind the hub** (lines 770–775) and says the Live sessions line ends `behind` (lines 752–754). D4 deletes that section. Task 14 (task L208) names the `list` section, `--all`, the table layout, door version 5 and the help layout, but not this paragraph. Task 14's grep rule covers only sentences about bare `list`. Name the paragraph explicitly.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The parent's latency target has no `tests/load/` task, and the walkthrough bound differs from the design

The design (L33, L37) and the parent slice (`260-slices.the-hub.md:270`, "about two thirds of the time") restate a latency target. `tests/load/` exists, but no task adds an entry there or a CI gate for it. Task 15 Step 7 (task L223) checks the timing in the regular test suite with stubs and asserts "under 4 s," while the design's walkthrough says "about two seconds" (design L336). Either move the timing check into `tests/load/` with a CI gate, or state why the walkthrough test is the NFR check. Then align the bound.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Tasks 5 and 6 share one commit covering about 25 files

The marker at task L145 covers the `DefaultListView` change, the reader updates, the `DOOR_VERSION` bump, the texts and pointers, `status --all`, and about 20 test files plus live tests. The plan's reason (L235) covers only the reply shape, `DOOR_VERSION` and the pointers. Split into a commit after Task 5 (the reply shape, `DOOR_VERSION` and their tests) and a commit after Task 6 (the texts, pointers and `status --all`). Each commit still passes the baseline test.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `_refusal` path never reaches the "below" or "above" branches

`call()` raises `_version_mismatch` whenever the reply header differs from `DOOR_VERSION` (call.py:213-214). `_refusal` with code `door_version` therefore runs only when the header matches. Task 2 (task file:77) gives branches for below, above and missing only. Say what `_refusal` prints when the versions are equal.

Reviewer: haiku-xhigh, run 1

### [NOTE] A non-integer reply header is quoted raw, which can carry terminal escapes

Task 2 (task file:77) says to quote a non-integer header. The hub already escapes the same kind of text with `_shown` (src/amoeba/hub/calls.py:150). Reuse that helper.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two client-ahead tests pin the upgrade command, which D6 reverses

`tests/hub/test_access.py:117-119` and `tests/hub/test_call.py:139-141` both assert the upgrade command for the client-ahead case, which D6 changes (the hub is the one to upgrade). Task 2 names only test_access. The rule for reversed behavior (task file:59) covers both, but list both under Task 2.

Reviewer: haiku-xhigh, run 1

### [NOTE] The timing check in Task 15 was loosened, and the design was not updated

Design:336 says `status` takes "about two seconds"; Task 15 step 7 (task file:223) asserts under 4 s. Sequential gathering would take about 7 s, so the test still separates the two, but the design should record the change. A load gate exists: `pyproject.toml:65-70` collects `tests/load`, and `.github/workflows/ci.yml:40` runs `uv run pytest`.

Reviewer: haiku-xhigh, run 1

### [NOTE] A failed working-directory `cf get` now waits for the `sq` listing to finish

Task 12 (task file:183) shuts the pool down with `wait`. Today that failure raises at once; now it waits for the listing, which has a 30 s timeout (`src/amoeba/operations/resume_timing.py:16`). Design:197 says the wait is normally about 1.5 s. The plan should state the worst case.

Reviewer: haiku-xhigh, run 1

### [NOTE] Three phrasings of "the cut text is whole in"

Task 10 adds `Cut text is whole in: amoeba status -j`. The existing texts are "A question cut with … is whole in:" (src/amoeba/cli/render/waiting.py:195) and "A note cut with … is whole in the -j result of this call." (src/amoeba/cli/render/messages.py:50). Use one constant.

Reviewer: haiku-xhigh, run 1

### [NOTE] Several signature changes need arguments the plan does not pass

`_text_of(result, *, removing)` takes no arguments, and its only caller is at commands.py:192. Task 4 (task file:104) needs it to pass the home directory and `arguments.program`, and Task 6 needs `--all`. Task 8 needs the home directory in `sessions_section` (src/amoeba/cli/render/sessions.py:27) and in `runs_on_other_machines_section` (machines.py:32). Task 4 names only `render_result`.

Reviewer: haiku-xhigh, run 1

### [NOTE] `list --program nope -j` exit code is not asserted

Design:366 requires the rejection document and the exit code to stay the same. Task 5 pins the bytes through the captured fixture but names no exit-code check.

Reviewer: haiku-xhigh, run 1

### [NOTE] Several unnamed tests will need mechanical updates the rule covers

These are covered by the mechanical-update rule (task file:58), so they are not findings. Examples: `test_admin.py:381` calls `render_members`; `tests/cli/render/test_waiting.py:106` passes `settled=`, which Task 6 removes; `tests/test_wiring.py:74` maps LIST to `ListResult`; `tests/operations/test_served.py:476` asserts `ListResult`; `tests/cli/render/test_registry.py:140` pins rules text.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 15 records into a "Slice Notes" section the design does not have

Task 15 L225 says to record the walkthrough and `Dead ends found:` in "the design's Slice Notes." The design's closest heading is "Implementation Notes" (design L378). Name the target.

Reviewer: haiku-xhigh, run 2

### [NOTE] Some tests that read bare `list` are not named, and the rule covers them only by inference

`test_members_door.py:280-286` reads `runs` and `programs[0]["members"]` from `list`, which D5 removes. Other unnamed readers include `tests/operations/test_status_machines.py:309` (`name="list"`), `tests/live/channels/test_two_machines_channels_live.py:79` (`list -j`), and `tests/operations/test_list_standing.py:107,138` (`ListResult` asserts). The rule at task L58–59 covers them. Name them in Task 6's list so the implementer does not miss them.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 2 does not say that `test_access.py` line 119 must change

Line 119 asserts `uv tool install --force amoeba-ai` for the client-ahead case. D6 reverses that text, because a client ahead of the hub is told to upgrade the hub. The reversal rule covers it, but Task 2 (task L78) says only to add tests "beside" that test.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 2's "below the hub" test cannot be set up by the method given

The existing test patches `call_module.DOOR_VERSION` (test_access.py:111), which changes only the client. A client below the hub needs the hub's version changed, for example through `create_app(door_version=...)` (hub/app.py:64). Task 2 should say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] Several docstrings that say bare `list` shows status sections are outside Task 6's rule

Task 6 (task L135) covers "each touched module whose docstring says bare list shows status sections." Left untouched are `operations/status_sessions.py:1`, `status_requests.py:1`, `status_machines.py:1`, `wake_status.py:1`, `cli/render/sessions.py:1`, `cli/render/waking.py:1`, `cli/render/messages.py:3`, `hub/call_sessions.py:8` and `operations/served.py:102`. Task 8 also deletes `behind_the_hub_section` from `machines.py` but not the module docstring at lines 1–2, which names that section.

Reviewer: haiku-xhigh, run 2

### [NOTE] The plan's trigger list for the run report is wrong

Plan check L234 says the run report's other triggers are `status`, `handle-pause` and the session tick. `store_calling_runs` is called only from `status` (status.py:210). `handle-pause` does run a message sweep (steps/begin.py:101), and nothing in `mcp/tick.py` runs a sweep or the run report. `status` remains the exit, so no state is stranded, but the plan should name `status` alone for the run report.

Reviewer: haiku-xhigh, run 2

### [NOTE] Only the renderer-level case covers the 300-character standing answer

Design L354 is a test case for `list standing`. Task 3's test (task L93) covers the table function with `wrap_last`, but no task tests the standing view. Add a `list standing` case to Task 4's tests.

Reviewer: haiku-xhigh, run 2

### [NOTE] The contract-docs test in Task 14 is not required by any success criterion

Task 14 L210 adds a check that `cli-contract.md` names each `DefaultListView` field and `--all`. No success criterion requires it. Keep it only if it is wanted.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 1's `-j` substitution must be by field path, not a text replacement

Task 1 (task L71) substitutes the captured door version in three fields. A textual replacement of `4` would also rewrite other numbers in the captured JSON. Substitute by field path.

Reviewer: haiku-xhigh, run 2

### [PASS] The architecture amendment is already committed

Lines 40 and 55 of `260-arch.the-hub.md` say what the task file claims (task L39). No task is needed.

Reviewer: haiku-xhigh, run 2

### [PASS] Every `add_parser` call in `cli/` is covered by Task 13

The nine files named in task L198 match every `add_parser` call under `src/amoeba/cli`. The code facts in Context (task L45–54) also check out: `list_view.py` is 264 lines, `waiting.py` 346, `DOOR_VERSION` 4 (wire/times.py:13), `_refusal` and `_version_mismatch` both say "Upgrade this client" (call.py:76, 89), and no test pins that text.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 19988 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 153
- Tokens — prompt / cached / cache write / completion / reasoning: 12163946 / 11613486 / 550316 / 289786 / not computed
- Duration: 1251.5 s
- Cost: $1.60
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Resolved 20261130 in `269-tasks.readable-status-and-list.md`. Task 6 was split, so the old Tasks 6–15 are now Tasks 6–18.

- F001 (`"settled": null`): changed. Task 5 gives `DefaultListView` a `document()` method that drops only a `None` `settled`; both `result_document` branches call it. A Task 5 test checks the keys with and without `all`, and that `here` keeps null `member`/`program`.
- F002 (architecture amendment not done): rejected. `260-arch.the-hub.md` line 210 already says "`status` shows who is working where" (amended 20261130), and none of the quoted sentences exist in the file. Run 2 confirmed it (F036). The Context line now cites lines 40, 55 and 210.
- F003 (`test_message_timing.py`): changed. Task 5 sets `LIST`'s worst case to one `cf get` plus the after-step and notes the reversed `LIST == STATUS` assertion (D5). Task 15 updates `STATUS`'s figure for the overlapping lookup and listing. The file is named in the Code facts and the test rule.
- F004 (Task 7 order, program dropped): changed. Old Task 7 is now Task 10. It only stops `render_waiting` flattening members and lists the sections that get the scope suffix. Each Program column is in the task that builds its table (11, 13, 14), and the two-program test is in Task 11.
- F005 (parser help for bare `list`): changed. Task 9 rewrites the `list`, `SUBJECT` and `--all` help, and its test checks `amoeba list --help`.
- F006 (empty store): changed. Task 6 prints the Here line and `No members.`. A Task 6 test covers a store with no programs.
- F007 (behind line for machines only): changed. Task 11 adds `Behind the hub's door <n>. Upgrade the machines marked: <cmd>` for when only machine rows are behind, tells the implementer to update D4, and Task 12 tests it.
- F008 (three design test cases): changed. Task 4 tests the joined-client `Default rules:` line. Task 6 tests the `every program` title for an empty program beside a full one. Task 14 tests that empty status sections are left out.
- F009 (one failing call): changed. A Task 15 test has one run-directory lookup fail and one time out while the others answer.
- F010 (two docs): partly changed. Task 17 adds `docs/config-contract.md` (`session_stale_seconds`, `max_wakes_per_day`). Rejected for `docs/mcp-server.md:159-160`: it maps each timed-out tool to its own shell command (`list` to `amoeba list`), which stays correct.
- F011 (Task 6 too large): changed. Split into Task 6 (bare-`list` text, Settled), Task 7 (`status --all`, render pointers), Task 8 (tests that read status views from bare `list`, live runs) and Task 9 (texts, parser help, docstrings).
- F012 (top-level usage line): changed. Task 16 names the three forms: top level `Usage: amoeba [options] [command]`, `hub` `Usage: amoeba hub [options] [command]`, and the command form. It tells the implementer to update D8, and the tests assert each.
- F013 (`open_runs` vs the after-step prune): changed. The Task 5 "no `open_runs`" test writes the prune marker first. The after-step test runs with no marker and expects `open_runs`. The door-count test keeps `status` first, with the reason in a comment.
- F014 (`_refusal` branch): changed. Task 2 removes `_refusal`'s `door_version` branch, which is reached only when the versions are equal, and puts all side-naming in `_version_mismatch`.
- F015 (cli-contract Behind the hub paragraph): changed. Task 17 names lines 747–775.
- F016 (latency target, bound): changed. Task 18 says the walkthrough test runs in CI through `uv run pytest` and is the slice's latency check. The bound is now under 3 s (sequential takes about 7 s), and the implementer updates the design's step 7. No separate `tests/load` entry.
- F017 (one commit for Tasks 5–6): changed. Tasks 9's texts now get their own commit. Tasks 5–8 still share one, because the suite fails if the reply shape, renderer, `status --all` and the migrated tests land apart. The Plan checks give that reason.
- F018 (note, `_refusal` unreachable): changed, with F014.
- F019 (note, raw header quote): changed. The "quoting the header" text is removed. The message says no usable version was sent.
- F020 (note, `test_call.py`): changed. Task 2 and the test rule name `test_access.py:119` and `test_call.py:141` as reversed by D6, which replaces the wrong "no test pins" claim.
- F021 (note, timing bound in design): changed, with F016.
- F022 (note, failed `cf get` waits for the listing): no change. Note only. D7 already states the wait.
- F023 (note, three phrasings): no change. Note only.
- F024 (note, signatures): changed. Task 4 corrects the `_text_of` instruction (`run_invoked` passes `arguments`). Task 7 says `--all` comes from `arguments.all`, and Task 11 gives `sessions_section` the home directory.
- F025 (note, exit code): no change. Note only. Adding a check would be new material.
- F026 (note, unnamed mechanical tests): no change. The rule covers them.
- F027 (note, Slice Notes): changed. Task 18 records into the design's Implementation Notes.
- F028 (note, unnamed bare-`list` readers): no change. Task 8's grep finds them.
- F029 (note, `test_access.py:119`): changed, with F020.
- F030 (note, below-hub setup): changed. Task 2's test sets the hub's version with `create_app(door_version=...)`.
- F031 (note, docstrings): no change. Task 9's rule and the mechanical rule cover them. Task 11 now also updates `machines.py`'s docstring.
- F032 (note, run report triggers): changed. The Plan checks say `status` alone stores the run report, and `status` and `handle-pause` run the sweeps.
- F033 (note, 300-character standing answer): no change. Note only.
- F034 (note, contract-docs test): no change. It guards the doc change.
- F035 (note, substitution by field path): changed. Task 1 substitutes by field path on the parsed document.
- F036, F037 (pass): no change.
