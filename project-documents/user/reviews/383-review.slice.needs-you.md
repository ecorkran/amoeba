---
docType: review
layer: project
reviewType: slice
slice: needs-you
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/383-slice.needs-you.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: 4b0abcea1bc37ce8390ec6355e793c45bd891f02
reviewedBlob: 1d838f51690b9b58c5ee6b71fae532d41b7e9163
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 104
injected:
  - key: input
    path: "project-documents/user/slices/383-slice.needs-you.md"
    chars: 38934
    sha256: 3f5f801991fd7472f62feaf3acfd00235b08b6b14aa73711ec8da46ee28ac090
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 33430
    sha256: cfa6fd1a4fb723cdf39f7d2e3eb0272bacb7da6d070e538df00282228e8694c1
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/operations/status_runs.py"
  - "src/amoeba/operations/pause_class.py"
  - "src/amoeba/operations/question_judge.py"
  - "src/amoeba/operations/status_placement.py"
  - "src/amoeba/operations/runs_document.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/upstream/squadron/run_file.py"
  - "src/amoeba/upstream/bounded_text.py"
  - "src/amoeba/operations/run_lookups.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/operations/steps/work.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/store/machine_runs.py"
  - "src/amoeba/operations/steps/models_work.py"
  - "src/amoeba/store/schema/004_answer_via.sql"
  - "src/amoeba/store/schema/013_local_work.sql"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/store/answers.py"
  - "tests/store/test_vocabulary_pinning.py"
  - "src/amoeba/cli/render/commands.py"
  - "src/amoeba/cli/render/waiting.py"
  - "tests/test_json_unchanged_269.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/operations/work_start.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/cli/hub_init_command.py"
  - "src/amoeba/wiring.py"
  - "tests/live/pause/test_hook_live.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/operations/dismiss.py"
  - "src/amoeba/upstream/squadron/run_list.py"
  - "src/amoeba/operations/question_sweep_scope.py"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "tests/test_message_timing.py"
  - "src/amoeba/operations/steps/models.py"
  - "tests/load/test_door_steps_load.py"
  - "src/amoeba/operations/served_runners.py"
  - "src/amoeba/operations/deps.py"
  - "tests/fixtures/squadron/run_file_schema5.json"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/store/question_closing.py"
  - "tests/hub/sessions_support.py"
  - "tests/user_configs.py"
  - "src/amoeba/operations/steps/begin.py"
