---
docType: review
layer: project
reviewType: slice
slice: readable-status-and-list
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/269-slice.readable-status-and-list.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261130
dateUpdated: 20261130
reviewedSha: 161ae764eb2f8dbfae79b343ca21691c2bd9b0a3
reviewedBlob: 59c1853cd9112bd370386865e0f7357e6929508b
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/269-slice.readable-status-and-list.md"
    chars: 26058
    sha256: 0876e5dfe1f931e9d7bb9ef72c823a68eca49bd795f06a50a79c747cbcc526e7
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 47855
    sha256: e1c6e98d35c47a1ef358484fee5582911da22e88a232ab465c88908de8aa6df2
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "src/amoeba/cli/render/waiting.py"
  - "src/amoeba/cli/render/style.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/wiring_gather.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/operations/deps.py"
  - "src/amoeba/operations/here.py"
  - "src/amoeba/upstream/context_forge/project_of.py"
  - "src/amoeba/upstream/context_forge/cli_call.py"
  - "src/amoeba/upstream/squadron/run_list.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/served_runners.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/cli/render/machines.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/cli/render/text.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/mcp/tools.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/cli/render/registry.py"
  - "src/amoeba/cli/render/dispatch.py"
  - "src/amoeba/wiring_results.py"
  - "src/amoeba/mcp/after_runner.py"
  - "tests/cli/test_list_cli.py"
  - "tests/hub/test_door_client.py"
  - "tests/wire/test_times.py"
  - "tests/operations/test_run_gather.py"
  - "src/amoeba/cli/render/messages.py"
  - "src/amoeba/cli/render/waking.py"
  - "src/amoeba/cli/render/commands.py"
  - "src/amoeba/wiring_steps.py"
  - "tests/test_after_step.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "src/amoeba/operations/list_registry.py"
  - "docs/rules.md"
  - "src/amoeba/cli/wake_command.py"
  - "tests/cli/test_pause_cli.py"
  - "tests/cli/test_parser_names.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/operations/status_models.py"
  - "tests/operations/test_served.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/operations/steps/session.py"
