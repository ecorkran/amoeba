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
reviewedSha: d3e5d5b8b7663ba6e82fdee501f137ffce46f182
reviewedBlob: 315f16d1409ffcc9c42b3fcf14bfce3974f32d15
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 53
injected:
  - key: input
    path: "project-documents/user/slices/385-slice.what-amoeba-knows.md"
    chars: 28728
    sha256: 28d3c1e58ccc5f6923b6d9b006a87c4dd73fca30cb99d2b744bba71577e9fbfc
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
  - "project-documents/user/slices/383-slice.needs-you.md"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/upstream/context_forge/target_read.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/list_registry.py"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "src/amoeba/wire/times.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/wiring.py"
searches:
  - "list_files **/store/schema/*.sql in ."
  - "list_files project-documents/user/slices/38*.md in ."
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*=|machine_report_seconds|default_rules_paths|def rules_choice|def read_committed_sources|def read_target|stderr_head|HUB_EMPTIED|COPY_RUNTIME_TABLES|WRITING_STEPS in ."
  - "grep EXPECTED_SCHEMA_VERSION\\s*=|DOOR_VERSION\\s*=|machine_report_seconds|def rules_choice|def read_committed_sources|def read_target|stderr_head|HUB_EMPTIED|COPY_RUNTIME_TABLES\\s*=|WRITING_STEPS\\s*=|STORE_TABLES\\s*= in src/amoeba"
  - "list_files project-documents/**/380-slices.hub-view.md in ."
  - "grep class SourceFile|class SourcesProblemKind|def output_head|CfRun\\s*=|def run_cf|def parse_git_date|class CfCallFailed|    text: str|    date: str|    member: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def output_head|^CfRun|OUTPUT_HEAD_CHARS\\s*[:=]|def run_cf|timeout=|def _run_once|CfCallFailed\\(|stdout\\s*\\+|stderr\\s*\\+|completed.stderr|completed.stdout in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge/cli_call.py"
  - "grep \"rules\"|_LIST_VIEWS|ALIAS|\"rule\"|\"members\"|\"standing\"|\"machines\"|\"programs\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "list_files src/amoeba/operations/list*.py in ."
  - "grep def acting_machine_id|def acting|class ActingOwner|class ActingMachine|def wake_command_of|def checkout_listing|def first_checkout_on|PAGE_CALLS|report_claim_id|machine_report_seconds|machine_runs|def owner_for|rules_claim_id in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/*page*.py in ."
  - "grep 385|what-amoeba-knows|What Amoeba knows|migration|schema in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep def acting_machine_id|class ActingOwner|def acting\\b|def acting_machine_name|def owner_for|raise .*owner in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep CREATE TABLE (IF NOT EXISTS )?(checkouts|machine_runs|machines|sessions)\\b|AUTOINCREMENT|CREATE TRIGGER|owner_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep matches no file|def select_rules|class RulesChoice|optional|entries|no rules|reads no rules|passages_max_chars|def rules_choice in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep DOOR_VERSION|door_version|WRITING_STEPS|STEP_CALLS|class Step|unknown step|not a known|malformed.*step|Step\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire"
  - "grep mirrored|def test_|TABLE|tables|STORE_TABLES|CREATE TABLE in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep machine_runs|machines\\.|\"[a-z_]+\": frozenset|report|cache|mirror in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep max_body|MAX_BODY|content.length|Content-Length|MAX_REQUEST|request_bytes|too large|413 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_CALL_BYTES\\s*[:=]|MAX_CALL_BYTES\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep STEP_CALLS|WRITING_STEPS|len\\(|== \\d+|steps in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "grep ListSubject|SUBJECT_ALIASES|\"dependencies\"|'dependencies'|\"standing\", \"machines\"|\\bsubject\\b.*choices|choices=.*machines in /Users/manta/source/repos/manta/amoeba"
  - "grep delete_machine_runs|DELETE_MACHINE_RUNS|DELETE FROM machines|def remove_machine|def delete_machine|load_user_config|UserConfig\\.load|read_config_file|def load_config in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep checkout_id|wake_command|CREATE TABLE checkouts|ALTER TABLE checkouts in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "list_files page/**/package.json in ."
  - "list_files {tests/load/test_door_steps_load.py,tests/operations/work_support.py,tests/hub/test_session_calls.py,tests/store/seed_all.py,tests/laptop_home.py,tests/hub/test_adopt.py,tests/hub/test_adoption_load.py,tests/test_contract_docs.py,tests/store/test_store_tables.py,tests/store/test_schema.py,docs/cli-c\u2026 in ."
  - "grep Walk|walk|PAGE|page|hub rm|hub empty|withdraw|\"said\"|--depends-on|--rules in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep EXPECTED_SCHEMA_VERSION\\b.*=|\"--rules\"|\"--depends-on\"|\"--member\"|\"withdraw\"|\"said\"|\"empty\"|\"rm\"|\"--lite\"|\"--name\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep machine_runs|put_machine_runs|machine_report|fresh|STEP_CALLS|timing|STEP_MODELS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep load config|load_config|config_path|joined|does not load|not load in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep load_config\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def _needs_config|NEEDS_CONFIG|needs_config in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep stderr_head|output_head|git_read\\(|GitReadResult\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep matches no file|rules.*exist|no such|does not exist|must exist|rules_paths.*missing in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep dev:fixtures|PAGE_CALLS|ActingOwner|act_as_owner|#/|/view/#|two calls|two reads|migration|0(19|2[0-4])_|Machines|read-only|read only in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep OperationName\\.LIST:|LIST:\\s|needs_config=True|importlinter|import-linter|forbidden|\\[tool\\.importlinter|layers in /Users/manta/source/repos/manta/amoeba"
  - "grep programs|subject|PAGE_CALLS|list in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/382-slice.agents-board.md"
  - "grep rules|rules_paths|matches|exists|validate in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/add.py"
  - "grep _LIST_VIEWS|ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED|len\\(STORE_TABLES\\)|STORE_TABLES ==|== \\(\\s*$ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"--program\"|\"--member\"|\"--text\"|\"--all\"|def _standing|def standing_arguments|STANDING in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/registration_arguments.py"
  - "grep STANDING|\"standing\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