searches:
  - "grep def classify_pause|def judge_in|judge_in\\s*=|def run_gather|def _pause_of|def place_runs|PAGE_CALLS\\s*[:=]|def _parse_via|def owner_for|def claim_work|def work_waiting|EXPECTED_SCHEMA_VERSION\\s*=|def cut_to_bound|CALL_BOUND_SECONDS\\s*=|RUNS_GATHER_SECONDS\\s*=|CF_GET_TIMEOUT_SECONDS\\s*=|MAX_TICK_SECO\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/{status_runs,question_judge,run_gather,runs_document,run_list,run_file,place_runs,page_calls,view_calls,view_local,served,served_runners,served_types,vocabulary,times,protocol,work,models_work,machine_runs,names,shown_commands,commands,waiting,dispatch,status,status_models,questions,session_repor\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep REFERENCES answers|answers\\(seq\\)|REFERENCES \\w+\\(seq\\)|sqlite_sequence|STORE_TABLES\\s*[:=]|CALL_BOUND|STDERR_TAIL_LIMIT_BYTES\\s*[:=]|CF_GET_TIMEOUT_SECONDS\\s*[:=]|MAX_WORK_PER_CLAIM\\s*[:=]|LIST_TIMEOUT|RUNS_LIST|list_runs.*timeout|timeout.*=\\s*30|\\bDOOR_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep RUN_POLL_TIMEOUT_SECONDS\\s*[:=]|TABLE answers|REFERENCES answers|answers_owner|owner_required|AUTOINCREMENT|PRAGMA foreign_key|via in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "list_files tests/**/{test_vocabulary_pinning,test_schema,test_migrations,test_contract_docs,test_json_unchanged_269,test_times,test_protocol,test_parser_names,test_tools,test_served,test_session_calls,test_work_waiting,test_claim_work,test_waiting,work_support,presence_rig,user_configs,test_user_config}.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/slices/{380,381,382,384,385,386}*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep from amoeba\\.cli\\.render\\.commands|import commands|render\\.commands|Waiting on you|Paused, not handled|Unplaced runs|Nothing needs you|Other runs in /Users/manta/source/repos/manta/amoeba"
  - "grep from amoeba\\.cli\\.render\\.commands import|cli\\.render\\.waiting|render_waiting|WAITING_ON_YOU|PAUSED_NOT_HANDLED|UNPLACED|unplaced_section in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class RefusalCode|SERVED_OPERATIONS|WRITING_CALLS|UNKNOWN_ADVICE|RefusalCode\\.\\w+: \\d+|HTTP|status_code|class OperationName|def cli_name|NEEDS|ANSWER = |DISMISS = |SESSION_TICK = |CLAIM_WORK|machine_report|report_machine in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep notify_poll_seconds|session_stale_seconds|answering_wait_seconds|prune_after_days|class UserConfig|class NotAuthorizedItem|STARTER|starter|def load_config|def config_text|PRESENT|required_keys|missing_file in /Users/manta/source/repos/manta/amoeba/src"
  - "grep after_call\\(|run_after_step\\(|def after_call|after_command|after_step in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {tests/live/pause/asks_unsettled_question.yaml,scripts/update_live.py,page/package.json,tests/browser,docs/hub-setup.md,docs/squadron-hook.md} in /Users/manta/source/repos/manta/amoeba"
  - "grep Go back a version|restore|--no-pause-hook|--run-id|runs prune|\"--resume\"|'--resume'|\\.squadron\\.toml|cf init|--lite|project rm|sign-out-all|notify_poll|\\bview\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep no-pause-hook|--run-id|\\.squadron\\.toml|on_pause_command|\"prune\"|'prune'|\"--resume\"|--resume|--yes|cf\\\", \\\"project|\\\"project\\\", \\\"rm\\\"|\\\"--lite\\\"|--lite in /Users/manta/source/repos/manta/amoeba"
  - "grep Go back a version|^## |restore in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep asks_unsettled_question|def .*restore|\\\"restore\\\"|'restore'|add_argument\\(\\s*\\\"(backup|restore)|project\\\", \\\"rm\\\"|\\\"rm\\\", \\\"--yes\\\" in /Users/manta/source/repos/manta/amoeba"
  - "grep reason in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/run_list.py"
  - "grep acting|record_answer|def dismiss|CLOSED|reopen|NoActingMachine|acting_machine_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep class ActingMachine|class ActingOwner|def acting_machine_id|def acting_machine_name|owner_id: int|def machines_called|class MachineCalled|last_called in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep ON answers|INDEX .* ON answers|REFERENCES questions|FOREIGN KEY in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep def worst_case_seconds|WORST|OperationName\\.\\w+:|for name in OperationName|class .*Bound in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_messages.py"
  - "grep machines|report_claim|answers|table_info|columns|LAST_RELEASE in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema.py"
  - "grep LAST_RELEASE_THAT_MOVES_STATE in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OperationName|for name in|worst in /Users/manta/source/repos/manta/amoeba/tests/test_message_timing.py"
  - "grep 019|020|021|022|[Dd]oor version|DOOR_VERSION|door 8|door 9|version 8|version 9|migration in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep 019_|020_|021_|migration 0|DOOR_VERSION|door version|[Dd]oor 8|[Dd]oor 9|version is 8|version 8|EXPECTED_SCHEMA|schema 2[01]|\\b0(19|20|21|22)\\b in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep 019_|020_|021_|migration 0|DOOR_VERSION|door version|[Dd]oor 8|version is 8|\\b0(19|20|21)\\b|EXPECTED_SCHEMA in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/382-slice.agents-board.md"
  - "grep 383|needs-you|Needs you|needs you|385|rules file in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep WRITING_STEPS|STEP_CALLS|STEP_MODELS|keeps_result|class Step\\b|writes: bool|needs_config: bool in /Users/manta/source/repos/manta/amoeba"
  - "grep STEP_FUNCTIONS|^def |\"open_runs\"|OPEN_RUNS|\"claim_work\"|\"session_end\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/dispatch.py"
  - "grep Door\\.(CLI|MCP)|for door in Door|in Door\\b|Door\\]|\\{Door|dict\\[Door|Door:|via in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def _step_documents|STEP_CALLS|def _timed in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_steps_load.py"
  - "grep def default_deps|load_user_config|UserConfig\\.load|read_user_config|user_config\\(|def load_config|config_for_after|ConfigError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def _check_without_store|DOOR_VERSION|door_version !=|!= door_version|RUN_POLL_TIMEOUT_SECONDS\\s*[:=]|AFTER_STEP_BOUND_SECONDS\\s*[:=]|MAX_AUTOMATIC_STARTS\\s*[:=]|CALL_BOUND|machine.*behind|upgrade in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep action_results|completed_steps|awaits_human|\"step\"\\s*:|interactive_checkpoint in /Users/manta/source/repos/manta/amoeba"
  - "grep reason in /Users/manta/source/repos/manta/amoeba/tests/fake_sq.py"
  - "grep completed_steps|action_results|\"reason\"|\"step\"|awaits_human|\"error\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/squadron"
  - "grep def classify_run_only|OTHER_CHECKPOINT|NO_QUESTION_TEXT|AGENT|agent_question|QUESTION|kind ==|is AGENT|CheckpointKind|return None in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pause_observed.py"
  - "grep extra=|extra\\s*=|model_config|forbid|ignore in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep notify_poll_seconds|session_heartbeat_seconds|answering_wait_seconds:|prune_after_days: in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep machine_report|report_claim|needs_you|needs-you|waiting_work|page_calls|PAGE in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep notify_poll_seconds|user_configs|starter_values|starter_text|write_starter|UserConfig\\(|user_config_from_text|CONFIG_TEXT|config\\.yaml in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def start_pause|\"run\"|\\[\\\"sq\\\"|SQ_EXECUTABLE|-p\\\", |\"-p\"|--no-pause-hook|PAUSE_COMMAND_OPT_OUT|yaml|model=|SLICE|str\\(slice|\"100\"|argv in /Users/manta/source/repos/manta/amoeba/tests/live/pause/harness.py"
  - "grep def build_argv|TARGET_PARAM_KEY|PARAM_FLAG|\"-p\"|return \\[|argv = \\[|SQ_RUN|\"run\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/launch.py"
  - "grep INSERT INTO owners|INSERT OR IGNORE INTO owners|def owner_id|def ensure_owner|OWNER_ROW|owners\\b.*VALUES|sqlite_sequence|DELETE FROM answers|DELETE FROM \\w+ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\.acting\\(|def dismiss_question|put_machine_runs\\(|store_calling_runs\\(|def store_calling_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep UserConfig\\(|UserConfig\\.model_construct|config_with\\(|dataclasses\\.replace\\(.*config|_replace\\(.*config|notify_poll_seconds= in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep waiting|#/needs|needs-you|/view/# in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep #/|/view/|needs|address|run directories|resolved in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/382-slice.agents-board.md"
  - "grep judge_in\\(|sweep_scope\\(|apply_sweep\\(|sweep_candidates_on_machine\\(|def pause_begin|question_sweep import|from amoeba.operations.question_judge in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def is_unhandled|HANDLED_BY_HANDLE_PAUSE|return .*pause in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/runs.py"