searches:
  - "list_files src/**/*.py in ."
  - "list_files project-documents/user/architecture/260-slices* in ."
  - "list_files **/cli/render/*.py in ."
  - "grep wiring_gather|def gather_|here_entry|def gather in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/wiring*.py in ."
  - "grep ListResult|\\.settled\\b|list_view\\(|from_document|pruned_list in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION|door_version in /Users/manta/source/repos/manta/amoeba"
  - "grep UPGRADE_COMMAND|AHEAD_OF_THE_HUB|UNKNOWN_ADVICE|amoeba list|`amoeba list`|list --all|list\\b.*question in /Users/manta/source/repos/manta/amoeba/src"
  - "grep uv tool install in /Users/manta/source/repos/manta/amoeba"
  - "grep add_parser\\(|ArgumentParser\\(|add_subparsers|HelpFormatter|formatter_class|instructions in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/cli/**/*.py in ."
  - "grep add_parser|SUPPRESS|help= in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep Behind the hub|DOOR_VERSION|door_version.*4\\b|== 4\\b|\"4\"|list --all|amoeba list|Unplaced runs|Other runs|Live sessions|Members:|inbox. or .amoeba list|look for the request|look at the question|\\bpruned_list\\b|ListResult|\\.status\\. in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class MemberRow|class CheckoutRow|class MembersView|checkouts|calling|acting_machine|def members_view in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep after_operation|prune|LIST|excep|bare in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_steps.py"
  - "grep prune|_prune\\(|deps\\.prune|run_after_step|after_call\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep bare|\\blist\\b.*prune|prune.*\\blist\\b|needs_here in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep after_operation\\(|after_call\\(|prunes= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep LIST|\"list\"|list_view|needs_here|pruned_list|open_runs|cf_run|list_runs in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"list\"\\)|\\\"list\\\", |run\\(.*\\\"list\\\"|inbox|Requests|requests in /Users/manta/source/repos/manta/amoeba/tests/cli/test_requests_scenario.py"
  - "grep look for the request|look at the question|amoeba list\\b|same result as|Behind the hub|DOOR_VERSION|== 4|door_version.*== ?4|\"door\"|cli-contract|mcp-server|squadron-hook|README in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def test_|cli-contract|list|status|section|heading in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep RUNS_GATHER_SECONDS|gather_runs|_Lookups|clock|cf_run|calls\\.|order in /Users/manta/source/repos/manta/amoeba/tests/operations/test_run_gather.py"
  - "grep well under half|time of the slowest|about the time of the slowest|two thirds|seven cf calls|3\\.5s|3\\.1 s in /Users/manta/source/repos/manta/amoeba/project-documents"
  - "grep \\bcf list\\b|cf list slices|the sq listing|\"list\", \"slices\"|list slices in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep list_command\\(|\"amoeba list|amoeba list|inbox -j|list -j|list --all in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\blist\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/server.py"
  - "grep amoeba list|`list`|list --all|list -j|list\\.|\\blist\\b.*(question|request|pause|waiting) in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep amoeba list|amoeba status|list\\b.*question|\\blist\\b in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep thread|concurrent|subprocess|ALLOWED|FORBIDDEN|allowed|forbid in /Users/manta/source/repos/manta/amoeba/tests/test_process_containment.py"
  - "grep thread|concurrent|threading|anyio|def test_|cli\\b|render in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep add_parser\\(|help=|SUPPRESS|hidden|cli_name|WAKE_RUN|RESUME_RUN|STAND_IN in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/wake_command.py"
  - "grep add_parser\\(|help=|SUPPRESS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep class (UnplacedRunEntry|RunEntry|SessionEntry|MachineRunLine|MachineEntry|HereEntry|RequestEntry)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep RUN_POLL_TIMEOUT_SECONDS: Final|RUN_POLL_TIMEOUT_SECONDS = in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/resume_timing.py"
  - "grep `list`|'list'|\"list\"|\\blist\\b (to|and|shows|for) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class _Counter|def calls|self\\.calls|open_runs|OPEN_RUNS in /Users/manta/source/repos/manta/amoeba/tests/hub/test_door_client.py"
  - "grep \"list\"|'list'|\"list\",|Behind the hub|Other runs|Unplaced runs|\"status\" in /Users/manta/source/repos/manta/amoeba/tests/live"
  - "list_files **/cli/render/*.py in ."
  - "list_files project-documents/user/architecture/260-slices* in ."
  - "grep DOOR_VERSION|RUNS_GATHER_SECONDS|gather_needed|behind_the_hub_section|GATHER_WORKERS|help_format in ."
  - "grep DOOR_VERSION|RUNS_GATHER_SECONDS|gather_needed|behind_the_hub_section|GATHER_WORKERS|help_format|def prose_line|COLUMNS in src"
  - "grep DOOR_VERSION|RUNS_GATHER_SECONDS|behind_the_hub|Behind the hub|door_version in tests"
  - "grep add_parser\\( in src"
  - "grep def here_entry|def resolve_scope|def open_runs|def status\\(|def gather_needed|def after_operation|excep|LIST|\"list\"|OperationName\\.LIST|class ListResult|ListResult|\\.from_document|project_of's|own note|def project_of in src/amoeba"
  - "grep after_operation|LIST|excepting|except.*list|bare in src/amoeba/wiring_steps.py"
  - "grep note|own|worktree|subdirector in src/amoeba/upstream/context_forge/project_of.py"
  - "grep def gather_list|def gather_status|def gather_caller_always|def gather_send|class Gather|needs_here|def run_list|def run_status in src/amoeba"
  - "grep def run_after_step|prune|sweep in src/amoeba/wiring_steps.py"
  - "grep amoeba list|list --all|list -j|`list`|\\blist\\b.*question|look in in src/amoeba"
  - "grep ListResult|list_view|render_waiting|\"Behind the hub\"|Behind the hub|RUNS_GATHER|gather_runs|cf_run in tests"
  - "grep list|prune|runs|cf_run|order|sequence|Behind in tests/test_contract_docs.py"
  - "grep LIST|list|prune|excepting|bare in tests/test_after_step.py"
  - "grep cf_run|order|calls ==|call_order|assert .*calls|sleep|Thread|thread in tests/operations"
  - "grep status|runs|ListResult|settled|here=|runs=|members|\\.status in tests/operations/test_list_view.py"
  - "grep def here_entry|def resolve_scope|hub_door_version:|class StatusResult|    machines:|    programs:|    unplaced_runs:|    notice:|    here:|class HereKind|class StatusOutcome|def status\\( in src/amoeba/operations"
  - "grep print_help|print_usage|ArgumentParser\\(|add_subparsers|formatter_class|version|exit_on|metavar|wake-run|resume-run|stand-in|HUB_COMMAND|def main|parse_args|parse_known in src/amoeba/cli"
  - "grep class MemberRow|class CheckoutRow|class Checkout|rules_paths|rules_from|calling|acting_machine|machine|outcome|def members_view|default_rules|config\\. in src/amoeba/operations/list_registry.py"
  - "grep amoeba list|`list`|list --all|list -j|list members|status in docs"
  - "grep amoeba list|`list`|list --all|list -j in README.md"
  - "grep DOOR_VERSION.*[=:] ?4|door.*== ?4|\\b4\\b.*door|door.*\\b4\\b|pinned in tests"
  - "grep DOOR_VERSION|== \\(|4 in tests/wire"
  - "grep wire.times|DOOR_VERSION in tests"
  - "grep ^class |^    [a-z_]+:  in src/amoeba/operations/status_models.py"
  - "grep render_result\\(|now=|datetime\\.now|def _render|paint= in src/amoeba/cli/commands.py"
  - "grep cf_run|list_runs|ListRuns|timeout|--all|def project_of|def gather_caller|CfRun\\b in src/amoeba"
  - "grep 269|readable|Readable|well under half|slowest|Dependencies in project-documents/user/architecture/260-slices.the-hub.md"
  - "grep SUPPRESS|expanduser|\"~\"|'~'|Path\\.home\\(\\)|home_dir|relative_to\\(Path in src/amoeba"
  - "grep --help|usage:|Usage:|format_help|print_help|\\{add|help=|parser names|build_parser in tests/cli"
  - "grep list --all|list -j|amoeba list|Unplaced runs|Live sessions|Requests|Nothing needs you|Members|Settled|standing answers in tests"
  - "grep list --all|list -j|--all|Unplaced|amoeba list|rules: |default \\(|behind in tests/cli/test_list_cli.py"
  - "grep list --all|amoeba list|Unplaced runs|Amoeba has no record|to see each one|default \\(|rules:  in tests/cli/render"
  - "grep list_command\\(|def list_command|OperationName\\.LIST in src/amoeba"
  - "grep sweep|prune|Prune|message_sweep|question_sweep in src/amoeba/mcp"
  - "grep sweep_messages|sweep_candidates|prune\\(|def prune|run_sweep|message_sweep in src/amoeba"
  - "grep sweep|def begin|def .*tick|SESSION_TICK|session_tick in src/amoeba/operations/steps/begin.py"
  - "grep SESSION_TICK|session_tick|sweep|prune in src/amoeba/hub/calls.py"
  - "grep from amoeba.operations.steps.begin import|steps\\.begin|begin_step|def run_begin|import begin|\\bbegin\\( in src/amoeba"
  - "grep pause_begin|PAUSE_BEGIN|SESSION_TICK|session_tick|def _session in src/amoeba/operations/steps/dispatch.py"
  - "grep sweep|prune in src/amoeba/operations/steps/session.py"
  - "grep gather_needed|gather_list|runs=True|runs is True|needs.*runs|\"runs\"|\\.runs in tests/operations/test_served.py"
  - "grep calls ==|calls\\[0\\]|calls\\[1\\]|call_order|\\.calls\\) in tests"
  - "grep UPGRADE_COMMAND|AHEAD_OF_THE_HUB|def is_ahead_of_hub|Upgrade in src/amoeba/wire/protocol.py"
  - "grep speaks|Upgrade|upgrade|hub serves|the hub in src/amoeba/hub/calls.py"
