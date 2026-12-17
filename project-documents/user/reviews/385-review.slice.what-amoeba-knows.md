---
docType: review
layer: project
reviewType: slice
slice: what-amoeba-knows
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/385-slice.what-amoeba-knows.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: 3ba2dd57762531d9d89146d0ac398c589397818c
reviewedBlob: c83c7fe37b1566eb7f4a6123dcf121723fc83832
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 72
injected:
  - key: input
    path: "project-documents/user/slices/385-slice.what-amoeba-knows.md"
    chars: 29871
    sha256: 7697f0fe90b709214316960ec7edf2fc487bbd6d4639ffea0845fc1e20efdc88
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 33681
    sha256: 4fd1e8735a677ddaeaeaa395c6424fba6886bcdecc8f9d71ef9dd68e8f3fe296
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/upstream/context_forge/target_read.py"
  - "src/amoeba/answering/source_reads.py"
  - "project-documents/user/slices/383-slice.needs-you.md"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/answering/passages.py"
  - "src/amoeba/wire/protocol.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/store/wakes.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/checkouts.py"
  - "src/amoeba/operations/member_answering.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wiring_door.py"
  - "tests/operations/test_served.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/answering/rule_imports.py"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "src/amoeba/hub/start.py"
  - "docs/hub-setup.md"