sectionsInDocument: 39
sectionsCovered: 30
sectionsNotCovered:
  - "D1 \u2014 `needs_you` is an operation, and the only definition"
  - "D2 \u2014 Which paused runs need a person"
  - "D3 \u2014 `status` shows the same entries, for its scope"
  - "D4 \u2014 A page write is one transaction under the call lock"
  - "D5 \u2014 The owner writes an answer through a third door"
  - "D6 \u2014 The report is work the machine claims"
  - "D7 \u2014 A report closes what is over"
  - "D8 \u2014 `amoeba view` on a machine with no hub does that machine's work"
  - "D9 \u2014 The door version is 9"
effort: xhigh
turns: 105
promptTokens: 12051568
cachedTokens: 11679218
cacheWriteTokens: 372248
completionTokens: 203766
durationSeconds: 858.9
costUsd: 1.362156
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: prerequisites
    summary: "Prerequisites omit the migration chain and door version the numbers depend on"
    location: "project-documents/user/slices/383-slice.needs-you.md:69-75"
  - id: F002
    severity: concern
    category: timing
    summary: "The 176-second bound holds only for a gather the code does not have"
    location: "src/amoeba/operations/run_gather.py:100-104"
  - id: F003
    severity: concern
    category: existing-code
    summary: "The listing's `reason` is read by nothing today"
    location: "src/amoeba/upstream/squadron/run_list.py:78-88"
  - id: F004
    severity: concern
    category: dependencies
    summary: "`_pause_of` needs more inputs than \"a stored run\""
    location: "src/amoeba/operations/status_runs.py:155-181"
  - id: F005
    severity: concern
    category: registration
    summary: "Registration omits the step and dispatch tables and a file the design changes"
    location: "project-documents/user/slices/383-slice.needs-you.md:103"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "The test list omits a test that fails when the step is added"
    location: "project-documents/user/slices/383-slice.needs-you.md:359-365"
  - id: F007
    severity: concern
    category: duplication
    summary: "D7 would copy logic `status` already runs through `sweep_scope`"
    location: "src/amoeba/operations/question_sweep_scope.py:29-48"
  - id: F008
    severity: concern
    category: state-exit
    summary: "The state table gives an unhanded answer an exit the judge never applies"
    location: "src/amoeba/operations/question_judge.py:142-150"
  - id: F009
    severity: concern
    category: state-exit
    summary: "`waiting_work` items do not say how they are cleared"
    location: "project-documents/user/slices/383-slice.needs-you.md:196"
  - id: F010
    severity: concern
    category: error-handling
    summary: "A failing report leaves nothing the page can show"
    location: "project-documents/user/slices/383-slice.needs-you.md:243"
  - id: F011
    severity: concern
    category: docs-accuracy
    summary: "The design misstates the parent: commands already trigger the report"
    location: "project-documents/user/slices/383-slice.needs-you.md:245"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F012
    severity: concern
    category: proportionality
    summary: "Several parts of the design are heavier than the requirement"
    location: "project-documents/user/slices/383-slice.needs-you.md:344-351"
  - id: F013
    severity: note
    category: nfr
    summary: "The NFR is named by constant, not restated with its target"
    location: "project-documents/user/slices/383-slice.needs-you.md:358"
  - id: F014
    severity: note
    category: test-coverage
    summary: "An out-of-range `machine_report_seconds` has no test case"
    location: "project-documents/user/slices/383-slice.needs-you.md:479"
  - id: F015
    severity: note
    category: error-handling
    summary: "A stop reason cut to 4 KB is cut silently"
    location: "project-documents/user/slices/383-slice.needs-you.md:186"
  - id: F016
    severity: note
    category: behavior-change
    summary: "Checkpoint pauses join \"Needs you\", which `status` does not show today"
    location: "project-documents/user/slices/383-slice.needs-you.md:168"
  - id: F017
    severity: note
    category: test-coverage
    summary: "The vocabulary pin test is not named among the tests this change affects"
    location: "project-documents/user/slices/383-slice.needs-you.md:360-365"