turns: 161
promptTokens: 17317465
cachedTokens: 16645116
cacheWriteTokens: 672169
completionTokens: 340015
durationSeconds: 1521.0
costUsd: 2.093739
runId: run-20261130-p4-76f275b8
squadronVersion: 0.24.45
findings:
  - id: F001
    severity: concern
    category: architecture
    summary: "Bare `list` drops the list surface the architecture defines"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:178-188"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F002
    severity: concern
    category: consistency
    summary: "Bare `list` is said to stop pruning, but the design's own after-step makes it prune"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:114"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F003
    severity: concern
    category: behavior
    summary: "`list` titles read the scope from rows, which can misname it"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:164"
  - id: F004
    severity: concern
    category: behavior
    summary: "Lookup-failed unplaced runs leave the default view, and their pointer names `list`"
    location: "src/amoeba/cli/render/waiting.py:285-287"
  - id: F005
    severity: concern
    category: consistency
    summary: "The `-j` byte-for-byte requirement fails after the door bump"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:343"
  - id: F006
    severity: concern
    category: failure-modes
    summary: "The concurrent gather: unstated failure modes, dedupe and budget, and a test it breaks"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:199-216"
  - id: F007
    severity: concern
    category: tests
    summary: "Existing tests the design breaks are not named, and \"each step leaves the suite passing\" is false"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:409"
  - id: F008
    severity: concern
    category: scope-creep
    summary: "`list --all` narrows settled questions by scope, which the plan does not ask for"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:183"
  - id: F009
    severity: concern
    category: under-specification
    summary: "The table primitive contradicts itself and leaves its inputs open"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:121-127"
  - id: F010
    severity: concern
    category: integration
    summary: "The door's bare-`list` reply type is not defined"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:188"
  - id: F011
    severity: concern
    category: docs
    summary: "Documents and docstrings that say bare `list` stores the run report are not in the change set"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:56"
  - id: F012
    severity: concern
    category: plan-alignment
    summary: "The 267 programs-column ownership misreads the plan"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:62"
    conflictsWith: "project-documents/user/architecture/260-slices.the-hub.md"
  - id: F013
    severity: concern
    category: process-rule
    summary: "Verification step 9 needs a release and the PM's machine"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:364"
  - id: F014
    severity: concern
    category: consistency
    summary: "The plan quotations in D7 do not match the plan, and the baseline differs"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:216"
  - id: F015
    severity: concern
    category: proportionality
    summary: "Overweight: the same checks are stated in up to three places"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:332-394"
  - id: F016
    severity: concern
    category: integration
    summary: "The door-version refusal tells a new client to upgrade itself"
    location: "src/amoeba/client/call.py:75-76"
  - id: F017
    severity: concern
    category: failure-modes
    summary: "The gather's failure order is contradicted within the design"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:390"
  - id: F018
    severity: concern
    category: existing-code
    summary: "The members view drops default rules on a joined machine, though the hub sends them"
    location: "src/amoeba/operations/list_registry.py:208"
  - id: F019
    severity: concern
    category: alignment
    summary: "The new age and \"up\" columns use the client's clock, against the architecture's \"the hub's clock is the clock\""
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:141"
  - id: F020
    severity: note
    category: under-specification
    summary: "The scope source is named as `here_entry`"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:181"
  - id: F021
    severity: note
    category: under-specification
    summary: "The help mechanism for hidden and aliased commands is missing"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:221-226"
  - id: F022
    severity: note
    category: docs
    summary: "Two citations are off"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:89"
  - id: F023
    severity: note
    category: under-specification
    summary: "The Program column and scope titles need `result.programs` passed to the renderers"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:151"
  - id: F024
    severity: note
    category: under-specification
    summary: "The empty-table behavior is left open"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:377"
  - id: F025
    severity: note
    category: under-specification
    summary: "Section headings already use the bold-cyan tone"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:85"
  - id: F026
    severity: note
    category: nfr
    summary: "The architecture's latency statement is not restated"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md#d7--the-gather-runs-its-calls-at-the-same-time"
  - id: F027
    severity: pass
    category: plan-alignment
    summary: "Plan 269's scope is covered, except the programs-column ownership"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md#technical-scope"
  - id: F028
    severity: pass
    category: existing-code
    summary: "Every field the new tables show is in the `status` document"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md#d2--which-sections-are-tables"
  - id: F029
    severity: pass
    category: existing-code
    summary: "The gather's call sequence and count match the code"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md#d7--the-gather-runs-its-calls-at-the-same-time"
  - id: F030
    severity: note
    category: docs
    summary: "The baseline differs from the plan's measurement"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:44"
  - id: F031
    severity: note
    category: docs
    summary: "Two quotes attributed to the slice plan are no longer in it"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:216"
  - id: F032
    severity: note
    category: operator-walkthrough
    summary: "Walkthrough step 9 is a post-release step that waits on the PM's machine"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:364"
  - id: F033
    severity: note
    category: proportionality
    summary: "The help rule and the new header tone go beyond what the plan asks"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:224"
  - id: F034
    severity: note
    category: alignment
    summary: "Architecture line 49 is about member lookups, and the run-directory lookups are a different case"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:209"
  - id: F035
    severity: note
    category: design
    summary: "The `status --all` flag must stay out of the request document"
    location: "project-documents/user/slices/269-slice.readable-status-and-list.md:193"
