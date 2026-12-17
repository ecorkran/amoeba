---
docType: review
layer: project
reviewType: slice
slice: what-amoeba-knows
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/385-slice.what-amoeba-knows.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: d5760909b136e594aeeb3b925adb2cbcba60487f
reviewedBlob: 54f216c4e1200c0ca694885899928c951020b2c6
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 77
injected:
  - key: input
    path: "project-documents/user/slices/385-slice.what-amoeba-knows.md"
    chars: 25652
    sha256: 46a401c8074649893ad202faab313a7eb2fd27d81e05743c8dabdde6a0393d78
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
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/operations/steps/models.py"
  - "src/amoeba/operations/steps/dispatch.py"
  - "src/amoeba/wire/protocol.py"
  - "tests/wire/test_protocol.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "src/amoeba/operations/steps/models_session.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/upstream/context_forge/target_read.py"
  - "src/amoeba/upstream/context_forge/cli_call.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/wakes.py"
  - "docs/cli-contract.md"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/member_answering.py"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/schema/014_sessions_across_machines.sql"
  - "src/amoeba/store/sql_machine_runs.py"
  - "src/amoeba/store/machine_runs.py"
  - "src/amoeba/store/sql_machines.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/served_types.py"
  - "src/amoeba/answering/rule_entries.py"
  - "project-documents/user/slices/383-slice.needs-you.md"
  - "tests/operations/test_step_machinery.py"
  - "tests/load/test_door_steps_load.py"
  - "src/amoeba/wiring_results.py"