---

# Review: slice — slice 383

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Prerequisites omit the migration chain and door version the numbers depend on

The design's `022`, "schema 21" and door `9` assume `019`-`021` from 380-382 and door `8` from 381. Prerequisites name the three slices but not those numbers. The store refuses a gap (`src/amoeba/store/migrations.py:54-57`), and the code is at `EXPECTED_SCHEMA_VERSION = 18` (`migrations.py:25`), so building 383 first leaves the store unopenable. The plan states the order (`380-slices.hub-view.md:28` and `:178`; 381 slice line 66, "`020` needs 380's `019`"; 382 slice line 87, "migration `021`"). Prerequisites also omit the 380 artifacts the design relies on that are not in `src/` yet: `open_for_reading`, `CALL_ORDER`, `ActingOwner`/`act_as_owner`, `operations/page_calls.py`, `hub/view_calls.py`, `cli/view_local.py`. Name them with the numbers.

### [CONCERN] The 176-second bound holds only for a gather the code does not have

D6 sets the 180 s floor above 176 s: `open_runs` 43 + `machine_report` 43 + lookups 60 + last lookup 30 (design line 239). That sum assumes the child calls `open_runs` beside the listing and does no caller-directory lookup. The current `gather_runs` runs `project_of` on the caller's directory first (`run_gather.py:100`), then calls `open_runs()` only after it returns (`:102-104`). That path is 30 + 43 + 60 + 30 + 43 = 206 s, above the floor. A child that outlives its interval lets a second claim start a second child, which breaks "one claimant per interval" (line 233). The `status` figure pinned in `tests/test_message_timing.py:215-222` has the same gap: it has no `open_runs` term. State the child's gather shape as the precondition, and test the 176 s figure against the new gather.