---

# Review: slice — slice 269

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $1.0231 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $1.0659 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 32 → 19 findings | $0.0047 |

## Findings

### [CONCERN] Bare `list` drops the list surface the architecture defines

Description: D5 makes bare `list` the members view and moves requests, questions, sessions and runs on other machines to `status`. The architecture says otherwise in three places: "Daily use does not change. The operations, their names and their results stay as they are." (260-arch.the-hub.md:40); "`list` and `status` show who is working where, across machines" and check Squadron runs on the calling machine (lines 209-210); and "`list` on either machine shows the same requests, questions and sessions" (line 264). Plan 269 does authorize the change (260-slices.the-hub.md:264, 267), so the parent is stale. Record the amendment in the architecture's "Changes to earlier decisions" table (lines 44-55) and its walkthrough, or the parent and the slice will keep disagreeing.

Also raised in run 2: "Bare `list` stops showing and doing what the architecture assigns it" (project-documents/user/slices/269-slice.readable-status-and-list.md:178-188)
Also raised in run 2: "Bare `list` changes its result against the architecture's "Daily use does not change" goal" (project-documents/user/slices/269-slice.readable-status-and-list.md:183-188)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Bare `list` is said to stop pruning, but the design's own after-step makes it prune

Description: Line 114 says bare `list` stops the prune, and also names the after-step "which stops excepting bare list" as a trigger. Both cannot hold. Today `after_operation` (src/amoeba/wiring_steps.py:191-194) skips the after-step prune for bare `list` only because `list` prunes in its own placement (`wiring_gather.pruned_list`). Removing that exception, as the design says, makes bare `list` run `_prune` through `run_after_step`. The walkthrough bullet at line 373 ("A user who only ever ran bare `list` no longer triggers ... the prune") is then false. The architecture says clean-up runs "on today's trigger ... from any call" (260-arch.the-hub.md:180). Keep bare `list` in the after-step and correct lines 114 and 373.

Also raised in run 2: "The prune and sweep triggers contradict the code and the design's own text" (project-documents/user/slices/269-slice.readable-status-and-list.md:112-114)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `list` titles read the scope from rows, which can misname it

Description: D3 derives `list` titles from the rows. `members_view` returns rows for members only (src/amoeba/operations/list_registry.py), while a program with no members is a normal state: `list programs --all` shows one (src/amoeba/operations/list_view.py:183). With program squadron (members) and trading (none), a directory that is in no program has scope "every program", yet all its rows are squadron, so the title reads `Members: program squadron`. The walkthrough contradicts the rule: step 4 (line 359) expects `Members: every program` for a fixture with "two members in one program" (line 354), which this rule gives as `program squadron`. Take the scope from `resolve_scope` (src/amoeba/operations/status.py:117-139), which counts empty programs, and pass it to the renderer outside the JSON. Correct step 4.

Also raised in run 2: "The scope title is derived from the program count, which is wrong for a one-program store" (src/amoeba/operations/status.py:132-139)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Lookup-failed unplaced runs leave the default view, and their pointer names `list`

Description: Today the default view prints each `lookup_failed` run on its own line, with "clears once `cf` answers; run this again:" and then `amoeba list` (waiting.py:279-287). D2 (line 138) reduces Unplaced runs in the default view to a count and `amoeba status --all`, so a run whose lookup failed (a transient `cf` error that clears on rerun) drops out of "what needs you" unless the reader adds `--all`. Plan 269's "one line with the count" (260-slices.the-hub.md:263) has the same effect, so the design must decide it: keep `lookup_failed` lines in the default view with `amoeba status` as the rerun command. The text list at line 197 also misses this pointer, so the claim that every text naming bare `list` is covered is false, and the operator dead-end list (lines 366-373) misses it too.

Also raised in run 2: "The "run this again" advice for an unplaced run still names bare `list`" (src/amoeba/cli/render/waiting.py:286-287)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `-j` byte-for-byte requirement fails after the door bump

