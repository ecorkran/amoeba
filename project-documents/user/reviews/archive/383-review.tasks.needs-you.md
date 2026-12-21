---
docType: review
layer: project
reviewType: tasks
slice: needs-you
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/383-tasks.needs-you.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261220
dateUpdated: 20261220
reviewedSha: f1b69e8a4f87e0dcef08bd592ba481515693b162
reviewedBlob: 7e950193e159e706aa57dd2e77d2c2012c5f982c
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 81
injected:
  - key: input
    path: "project-documents/user/tasks/383-tasks.needs-you.md"
    chars: 42393
    sha256: 5ef224d8e666506282e82b53063fdf640e296c020edd302f8c25ed9f771a466d
    whole: true
  - key: against
    path: "project-documents/user/slices/383-slice.needs-you.md"
    chars: 40425
    sha256: 87adb9d3f386d18de24479d1f72e1ba5a5bee16670445120c21abe4019db6b7e
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/wire/times.py"
  - "src/amoeba/operations/resume_timing.py"
  - "src/amoeba/operations/steps/limits.py"
  - "src/amoeba/store/schema/008_waiting_on_request.sql"
  - "src/amoeba/store/schema/004_answer_via.sql"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/operations/dismiss.py"
  - "src/amoeba/store/question_closing.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/store/machine_runs.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/steps/work.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/operations/status_runs.py"
  - "src/amoeba/operations/pause_observed.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/store/work.py"
  - "src/amoeba/cli/render/commands.py"
  - ".github/workflows/ci.yml"
  - "src/amoeba/operations/work_start.py"
  - "src/amoeba/config/user_config.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/mcp/server.py"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep class Door|CLI = |MCP = |PAGE in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/vocabulary.py"
  - "grep DOOR_VERSION|EXPECTED_SCHEMA_VERSION|MAX_WORK_PER_CLAIM|CALL_BOUND_SECONDS|RUN_POLL_TIMEOUT_SECONDS|CF_GET_TIMEOUT_SECONDS|RUNS_GATHER_SECONDS|GATHER_WORKERS|RUNS_DOCUMENT_MAX_BYTES in /Users/manta/source/repos/manta/amoeba/src"
  - "grep sqlite_sequence|starts_exhausted|def empty_records|REFERENCES answers|answers\\(seq\\)|answers \\(seq\\) in /Users/manta/source/repos/manta/amoeba"
  - "grep REFERENCES|CREATE TRIGGER|AUTOINCREMENT in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep answers in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep answers|sqlite_sequence|DELETE FROM in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep def _parse_via|def _by_machine|def record_answer|def dismiss|def add_pm_answer|transaction\\.acting|\\.acting\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def |acting = transaction\\.acting|transaction\\.acting\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/questions.py"
  - "grep ^def |acting in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/machine_runs.py"
  - "grep ClientValues|class ClientValues|via in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served.py"
  - "grep WRITING_STEPS|STEP_CALLS|class Step\\b|class Step\\(|keeps_result|needs_config|writes:|writes= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\.writes\\b|writes in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^class |^def |^    [A-Z_]+ = |^[A-Z_]+: Final|^[A-Z_]+ =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_runs.py"
  - "grep class PauseClass|^    [A-Z_]+ = \"|class RunFileUnreadable|RUN_FILE_UNREADABLE|^def classify_pause in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep ^class |^def |^[A-Z_]+ ?[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/models_work.py"
  - "grep def run_facts_needed in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^class |^    [a-z_]+: |^def |^[A-Z_]+: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/run_list.py"
  - "grep ^class |^    [a-z_]+: |^def |^[A-Z_]+: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/runs_document.py"
  - "grep ^class |^    [a-z_]+: |^def |^[A-Z_]+: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/run_file.py"
  - "grep def remove_machine|def machine_removed|def _close|DELETE FROM|UPDATE questions|machine_removed|question_machine in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def (_fate|sweep_scope|apply_sweep|judge_in|sweep_candidates_on_machine|latest_rows_by_run|open_questions|programs_of|resume_work|dead_claim_work|held_work|store_calling_runs|read_machines|start_claimed|_start_one|run_after_step|place_runs|checkouts_on_machine|waiting_live_sessions|waiting_questions\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_models.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/runs.py"
  - "grep class StatusResult|class MachineEntry|hub_door_version|machines:|class StatusMachine|class StatusResult in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "list_files tests/{test_json_unchanged_269.py,user_configs.py,process_containment.py,test_contract_docs.py,test_page_fixtures.py,test_protocol.py,test_times.py,test_parser_names.py,test_served.py,test_tools.py,test_step_machinery.py,test_door_steps_load.py,test_door_load.py,work_support.py,test_session_calls.py\u2026 in ."
  - "list_files {tests/live/pause/asks_unsettled_question.yaml,tests/fixtures/squadron/**,tests/browser/**,tests/load/**,page/package.json,page/fixtures/full.json,docs/*.md,scripts/update_live.py,src/amoeba/cli/view_local.py,src/amoeba/hub/view_calls.py,src/amoeba/operations/page_calls.py,src/amoeba/cli/record_said\u2026 in ."
  - "list_files tests/**/{test_protocol.py,test_times.py,test_parser_names.py,test_served.py,test_tools.py,test_step_machinery.py,test_work_waiting.py,test_claim_work.py,test_waiting.py,test_user_config.py,presence_rig.py,test_schema_holds_no_mirrored_state.py,test_vocabulary_pinning.py,test_session_calls.py,work_s\u2026 in ."
  - "list_files {.github/workflows/*.yml,.github/workflows/*.yaml,page/**/package.json,page/fixtures/*.json,page/src/data/*} in ."
  - "grep load|pytest|browser|live|marker|-m  in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep testpaths|markers|addopts|load|live|browser in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep ci\\.yml|workflow|GitHub Actions|CI job|in CI|playwright install|chromium|pnpm test|tests/load|tests/browser in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep def _record_failed_start|def _log_failed_handle_pause|def report_claim|report_claim|report_problem|report_claimed_at|last_called_at in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def add_missing_keys|def load_config|CLI_ONLY_COMMANDS\\s*[:=]|joined|def _require|REQUIRED_KEYS|view_sign_in_hours|def load_user_config|class UserConfig in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _pause_of|machines\\b.*column|answers.*columns|COLUMNS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep add_missing_keys|view_sign_in_hours|CLI_ONLY_COMMANDS|def load_config\\b|def load_config\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep missing_keys|add_missing|CLI_ONLY_COMMANDS\\s*[:=]|class ToolSpec|READ_ADVICE\\s*[:=]|takes_directory|IN_PROCESS|def load_config|TOP_LEVEL_KEYS\\s*[:=]|class ServedOperation in /Users/manta/source/repos/manta/amoeba"
  - "grep answering_wait_seconds|UserConfig\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep UserConfig\\(|UserConfig\\.model_validate|user_config_from_text|def user_config|answering_wait_seconds in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"answers\"|\"machines\"|answers\\b.*=|machines\\b.*=\\s*\\(|via|Door in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep config|machine|column|COLUMNS|machines|answers|CREATE TABLE|schema in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/presence_rig.py"
  - "grep class AnswerRequest|class ClientValues|def run_answer|def gather_answer|CALL_ORDER\\s*[:=]|^CALL_ORDER|class DismissRequest|run_dismiss|OperationName.DISMISS: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep complete slice|slice 2[0-9][0-9] in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "grep def migrate|MIGRATIONS|up_to|through|cut|def _migrations|NUMBERED|\\.sql in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/migrations.py"
  - "grep def two_machine|two_machine_hub|two-machine|def two_machines|two_machine in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def two_machine_hub|def test_clients|^def two_ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep NoActingMachineError|Waiting on you|Paused, not handled|Unplaced runs|Other runs|WAITING_ON_YOU|UNPLACED|PAUSED_NOT_HANDLED|render_waiting|is_unhandled|unplaced_section|other_runs_section in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep MAX_CALL_BYTES\\s*[:=]|MAX_CALL_BYTES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep NOTHING_NEEDS_YOU|Waiting on you|Paused, not handled|Unplaced runs|listed=False|cli_only=|work_waiting\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep instructions|INSTRUCTIONS in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep \"--resume\"|--resume|runs prune|\"prune\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep runs prune|runs list --all|runs wait|sq runs in /Users/manta/source/repos/manta/amoeba"
  - "grep CREATE (VIEW|INDEX|UNIQUE INDEX) in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
sectionsInDocument: 21
sectionsCovered: 21
effort: xhigh
turns: 82
promptTokens: 10043831
cachedTokens: 9745119
cacheWriteTokens: 298614
completionTokens: 182539
durationSeconds: 740.7
costUsd: 1.126362
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The `answers` rebuild writes `sqlite_sequence` back with `INSERT OR REPLACE` after the copy, leaving two rows"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:84"
  - id: F002
    severity: concern
    category: correctness
    summary: "`claim_report` cannot check the interval it is given"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:146"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Paused runs are never added to the read that `status` and the operation share"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:200"
  - id: F004
    severity: concern
    category: architecture
    summary: "`status_command` stays in the CLI renderer, so the operation layer would import from it"
    location: "src/amoeba/cli/render/commands.py:81"
  - id: F005
    severity: concern
    category: agent-surface
    summary: "The MCP `INSTRUCTIONS` still send the PM to `status` for what needs them"
    location: "src/amoeba/mcp/server.py:68"
  - id: F006
    severity: concern
    category: exits
    summary: "Some paused runs have no command in the list that clears them"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:213"
  - id: F007
    severity: concern
    category: verification
    summary: "`sq runs prune` and the other `sq` forms are not checked against Squadron"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:191"
  - id: F008
    severity: concern
    category: proportionality
    summary: "11.2 packs several independent rules into one item, and section 16 is the same shape"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:213"
  - id: F009
    severity: concern
    category: privacy
    summary: "The fixture plan would commit a real run file from the PM's machine"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:121"
  - id: F010
    severity: concern
    category: coverage
    summary: "The Test Case \"Ctrl-C leaves that run going\" is not tested, and 19.2 defers coverage gaps to the end"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:265"
  - id: F011
    severity: concern
    category: ci
    summary: "The load case has no named CI gate, and its cadence is undefined"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:286"
  - id: F012
    severity: note
    category: docs
    summary: "Two code facts name the wrong place or the wrong slice"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:56"
  - id: F013
    severity: note
    category: docs
    summary: "Three references to existing code are misplaced"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:87"
  - id: F014
    severity: note
    category: config
    summary: "3.1 leaves out the joined-machine exemption that the design states"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:113"
  - id: F015
    severity: note
    category: spec
    summary: "4.2 omits the 4 KB limit and the defaults for the new fields"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:126"
  - id: F016
    severity: note
    category: coverage
    summary: "The three-start hand-off in D1 already exists, and no test in 10.3 covers how it reaches the list"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:206"
  - id: F017
    severity: note
    category: commits
    summary: "Sections 5 to 8 go without a commit marker"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:134"
  - id: F018
    severity: note
    category: tests
    summary: "1.1 assumes a migration cut-off that `migrate` does not have"
    location: "src/amoeba/store/migrations.py:121"
  - id: F019
    severity: note
    category: coverage
    summary: "12.3's machine-naming line has no CLI test"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:228"
  - id: F020
    severity: note
    category: spec
    summary: "14.2 does not say how dismiss is called from the page"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:250"
  - id: F021
    severity: pass
    category: verified
    summary: "The 5.2 bound is 43 + 90 + 43 = 176, below the minimum of 180"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:139"
  - id: F022
    severity: pass
    category: verified
    summary: "Dismissing a question whose answer waits on its machine works, so D1's exit holds"
    location: "src/amoeba/store/question_closing.py:100"
  - id: F023
    severity: pass
    category: verified
    summary: "`hub rm` already closes waiting questions and marks their answers `not_delivered`"
    location: "src/amoeba/store/machine_removal.py:4"
  - id: F024
    severity: pass
    category: verified
    summary: "`gather_runs` calls `open_runs` on the calling thread while the listing runs"
    location: "src/amoeba/operations/run_gather.py:104"
---

# Review: tasks — slice 383

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The `answers` rebuild writes `sqlite_sequence` back with `INSERT OR REPLACE` after the copy, leaving two rows

Line 84 writes the value back "as the larger of it and the highest copied seq", so the write-back comes after the copy. Copying rows with explicit `seq` values already creates the `answers` row in `sqlite_sequence`. That table is defined as `CREATE TABLE sqlite_sequence(name,seq)` with no unique key on `name`, so `INSERT OR REPLACE` cannot replace the row and adds a second `answers` row. The sequence SQLite reads back is then not reliably the highest, and an answer number can repeat, which design line 359 forbids. Use `UPDATE ... WHERE name = 'answers'` after the copy, or write the value before the copy, and say which name applies before and after `RENAME`. Not executed here (Bash disabled). `empty_records` (`src/amoeba/store/adoption.py:177`) deletes rows only, so the emptied-store test in 1.3 can pass.

### [CONCERN] `claim_report` cannot check the interval it is given

6.1 defines `report_due(transaction, machine_id, now, seconds)` (line 145) and says `claim_report` sets the claim "only while `report_due` still holds". But `claim_report(transaction, machine_id, claim_id, now)` has no `seconds`, and 6.2 gives it no other way to read `machine_report_seconds`. Add the parameter, and say the caller passes `config.machine_report_seconds`.

### [CONCERN] Paused runs are never added to the read that `status` and the operation share

10.2 makes `needs_you_in` the one definition `status` also calls, and it covers questions, refused resumes, sessions and waiting work. Design line 109 says the read returns the entries in order. Paused runs come only in 11.2, which creates `operations/needs_you_runs.py` (line 213) without saying that `needs_you_in` must call it. As written, 11's tests can pass against the runs module while `needs_you` and `status` list no paused runs. Name the call in 11.2 and state that 11.3's tests go through `needs_you`.

### [CONCERN] `status_command` stays in the CLI renderer, so the operation layer would import from it

9.2 moves `answer_command`, `dismiss_command` and `handle_pause_command` to `operations/shown_commands.py`, then says the needs-you runs reuse `status_command` for an unplaced run whose lookup failed. `status_command` stays in `cli/render/commands.py`, so `operations/` would import the CLI renderer. Design line 94 says the builders the entries need move so the operation can give the text. Move `status_command` too, with the `ALL_FLAG` and `JSON_FLAG` it uses. The moved builders also need `ANSWER_PLACEHOLDER` and `REASON_PLACEHOLDER` (`commands.py:20-21`), which 9.2 does not name.

### [CONCERN] The MCP `INSTRUCTIONS` still send the PM to `status` for what needs them

The project rule makes each MCP server's `instructions` the place for cross-tool guidance. `INSTRUCTIONS` says "What needs the PM: `status`. Its listing gives the `run_id` ... and the question key for `answer`." 12.2 (line 227) only gives the new tool a description. Once `needs_you` exists, this guidance should point to it, and `status` should be described as the scope view. Add this to 12.2.

### [CONCERN] Some paused runs have no command in the list that clears them

D2 (design lines 170–171) and 11.2 list `other_checkpoint` and `no_question_text` runs with `sq run --resume` only. A run that stops again on each resume, for example at a usage limit, comes back after every resume with no way out in the list. The operator walkthrough row for an old paused run the PM does not want (design line 530) relies on `sq runs prune <run> --yes`, which the list never shows for these kinds. Either show `prune_run_command` on these entries alongside the resume, or change the walkthrough. The design's own rule is that every state has an exit.

### [CONCERN] `sq runs prune` and the other `sq` forms are not checked against Squadron

The design rules ask that other tools' commands be verified when a task is written. The repo runs `sq runs list --json --all` (`src/amoeba/upstream/squadron/run_list.py:31-32`) and `sq run --resume`, and nothing in `src/`, `tests/`, `docs/` or `scripts/` runs `sq runs prune`. 9.2's `prune_run_command`, and the cleanup in 19.1 and design step 8, depend on its arguments and on `--yes` removing runs rather than listing them. Run `sq runs prune --help` and record the result under 9.2 before the command is shown to the PM. Not run here (Bash disabled).

### [CONCERN] 11.2 packs several independent rules into one item, and section 16 is the same shape

11.2 is one bullet holding D2's first table with its commands, the unplaced-run table, the `text` rule, the `stopped_because` rule, the `problem` rule and the `checkpoint_kind` rule. Split it into (a) judging placed runs row by row, (b) unplaced runs with their commands, and (c) the text, reason and problem fields. Section 16 (line 270, effort 4, five items) should split the list (16.1–16.2) from the forms and session page (16.3–16.4).

### [CONCERN] The fixture plan would commit a real run file from the PM's machine

4.1 copies a run file from the PM's Mac into `tests/fixtures/squadron/`, replacing only the home path. A run file carries params, the working directory and the question text, which can name the PM's projects. `tests/` is part of the source archive built by `uv build`. Make the generated `sq` run (line 122) the only route, or name what is removed from the copy and check it before committing.

### [CONCERN] The Test Case "Ctrl-C leaves that run going" is not tested, and 19.2 defers coverage gaps to the end

Design line 485 has two halves: an answer resumes its run, and Ctrl-C ends the command "and leaves that run going". 15.2 tests the first with a fake spawner and asserts exit 0 and no thread left. It does not assert that the spawned child was left running, for example that the fake child received no signal. Add that assertion. 19.2 (line 309) says to add the test "if one is missing", which leaves coverage checks to the last step. Each Test Case should name its test now.

### [CONCERN] The load case has no named CI gate, and its cadence is undefined

17.2 adds a case to `tests/load/test_door_load.py`. CI runs a bare `uv run pytest` (`.github/workflows/ci.yml:40`), and `pyproject.toml:72` ignores only `tests/live`, so the file is collected. 380's task 12.1 pins that `Tests` step with `tests/test_ci_gates_load.py`. The gate exists but this file does not state it, and the project rule says CI gating is not left implicit. Add one line naming the step and the pin. The task also says "each once per cycle of the test's own cadence" without defining a cadence. Say which clock the test advances, and that the report interval is `machine_report_seconds`.

### [NOTE] Two code facts name the wrong place or the wrong slice

`CF_GET_TIMEOUT_SECONDS` is defined in `src/amoeba/upstream/context_forge/project_of.py:28`, not in `deps.py`; `RUN_POLL_TIMEOUT_SECONDS` is defined in `src/amoeba/operations/resume_timing.py:16`, and `deps.py` only imports it. Line 61 says `two_machine_hub` "comes with 380", but it is already defined in `tests/hub_fixture.py:385` and used by existing CLI and hub tests, so 8.3, 12.4 and 17.1 can use it now. The 5.2 arithmetic is unaffected.

### [NOTE] Three references to existing code are misplaced

1.2 names `tests/mcp_server/presence_rig.py` as a column-list pin; it has no column list and builds its config from the `user_config()` helper. The real pin is `tests/store/test_schema_holds_no_mirrored_state.py:23`, where each new `machines` column needs a reason. 3.2 (line 114) says `add_missing_keys` adds the key; that function is `scripts/update_live.py:223` and wraps `fill_missing_keys` (`src/amoeba/config/starter.py:103`), which `amoeba init` calls (`src/amoeba/cli/init_command.py:80`). 12.2 (line 227) places `ToolSpec` in `mcp/tools.py`; it is defined in `src/amoeba/mcp/tool_spec.py:37`.

### [NOTE] 3.1 leaves out the joined-machine exemption that the design states

D6 (design line 241) makes the key required for a hub and for a machine with no hub, and not for a joined machine. 3.1 says only "a required whole number". Joined machines do not read their own `config.yaml` (`src/amoeba/cli/init_command.py:68`), so nothing breaks today. An implementer who makes `init` add the key on every machine would change a joined one, so say the exemption in 3.1.

### [NOTE] 4.2 omits the 4 KB limit and the defaults for the new fields

Design line 188 cuts `stopped_because` to 4 KB with `cut_to_bound`. 4.2 says only "cut by `cut_to_bound`", and `cut_to_bound(text)` takes no limit (`src/amoeba/upstream/bounded_text.py:8`), so the limit has to be applied by the caller. Also say the new fields default to `None` on `RunFacts` and `ListedCheckpoint` (`src/amoeba/upstream/squadron/run_list.py:41`), or every existing construction breaks.

### [NOTE] The three-start hand-off in D1 already exists, and no test in 10.3 covers how it reaches the list

Design line 157 says an answer that has used three starts becomes `refused` and its question waits as `starts_exhausted`. That is existing behaviour (`_refuse_resume` at `src/amoeba/operations/steps/work.py:119`, `_exhaust_start` at `:166`, limit `MAX_AUTOMATIC_STARTS` in `src/amoeba/operations/steps/limits.py:22`). The list reads it through 9.1, so no new code is needed. The move from `waiting_work` to a `refused_resume` or `question` entry is new visible behaviour, and 10.3 does not test it.

### [NOTE] Sections 5 to 8 go without a commit marker

Section 6 cannot commit alone: `_start_one` (`src/amoeba/operations/work_start.py:67`) has no case for a report item, so a handed-out item is dropped without error until 8.2. Section 5 (`gather_report_runs`) is complete and tested without the rest, so it can take its own marker.

### [NOTE] 1.1 assumes a migration cut-off that `migrate` does not have

`migrate(connection)` applies every numbered file; it has no cut-off. 1.1's "migrate with the list cut at 21" depends on the helper 382 builds for `schema_20.py`, which is not merged. Name that helper in 1.1.

### [NOTE] 12.3's machine-naming line has no CLI test

12.3 requires `Nothing needs you.` to name each machine that never reported or whose report cannot be read. 12.4 tests each kind's text and markup, not this line. Design line 462 is page-only, so 16.5 covers the page, but the CLI behaviour 12.3 asks for has no test. Add one assertion to 12.4.

### [NOTE] 14.2 does not say how dismiss is called from the page

14.2 names `run_served` with `ClientValues(via=Door.PAGE)` for `answer` and returns "`AnswerResult` or `DismissResult`", but not how dismiss runs. `dismiss` (`src/amoeba/operations/dismiss.py:66`) takes no `via` and no `ClientValues`. Say that dismiss is called directly inside the same `call_scope`, after the same `not_waiting` check.

### [PASS] The 5.2 bound is 43 + 90 + 43 = 176, below the minimum of 180

`CALL_BOUND_SECONDS` is 3 + 10 + 30 = 43 (`src/amoeba/wire/times.py:23`). `RUN_POLL_TIMEOUT_SECONDS` is 30 (`src/amoeba/operations/resume_timing.py:16`), so the overlap is max(30, 43) = 43. `RUNS_GATHER_SECONDS` (60) plus `CF_GET_TIMEOUT_SECONDS` (30) is 90. The test that derives the figure from constants is the right design, since any change to a constant moves it.

### [PASS] Dismissing a question whose answer waits on its machine works, so D1's exit holds

The `ANSWERED` branch of `dismiss_question` closes the question when the latest answer has no outcome and no resume has started, and marks the answer `not_delivered`. The `amoeba dismiss` exit on a `waiting_work` item therefore works without change.

### [PASS] `hub rm` already closes waiting questions and marks their answers `not_delivered`

Per the module docstring, removal closes waiting questions as `machine_removed`, marks answered ones `not_delivered`, and clears the machine on questions and wakes. The `hub rm` cases in 10.3 and 11.3 need no new mechanism for questions. Paused runs leave because `remove_machine` deletes the machine's `machine_runs` row (`src/amoeba/store/sql_machines.py:67-70`).

### [PASS] `gather_runs` calls `open_runs` on the calling thread while the listing runs

`open_runs()` runs after the caller's project lookup and before `listing.result()` at line 105. So 5.1's "called on the calling thread at once, while the listing runs" describes the existing shape, and `gather_report_runs` only drops the lookup.

### Run Digest

- Response length: 36676 chars
- Response is newline-free: no
- Tool calls made: 81
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 82
- Tokens — prompt / cached / cache write / completion / reasoning: 10043831 / 9745119 / 298614 / 182539 / not computed
- Duration: 740.7 s
- Cost: $1.13 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24