sectionsInDocument: 33
sectionsCovered: 22
sectionsNotCovered:
  - "Architecture"
  - "Technical Decisions"
  - "D1 \u2014 The rules files are a subject of `list`"
  - "D2 \u2014 The files are found by the code that reads them for an answer"
  - "D3 \u2014 The rules go in a step of their own, beside the runs"
  - "D4 \u2014 No rules text leaves the machine"
  - "D5 \u2014 One row for each machine, apart from its runs"
  - "D6 \u2014 `list members` for the owner has no \"here\""
  - "D7 \u2014 The door version stays 9"
  - "Provides to Other Slices"
  - "Consumes from Other Slices"
effort: xhigh
turns: 54
promptTokens: 4692286
cachedTokens: 4424189
cacheWriteTokens: 268041
completionTokens: 173441
durationSeconds: 729.6
costUsd: 0.803703
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: integration
    summary: "The page cannot join rules to checkouts as written"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:106"
  - id: F002
    severity: concern
    category: integration
    summary: "`list programs` has no PAGE_CALLS entry"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:93"
  - id: F003
    severity: concern
    category: sequencing
    summary: "The migration number and prerequisites contradict the plan's build order"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:67"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F004
    severity: concern
    category: sequencing
    summary: "The page needs 382's shell, which is not declared"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:6-8"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F005
    severity: concern
    category: consistency
    summary: "The design changes 383's stated contract for the report"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:150"
  - id: F006
    severity: concern
    category: under-specification
    summary: "`max_chars` is undefined, and the design uses two different limits"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:102"
  - id: F007
    severity: concern
    category: under-specification
    summary: "The second thread has no defined path on a machine with no hub"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:100"
  - id: F008
    severity: concern
    category: consistency
    summary: "A member in no program cannot be seen, though the design promises it"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:39"
  - id: F009
    severity: concern
    category: verification
    summary: "Test Cases omit behaviour the design already decides"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:393"
  - id: F010
    severity: note
    category: consistency
    summary: "The new columns need a reason in the no-mirrored-state test"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:229"
  - id: F011
    severity: note
    category: integration
    summary: "`hub rm` needs the delete in `remove_machine`"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:83"
  - id: F012
    severity: note
    category: consistency
    summary: "D7 overstates \"no existing result changes\""
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:190"
  - id: F013
    severity: note
    category: alignment
    summary: "A premise is cited to 381 D8 but says less than the design needs"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:150"
  - id: F014
    severity: note
    category: verification
    summary: "One walkthrough row has no way on, and \"No dead end found\" is overstated"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:449"
  - id: F015
    severity: note
    category: sequencing
    summary: "A 383 machine on a 385 hub claims rules it cannot send"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:441"
  - id: F016
    severity: note
    category: under-specification
    summary: "A checkout that fails after its commit is known shows no commit"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:139"
  - id: F017
    severity: note
    category: proportionality
    summary: "The load case restates values and adds a second load case"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:303"
  - id: F018
    severity: note
    category: under-specification
    summary: "The 512 KB limit has no stated reason"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:172"
  - id: F019
    severity: pass
    category: verification
    summary: "The gather's time budget and signatures work as described"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:145"
  - id: F020
    severity: pass
    category: verification
    summary: "Checkout ids are never reused"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:170"