### [CONCERN] The listing's `reason` is read by nothing today

D2 says "For any other kind it is the listing's `reason`" (design line 186). The gather does not have it. `_Entry` is `extra="ignore"` with no `reason` field (`run_list.py:82-88`), `ListedRun` has none (`:50-60`), and `RunCheckpoint` has none (`src/amoeba/operations/runs_document.py:63-68`). The field does exist in Squadron's output (`tests/fixtures/squadron/runs_list/list_mixed.json:111`, `"reason": "checkpoint"`). Name the parser change, and say that stored reports from before the slice carry no reason.

### [CONCERN] `_pause_of` needs more inputs than "a stored run"

Design line 164 says `_pause_of` "takes a stored run". It takes the run, `rows` (latest question row and answer per run), `requests` (held request states), `claim_age_limit` and `now` (`status_runs.py:155-160`). `status` gets them from `latest_rows_by_run`, `held_request_states` and `pause_claim_seconds(config)` (`status.py:205-206` and `:224-226`). The read in Data Flow (design line 108) names none of these and no config. Add them to the read, and give the operation `needs_config`. As written, "made public and used by both" cannot be built from the stated inputs.

### [CONCERN] Registration omits the step and dispatch tables and a file the design changes

A new step is a row in `STEP_MODELS` (`src/amoeba/operations/steps/models.py:77-100`) and a function in `STEP_FUNCTIONS` (`src/amoeba/operations/steps/dispatch.py:37`). `tests/operations/test_step_machinery.py:58-59` asserts the two have the same keys. Neither file is listed. The step also needs a placement decision. `STEP_CALLS` (`src/amoeba/wire/protocol.py:63-83`) takes it. `WRITING_STEPS` must not, because that set is documented as the steps whose result is kept (`protocol.py:84-85`). Line 306's "writes, keeps no result" then means `writes=True, keeps_result=False`, as in the precedent at `tests/operations/test_session_end_steps.py:162-165`. The Component table also omits `operations/status_machines.py`: `store_calling_runs` (`:52-61`) is where a `status` store must clear the claim (line 237).

### [CONCERN] The test list omits a test that fails when the step is added