searches:
  - "list_files **/{store/schema/*.sql,store/migrations.py,store/adoption.py,store/machine_runs.py,store/sql_machines.py,store/sql_machine_runs.py,store/wakes.py,store/machine_rules.py,store/sql_machine_rules.py,operations/rules_document.py,operations/rules_gather.py,operations/steps/models.py,operations/steps/disp\u2026 in ."
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*=|MAX_TICK_SECONDS\\s*=|MAX_GAP_SECONDS\\s*=|WRITING_STEPS\\s*=|HUB_EMPTIED|COPY_RUNTIME_TABLES|STORE_TABLES in ."
  - "grep EXPECTED_SCHEMA_VERSION\\s*=|DOOR_VERSION\\s*=|MAX_TICK_SECONDS\\s*=|MAX_GAP_SECONDS\\s*=|WRITING_STEPS\\s*=|HUB_EMPTIED\\s*=|COPY_RUNTIME_TABLES\\s*=|STORE_TABLES\\s*= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep door_version|DOOR|WRITING_STEPS|STEP_NAMES|class Step|= 9\\b|= 8\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire"
  - "grep default_rules_paths|passages_max_chars|def rules_choice|def read_committed_sources|def read_target|stderr_head|class GitReadResult|def members_view|class ActingOwner|PAGE_CALLS\\s*[:=]|WRITING_STEPS|UNKNOWN_ADVICE|\\bneeds_config\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep PAGE_CALLS|page_calls|ActingOwner|no caller|def members_view|checkouts in /Users/manta/source/repos/manta/amoeba"
  - "grep def output_head|def run_cf|timeout|CF_TIMEOUT|stderr_head in /Users/manta/source/repos/manta/amoeba/src"
  - "grep READ_TIMEOUT_SECONDS|RUN_POLL_TIMEOUT_SECONDS|BUSY_TIMEOUT_SECONDS|CF_TIMEOUT|= 30\\b|matches no file|sources_too_large|TOO_LARGE in /Users/manta/source/repos/manta/amoeba/src"
  - "grep PAGE_CALLS|page_calls|ActingOwner|ActingMachine|acting_machine_id in /Users/manta/source/repos/manta/amoeba"
  - "list_files page/**/*.{json,ts,tsx} in /Users/manta/source/repos/manta/amoeba"
  - "grep def wake_command_of|def first_checkout_on|def checkout_listing|def programs_of|def members_of in /Users/manta/source/repos/manta/amoeba/src"
  - "grep wake command|wake_command in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep secret|plain text in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep class SourceFile|class SelectedFile|class RulesChoice|def parse_git_date|def file_pieces|date:|def unreadable|class SourcesProblem\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep machine_runs|CREATE TABLE checkouts|checkout_id|owner_id.*TRIGGER|TRIGGER|AUTOINCREMENT in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep delete_machine_runs|DELETE_MACHINE|DELETE FROM machines|machine_runs|DELETE_MACHINE_RUNS|hub rm|def remove_machine|def rm_machine in /Users/manta/source/repos/manta/amoeba/src"
  - "grep 0(19|2[0-4])_[a-z_]+\\.sql|DOOR_VERSION|door version (is|stays|becomes|goes)|door version [0-9]|machine_report|report-machine|machine_report_seconds|EXPECTED_SCHEMA_VERSION|schema (version )?2[0-4] in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep STORE_TABLES|COPY_RUNTIME|EXPECTED_SCHEMA_VERSION|== 2[0-9]\\b|len\\(.*TABLES|machine_runs in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep machine_runs|STORE_TABLES|COPY_RUNTIME|holds \\[|EMPTIED|RECORD_TABLES in /Users/manta/source/repos/manta/amoeba"
  - "grep machine_runs|holds \\[|table in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep COPY_RUNTIME|HUB_EMPTIED|RECORD_TABLES|EMPTIED_TABLES|STORE_TABLES|DELETE_COPY_RUNTIME|record_counts in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ListSubject|subject|machines\\b.*members|\"list\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tools.py"
  - "grep ListSubject|MachinesView|MembersView|DependenciesView|ListOutcome|list_view in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _LIST_VIEWS|list_view_type|LIST_VIEWS in /Users/manta/source/repos/manta/amoeba"
  - "grep ListSubject|SUBJECT_ALIASES|\"machines\", \"members\"|subjects in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep stderr_head|GitReadResult\\(|exited 128|exited 1[^0-9]|fatal:|stdout=.*stderr|exited \\{|exited 2 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"--rules\"|\"--depends-on\"|\"--member\"|\"withdraw\"|\"view\"|\"--sign-out-all\"|\"empty\"|\"rm-machine\"|\"hub\"|\"--text\"|\"--program\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep \\[project.scripts\\]|amoeba\\s*=|^name\\s*= in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep withdraw in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep PAGE_CALLS|ActingOwner|refused|list.*members|rules in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep 385|what-amoeba-knows|What Amoeba knows|known in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep /view/#/|#/known|known in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/382-slice.agents-board.md"
  - "grep \"said_record\"|\"open_runs\"|SAID_RECORD|OPEN_RUNS\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep AMOEBA_HOME|XDG_STATE_HOME|XDG_CONFIG_HOME in /Users/manta/source/repos/manta/amoeba/src"
  - "grep backup in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep backup|set_aside|migrate\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep def open_state_store|def open_hub_store|migrate|backup in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/store_open.py"
  - "grep migrate\\(|pre-migration|def open\\(|create_if_missing|def open_state_store in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep STEP_CALLS|STEP_MODELS|WRITING_STEPS|len\\(.*STEP|== 19|== 17|== 18 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep foreign_keys|remove_machine\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
sectionsInDocument: 33
sectionsCovered: 31
sectionsNotCovered:
  - "Provides to Other Slices"
  - "Consumes from Other Slices"