---

# Review: slice — slice 385

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The page cannot join rules to checkouts as written

Line 106 says the page "puts the rows together by member and checkout id", and line 183 says it works from `checkouts` in `list members`. But `list members` has no checkout id. `CheckoutRow` holds only `machine`, `path`, `cf_project_id` and `wake_command` (`src/amoeba/operations/list_registry.py:78-84`). `list rules` rows carry `checkout_id`, `member_id`, `machine` and `path` (lines 210-211). The page can join on member, machine and path, which both results carry. Adding `checkout_id` to `CheckoutRow` would change an existing result's shape, which line 190 rules out and 380's door rule forbids (`380-arch.hub-view.md:197`). A join in the page also sits against "Nothing is computed only in the page" (`380-arch.hub-view.md:57`). Name the join on member, machine and path, or have `list rules` return a complete row.

### [CONCERN] `list programs` has no PAGE_CALLS entry

The page posts `list` for `programs` (line 106). The PAGE_CALLS additions are `members`, `standing` and `rules` (line 93; line 310). 380 holds only `machines` and `sessions`, and refuses any other `list` subject as `not_served` (`380-slice.browser-door.md:206`). 382 posts only `machines` and `sessions` (`382-slice.agents-board.md:103`). The programs part therefore has no read. Add `programs` to the entries and to the walk at line 310.

### [CONCERN] The migration number and prerequisites contradict the plan's build order

The file and version are fixed as `024_machine_rules.sql` and `EXPECTED_SCHEMA_VERSION` 24 (lines 82 and 229). Line 67 says "schema 24 needs 019 to 023" and "If 385 is built before 384, it takes 023". 384 is planned as `023_activity_indexes.sql` (`384-slice.activity.md:87`). The plan says 385 "needs only 380 and 383 and can move later" (`380-slices.hub-view.md:146`, `:178`), but this design needs 381 to 384's migrations in place. Pick one build order and derive the number from it.

### [CONCERN] The page needs 382's shell, which is not declared

The frontmatter names 380 and 383 only, and the plan says 385 needs only those two. But the address `/view/#/known` is "added to 382's list" and the header links to it (line 257). The Machines section "is the board's, used again" (line 260). Both are 382's (`382-slice.agents-board.md:50`, `:178-181`). Declare 382 as a dependency, or say which shell parts 385 builds itself.

### [CONCERN] The design changes 383's stated contract for the report

Line 150 moves the rules into a second step, where 383 expected "its `machine_report` request to gain the rules files" (`383-slice.needs-you.md:335`). Line 154 adds a new reason for the report to be due. 383's Integration Requirements say "385 can add to the report with no change to when it is due or who sends it" (`383-slice.needs-you.md:374`). The two designs disagree. Amend 383 to match, or change 385, before either is built.

### [CONCERN] `max_chars` is undefined, and the design uses two different limits

The `rules_to_read` reply carries `max_chars` (line 200), which line 102 calls "the size limit". The reading function stops with `sources_too_large` once text exceeds the `max_chars` it is given (`src/amoeba/answering/source_reads.py:234-246`, `:296-301`). Answering passes `config.passages_max_chars` (`src/amoeba/operations/member_answering.py:69`, `src/amoeba/config/user_config.py:89`). The 512 KB cap in D5 (line 172) is a different limit, on the report's bytes. If the hub sends the 512 KB cap as `max_chars`, the list's too-large reasons diverge from answering, which line 135 says cannot happen. Name `passages_max_chars` in the reply and the gather.

### [CONCERN] The second thread has no defined path on a machine with no hub

D3 says a second thread "with its own connection to the hub" does the rules. A machine with no hub has no hub. It runs every operation in the command's own process (`380-arch.hub-view.md:79`), and walkthrough step 2 runs on exactly that path (lines 328-351). The design does not say the thread opens its own local store connection, runs the two steps in-process, or handles a busy store when two threads write. A hub-less machine is a supported mode (`380-arch.hub-view.md:39`). State the local path and the write contention.

### [CONCERN] A member in no program cannot be seen, though the design promises it

The Value says the PM can spot "a repo that is missing" (line 39). The walkthrough says a repo with no program "is under no program" and is fixed with `amoeba add` (line 443). But `members_view` walks programs only (`src/amoeba/operations/list_registry.py:196-208`), and `list rules` covers "each active member" (line 126). The "What is wrong" table (lines 265-272) has no row for this case. Plan line 139 asks for it, and `380-arch.hub-view.md:93` says a session whose member is in no program is still listed. Add a row, and say which read lists such members.

### [CONCERN] Test Cases omit behaviour the design already decides