`tests/load/test_door_steps_load.py:364` asserts `set(timings) == set(STEP_CALLS)`, and `_step_documents()` (`:194`) supplies one document per step. Adding `machine_report` to `STEP_CALLS` fails this test until the step is timed there. The list names other files but not this one, nor `tests/operations/test_step_machinery.py`. Add both.

### [CONCERN] D7 would copy logic `status` already runs through `sweep_scope`

D7 says the step "judges that machine's open questions with `judge_in`, as `status` does" (design line 250). `status` does not call `judge_in` directly. It calls `sweep_scope` (`status.py:231`), which builds each fate from the document, including the absent-run rule (`question_sweep_scope.py:51-63`), and then applies it. The report step should call `sweep_scope` on the candidates filtered to `updated_at < claimed_at` (line 252). Calling `judge_in` directly means copying `_fate`, which the project's no-duplicate rule forbids.

### [CONCERN] The state table gives an unhanded answer an exit the judge never applies

The table says an answer not yet handed back ends when "its run leaving that pause" (design line 131). `_mark_undelivered` returns for any answer whose latest outcome is not `refused` (`question_judge.py:148-149`), so a report never closes an unhanded answer. The real exit is the machine's next call, which tries to resume a run that is no longer paused. I could not confirm from this repo what Squadron returns for that, so the design should say what the machine records and add a test: "a run resumed by hand, its answer waiting for a machine that is off: the first call records the outcome and the entry appears."

### [CONCERN] `waiting_work` items do not say how they are cleared

The API gives each `waiting_work` item `run_id`, `member`, `kind` and `since` only (design line 279). The `status` line names the run, machine and last call (line 196). Its exits (line 155, and the walkthrough row at 521) are `amoeba dismiss` and `amoeba hub rm`, which the PM never sees. The parent requires that each entry "names its machine and member and says how it is cleared" (`380-arch.hub-view.md:149`). Give each item its clearing command in the API and the text.

### [CONCERN] A failing report leaves nothing the page can show

When `sq` gives no listing, nothing is sent. The child's error goes to a file overwritten on every start, and the failure is recorded nowhere the page reads. The page shows only a growing age. A machine without `sq` starts a failing child every 180 s for ever. `RunsDocument` already has `listing_problem` (`src/amoeba/operations/runs_document.py:135`), and `status` turns it into an error (`status.py:207-211`). The child could send a `machine_report` carrying the problem, and the hub could store it beside the last good report and show it in `machines`. That keeps "the last good report stays" and makes the failure visible.

### [CONCERN] The design misstates the parent: commands already trigger the report

The design says "The architecture had this for sessions only. It now says both." The parent already says both: "while any session there is ticking, and when an `amoeba` command is run there" (`380-arch.hub-view.md:51`), and "no `amoeba` command run on it sends nothing" (line 136). Nothing in the parent needs changing. Delete the sentence. The decision itself, that commands run the after-step, is already the parent's.

### [CONCERN] Several parts of the design are heavier than the requirement

Cuts that keep what the parent requires:
1. Functional Requirements (344-351) restate the walkthrough and the Test Cases. Keep one.
2. The timing derivation in D6 (239) is a paragraph of arithmetic. State the figure and its constants, and move the sum into a test.
3. D6's Failures (243) restates Test Cases 460-462.
4. The operator table (515-529) repeats D9 (263-266) and the walkthrough.
5. `report_claim_id` (lines 235, 237, 313) is a second column and a clearing rule for something `report_claimed_at` already identifies, because the timestamp is unique per claim. Drop the id and key the item and the step request on the timestamp.

### [NOTE] The NFR is named by constant, not restated with its target

"Keeps every tick within `MAX_TICK_SECONDS` and every gap within `MAX_GAP_SECONDS`" points at `tests/load/door_load_support.py:242-243`, which hold 2.0 s and 3.0 s. The parent asks that "no tick is slowed". State the figures in the slice doc.