searches:
  - "list_files **/store/schema/*.sql in ."
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*=|stderr_head|def read_committed_sources|def read_target|class ActingOwner|WRITING_STEPS\\s*=|COPY_RUNTIME_TABLES\\s*=|STORE_TABLES\\s*=|HUB_EMPTIED|passages_max_chars|default_rules_paths|def rules_choice|def members_view|def _member_row in ."
  - "list_files project-documents/user/slices/38*.md in ."
  - "list_files project-documents/user/architecture/380*.md in ."
  - "grep 385|what-amoeba-knows|024|023|022|021|020|019|door version|DOOR in project-documents/user/architecture/380-slices.hub-view.md"
  - "grep migration|door version|DOOR_VERSION|machine_report_seconds|176|146|list rules|rules_to_read|machine_rules|superseded|report-machine|report_machine in project-documents/user/slices/383-slice.needs-you.md"
  - "grep EXPECTED_SCHEMA_VERSION|door_version|DOOR_VERSION|WRITING_STEPS|read_committed_sources|read_target|stderr_head|output_head in src"
  - "grep 176|\\b43\\b|lowest|highest|MAX_TICK|MAX_GAP|rules|timeout|seconds in project-documents/user/slices/383-slice.needs-you.md"
  - "grep def run_cf|def output_head|CfRun\\b.*=|class CfRun|timeout|stderr|stdout in src/amoeba/upstream/context_forge/cli_call.py"
  - "list_files src/amoeba/**/{page_calls,list_rules,list_view,served,served_types,list_registry,rules_document,rules_gather,models_rules,rules,models,dispatch,work,machine_runs,machine_rules,sql_machine_rules,sql_machines,report_machine_command,report_machine,wakes,adoption,migrations,protocol,times,render/rules,r\u2026 in ."
  - "grep EXPECTED_SCHEMA_VERSION|STORE_TABLES|COPY_RUNTIME|DOOR_VERSION:|DOOR_VERSION =|STEP_CALLS|WRITING_STEPS|class ServedResult|class OperationResult|class ListOutcome|_LIST_VIEWS|class SourceFile|changed_at in src/amoeba"
  - "grep stderr_head|machine_runs|DOOR_VERSION|STEP_CALLS|test_protocol|step_count|len\\(.*STEP in tests"
  - "grep class ListSubject|class ListRequest|DefaultListView\\b.*=|^type ServedResult|ServedResult\\s*=|OperationResult\\s*=|class ListOutcome|ListOutcome\\s*=|alias|ALIAS|def acting_machine_id|def wake_command_of|def first_checkout_on|def checkout_listing|class ActingOwner|ActingOwner in src/amoeba"
  - "grep PAGE_CALLS|ALL_NOT_ACCEPTED|def wake_command_of|def acting_machine_id|def first_checkout_on|def checkout_listing|class ServedResult|ServedResult =|OperationResult =|class OperationResult in src"
  - "grep \\b176\\b|\\b43\\b|TIMEOUT|timeout_seconds\\s*[=:]|def steps_for|timeout= in src/amoeba"
  - "grep \\b176\\b|machine_report_seconds|lowest|at least 1\\d\\d in project-documents"
  - "grep 180|86400|bound|floor|MAX_TICK|MAX_GAP|seconds in project-documents/user/slices/383-slice.needs-you.md"
  - "grep class LastReply|class DoorSteps|class LocalSteps|def __init__|self\\._.* = |threading|Lock\\( in src/amoeba/wiring_door.py"
  - "grep class LastReply|class SessionIdentity|class DoorSteps|class LocalSteps in src/amoeba"
  - "grep len\\(|STEP_CALLS|== \\d+|assert .*\\b(19|18|20)\\b in tests/wire/test_protocol.py"
  - "grep machine_runs|DELETE FROM machines|def remove_machine|def rm_machine|DELETE.*machines in src/amoeba"
  - "grep \\bunreachable\\b|\\.work\\b\\s*=|last\\.work|last\\.problem in src/amoeba"
  - "grep len\\(|== \\d{1,2}\\b|STEP_CALLS|ListSubject|SUBJECT_ALIASES|ALL_NOT_ACCEPTED|STORE_TABLES|COPY_RUNTIME|EXPECTED_SCHEMA|DOOR_VERSION|assert .* == \\{ in tests"
  - "list_files {page/package.json,tests/browser,docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/hub-setup.md,scripts/update_live.py,tests/laptop_home.py,tests/hub/test_adopt.py,tests/hub/test_adoption_load.py,tests/load/test_door_steps_load.py,tests/operations/work_support.py,tests/hub/test_ses\u2026 in ."
  - "grep \"--rules\"|\"--depends-on\"|\"--member\"|\"--text\"|\"withdraw\"|\"view\"|\"--sign-out-all\"|\"--all\"|\"rule\" in src/amoeba/cli"
  - "grep backup|Go back a version|def restore|\"restore\" in docs/hub-setup.md"
  - "grep AMOEBA_HOME|XDG_STATE_HOME|def logs_dir|logs_dir\\s*=|\"logs\"|/ \"logs\"|withdraw in src/amoeba"
  - "grep mkstemp|tempfile|NamedTemporaryFile|scratch|pickle|\\.write_text|write\\( in src/amoeba/operations/list_registry.py"
  - "grep OperationName\\.VIEW|\"view\"|VIEW\\s*= in src/amoeba"
  - "grep stderr_head|stderr_head= in tests"
  - "grep f\"|f' in src/amoeba/answering/source_reads.py"
  - "grep def follow_imports|def read_file|def select_rules|decode|UnicodeDecodeError|\\.text\\b|errors= in src/amoeba/answering"
  - "grep def rule_imports|re\\.compile|_IMPORT|def _resolve|not found|is not|problem|SourcesProblem\\( in src/amoeba/answering/import_follow.py"
  - "grep rule_imports|IMPORT_PATTERN|_IMPORT_RE|re\\.compile in src/amoeba/answering"
  - "grep migration|Door version|door version|DOOR|schema|EXPECTED_SCHEMA_VERSION|\\b02[0-4]_ in project-documents/user/slices"
  - "grep migration `0\\d\\d|migration \\d\\d\\d|Door version|door version \\d|Door version \\d|version 8|version 9|`0\\d\\d_ in project-documents/user/slices"
  - "grep five seconds|5 seconds|every 5|5s|poll|every second|seconds while in project-documents/user/slices/382-slice.agents-board.md"
  - "grep MAX_BODY|max_body|body_limit|BODY_BYTES|Content-Length|content_length|MAX_REQUEST|max_request|too large|413 in src/amoeba"
  - "grep from amoeba\\.operations|import amoeba\\.operations in src/amoeba/hub"
  - "grep MAX_CALL_BYTES in src/amoeba"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|2\\.0 seconds|3\\.0 seconds|under 2|under 3 in project-documents/user/slices"
  - "grep \"machines\"|ListSubject|SUBJECT_ALIASES|\"standing\"|subject in tests"
  - "grep def acting\\(|class Acting|raise .*[Aa]cting|no acting|not acting in src/amoeba/store"
  - "grep checkout_id\\s+INTEGER|CREATE TABLE checkouts|AUTOINCREMENT in src/amoeba/store/schema"
  - "grep matches no file|rules entry in src/amoeba/answering"
  - "grep def gather_list|def _list_needs|subject|ListSubject|needs\\.runs|runs= in src/amoeba/wiring_gather.py"
  - "grep def gather_list|gather_list\\b|def needs_for|class Needs|HereKind\\.|list.*needs|needs.*list in src/amoeba"
  - "grep ^### D\\d|^## |failure|Failures in project-documents/user/slices/383-slice.needs-you.md"
  - "grep UNKNOWN_PROGRAM|MALFORMED\\b|\"unknown_program\"|\"malformed\" in src/amoeba/operations"