Description: Line 343 requires `status -j` to be byte-for-byte what it was. D6 raises `DOOR_VERSION` to 5 (src/amoeba/wire/times.py:13 holds 4). `status()` sets `hub_door_version=door_version` (src/amoeba/operations/status.py:259), and `behind` for each machine and session is "door version differs from the hub's" (status_machines.py:45-49; status_sessions.py:50). After the bump, `status -j` shows `"hub_door_version": 5` and `"behind": true` on every session and machine still at 4. The fixture comparison in Development step 5 (line 404) cannot pass as written. Name these fields as the exception and say how the fixture is recaptured after the bump.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The concurrent gather: unstated failure modes, dedupe and budget, and a test it breaks

Description:
- (a) Dedupe. `_Lookups.of` checks `directory not in self._found` before looking up (src/amoeba/operations/run_gather.py:156-163). Called from worker threads, that check-then-set can look a directory up twice. The distinct set must be built on the main thread before dispatch.
- (b) Budget start. "`RUNS_GATHER_SECONDS` keeps its meaning," but the design does not say when the budget starts. Today it starts when `_Lookups` is built, after the listing.
- (c) Exit. A main-thread error while workers run (an `open_runs` refusal, such as the door-version refusal an upgrade can cause, or Ctrl-C) leaves `with ThreadPoolExecutor` waiting for in-flight calls, up to `RUN_POLL_TIMEOUT_SECONDS` = 30 s (src/amoeba/operations/resume_timing.py:16). State whether the pool is awaited or abandoned.
- (d) Existing test. `tests/operations/test_run_gather.py:183-208` gives three sequential lookups 10 s each on a shared fake clock and expects the third to run out of budget. Parallel lookups all start at once, so that premise fails. The budget test needs `GATHER_WORKERS` set to 1, and the design should say so.
- (e) `tests/hub/test_door_client.py:202-213` is named "raises before any hub call" and covers STATUS, which D7 (line 212) makes false. Its body asserts no count, so it still passes. Rename it or assert.

Also raised in run 2: "A hub outage during the concurrent gather has no decided handling" (project-documents/user/slices/269-slice.readable-status-and-list.md:210-212)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Existing tests the design breaks are not named, and "each step leaves the suite passing" is false

Description: Steps 4 and 5 change behavior these tests pin:
- Bare `list` as members, requests and settled: `tests/cli/test_list_cli.py:35-55, 58-84, 93-115`; `tests/cli/test_requests_scenario.py:97-105, 135-137, 160-163`; `tests/live/mcp/test_mcp_walkthrough_live.py:176-183`; `tests/live/pause/test_status_walkthrough_live.py:147-160`.
- The door-call count, which includes bare `list`'s `open_runs`: `tests/hub/test_door_client.py:108-123` asserts 4.
- The door version: `tests/wire/test_times.py:19-30` pins `(4, ...)`.
- The new text: `tests/cli/test_list_cli.py:118-154` (programs and members text), `tests/cli/render/test_waiting.py:150, 239, 276-279`, `tests/cli/render/test_machines.py:102, 115`.

These changes are the work, but the design should list them per step. It cannot say steps 2 to 7 each leave the suite green.

Also raised in run 2: "The budget test pins sequential lookups and a clock advanced inside each call, and the design does not name it" (tests/operations/test_run_gather.py:183-208)
Also raised in run 2: "Existing tests break and the design names none of them" (tests/operations/test_list_view.py:97)
Also raised in run 2: "Tests pin the Behind-the-hub text and the lowercase argparse usage text, and the design names neither" (tests/cli/render/test_machines.py:102-126)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `list --all` narrows settled questions by scope, which the plan does not ask for

Description: `list --all` filters settled questions by `--program` only (src/amoeba/operations/list_view.py:221-224; `_in_scope` at 250-251). D5 adds the scope filter, so in a member checkout `list --all -j` and its text drop other programs' settled questions. Plan 269 says `list --all` "keeps adding what settled recently" (260-slices.the-hub.md:264), with no narrowing. Drop the filter, or add it to the plan entry with a reason.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The table primitive contradicts itself and leaves its inputs open

Description: D1 says a table prints "one line per row," then that standing answers "wrap in their column" (line 126), and `list standing` has a wrapped Text column (line 148). No rule covers wrap width or continuation lines. `table(headers, rows, ...)` has no painter argument (lines 84, 121), though renderers are pure and color comes from `Painter` (src/amoeba/cli/render/style.py:33-54). The width of a cut prose column that follows wide columns is not given; line 125 says only "inside COLUMNS." The sessions row in the UI example is about 114 columns (line 266) because a path is never cut, so the 100-column rule holds only for prose lines. State these rules in D1.

Also raised in run 2: "The table model cannot express wrapped standing answers, and the design's own rules say one line per row" (project-documents/user/slices/269-slice.readable-status-and-list.md:121)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The door's bare-`list` reply type is not defined

Description: "`ListResult` loses its `status` field" leaves the replacement open: the reply's model (here, members, settled), its rejection (still a status-shaped document, line 184), and the client's parse of it. The readers of `ListResult.status` are `wiring_gather.pruned_list` (src/amoeba/wiring_gather.py:159-163), `is_rejected` (src/amoeba/wiring_results.py:86), `render_result` (src/amoeba/cli/render/dispatch.py:80-83) and the door's parse, `ListResult.from_document` (src/amoeba/operations/served.py:264). The door reply is the integration point that the version bump protects, so name the model and what each reader does with it.