effort: xhigh
turns: 78
promptTokens: 7060926
cachedTokens: 6777090
cacheWriteTokens: 283752
completionTokens: 160899
durationSeconds: 681.3
costUsd: 0.900404
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: fail
    category: architecture-boundary
    summary: "A signed-in browser receives every checkout's wake command through `list members`"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:184"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F002
    severity: concern
    category: state-exit
    summary: "A rules state that never refreshes while `status` runs"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:155"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F003
    severity: concern
    category: error-handling
    summary: "The 60-second shared budget can't be enforced with the current signatures"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:142"
  - id: F004
    severity: concern
    category: dependency
    summary: "The report's total time now exceeds 383's minimum interval"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:151"
    conflictsWith: "project-documents/user/slices/383-slice.needs-you.md"
  - id: F005
    severity: concern
    category: concurrency
    summary: "Rules are stored even when their claim is superseded"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:153"
    conflictsWith: "project-documents/user/slices/383-slice.needs-you.md"
  - id: F006
    severity: concern
    category: integration
    summary: "`list rules` would raise `KeyError` through the door, and two result unions are not named"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:89"
  - id: F007
    severity: concern
    category: under-specification
    summary: "Per-file `chars` is not defined and the reader does not supply it"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:202"
  - id: F008
    severity: concern
    category: architecture-boundary
    summary: "Health marks are computed only in the page, and not-reported rows have no CLI text"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:260-267"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F009
    severity: concern
    category: nfr
    summary: "The no-slowdown NFR is restated without figures, and the load case is inconsistent"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:297"
  - id: F010
    severity: concern
    category: test-coverage
    summary: "The test-update list omits a test that the new step list breaks"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:299-305"
  - id: F011
    severity: concern
    category: proportionality
    summary: "The separate table's stated reason does not hold"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:169"
  - id: F012
    severity: concern
    category: dependency
    summary: "The design measures against 384's load case but says 385 can come first"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:297"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F013
    severity: concern
    category: test-coverage
    summary: "An older hub's refusal of `rules_to_read` is decided in prose but has no test line"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:189"
  - id: F014
    severity: note
    category: data-model
    summary: "`hub rm` needs an explicit delete in `remove_machine`, which the design doesn't name"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:82"
  - id: F015
    severity: note
    category: contract-doc
    summary: "Contract rows that name `machine_runs` aren't listed for change"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:51"
  - id: F016
    severity: note
    category: integration
    summary: "The owner path needs a named branch point in `members_view`"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:182"
  - id: F017
    severity: note
    category: operator-walkthrough
    summary: "The upgrade walkthrough covers only the hub"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:430"
  - id: F018
    severity: note
    category: operator-walkthrough
    summary: "A walkthrough check depends on a registration no step performs"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:343"
  - id: F019
    severity: note
    category: test-coverage
    summary: "Test Cases omit the changed_at and 512 KB edge cases"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:387-407"
  - id: F020
    severity: note
    category: under-specification
    summary: "The migration number is conditional, and the component table fixes one value"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:81"
  - id: F021
    severity: note
    category: integration
    summary: "`/view/#/known` is a change to 382 that Integration Points doesn't list"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:253"
  - id: F022
    severity: note
    category: proportionality
    summary: "Some sections can be cut without losing a requirement"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:411"
  - id: F023
    severity: pass
    category: data-model
    summary: "The table kinds and the copy list match the code"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:166-177"
  - id: F024
    severity: pass
    category: error-handling
    summary: "The stderr claim in D4 is accurate"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:159-164"
  - id: F025
    severity: pass
    category: integration
    summary: "The reads D2 relies on exist and behave as described"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:132-140"
  - id: F026
    severity: pass
    category: dependency
    summary: "The migration chain and door version match the sibling slices"
    location: "project-documents/user/slices/385-slice.what-amoeba-knows.md:64-67"
---

# Review: slice — slice 385

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] A signed-in browser receives every checkout's wake command through `list members`

D6 says `checkouts` "holds each wake command, so a signed-in browser receives it." The parent says a browser sign-in "cannot reach wake commands, so it cannot start a command on any machine" (380-arch line 194). This slice adds `list members` to `PAGE_CALLS` (line 91), so the browser reaches it. The page needs only whether a checkout has a command, which the design itself says (line 184). Test case line 404 nulls only the member-level `wake_command`. The command text is also in each `checkouts[].wake_command` (`src/amoeba/operations/list_registry.py:238-244`), and no test covers that. Fix: for an `ActingOwner`, send no command text in `checkouts` (a boolean if the page needs one), and test every `checkouts[]` entry.

### [CONCERN] A rules state that never refreshes while `status` runs