sectionsInDocument: 33
sectionsCovered: 25
sectionsNotCovered:
  - "D1 \u2014 The rules files are a subject of `list`"
  - "D2 \u2014 The files are found by the code that reads them for an answer"
  - "D3 \u2014 The rules go in a step of their own, beside the runs"
  - "D4 \u2014 No rules text leaves the machine"
  - "D5 \u2014 One row for each machine, apart from its runs"
  - "D6 \u2014 `list members` for the owner has no \"here\""
  - "D7 \u2014 The door version stays 9"
  - "Implementation Details"
effort: xhigh
turns: 73
promptTokens: 6285036
cachedTokens: 6016246
cacheWriteTokens: 268722
completionTokens: 172709
durationSeconds: 721.9
costUsd: 0.842684
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: testing
    summary: "Success criterion says \"exactly\" what an answering run reads, but plan and concept files are excluded"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:299"
  - id: F002
    severity: concern
    category: accuracy
    summary: "D3 gives a wrong reason for its design, citing 383 for a step 383 does not describe"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:154"
    conflictsWith: "project-documents/user/slices/383-slice.needs-you.md"
  - id: F003
    severity: concern
    category: accuracy
    summary: "Timing argument rests on a 176-second figure and a minimum interval that 383 does not state"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:158"
  - id: F004
    severity: concern
    category: consistency
    summary: "Two stored reports per machine, where 380 says one"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:171"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F005
    severity: concern
    category: scope
    summary: "A repo Amoeba does not know about is not shown, against the plan's Value"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:452"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F006
    severity: concern
    category: security
    summary: "An import token can carry rules text into a reason"
    location: "src/amoeba/answering/rule_imports.py:25"
  - id: F007
    severity: concern
    category: testing
    summary: "Schema-pinning test does not name the new claim column or the reason for the new table"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:313"
  - id: F008
    severity: concern
    category: contract
    summary: "Claim and due-time changes to 383 are not declared as an interface"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:11"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F009
    severity: concern
    category: under-specification
    summary: "Two states can apply to one row, and nothing orders them"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:223"
  - id: F010
    severity: concern
    category: walkthrough
    summary: "The `amoeba withdraw` command in the walkthrough fails as written"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:375"
  - id: F011
    severity: concern
    category: testing
    summary: "Two normal-use cases the design decides have no Test Cases line"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:143"
  - id: F012
    severity: concern
    category: error-handling
    summary: "Limits and refusals without a stated outcome"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:178"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Effort and mechanism count are well above the plan's sizing"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md#technical-decisions"
  - id: F014
    severity: note
    category: state
    summary: "The two report threads do not say which `LastReply` each gets"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:156"
  - id: F015
    severity: note
    category: consistency
    summary: "Load targets are typed again rather than referenced"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:309"
  - id: F016
    severity: note
    category: testing
    summary: "The hub going silent during `rules_to_read` has no test line"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:416"
  - id: F017
    severity: note
    category: accuracy
    summary: "The too-large reason says \"plan text\", which this list never reads"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:404"
  - id: F018
    severity: note
    category: accuracy
    summary: "The `changed_at` sentence contradicts itself"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:209"
  - id: F019
    severity: note
    category: walkthrough
    summary: "Walkthrough step 2 expects a result that no step produces"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:357"
  - id: F020
    severity: note
    category: scope
    summary: "Prerequisites are not in the repo yet"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:67"
  - id: F021
    severity: pass
    category: accuracy
    summary: "Code claims in D2, D4, D5 and D6 check out"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:149"
---

# Review: slice — slice 385

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Success criterion says "exactly" what an answering run reads, but plan and concept files are excluded

Line 299 requires a checkout's files to be "exactly those an answering run reads there", and a test compares the two. Line 59 excludes plan and concept files, and line 147 says an answering run adds them to its total. On any repo with plan files, a rules-only list cannot equal what an answering run reads. Restate the criterion as the rules files an answering run reads (imports and wildcards included), and have the test compare rules passages only, with plan and concept files left out on both sides.

### [CONCERN] D3 gives a wrong reason for its design, citing 383 for a step 383 does not describe