Also raised in run 2: "The component table omits the modules where bare `list` changes, and the new default-view model is never named" (project-documents/user/slices/269-slice.readable-status-and-list.md:82-91)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Documents and docstrings that say bare `list` stores the run report are not in the change set

Description: After D5, bare `list` no longer stores the machine's run report or runs the sweeps. `docs/store-contract.md` says the reverse at line 413 ("the runs document that machine last sent with `status` or `list`") and at lines 639-642 ("`status`, `list` and `handle-pause` run it through a wrapper"). Source docstrings say the same: src/amoeba/store/machine_runs.py:3, src/amoeba/operations/message_sweep.py:3, src/amoeba/wire/protocol.py:40. The document list (line 56) names cli-contract, mcp-server, squadron-hook and README, not store-contract. Add store-contract and the docstrings.

Also raised in run 2: "Docs that the change makes false are missing from the document list" (project-documents/user/slices/269-slice.readable-status-and-list.md:56)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The 267 programs-column ownership misreads the plan

Description: Plan 269 says "267 adds a programs column to the members table; whichever of the two is built second makes that change" (260-slices.the-hub.md:281). The design says "267 adds it if it is built second." If 267 is built first, the design gives 269 no part in the change, but the plan says 269 makes it. Restate both cases.

Also raised in run 2: "The programs-column exclusion defers to 267 in a way the plan does not allow" (project-documents/user/slices/269-slice.readable-status-and-list.md:62)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Verification step 9 needs a release and the PM's machine

Description: Step 9 times `amoeba status` "on the PM's machine after the release." Amoeba's design rules say "No development step waits on real-world usage. No task needs the PM or anyone else to generate events" (AGENTS.md, Amoeba Design Rules). Step 7 already measures timing with stubs. Remove step 9.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The plan quotations in D7 do not match the plan, and the baseline differs

Description: The design says the plan "said the answer would come back 'in well under half the time' and that `status` would finish 'in about the time of the slowest' call," and that "both lines are corrected in the plan with this design." Neither phrase is in 260-slices.the-hub.md. The plan now says "the time is the listing plus one lookup" (line 265) and "about two thirds of the time" (line 270). It records 3.5 s measured, with "seven cf calls" at 1.2 s (line 265), where this design says 3.1 s (lines 44, 364) and six `cf` calls plus one `sq` call. Quote the plan as it reads, reconcile the baseline, and say which file changes.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Overweight: the same checks are stated in up to three places

Description: Each check appears in Success Criteria, the Verification Walkthrough and Test Cases: `status -j` equals `status --all -j` (lines 193, 335, 358); piped output has no escape codes (338, 357); the behind line (268, 333, 356, 383); the timing with sleep stubs (336, 362, 392-393). The Data Flow diagram (lines 93-110) restates D7 (199-216). The Overview (33-40) restates Technical Scope and Value. D1's edge prose (123-126) repeats Test Cases 378-381, and D2's member prose (155) repeats 384-386.

Cut: keep each check once, in Test Cases or the walkthrough; delete the Data Flow diagram; delete the D1 and D2 edge prose that a Test Case line already covers. The help rule "one phrase starting with a capital and ending without a period" (line 224) rewrites every help string in eight modules. Plan 269 asks for the `cf` layout (260-slices.the-hub.md:266), not capitalization, so delete the rule.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The door-version refusal tells a new client to upgrade itself

D6 (line 195) says a client and hub on different sides of the release "refuse each other with the upgrade message, as 260 built." The client always appends "Upgrade this client: `uv tool install --force amoeba-ai`" (`call.py:76` and `:89`), even when the hub is the older one. The hub's own message says which side is which (`hub/calls.py:149`). A client at door 5 talking to a hub still at door 4 is told to upgrade itself, and running the command again does not help. The architecture's order (hub first, walkthrough line 271) makes this less likely, but the design claims both directions work and has no test for this one. Make the message name the side that is behind, and add a test line: "A client at door 5 against a hub at door 4 says to upgrade the hub."

Reviewer: haiku-xhigh, run 2

### [CONCERN] The gather's failure order is contradicted within the design

D7 (line 212) says `open_runs` "has already been made when the working-directory lookup fails." Test case line 390 says that same failure gives "`ContextForgeError` after `sq` returns, and no hub part runs." The code's docstring (`src/amoeba/wiring_gather.py:7`) states the invariant the test repeats, which this design breaks. D7 also does not say whether the stage-two lookups still start after a failed working-directory lookup. Choose one behavior. Either the `open_runs` read stays before the lookup and the test line changes, or it moves after and D7 changes. Say which for stage two.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The members view drops default rules on a joined machine, though the hub sends them

D2 (line 155) says the default-entries line is "left out on a joined machine, which does not hold that config." `members_view` runs in the hub part, reads the hub's config, and returns `rules_paths` for default members (`list_registry.py:208`). A joined client already has the entries in its reply, and `list members` prints `default (CLAUDE.md, AGENTS.md)` today. The design would hide data the reply carries and would need a joined-machine check in a renderer that D1 keeps free of I/O (line 124). Print the entries from the reply.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The new age and "up" columns use the client's clock, against the architecture's "the hub's clock is the clock"