### [NOTE] An out-of-range `machine_report_seconds` has no test case

Line 239 decides the range (180 to 86400), but Test Cases lists only "missing". Add one line: a value of 179 or 86401 is refused and the message names the key. This is typo-level, so a note.

### [NOTE] A stop reason cut to 4 KB is cut silently

`stopped_because` is cut by `cut_to_bound` with no marker. `status` already marks cut text ("A question cut with … is whole in:", `src/amoeba/cli/render/waiting.py:196-198`). Mark a cut reason the same way, or say it is shown as cut.

### [NOTE] Checkpoint pauses join "Needs you", which `status` does not show today

Today such runs appear only under `--all`. `is_unhandled` admits only `HANDLED_BY_HANDLE_PAUSE` (`src/amoeba/cli/render/runs.py:116-118`, `src/amoeba/operations/status_runs.py:44-50`), and that set excludes `OTHER_CHECKPOINT`. The table makes them entries, which the parent supports, but the design never says `status` changes for them. Say so in D2 or the walkthrough.

### [NOTE] The vocabulary pin test is not named among the tests this change affects

`tests/store/test_vocabulary_pinning.py:57` ties `answers.via` to `Door`. Adding `Door.PAGE` passes only if `022`'s CHECK also lists `page`. The design does this, but the list of tests the change pins should name it.

### Run Digest

- Response length: 28464 chars
- Response is newline-free: no
- Tool calls made: 104
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 105
- Tokens — prompt / cached / cache write / completion / reasoning: 12051568 / 11679218 / 372248 / 203766 / not computed
- Duration: 858.9 s
- Cost: $1.36 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 17
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 17
- Finding-shaped matches — surviving validation: 17

## Resolution

- Finding 1: changed. Prerequisites names migrations `019` to `021` and door 8. The 380 artifacts stay named as its sign-in, page calls and owner reads.
- Finding 2: changed. D6 says how the child's gather differs from `status`'s (no caller lookup, the listing beside `open_runs`), which is what the 176 seconds rest on, and a test works the figure out.
- Finding 3: changed. D2 says `run_list.py` ignores the listing's `reason` today and gains it. It already said stored reports from before the slice have none.
- Finding 4: changed. Data Flow lists the questions, answers, request states and claim limits the judging takes, and the operation needs the config.
- Finding 5: changed. The component table names the step and dispatch tables and `status_machines.py`, and the API section puts the step in `STEP_CALLS` and not in `WRITING_STEPS`.
- Finding 6: changed. Both tests are in the list.
- Finding 7: changed. The fates come from one function taken out of `sweep_scope`, which both callers use. The step cannot call `sweep_scope` itself, because that opens its own transaction.
- Finding 8: changed. The state table has a row for each of the two, and only the stale claim ends by its run leaving the pause. A test case covers the answer: the machine records `not_delivered` (`operations/resume.py`), so no entry appears.
- Finding 9: changed. Each `waiting_work` item has its `amoeba dismiss` command, in the API and in the text.
- Finding 10: changed. The child sends the listing's problem, and the hub shows it beside the last good report, in a new column `machines.report_problem`.
- Finding 11: changed. The sentences are deleted.
- Finding 12: changed in part. The timing sum moved to a test, Failures was rewritten for finding 10, and D9 no longer repeats the upgrade window. Functional Requirements stays, because it holds the slice plan's criteria. The operator table stays, because the project's rules require that walkthrough. `report_claim_id` stays: a timestamp key would put a time in a step's request, which the steps do not allow, and `resume_claim_id` is the same pattern.
- Finding 13: no change. The constants are the one definition of the limits.
- Finding 14: deferred to the task breakdown: the config key's tests cover its range.
- Finding 15: no change. The limit is 4 KB, and the run file holds the whole text.
- Finding 16: no change. D2's table lists these pauses as entries, and D3 says `status` shows the same entries.
- Finding 17: deferred to the task breakdown. The test passes once `022` and `Door` agree, so it needs no edit.