383 line 335 says "the same command also sends the rules files, in a step of its own", and its table at line 305 gives the `machine_report` request as `claim_id` and `runs`. So a separate step is what 383 describes, and D3's decision stands. The expectation that the report would "gain" the rules is the plan's wording (`project-documents/user/architecture/380-slices.hub-view.md:137`). D3 departs from that wording without saying so. Cite the plan and say the step departs from it, or drop the sentence.

### [CONCERN] Timing argument rests on a 176-second figure and a minimum interval that 383 does not state

The 146-second total checks out. `CALL_BOUND_SECONDS` is 43 (`src/amoeba/wire/times.py:23`, 30 + 3 + 10), so 43 + 60 + 43 = 146. But 383 as it now reads has no 176-second figure, no lower bound on `machine_report_seconds` (its line 235 has none), and no test that "works out both". The archived 383 review (`project-documents/user/reviews/383-review.slice.needs-you.md:265`) records that the 176 figure was a finding because it rested on timeouts the code lacked. The comparison "under the lowest `machine_report_seconds`" therefore has no source. State 385's own time limit and the minimum interval it assumes, or drop the comparison. Overlap is already handled: a late replacement answers `superseded` (line 162).

### [CONCERN] Two stored reports per machine, where 380 says one

380 line 137 says "The hub keeps one report per machine, the newest, as it keeps a machine's runs today." D5 keeps `machine_runs` and a new `machine_rules` row per machine, each with its own time, and rejects putting the rules in `machine_runs` (line 182). The rejection is reasoned, but it changes what 380 states, and 380's "Changes to earlier decisions" table does not list it. Add the change there, or explain how two rows still meet "one report per machine".

### [CONCERN] A repo Amoeba does not know about is not shown, against the plan's Value

The Value (line 41) says the PM can spot "a repo that is missing", and the plan says the same (`380-slices.hub-view.md:139`). The operator walkthrough at line 452 says such a repo "is not listed anywhere", with `amoeba add` in it as the way on. The page gives the PM no way to find that repo. Either narrow the Value to what the page does show (a member with no checkout, and a checkout whose directory is gone, which lines 407 and 453 already cover) and say the plan's wording is narrowed, or name what the page shows for an unregistered repo.

### [CONCERN] An import token can carry rules text into a reason

Line 169 says a reason naming a missing import "is a path, like the rest of the report". The code does not guarantee that. `_TOKEN` (`rule_imports.py:25`) takes any run of non-space after `@`, and `_is_import_path` (lines 45–50) keeps any token that ends in `.md` and does not start with `/` or `~`. `import_follow.py:105` then writes the token into the reason: `import @{written} in {path} matches no file`. Rules text with the shape `@something.md` therefore reaches the report. The leak test at line 306 puts markers only in file bodies, so it would not catch this. Add a marker in a missing import's name to that test, and either bound the quoted token or change the claim at line 169.

### [CONCERN] Schema-pinning test does not name the new claim column or the reason for the new table

`tests/store/test_schema_holds_no_mirrored_state.py` fails for any column without a reason (`COLUMN_REASONS`, line 23 on), and `docs/store-contract.md` must list the same columns under the same reasons. Line 313 names the file as "the table". It does not name `machines.rules_claim_id`, and it does not give a reason for `machine_rules.*`. `machine_rules.document` mirrors a machine's disk in the way `machine_runs.document` does, so it belongs under the `presence` reason. `machines.rules_claim_id` belongs under `ownership`, with the other `machines` columns. Name both so the test update is not guesswork.

### [CONCERN] Claim and due-time changes to 383 are not declared as an interface

383's claim sets `machines.report_claim_id` and `report_claimed_at` in one transaction (383 line 237), and its due rule reads "the newer of the machine's last report and its last claim" (line 235). 385 adds `machines.rules_claim_id`, written by the same `claim_work` (D3, lines 160–162), and a due rule that reads "its last claim" without naming the column. So 385 changes `claim_work` and `work_waiting`, which 383 defines. The frontmatter still says `interfaces: []` (line 11), Integration Points says the slice provides nothing (line 286), and the plan says 385 "Extends the machine report" (`380-slices.hub-view.md:147`). Name `report_claimed_at` and the 383 steps under "Consumes", and declare the extended report as the interface.

### [CONCERN] Two states can apply to one row, and nothing orders them