Line 155 says `status` stores runs and not rules and puts off the next report, so rules are not read again while `status` runs more often than `machine_report_seconds`. 383 makes a report due when the newer of the last report and the last claim is one interval old, and says a `status` store counts as a report (383 lines 235, 239). Resetting the clock is right for runs, since `status` just gathered them. It is wrong for rules, which `status` does not read. During any stretch of frequent `status` calls, the rules never refresh, and nothing ends that state except a pause the design doesn't control. That breaks "every state has an exit", so "No dead end found" (line 441) is wrong. The parent says a machine reports its rules "when an `amoeba` command is run there" (380-arch line 51). Fix: give rules their own due time from `machine_rules.reported_at`, and test that frequent `status` calls still refresh rules within one interval.

### [CONCERN] The 60-second shared budget can't be enforced with the current signatures

Line 142 says each `cf` or `git` call gets the smaller of 30 s and what is left of a shared 60 s. `read_target` takes one `timeout_seconds` for its `cf` call (`src/amoeba/upstream/context_forge/target_read.py:111-113`). `read_committed_sources` takes one `timeout_seconds`, stored in `GitReads` and used for every git call it makes (`src/amoeba/answering/source_reads.py:95-101, 234-242`). One checkout's read makes several git calls: the commit, listings, existence checks, and two per file. Passing `min(30, remaining)` once per checkout lets each call wait that whole value, so a checkout can run far past its share, and test line 395 can't pass as written. Fix: pass a deadline (seconds left, as a function) through `GitReads` and `run_cf`. `READ_TIMEOUT_SECONDS` (`src/amoeba/operations/pause_context.py:61`) is the existing 30 s to reuse.

### [CONCERN] The report's total time now exceeds 383's minimum interval

Line 151 says the time one report may take "does not change". But the rules step now runs after the runs in the same command, with up to 60 s of reads (line 142). 383 says the longest report is 176 s and the lowest `machine_report_seconds` (180) is above it (383 line 241). With rules, the worst case is about 236 s. 383 makes a report due again one interval after its claim (line 237), so a healthy but slow child is followed by a second child that starts while the first is still reading rules. Fix: restate 383's bound with the rules budget and raise the minimum to match, or claim rules as their own item with their own interval.

### [CONCERN] Rules are stored even when their claim is superseded

Line 153 says the rules step runs "`superseded` included". 383 line 239 stores the report only while its claim is current, "so a slow child never replaces newer runs". `machine_rules` has no claim id and stores unconditionally, so an older child's read can replace a newer one. `reported_at` is the hub's store time, so the older read then looks fresh. Line 157's reason ("moments apart") does not hold, because a child can run about 236 s (see the finding above). Fix: send the claim id with `machine_rules` and store only while it is current, as 383's step does, and add a test where a superseded child's rules arrive last.

### [CONCERN] `list rules` would raise `KeyError` through the door, and two result unions are not named

The Read row names only `operations/served_types.py`. `served.py:272` looks up `_LIST_VIEWS[subject]` with no default (`_LIST_VIEWS` is at `src/amoeba/operations/served.py:257-263`). So a `rules` reply raises `KeyError` on every `amoeba list rules`, MCP call and page read. `src/amoeba/wiring_results.py:52-59` (`OperationResult`) and the `ServedResult` union (`src/amoeba/operations/served_types.py:48-69`) also need the new view type for the typecheck. Fix: add `served.py` and `wiring_results.py` to the Read row and name the view type.

### [CONCERN] Per-file `chars` is not defined and the reader does not supply it

Line 202 gives each file a `chars` value, and line 212 repeats it. `read_committed_sources` returns only the total (`CommittedSources.chars`, `src/amoeba/answering/source_reads.py:86-92`). `SourceFile` has no size (`src/amoeba/answering/passages.py:51-62`). The total counts what `file_pieces` adds after duplicate sections are dropped (`passages.py:158`). Per-file size could be the raw text length or the `file_pieces` count, and the two differ in the design's own case where `AGENTS.md` repeats `CLAUDE.md` (line 388). Then the per-file numbers don't sum to the total the limit counts. Fix: name the per-file count and the function that produces it.

### [CONCERN] Health marks are computed only in the page, and not-reported rows have no CLI text