Three decided behaviours need a Test Cases line each:
- A rules file that imports a missing file, with a reason naming the import (line 163, in prose). A renamed file is normal use.
- The hub unreachable when the report runs, so the claim lapses by its interval and no rules are sent (State table, line 117).
- Rules text over `passages_max_chars`, shown with the reason answering gives (line 141).

### [NOTE] The new columns need a reason in the no-mirrored-state test

`tests/store/test_schema_holds_no_mirrored_state.py` pins every column to a reason and asks whether it mirrors what Context Forge or Squadron says. `machine_rules.document` is a copy of git's facts, as `machine_runs.document` is a copy of Squadron's, and that test already pins it under `presence` (lines 258-261). Name the reason for `machines.rules_claim_id` and each `machine_rules` column, so the store contract matches.

### [NOTE] `hub rm` needs the delete in `remove_machine`

The Store row says the report is deleted "with the machine" through `sql_machines.py`. The deletion actually happens in `remove_machine` (`src/amoeba/store/machines.py:284-299`), which deletes each child table by explicit statement before the machine row. With the new foreign key, a missing delete there makes `hub rm` fail. Name `remove_machine` in the table.

### [NOTE] D7 overstates "no existing result changes"

D4 changes `stderr_head`, which answering puts into its decline text (`src/amoeba/answering/source_reads.py:111`). The text changes whenever a failed git call printed to stdout. It is harmless, but it is a change to an existing result.

### [NOTE] A premise is cited to 381 D8 but says less than the design needs

"A joined machine does not load its own config (as 381, D8)". 381 D8 (`381-slice.session-report.md:250`) says only that a joined machine needs no `session_silent_seconds` key. The code precedent is `src/amoeba/cli/commands.py:251-252`. Cite that.

### [NOTE] One walkthrough row has no way on, and "No dead end found" is overstated

"The rules of one machine stop being reported" points to the output file but gives no fix. The likely cause, per line 190, is an older hub refusing `rules_to_read`. The way on is to upgrade the hub. Name the causes and the fix, then drop "No dead end found" at line 452.

### [NOTE] A 383 machine on a 385 hub claims rules it cannot send

Door version 9 is shared by 383 and 385 (line 190), so an upgraded hub accepts a machine still on 383. Its rules come due at every interval, and it runs a report that sends runs and never rules, until it is upgraded. This is not wrong data, but it is unexpected. Add a row to the walkthrough, or make the rules due only for machines that can send them.

### [NOTE] A checkout that fails after its commit is known shows no commit

Line 139 promises the branch and commit on each row. On failure `read_committed_sources` returns only a `SourcesProblem` (`src/amoeba/answering/source_reads.py:250-264`), so a checkout that is too large shows `commit: null` although the commit was resolved (lines 203, 213). Say so, or carry the commit with the problem.

### [NOTE] The load case restates values and adds a second load case

Line 303 restates the 2.0 s and 3.0 s bounds. 383 names `MAX_TICK_SECONDS` and `MAX_GAP_SECONDS` for them (`383-slice.needs-you.md:360`). Reference the constants, and fold the rules reads into 383's load case rather than add another. Lines 263 and 326 restate 380's conventions, and lines 63 to 68 restate 380 and 383. Those can be cut to a reference.

### [NOTE] The 512 KB limit has no stated reason

The cap is justified only by a count of files. The real limit is the call size: the hub refuses any call over `MAX_CALL_BYTES`, 1 MiB (`src/amoeba/wire/protocol.py:122`). Say so, and say the cap leaves room for the call's envelope.

### [PASS] The gather's time budget and signatures work as described

`read_committed_sources` and `read_target` both take `run` and `timeout_seconds` (`src/amoeba/answering/source_reads.py:234-242`, `src/amoeba/upstream/context_forge/target_read.py:111-113`). `run_cf` passes `timeout=` to `run` (`src/amoeba/upstream/context_forge/cli_call.py:45-52`), so the capping wrapper works with no signature change. `slice_ref=None` reads no plan file (`source_reads.py:199`). `CALL_BOUND_SECONDS` is 43 (`src/amoeba/wire/times.py:23`), and 43 + 43 + 60 = 146 as line 152 says.

### [PASS] Checkout ids are never reused

`checkouts.checkout_id` is `INTEGER PRIMARY KEY AUTOINCREMENT` (`src/amoeba/store/schema/012_members_by_name.sql:30`), so an id is not reissued after `hub empty` deletes the rows. Line 170 holds.

### Run Digest

- Response length: 21323 chars
- Response is newline-free: no
- Tool calls made: 53
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 54
- Tokens — prompt / cached / cache write / completion / reasoning: 4692286 / 4424189 / 268041 / 173441 / not computed
- Duration: 729.6 s
- Cost: $0.80 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20