A checkout of a member set to read no rules is `no_rules` (line 226) and also `not_reported` (line 228) when it is in no report. The operation must return one state, and nothing says which. D1 (line 130) says the CLI and the page must say the same, so an order is needed. Adding a member that reads no rules, before its first report, is normal use. Add a precedence list and one test line. The other pairs do not overlap.

### [CONCERN] The `amoeba withdraw` command in the walkthrough fails as written

`src/amoeba/cli/parser.py:237` makes `--reason` required, so `amo withdraw 1` exits with argparse's "required" error. The operator table repeats the form at line 456 (`amoeba withdraw <number>`). Use `amo withdraw 1 --reason "test"` in step 4 and `amoeba withdraw <number> --reason <why>` in the table.

### [CONCERN] Two normal-use cases the design decides have no Test Cases line

(1) An uncommitted edit, or one on another branch, is not shown (line 143). The only check is the manual step at line 368. (2) A file named by an entry and also imported by another is read once and listed once (`read_committed_sources` checks `has_read`, `source_reads.py:256`). Neither is in Test Cases (lines 399–427). Add one line for each.

### [CONCERN] Limits and refusals without a stated outcome

(1) D5 says the document "is checked when it arrives" (line 174), but not what the hub does with an oversize document: the refusal code, the reply, and what the command writes to its output file. (2) Line 209 says the hub "refuses a text that is not a time with an offset", with no reply, no output text and no test. (3) The 60-second budget (line 149) is hit on every report if one checkout is slow, and the design gives no way out. The project rules require each limit to say what happens and each state to have an exit. Name the refusal codes and output text for (1) and (2), and for (3) name what the PM does. Add a test line for each refusal.

### [CONCERN] Effort and mechanism count are well above the plan's sizing

The plan sizes 385 at Relative Effort 2 and Risk Low (`380-slices.hub-view.md:148–149`). The design has seven decisions, a second thread and step, a table and migration, a claim column, a change to 383's due check, a 512 KB cap, a timeout wrapper, a five-read page part, and its own load case. Cuts that leave behavior unchanged:
- (a) "What the page says" (lines 271–278) restates the state table (223–229) and the marks (268).
- (b) Prerequisites (67–73) and Interfaces Required (76–78) restate 380–384.
- (c) The 120-bytes-per-file arithmetic (178) and the "(20261217)" measurement (149) are rationale, and a test line replaces them.
- (d) The separate load case (309) could be one more read in 383's shared load case, which is how 383 and 384 do it.
- (e) Each `list rules` row repeats `programs`, which `list members` already gives the page (217). Drop it unless the CLI text needs it.

A larger option: replace the per-call timeout rewrite (149) with a clock check before each checkout. The 146-second arithmetic (158) would then need redoing.

### [NOTE] The two report threads do not say which `LastReply` each gets

"Each thread opens its own `steps_for`" does not say what `last` it receives. `steps_for` takes a `LastReply` (`src/amoeba/wiring_door.py:76–84`), and `DoorSteps` writes into it (`wiring_steps.py:86–88`, `:145`). If both threads share one object, one thread's `unreachable` flag reaches the other's after-step check (`wiring_steps.py:187`). Nothing in this design runs an after-step in the report child, so there is no effect today. Say which object each thread gets.

### [NOTE] Load targets are typed again rather than referenced

The targets (2.0 s and 3.0 s) are repeated here. 384 gives them once, as `MAX_TICK_SECONDS` and `MAX_GAP_SECONDS` in `tests/load/door_load_support.py` (`384-slice.activity.md:386`). Name the constants. "Gap" is not defined either. Say what is measured between two reads.

### [NOTE] The hub going silent during `rules_to_read` has no test line

The failure cases cover the hub going silent during `machine_rules` (line 416), but not during `rules_to_read`. Line 156 gives the same handling ("fails into the output file and the next report does it again"), but it is written for store waits. Add one line for `rules_to_read`.

### [NOTE] The too-large reason says "plan text", which this list never reads

The answering run's reason reads "rules and plan text is at least N characters; the limit is M" (`src/amoeba/answering/source_reads.py:299–300`). This page reads no plan files, so the wording is wrong here. Line 404 says it is the same reason. Word the list's reason separately, or say that the wording is accepted.

### [NOTE] The `changed_at` sentence contradicts itself

The sentence says "a step's request holds no time field, and a test says so". But the `machine_rules` request does carry `changed_at` in each file, as line 209 also says. Probably "no time stamped by the hub" was meant. Reword it, and say what the test asserts.

### [NOTE] Walkthrough step 2 expects a result that no step produces