"A member with no checkout" and "A member set to read no rules" are marked in the page only. `list rules` has one row per checkout (line 123), so a member with no checkout has no row, and the page derives the mark from an empty `checkouts` list. The parent says nothing is computed only in the page and the same operation from the CLI gives the same result (380-arch line 57). Also, line 221 prints one line per file, with the reason in place of files. A row with no files and no reason, which line 217 says means "Not reported yet", gets no CLI line at all. Fix: put each state in the operation, and give each state a CLI line.

### [CONCERN] The no-slowdown NFR is restated without figures, and the load case is inconsistent

Line 297 restates the NFR as the constant names. The figures are `MAX_TICK_SECONDS = 2.0` and `MAX_GAP_SECONDS = 3.0` (`tests/load/door_load_support.py:242-243`). The 383 review asked for this same restatement (`project-documents/user/reviews/383-review.slice.needs-you.md:316`). Line 297 has each page making the five reads "every second", but line 104 says every five seconds. The load case also doesn't size the rules documents, which can reach 512 KB per machine and are validated on each read (line 173). 383's load case sizes its reports at the limit (383-slice line 360). Fix: state 2.0 s and 3.0 s, one read rate, and the document size used.

### [CONCERN] The test-update list omits a test that the new step list breaks

`tests/load/test_door_steps_load.py:364` asserts `set(timings) == set(STEP_CALLS)`. Adding `rules_to_read` and `machine_rules` to `STEP_CALLS` fails that assertion unless the load test times both steps. Fix: add the file to the list and say both steps are timed.

### [CONCERN] The separate table's stated reason does not hold

D5 says the rules get their own table "because `status` replaces the runs without the rules." `PUT_MACHINE_RUNS` sets only `reported_at` and `document` on conflict (`src/amoeba/store/sql_machine_runs.py:8-12`), so rule columns on `machine_runs` would survive a `status` store. The real reason is that `hub empty` must drop rules with the checkouts but keep the machine's runs (`src/amoeba/store/adoption.py:55` and `:104`), and the design doesn't say so. The table costs a migration, a store module pair, a `STORE_TABLES` row, a `COPY_RUNTIME_TABLES` entry and the pins on lines 301-302. Fix: state the `hub empty` reason, and weigh two columns on `machine_runs` (plus an UPDATE in emptying) against the table. The parent's "one report per machine" (380-arch line 137) favours the columns.

### [CONCERN] The design measures against 384's load case but says 385 can come first

Line 297 relies on 384's load case. Line 66 says 385 may be built before 384. Prerequisites (lines 64-65) list only 380 and 383, as the slice plan does ("385 needs only 380 and 383 and can move later", 380-slices line 178). If 385 is built first, no such load case exists. Fix: list 384 as a prerequisite, or give this slice its own load case.

### [CONCERN] An older hub's refusal of `rules_to_read` is decided in prose but has no test line

D7 decides that a machine upgraded before its hub sends the runs, then stops at `rules_to_read`, with the refusal in its own output file. The walkthrough calls this normal ("A machine upgraded first", line 430). It is not in Test Cases. Fix: add one line: runs stored, `rules_to_read` refused, refusal in the output file.

### [NOTE] `hub rm` needs an explicit delete in `remove_machine`, which the design doesn't name

`remove_machine` (`src/amoeba/store/machines.py:284-300`) deletes each child table by name before `DELETE FROM machines`, and foreign keys are on (`src/amoeba/store/sql.py:20`). Without deleting `machine_rules` there, `hub rm` fails on the foreign key. Test line 406 would catch it. Fix: name `remove_machine` in the Store row.

### [NOTE] Contract rows that name `machine_runs` aren't listed for change

The design lists `docs/store-contract.md` and `docs/cli-contract.md` as changed, but not the rows that must also name `machine_rules`: `docs/store-contract.md:732` (`hub rm`), `:736` (adoption load), `:737` (`hub empty`), and `docs/cli-contract.md:1583`. Fix: list those rows.

### [NOTE] The owner path needs a named branch point in `members_view`