The Live sessions table has "Up" and "Last beat," and the Requests table has "Age." The renderer's `now` is `datetime.now(UTC)` on the client (`src/amoeba/cli/commands.py:225`), and `how_long` computes from it (`cli/render/sessions.py:46-47`). The architecture says ages and heartbeats use the hub's time (line 65), and that a stale row is judged against the hub's clock (line 209). The design does not say which clock the new columns use. State whether the hub supplies "now" in the status document, or why the client clock is acceptable.

Reviewer: haiku-xhigh, run 2

### [NOTE] The scope source is named as `here_entry`

Description: `here_entry` (src/amoeba/operations/status.py:142-156) gives the Here line, not the scope. The scope rule is `resolve_scope` (status.py:117-139), which also rejects an unknown `--program`. Name `resolve_scope`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The help mechanism for hidden and aliased commands is missing

Description: The three internal commands are not hidden today: src/amoeba/cli/wake_command.py:53-56, resume_command.py:18-22 and stand_in_command.py:84-89 set `help="internal: ..."`. The design needs a named mechanism (`help=argparse.SUPPRESS` or a helper flag). `rm` has an alias, `remove` (src/amoeba/cli/registration_arguments.py:181), which the Commands listing must handle. "Exit codes do not change: no command is still a usage error, exit 2" (line 226) reads as if no command is a usage error; say what exit 2 covers.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two citations are off

Description: `wiring_gather.py` is `src/amoeba/wiring_gather.py`, not under `operations/`. Line 195 quotes `DOOR_VERSION`'s rule as "raised when the call format changes"; the comment in src/amoeba/wire/times.py:12 reads "call format or a time changes."

Reviewer: haiku-xhigh, run 1

### [NOTE] The Program column and scope titles need `result.programs` passed to the renderers

Description: The status renderers receive a flattened member list (`_others` and `sessions_section`, src/amoeba/cli/render/waiting.py:164-181 and sessions.py:27). The Program column (line 151) and the scope titles (lines 160, 164) need the program list. Say how it reaches the renderers.

Reviewer: haiku-xhigh, run 1

### [NOTE] The empty-table behavior is left open

Description: The Test Case says the section "is left out, or the view prints its `No ...` line." Choose one per view. `list members` already prints `No members.` (src/amoeba/cli/render/registry.py:38, 68-70).

Reviewer: haiku-xhigh, run 1

### [NOTE] Section headings already use the bold-cyan tone

Description: `Tone.HEADING` is bold cyan (src/amoeba/cli/render/style.py:26), and every section heading uses it (waiting.py:129-130). Line 85 says headers are bold cyan and titles bold, so section headings change color. State that, since docs/cli-contract.md:25 documents the current colors.

Reviewer: haiku-xhigh, run 1

### [NOTE] The architecture's latency statement is not restated

Description: The architecture states a latency form for CLI calls (260-arch.the-hub.md:290: "A whole-on-hub CLI call is a `cf` call plus one round trip"), and `status` and `list` touch that path. Restate the form here, with the 2.0 s target as a measured figure.

Reviewer: haiku-xhigh, run 1

### [PASS] Plan 269's scope is covered, except the programs-column ownership

Description: Tables, section titles, the behind line, bare `list` as the members view, the concurrent gather, the help layout, `-j` for other commands, the door bump and `docs/cli-contract.md` each appear in the design and match 260-slices.the-hub.md:260-284. Only line 62 departs.

Reviewer: haiku-xhigh, run 1

### [PASS] Every field the new tables show is in the `status` document

Description: Checked against src/amoeba/operations/status_models.py (`UnplacedRunEntry`, `RunEntry`, `RequestEntry`, `SessionEntry`, `HereEntry`), status_machine_models.py (`MachineRunLine`, `MachineEntry`) and list_registry.py (`MemberRow`, `CheckoutRow`). The status document needs no new field.

Reviewer: haiku-xhigh, run 1

### [PASS] The gather's call sequence and count match the code

Description: Today the order is `cf get` for the working directory (src/amoeba/wiring_gather.py:92), the `open_runs` read (line 96), the `sq` listing (src/amoeba/operations/run_gather.py:79), then one `cf get` per open run's directory, with the working directory looked up again (run_gather.py:156-175). That gives seven calls, as D7 says. The reuse the design proposes removes one.

Reviewer: haiku-xhigh, run 1

### [NOTE] The baseline differs from the plan's measurement

The design says `status` is about 3.1 s today. Plan line 265 gives 3.5 s for the same day. The design does not say why the numbers differ. Reconcile them, since walkthrough step 9 (line 364) compares against 3.1 s.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two quotes attributed to the slice plan are no longer in it

D7 says the plan said "in well under half the time" and "in about the time of the slowest" call. Neither phrase is in the plan now. Plan line 265 says "the listing plus one lookup," and line 270 says "about two thirds of the time." Delete the paragraph or quote the current text.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 9 is a post-release step that waits on the PM's machine

Step 9 needs the PM's machine after the release. The project's rule is that no development step waits on real-world use. Step 7 already times the fixture, so step 9 can be dropped.

Reviewer: haiku-xhigh, run 2

### [NOTE] The help rule and the new header tone go beyond what the plan asks

The rule that every help line starts with a capital and has no period rewrites every help string in the codebase, and the plan asks only for the layout. Keep the layout and drop the wording rule unless `cf` parity on wording is needed. Separately, D1's new header tone would be bold cyan, the same as the existing `Tone.HEADING` (`cli/render/style.py:26`). Reuse that tone.