The expected result includes "A checkout registered after the first report says Not reported yet". No command in steps 2–4 registers a checkout after the first report. Add a step that does, or drop the sentence.

### [NOTE] Prerequisites are not in the repo yet

These are not in the repo yet: `ActingOwner` (no match in `src/`), `PAGE_CALLS` and `operations/page_calls.py`, `cli/report_machine_command.py`, `report_claim_id` and `machine_report_seconds` (383), the `page/` package and `tests/browser/` (380), and the `view` command. The repo is at schema 18 (`src/amoeba/store/migrations.py:25`) and door 7 (`src/amoeba/wire/times.py:13`). The design's numbers (024, door 9, schema 24) match the plan's order: 380 takes 019, 381 takes 020 and door 8, 382 takes 021, 383 takes 022 and door 9, 384 takes 023. The walkthrough cannot run until 380–384 land. Say so in Prerequisites.

### [PASS] Code claims in D2, D4, D5 and D6 check out

`read_target` and `read_committed_sources` already take the run and timeout the design passes, so no signature changes (`upstream/context_forge/target_read.py:111`, `answering/source_reads.py:234`). `run_cf` passes `timeout=` through the `run` callable (`cli_call.py:45–50`), so the wrapper at line 149 works. `stderr_head` uses stdout when it is non-empty (`git_read.py:149`, `cli_call.py:31–36`), so the fix at line 167 is a real change. In the adoption lists, `machine_runs` is `HUB_KEPT` and `HUB_EMPTIED` tables are emptied by `hub empty` (`store/adoption.py:34–73`). `checkouts.checkout_id` is `AUTOINCREMENT` (`012_members_by_name.sql:30`), so line 176 holds. The owner's null wake command is needed, because `wake_command_of` and `first_checkout_on` are acting-machine lookups (`store/wakes.py:155`, `store/checkouts.py:120`).

### Run Digest

- Response length: 26813 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 6285036 / 6016246 / 268722 / 172709 / not computed
- Duration: 721.9 s
- Cost: $0.84 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21

## Resolution

- Finding 1: changed. The criterion and its test now compare the rules files only, with the plan and concept files left out.
- Finding 2: changed. D3 now says that it departs from the plan's wording. 383's own line was amended in round 2, so it no longer held the expectation D3 cited.
- Finding 3: rejected. 383, D6 states both figures: the lowest value of `machine_report_seconds` is 180, the longest report is 176 seconds, and a test works that out from the constants.
- Finding 4: changed. The architecture now says that the hub keeps, for each machine, the newest report of its runs and the newest of its rules files, each with its own time.
- Finding 5: changed. The Value now says what the PM can do: miss a repo he expected in the list. Amoeba cannot name a repo it was never told of.
- Finding 6: changed. D4 now says that the name of a missing import is the one word of a file a report can hold, and the leak test covers a line with such an import.
- Finding 7: changed. The test list names `machines.rules_claim_id` under `ownership` and the columns of `machine_rules` under `presence`.
- Finding 8: changed. Integration Points names the claim's columns and the two functions of 383 that change, and D3 names `report_claimed_at`. `interfaces` stays empty, because it lists slices that depend on this one and there are none.
- Finding 9: changed. The states are in order and the first that fits is given. A test line covers `no_rules` before the first report.
- Finding 10: changed. Both places give `--reason`.
- Finding 11: changed. Two test lines added.
- Finding 12: changed. A document that is too long or malformed, a bad `changed_at` included, is refused as `malformed_call`, with a test line. A read that runs out of time names the call that timed out, and the operator walkthrough gives the way on.
- Finding 13: changed in part. Cut: the page's table of messages, the file arithmetic, the measurement, the separate load case and `programs` on each row. The plan's effort is now 3. The prerequisites stay, because earlier findings asked for them. The timeout on each call stays, because a check between checkouts would let one slow checkout pass the limit the timing rests on.
- Finding 14: no change. Nothing in the report command reads the flag, as the finding says.
- Finding 15: changed. The load case names the two constants beside the figures.
- Finding 16: no change. D3 gives the same handling for either call, and a test line covers the hub not answering.
- Finding 17: no change. The design says the reason is the one an answering run gives, and that wording is accepted.
- Finding 18: changed. The sentence now says what the existing test checks: the types of a request's fields.
- Finding 19: changed. The step now says which checkout may show it and why.
- Finding 20: no change. The prerequisites already name the slices that come first.
- Finding 21: no change needed (pass).