`_member_row` takes its caller from `acting_machine_id` (`src/amoeba/operations/list_registry.py:216-217, 228`), and `wake_command_of` does the same (`src/amoeba/store/wakes.py:159-161`). Both raise for an owner. 380 supplies the owner seam (`act_as_owner`, with `Transaction.acting` raising for `ActingOwner`; 380-slice lines 195-199). The design doesn't say which function branches on it. Fix: name the branch.

### [NOTE] The upgrade walkthrough covers only the hub

Line 225 says "the hub takes its usual backup first." `Store.open` runs `migrate` on every open (`src/amoeba/store/store.py:157`), so a no-hub installation migrates on its first command after upgrade. The walkthrough says nothing about that path or its backup. Fix: add the row.

### [NOTE] A walkthrough check depends on a registration no step performs

Line 343 says a checkout registered after the first report shows "Not reported yet". No step in the walkthrough registers one after the first report. Fix: add the step or drop the sentence.

### [NOTE] Test Cases omit the changed_at and 512 KB edge cases

Two decided behaviours have no test line: a `changed_at` that is not a time with an offset is refused (line 202), and a checkout that overflows the 512 KB limit is sent with no files and the overflow reason (line 173). Neither is normal use. Fix: one line each.

### [NOTE] The migration number is conditional, and the component table fixes one value

The component table says `024_machine_rules.sql` and `EXPECTED_SCHEMA_VERSION` 24. Line 66 says it takes `023` if 384 is built later. Fix: state the file name for the plan's order.

### [NOTE] `/view/#/known` is a change to 382 that Integration Points doesn't list

Line 253 requires the address in 382's list. 382's address list (`project-documents/user/slices/382-slice.agents-board.md:178-181`) has no such row, and Integration Points (lines 271-280) doesn't mention this change to 382. Fix: list it there.

### [NOTE] Some sections can be cut without losing a requirement

The Development Approach (lines 411-422) restates an order the task breakdown owns. The Verification Walkthrough (lines 308-383) and the Operator walkthrough (lines 424-441) overlap. The 512 KB overflow handling covers thousands of files, which normal use doesn't reach.

### [PASS] The table kinds and the copy list match the code

`STORE_TABLES` (`src/amoeba/store/adoption.py:39-63`) and `COPY_RUNTIME_TABLES` (`adoption.py:104`) are as the design describes. `machine_runs` is `HUB_KEPT` beside `machines`, and "beside `machine_runs`" is accurate. Checkout ids use `AUTOINCREMENT` (`src/amoeba/store/schema/012_members_by_name.sql:30`), so "never used twice" holds.

### [PASS] The stderr claim in D4 is accurate

`output_head` takes stdout if it is non-empty, else stderr (`src/amoeba/upstream/context_forge/cli_call.py:31-36`), and `git_read` sets `stderr_head` from it (`src/amoeba/upstream/git_read.py:149`). So a failed git call that prints file text to stdout does quote it. No existing test depends on stdout-first text; the failure fakes put text on stderr (`tests/operations/test_program_sources.py:291`).

### [PASS] The reads D2 relies on exist and behave as described

`read_target`, `read_committed_sources` (with `slice_ref=None`) and `rules_choice` exist. The reason texts "rules entry ... matches no file" and "no rules file found; tried: ..." match `src/amoeba/answering/rule_entries.py:65-70, 99-105`. An empty rules list gives no files and no reason, as Test Case line 391 says.

### [PASS] The migration chain and door version match the sibling slices

380 (019), 381 (020), 382 (021), 383 (022, door 9) and 384 (023, door unchanged) match the numbers at lines 66, 189 and 298. The store is at 18 today (`src/amoeba/store/migrations.py:25`), so 019 to 023 must land first, and the prerequisites say so.

### Run Digest

- Response length: 28819 chars
- Response is newline-free: no
- Tool calls made: 77
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 78
- Tokens — prompt / cached / cache write / completion / reasoning: 7060926 / 6777090 / 283752 / 160899 / not computed
- Duration: 681.3 s
- Cost: $0.90 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26