Reviewer: haiku-xhigh, run 2

### [NOTE] Architecture line 49 is about member lookups, and the run-directory lookups are a different case

Architecture line 49 says a client asks `cf` only about its own directory. D7 keeps per-run-directory `cf get` calls. Those are for Squadron's runs on this machine, not member lookups, but the design does not say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `status --all` flag must stay out of the request document

The flag only changes the text. The `status` parser has only `--program` today (`src/amoeba/cli/parser.py:94-102`). If `--all` enters the request document, the byte-for-byte `-j` check can break. Say that the flag is a render option, not part of the request.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 24022 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 161
- Tokens — prompt / cached / cache write / completion / reasoning: 17317465 / 16645116 / 672169 / 340015 / not computed
- Duration: 1521.0 s
- Cost: $2.09
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Resolved 20261130 in `269-slice.readable-status-and-list.md`; the architecture (`260-arch.the-hub.md`) was amended for F001.

- F001 (bare `list` against the architecture): changed. The architecture gains a row in "Changes to earlier decisions", a clause on "Daily use does not change", and every line that said `list` shows requests, questions, sessions or runs now says `status`. The design's scope lists the amendment.
- F002 (prune): changed. Bare `list` prunes in the after-step like every other call; State Management and the operator walkthrough say so, and a Test Case covers it.
- F003 (`list` titles from rows): changed. Bare `list`'s document carries `programs`, the ids in scope with empty ones included, and uses `status`'s rule on it; the subject views are titled from the `--program` argument. Walkthrough step 4 now uses a two-program fixture. Two Test Cases added.
- F004 (lookup-failed runs): changed. A run whose lookup failed keeps its own lines in plain `status`, with `amoeba status` as the command; D6's text list and the operator walkthrough name the pointer. Test Case added.
- F005 (byte-for-byte after the bump): changed. The requirement names `hub_door_version` as the one value that differs and says the fixture's sessions are written at `DOOR_VERSION`.
- F006 (concurrent gather): changed. D7 is now an ordered list: the distinct set is built on the main thread, the budget starts when the lookups are submitted, a raising main thread cancels what has not started and awaits the pool, and the worker count is an argument so the budget test runs with one. The `open_runs` step now follows the working-directory lookup, so `test_a_failing_cf_raises_before_any_hub_call` stays true. Test Cases added for two runs in one directory and a refused `open_runs`.
- F007 (tests not named): changed. Development Approach names the test files each step changes, and the claim that each step leaves the suite passing is removed.
- F008 (`settled` narrowed by scope): changed. The filter is dropped; `settled` keeps today's `--program` filter. The Test Case is reversed.
- F009 (table primitive): changed. D1 gives the signature with `paint` and `wrap_last`, the continuation rule, the width of the prose column and its minimum, and says a table with a path is as wide as its longest path.
- F010 (reply type): changed. D5 names `DefaultListView`, says a rejection is a rejected `StatusResult`, and lists what each reader of `ListResult` does; the component table lists those modules.
- F011 (documents and docstrings): changed. `docs/store-contract.md` and the three docstrings are in Technical Scope.
- F012 (267 programs column): changed. The exclusion is replaced by both cases: 269 builds the Program column, and shows every program of a member if 267 has merged first.
- F013 (walkthrough step 9): changed. Removed.
- F014 (plan quotations and baseline): changed. The paragraph quoting the plan is deleted; Value says the 3.1 s is this design's trace and the plan's 3.5 s the PM's run.
- F015 (overweight): changed. The Data Flow diagram is deleted, the Overview is cut to one paragraph, Functional Requirements now point at the walkthrough and Test Cases, the D1 and D2 edge prose that a Test Case covers is removed, and the help capitalization rule is deleted (the help mock shows today's lines).
- F016 (refusal tells a new client to upgrade itself): changed. D6 makes the client's refusal name the side that is behind, `client/call.py` is in the component table, and the Test Case covers both directions. The integration requirement it replaces is removed.
- F017 (failure order): changed, with F006. A failed working-directory lookup raises before `open_runs` and before any run-directory lookup; the Test Case matches.
- F018 (default rules on a joined machine): changed. The line is printed from the rows' `rules_paths` on every machine. Test Case added.
- F019 (client clock): changed. D2 states that the age columns are display only, worked out as today from the printing machine's clock, and that staleness and expiry are judged on the hub.
- F020 (note, scope source): changed. D5 names `resolve_scope`.
- F021 (note, help mechanism): the exit 2 sentence is reworded. Nothing added for the hiding mechanism or the `rm` alias.
- F022 (note, citations): changed. The path reads `amoeba/wiring_gather.py` and the `DOOR_VERSION` rule is quoted whole.
- F023 (note, `result.programs` to the renderers): no change.
- F024 (note, empty table): changed. The Test Case says which form each kind of view takes.
- F025 (note, heading tone): changed. Section titles keep their tones; the table header tone is bold, not bold cyan.
- F026 (note, latency statement): no change.
- F027, F028, F029 (pass): no change.
- F030 (note, baseline): changed, with F014.
- F031 (note, plan quotes): changed, with F014.
- F032 (note, step 9): changed, with F013.
- F033 (note, help rule and header tone): changed, with F015 and F025.
- F034 (note, architecture line 49): no change.
- F035 (note, `--all` out of the request): changed. D6 says the flag is a render option of the CLI, not a field of the request.
