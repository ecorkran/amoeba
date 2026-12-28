---
docType: review
layer: project
reviewType: tasks
slice: looking-things-up
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/322-tasks.looking-things-up.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 516965042b53fcdc040b9c4fb1e4c37ad4a71207
reviewedBlob: 9eae4df81d114f88097c7484acdfcdd8dc330817
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/322-tasks.looking-things-up.md"
    chars: 37821
    sha256: c36356810172bccd683f368de2940df10f292193844833b173cdee76c2e52672
    whole: true
  - key: against
    path: "project-documents/user/slices/322-slice.looking-things-up.md"
    chars: 47200
    sha256: c134d8174de17e7b1b0762848ad82e4d2779b71fd1eeece6e176c904985e19b1
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/upstream/git_read.py"
  - "src/replay/past_repo.py"
  - "tests/test_import_boundaries.py"
  - "tests/upstream/test_git_read.py"
  - "tests/upstream/test_git_read_only_place.py"
  - "tests/test_read_side_defined_once.py"
  - "src/amoeba/operations/claude_call.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/operations/stand_in_reply.py"
  - "src/amoeba/operations/judge_input.py"
  - "src/amoeba/operations/stand_in.py"
  - "tests/operations/test_stand_in_reply.py"
  - "tests/fixtures/claude/print_result.json"
  - ".github/workflows/ci.yml"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/operations/steps/models_cases.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "tests/test_contract_docs.py"
  - "tests/user_configs.py"
  - "src/amoeba/upstream/squadron/run_list.py"
  - "src/amoeba/upstream/context_forge/plan.py"
  - "src/amoeba/upstream/context_forge/plan_read.py"
  - "src/replay/run.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/operations/stand_in_instructions.md"
searches:
  - "grep call_claude|isolated in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|CASE_KEYS|DOOR_VERSION|JUDGE_COST_USD|judge_turn_seconds in /Users/manta/source/repos/manta/amoeba"
  - "grep RUNS_EXTERNAL_TOOLS|UPSTREAM_ALLOWED_TO_STEPS|def test_ in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep GIT_SUBCOMMANDS|_MAIN_NAMES|_usual_main|for-each-ref in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/upstream/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep TICK_TIMES|def invoke|after_step|class DoorTimes|DOOR_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^(from|import) |^class |^def |^[A-Z_]+[: ]|^    [A-Za-z_]+: .*=|\"\"\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/store/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/fixtures/** in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/load,tests/live/stand_in,src/amoeba/look_ups,tests/look_ups}/**/* in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION|door_version.*(==|!=) ?1[01]|\\b11\\b.*door|door.*\\b11\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep judge_model|judge_turn_seconds|CASE_KEYS in /Users/manta/source/repos/manta/amoeba"
  - "grep tests/load|run_tests|pytest in /Users/manta/source/repos/manta/amoeba"
  - "grep ask_model|JUDGE_COST_USD|def _decide|def settle_case|class CaseTerms|class CaseSettleRequest|class BasisKind|_BASIS_WORDS|contained_popen|def process_environment in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/stand_in_turn.py,tests/claude_stub.py,tests/test_stand_in_turn.py,tests/git_repo.py,tests/user_configs.py,tests/cli/stand_in_support.py,tests/cli/test_stand_in_decides_nothing.py,tests/cli/test_stand_in_report_door.py,tests/hub/test_cases_across_machines.py,tests/replay_tool/test_past_repo.py\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def test_|^    def test_|based_on|BasisKind|DOOR|door|cli-contract|mcp-server|store-contract|hub-setup in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep test_an_entry_whose_repo_is_gone|def test_.*repo_is_gone|JUDGE_COST|judge_cost|--judge|run_all_the_same in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep since slice|door version|Door version|door_version in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep EXPECTED_SCHEMA_VERSION\\s*[:=]|^from|^import in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/migrations.py"
  - "grep def git_root|def reduce_origin|class CFInitiative|class CFSliceEntry|def read_slice_list|def read_initiatives|def list_runs|def read_run_facts|class ListedRun|class ListedCheckpoint|def read_task_counts|nobody reads|def gather_caller|class RunInfo|class RunResult|def list_sessions|def activity\\b|cla\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep --reply|--ask|hang|add_argument\\( in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep def turn_end|class TurnEnd|VerdictKind|settled|Verdict in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/turn_events.py"
  - "list_files {src/replay/*.py,page/src/data/constants.ts,page/src/activity/case-view.tsx,page/fixtures/full.json,src/amoeba/cli/render/activity_record.py,src/amoeba/cli/render/text.py,src/amoeba/operations/stand_in_instructions.md,src/amoeba/cli/stand_in_case.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep door_times|def invoke|^from amoeba\\.operations\\.stand_in|^from amoeba\\.operations\\.|CASE_TEXT_MAX_CHARS *[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep settle_case|ask_model|judge_hand_off|call_claude|StandInError|CaseSettleRequest|from mcp|\"mcp in /Users/manta/source/repos/manta/amoeba"
  - "grep ^CASE_COLUMNS|CASE_COLUMNS\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "list_files project-documents/user/architecture/320-slices.stand-in.md in /Users/manta/source/repos/manta/amoeba"
  - "grep isolated|call_claude\\(|ask_model in ."
  - "list_files **/*320*slices*.md in ."
  - "grep starter|judge_max|\\$1\\b|JUDGE_COST|open_past_repo|past repo in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture"
  - "list_files src/amoeba/{operations,cli,upstream,steps,store}/**/*.py in ."
  - "grep _MAIN_NAMES|_usual_main|def open_past_repo|class RepoThen|class CommitGone|class GitFailed|JUDGE_COST_USD|def judge_one|def run_entry in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep TICK_TIMES|def invoke|door_times|DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|CASE_KEYS\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/load/**/*.py,tests/fixtures/**/*,tests/stand_in_turn.py,tests/claude_stub.py,tests/store/table_dump.py,tests/user_configs.py,tests/test_page_vocabulary.py,tests/test_page_fixtures.py,tests/test_contract_docs.py,tests/test_stand_in_turn.py,tests/store/test_schema_holds_no_mirrored_state.py,tes\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep tests/load|test_door_load|test_door_steps_load|run_tests in /Users/manta/source/repos/manta/amoeba"
  - "grep TICK_TIMES|def invoke\\(|DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|CASE_KEYS\\s*[:=]|REQUIRED_|door_times in /Users/manta/source/repos/manta/amoeba/src"
  - "grep TICK_TIMES\\s*[:=]|DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|CASE_KEYS\\s*[:=]|def invoke\\(|after_step\\s*[:=]|_BASIS_WORDS\\s*[:=]|class BasisKind|BasisKind\\s*=|class CaseTerms|class CaseSettleRequest|CASE_COLUMNS\\s*[:=]|def look_ups|class CaseView|class BasisRow|class CaseBasis in /Users/manta/source/repos/manta/amoeba"
  - "grep BasisKind|based_on|rests on|\"judge_model\"|judge_turn_seconds in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep def _decide|def settle_case|def leave_case|def case_open|def turn_end|def settle|def decide|def record_case|def look_ups|judge_turn_seconds|judge_model in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class CFInitiative|class CFSliceEntry|nobody reads|def read_slice_list|def read_initiatives|class ListedRun|class ListedCheckpoint|def list_runs|def read_run_facts|def reduce_origin|class RunListProblem|class RunFileProblem|class ReadFailure|def git_root in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep --reply|--ask|choices|already_done|def _reply|hang in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "list_files {tests/store/schema_*.py,tests/store/test_migration_*.py,tests/git_repo.py,tests/fixtures/gh,docs/*.md,page/fixtures/full.json,src/replay/report.py,src/replay/commands.py,src/replay/records.py,src/replay/settings.py,src/replay/prompts_hash.py,src/replay/show.py,src/replay/look_ups_then.py,src/amoeba\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep _usual_main|_MAIN_NAMES|GIT_SUBCOMMANDS|JUDGE_COST|judge_cost|needless|wrong order|already_done|def test_an_entry_whose_repo_is_gone in /Users/manta/source/repos/manta/amoeba"
  - "grep 0\\.2|median|2\\.0|seconds|BOUND|bound in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep def contained_popen|def process_environment|def run_cf|^def output_head in /Users/manta/source/repos/manta/amoeba"
  - "grep release|do nothing|nothing to do|for_pm|settled|VERDICT|verdict in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_instructions.md"
  - "grep add_argument\\(|\"--(max-cost|continue|sample|all|baseline|seconds|model|judge-cost|run)\"|def clear|\"clear\" in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep baseline|sample|34|needless|def |wrong order|already in /Users/manta/source/repos/manta/amoeba/src/replay/report.py"
  - "grep Go back a version|^## Unreleased|^## \\[?Unreleased|reason|^#+ .*[Ss]tore in /Users/manta/source/repos/manta/amoeba"
  - "grep look_ups|reason|mirrored|REASON|_REASONS in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep \"mcp|mcp>=|mcp\\[|CASE_KEYS|judge_turn_seconds|judge_model in /Users/manta/source/repos/manta/amoeba"
  - "grep from amoeba.operations.stand_in import|from amoeba.operations.steps|from amoeba.operations.stand_in_judge|from amoeba.operations.claude_call in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps"
  - "grep class RunCheckpoint|class RunFacts|class RunFile|extra=|step|why|paused_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/run_outcome.py"
  - "grep class RunFacts|class RunFileProblem|step|reason|paused in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/run_file.py"
  - "list_files scripts/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep case_load|def test_.*case|activity in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep for_pm|stand_in_instructions|INSTRUCTIONS|settled in /Users/manta/source/repos/manta/amoeba"
  - "grep kill.after|kill_after|--kill in /Users/manta/source/repos/manta/amoeba"
  - "grep def (fake|hub_goes|changes|prompted_meanwhile|removes_beta)\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CASE_COLUMNS|upstream|context_forge|run_cf|project_of in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 107
promptTokens: 7040285
cachedTokens: 6569990
cacheWriteTokens: 470205
completionTokens: 304164
durationSeconds: 1208.5
costUsd: 1.357416
runId: run-20261228-p456-2fab848d
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: missing-task
    summary: "Walkthrough step 3 needs `--reply already_done`, which the fixture does not have"
    location: "tests/stand_in_turn.py:229"
  - id: F002
    severity: concern
    category: test-coverage
    summary: "The user-settings Stop-hook criterion has no test"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:287"
  - id: F003
    severity: concern
    category: design-conflict
    summary: "A settle that cites an un-asked look-up is refused, which contradicts D8 and its Test Case"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:206"
  - id: F004
    severity: concern
    category: missing-requirement
    summary: "Look-ups of a judgement stopped meanwhile are not kept"
    location: "src/amoeba/store/case_ends.py:45"
  - id: F005
    severity: concern
    category: missing-requirement
    summary: "Cost and failure readers parse the whole output, so `stream-json` loses the cost and the limit text"
    location: "src/amoeba/operations/stand_in_reply.py:65"
  - id: F006
    severity: concern
    category: error-handling
    summary: "A killed call's partial output is bytes, and no task says how to read it"
    location: "src/amoeba/operations/claude_call.py:89"
  - id: F007
    severity: concern
    category: missing-wiring
    summary: "The hook never passes `repos` to the judge's prompt"
    location: "src/amoeba/operations/judge_input.py:54"
  - id: F008
    severity: concern
    category: test-fixtures
    summary: "Parsers for new `cf` and `sq` output have no recording step"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:131"
  - id: F009
    severity: concern
    category: count
    summary: "Task 2.8 says five network look-ups; there are six"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:123"
  - id: F010
    severity: concern
    category: process
    summary: "Task 11.1 commits a wording fix in the middle of a task"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:302"
  - id: F011
    severity: concern
    category: coverage
    summary: "Architecture sentences that D6 and D9 change are in no task"
    location: "project-documents/user/architecture/320-slices.stand-in.md:40"
  - id: F012
    severity: concern
    category: coverage
    summary: "`show` must print the look-ups, and no task says so"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:261"
  - id: F013
    severity: concern
    category: coverage
    summary: "The `--judge-cost` behaviour has no test"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:263"
  - id: F014
    severity: concern
    category: proportionality
    summary: "9.2 holds too much for one task"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:261"
  - id: F015
    severity: concern
    category: proportionality
    summary: "10.2 repeats tests already in 8.7, 8.9 and the walkthrough, and needs the missing script change"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:281"
  - id: F016
    severity: concern
    category: coverage
    summary: "The git look-ups have no found, found-nothing and unknown test"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:101"
  - id: F017
    severity: concern
    category: consistency
    summary: "The D5 limits are assigned to two modules"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:76"
  - id: F018
    severity: concern
    category: coverage
    summary: "A slice with no task file is not tested"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:138"
  - id: F019
    severity: note
    category: sequencing
    summary: "`test_stand_in_live.py` calls `ask_model` in the old form until 8.10"
    location: "tests/live/stand_in/test_stand_in_live.py:336"
  - id: F020
    severity: note
    category: test-coverage
    summary: "The door-version sentence is pinned by a test, but no task names it"
    location: "docs/cli-contract.md:1971"
  - id: F021
    severity: note
    category: missing-requirement
    summary: "D8's 40,000-character bound has no task"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:191"
  - id: F022
    severity: note
    category: proportionality
    summary: "Task 10.2 overlaps 8.7 and 8.9"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:281"
  - id: F023
    severity: note
    category: missing-pointer
    summary: "The measure's pass lines and baseline ids are not in the task"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:301"
  - id: F024
    severity: note
    category: missing-step
    summary: "Walkthrough step 5 has no command for `judge_turn_seconds: 10`"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:485"
  - id: F025
    severity: pass
    category: ci
    summary: "Load tests are already gated in CI"
    location: ".github/workflows/ci.yml:49"
  - id: F026
    severity: pass
    category: scope
    summary: "Nothing merges or pushes"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:37"
  - id: F027
    severity: pass
    category: code-facts
    summary: "Named code facts match the source"
    location: "src/amoeba/upstream/git_read.py:35"
  - id: F028
    severity: note
    category: proportionality
    summary: "2.8 and 3.7 are one-line tasks"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:123"
  - id: F029
    severity: note
    category: consistency
    summary: "11.3 gives the slice plan's path without its directory"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:307"
  - id: F030
    severity: note
    category: coverage
    summary: "11.1 does not state the sample's pass threshold"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:301"
  - id: F031
    severity: note
    category: consistency
    summary: "10.3 repeats 8.2 for `test_replay_live.py`"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:290"
  - id: F032
    severity: note
    category: coverage
    summary: "No test asserts the outside-path answer hides whether the path exists"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:95"
  - id: F033
    severity: note
    category: coverage
    summary: "`LookUpSources` JSON round trip is not tested directly"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:78"
  - id: F034
    severity: note
    category: consistency
    summary: "The Context Summary misdescribes one of the four fakes"
    location: "tests/hub/test_cases_across_machines.py:240"
  - id: F035
    severity: pass
    category: coverage
    summary: "The load test is already gated in CI"
    location: "scripts/run_tests.py:37"
  - id: F036
    severity: pass
    category: coverage
    summary: "The Context Summary's code facts and the commit markers check out"
    location: "project-documents/user/tasks/322-tasks.looking-things-up.md:44"
---

# Review: tasks — slice 322

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.7088 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.6465 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 20 → 18 findings | $0.0021 |

## Findings

### [CONCERN] Walkthrough step 3 needs `--reply already_done`, which the fixture does not have

The walkthrough (slice line 440) says `--reply` "gains `already_done`, with `done` as `release`". The fixture's `--reply` takes `choices=list(Reply)`, and the docstring (line 9) lists only `settled|for_pm|fail|hang`. Task 8.1 (line 224) covers `--ask` and `--reply hang` only. So step 3 in 12.5 (line 320) and the turn test in 10.2 (line 281) cannot run. Add `already_done` and the `done` option to 8.1.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The walkthrough's `--reply already_done` and `done` are assigned to no task" (tests/stand_in_turn.py:229)

Walkthrough step 3 (design lines 468–469) runs `turn end … --reply already_done --ask …`, and the design says `--reply` gains `already_done`, with `done` as `release` (design line 440). The script's `--reply` takes only `settled|for_pm|fail|hang` (`tests/stand_in_turn.py:229`). 8.1 (task line 224) adds the `--ask` look-ups but never names their `NAME[:JSON]` syntax, the new reply, or how `done` is passed. 8.8 does not name the script either. 10.2 (task line 281) and walkthrough steps 3 and 12.5 depend on it. Add the reply and the `done` argument to 8.1 or 8.8, and say how `done` is set.

### [CONCERN] The user-settings Stop-hook criterion has no test

Design success criterion (slice line 407): "with a Stop hook in the user's settings and in the directory, neither runs." Task 10.3 (line 287) plants a Stop hook only in the directory. Task 8.7 (line 238) checks argv for `--safe-mode`, not behavior. Only the live tier can show that a settings hook does not run. Add the settings-hook case to 10.3, planted in the test's own throwaway home, and assert that its mark is absent.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No test covers a Stop hook in the user's settings" (project-documents/user/tasks/322-tasks.looking-things-up.md:287)

The design's functional requirement (design line 407) says a judgement starts no other "with a Stop hook in the user's settings and in the directory". 10.3 (task line 287) plants the hook only "in the directory". 8.7 checks the judge's flags in `test_claude_call.py`, not that a user-settings hook does not run. Add the user-settings hook to 10.3's hostile-message test, in the test's throwaway home.

### [CONCERN] A settle that cites an un-asked look-up is refused, which contradicts D8 and its Test Case

Task 7.5 says a `rests_on` number that is not among `look_ups` "is refused with an error". D8 (slice line 300) says such a number "adds nothing, and a `settled` decision stands", and the Test Case at slice line 533 says "settled cites look-up 7 of 3 … the decision stands". The slice's API table (line 360) can be read as validation, so the design itself is inconsistent, but the task picks refusal without saying so. A refused request records no decision at all. Choose the Test Case's behavior, or change D8 and the Test Case and say so in the task.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Look-ups of a judgement stopped meanwhile are not kept

D8 (slice line 296) and task 7.3 (line 199) say look-ups are stored "also when decisions were stopped meanwhile". `settle_case` (case_ends.py:45–64) changes nothing unless the judgement is still open and its time has not passed. Task 7.1 (lines 190–191) only says `settle_case` and `leave_case` "store the judgement's look-ups", and 7.5 tests a left-to-PM case and a failed one, not this path. The look-ups and cost of a late judgement would be dropped. Name the path, store there, and test it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Cost and failure readers parse the whole output, so `stream-json` loses the cost and the limit text

Task 5.2 (line 172) says the result object is the last line so that `json` and `stream-json` share one reader. Only `read_result` is affected by that wording. `cost_in` (lines 65–71) and `failure_words` (lines 50–54) also call `model_validate_json` on the whole output, and they feed `call_claude`'s error path (`claude_call.py:93–96`). On multi-line `stream-json` both return None or stderr, so a failed call's cost and the cost-limit text (D6, task 8.2 line 227) are lost. Name these two readers in 5.2 and test them on multi-line output in 5.3. The existing tests use one line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A killed call's partial output is bytes, and no task says how to read it

`subprocess.run(text=True)` raises `TimeoutExpired` with `stdout` as bytes (design, Interfaces Required). `call_claude` catches it at lines 89–91 and keeps only `str(error)`. A kill can cut a multi-byte character, and a strict decode would raise. Task 8.2 (lines 226–227) requires each `StandInError` to carry the look-ups "found in what was printed" but says nothing about decoding, dropping the cut last line, or `stdout` being None. The killed-call Test Case (design line 537) depends on all three. Add them to 8.2, and add a cut multi-byte case to the 5.3 recording test.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The hook never passes `repos` to the judge's prompt

Task 8.4 (line 232) adds `JudgeInput.repos` and a prompt section. The builder `judge_input(...)` (lines 54–80) has no `repos` parameter, and the hook's only call (`cli/stand_in_command.py:171–179`) does not pass one. Task 8.5 (lines 233–235) lists the sources but not this call. On the hook's path the section would list nothing. Task 9.2 covers the replay only. Name the parameter and the call site in 8.4 or 8.5.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Parsers for new `cf` and `sq` output have no recording step

The Rules (line 64) require parsers to be tested on output recorded from the real program and listed in `tests/fixtures/README.md` with date, version and what was removed. Tasks 2.3 and 5.1 do this. Task 3.1 (line 131) tests `cf list tasks` output, and 3.2 (line 133) tests `sq review show --json` and the new `sq runs list` fields, both on "recorded output". Neither task says to record it, and `tests/fixtures/cf/` has no tasks fixture and `tests/fixtures/squadron/` has no review fixture. Add a recording step and a README entry to each.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 2.8 says five network look-ups; there are six

The network look-ups are `remote_refs`, `pull_request`, `issue`, `ci_runs`, `github_releases` and `published`. D4's table has five rows only because it puts `pull_request` and `issue` in one row. Task 2.7 (line 122) already names all six. Say six, so that 1.10's test covers each.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 11.1 commits a wording fix in the middle of a task

Line 302 says to commit a wording change as `fix: …` and rerun the sample. The commit rule in AGENTS.md says implementation commits happen only at the task file's `**Commit**:` markers. Let the change go into the 11.3 commit, or name a marker for it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Architecture sentences that D6 and D9 change are in no task

The architecture says the judge's limit "come[s] from config, with today's values as the starter values." D6 (design line 256) says that sentence "is changed to say so", because the cost limit is new. D9 (design line 316) says "The architecture is changed to say this", about the past repo's files. No task edits this file. 11.3 (task line 307) only adds counts and notes to it. Add the two sentence edits to 6.1 and to 9.1 (or 12.x). The agent makes them; no approval is needed.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `show` must print the look-ups, and no task says so

D9 (design line 321) says "A result keeps its look-ups, `show` prints them." 9.2 lists `show.py` among its files (task line 261), but none of its four bullets says what `show` prints, and 9.3 and 9.5 test nothing of it. Add the printing to 9.2 and a test to 9.5.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The `--judge-cost` behaviour has no test

D9 (design line 321) makes `--judge-cost USD` required for a new run, and makes it exit 2 with `--continue`. 9.2 (task line 263) implements it, and `src/replay/commands.py:64–66` has no such option yet. 9.3 and 9.5 name no test for either rule. The existing-test table covers test updates in `test_run.py`, not these new behaviours. Add a Test Case for both.

Reviewer: haiku-xhigh, run 2

### [CONCERN] 9.2 holds too much for one task

9.2 changes six files (`run.py`, `records.py`, `commands.py`, `settings.py`, `prompts_hash.py`, `show.py`). It bundles four separate changes: a judgement inside `open_past_repo` with its failure path (`CommitGone`, `GitFailed`), the `--judge-cost` option and `RunInfo`, `RunResult`'s new fields, and the prompt hash. It also needs `show`'s output (see above). Split it into the judgement and its failure path in `run.py`, and the records, option, settings, hash and `show`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] 10.2 repeats tests already in 8.7, 8.9 and the walkthrough, and needs the missing script change

10.2 asks for a turn with two `--ask`, a turn with `already_done`, and a hung look-up that is killed with no process left. 8.7 already covers the killed call's process (task line 241; `--kill-after` exists at `tests/stand_in_turn.py:232`). 8.9 covers `already_done`, and 12.5 runs walkthrough steps 3 and 5. The `already_done` case also depends on the script change above. Merge whatever is unique into 8.7 or cut 10.2.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The git look-ups have no found, found-nothing and unknown test

Design line 413 requires each look-up to be tested for found, found nothing, and unknown. 1.7 does this for the file look-ups, 2.3 for GitHub and the registries, and 3.6 for `plan`, `runs` and `amoeba_record`. 1.9 (task lines 101–103) does not do it for `git_history`, `git_commit`, `git_branches` or `git_tags`. It lists only edge cases. Add the triad for each of the four.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The D5 limits are assigned to two modules

1.1 (task line 76) puts "the bounds of D5 and D8" as constants on `LookUp` in `models.py`. 4.1 (task line 149) says "the limits of D5 are constants here", in `table.py`. D5 (design lines 233–238) says `table.py`. `files.py` needs the 8,000-character bound, and it cannot import `table.py` without a cycle. So the bounds that look-up functions read belong in `models.py`, and `table.py` should import them. Say which module holds each constant, and define each one once.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A slice with no task file is not tested

D2 (design line 185) says "A slice with no task file has no tasks." A planned slice often has only its design, so this is normal use. 3.3 (task line 134) does not say it, and 3.6 (task lines 138–141) tests only a failed tasks read. Without a test, such a slice could show as unknown or as an error. Add the case to 3.6.

Reviewer: haiku-xhigh, run 2

### [NOTE] `test_stand_in_live.py` calls `ask_model` in the old form until 8.10

Task 8.3 makes `sources` required. The live file calls `ask_model(prompt, STARTER_MODEL, STARTER_SECONDS)` at line 336. The Rules (line 61) say a mechanical update is made in the task that makes the change, which is 8.3, but 8.10 (line 253) makes it. The file is broken from 8.3 to 8.10. It is in the live tier, so the suite gate does not see it. Move the one call to 8.3.

Reviewer: haiku-xhigh, run 1

### [NOTE] The door-version sentence is pinned by a test, but no task names it

`tests/test_contract_docs.py:642–645` asserts `it is {DOOR_VERSION} since slice`. The document says "it is 11 since slice 320". Task 7.3 bumps `DOOR_VERSION` to 12 (`src/amoeba/wire/times.py:13`), so the gate at the 7.5 marker fails. The mechanical-update rule covers this, but 7.8 names only `look_ups` and the kind, and 12.4 covers the CHANGELOG. Name this line in 7.3.

Reviewer: haiku-xhigh, run 1

### [NOTE] D8's 40,000-character bound has no task

D8 (slice line 296) caps a case's answers at 40,000 characters. Twenty answers of 2,000 characters meet that, so answers are bounded in practice. The stored `arguments` have no bound at all, and neither 7.1 nor 7.3 sets one. Name the bound and test it, or say why `arguments` need none.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10.2 overlaps 8.7 and 8.9

Its scenarios (two asks, `already_done`, a killed look-up) repeat the hook tests in 8.7 and 8.9 with the same fixture. Keep it only for the walkthrough script, or merge it into 8.7 and 8.9.

Reviewer: haiku-xhigh, run 1

### [NOTE] The measure's pass lines and baseline ids are not in the task

Tasks 11.1 and 11.2 say to note counts but give no pass line. D9 (slice line 327) has the 34-question limit against baseline 20261228T142129Z. Task 11.2 compares with 20261228T135725Z. Point 11.1 at slice line 327 and say which baseline each count uses.

Reviewer: haiku-xhigh, run 1

### [NOTE] Walkthrough step 5 has no command for `judge_turn_seconds: 10`

Task 12.5 runs steps 1 to 7 as written. Step 5 says "Set `judge_turn_seconds: 10`" with no command. Give one, such as a `sed` on `$AMOEBA_HOME/config.yaml`.

Reviewer: haiku-xhigh, run 1

### [PASS] Load tests are already gated in CI

The matrix runs `scripts/run_tests.py load`, which covers `tests/load/*.py` (`scripts/run_tests.py:37`). Task 10.1 needs no new CI task.

Reviewer: haiku-xhigh, run 1

### [PASS] Nothing merges or pushes

The Context Summary says to commit only at markers and not to merge or push, and no task asks for either.

Reviewer: haiku-xhigh, run 1

### [PASS] Named code facts match the source

I checked these against the source and tests: the three `isolated` callers of `call_claude`; the four subcommands in `GIT_SUBCOMMANDS` and the test pinning them (`tests/upstream/test_git_read.py:120`); `_MAIN_NAMES` and `_usual_main` in `past_repo.py`; `EXPECTED_SCHEMA_VERSION` 27; `DOOR_VERSION` 11; `CASE_KEYS`; `RUNS_EXTERNAL_TOOLS`; `wiring.invoke`'s `door_times`; the `plan.py` docstring on `status`; `read_slice_list` and `read_initiatives` taking a project id; the four `ask_model` fakes; and `stand_in.py` being loaded by `models_cases.py`. All match the file's description, apart from the points above.

Reviewer: haiku-xhigh, run 1

### [NOTE] 2.8 and 3.7 are one-line tasks

2.8 (task lines 123–124) and 3.7 (task lines 142–143) hold only "join 1.10's test" and "checks pass." Fold each into the test task before it, 2.7 and 3.6. This is not a blocker.

Reviewer: haiku-xhigh, run 2

### [NOTE] 11.3 gives the slice plan's path without its directory

`320-slices.stand-in.md` is in `project-documents/user/architecture/`, the design's `parent`. Give the full path.

Reviewer: haiku-xhigh, run 2

### [NOTE] 11.1 does not state the sample's pass threshold

D9 (design lines 323–327) sets at most 34 needless questions, taken from the sample's baseline run `20261228T142129Z`. 11.1 says only "the result by D9's three points." The agent can read D9, so this is clarity only. Name the 34 and the baseline id in 11.1.

Reviewer: haiku-xhigh, run 2

### [NOTE] 10.3 repeats 8.2 for `test_replay_live.py`

8.2 (task line 226) already has `test_replay_live.py` pass `None`. 10.3 (task line 290) asks for "the new arguments" again. Drop one.

Reviewer: haiku-xhigh, run 2

### [NOTE] No test asserts the outside-path answer hides whether the path exists

Design line 520 says the answer "does not say whether it is there". 1.7 lists `..` and the absolute path outside, but asserts no wording. Add the assertion.

Reviewer: haiku-xhigh, run 2

### [NOTE] `LookUpSources` JSON round trip is not tested directly

1.1 says `LookUpSources` "is written as JSON and read back the same." No task names a round-trip test. 4.3 covers the server's reading only indirectly.

Reviewer: haiku-xhigh, run 2

### [NOTE] The Context Summary misdescribes one of the four fakes

Context Summary line 44 says the four fakes take "a function of three positional arguments." `removes_beta(*_args: object)` takes any number. The three others match. The fix is the same for all four, since each breaks once `partial` passes keywords, so the plan is unaffected.

Reviewer: haiku-xhigh, run 2

### [PASS] The load test is already gated in CI

`LOAD: "tests/load/*.py"` is a CI group (`.github/workflows/ci.yml:40`), and `case_load.py` is imported by the door-load tests. So 10.1 needs no CI wiring task. Its bounds (`tests/load/door_load_support.py:48–50`: 2.0 s and 0.2 s) match the design.

Reviewer: haiku-xhigh, run 2

### [PASS] The Context Summary's code facts and the commit markers check out

I checked the Context Summary's facts (lines 44–56) against the code, and all but the fake-arity detail above are accurate. The `**Commit**:` markers (lines 89 to 330) are plain lines, sit after tested sections, and no task merges or pushes.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 17263 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 107
- Tokens — prompt / cached / cache write / completion / reasoning: 7040285 / 6569990 / 470205 / 304164 / not computed
- Duration: 1208.5 s
- Cost: $1.36
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

1. Changed: 8.1 names `--ask NAME[:JSON]`, and 8.8 gives the script the reply `already_done`, which always says `done` as `release`.
2. Changed: 10.2 has a test with hooks in a throwaway `CLAUDE_CONFIG_DIR`. Tried on 20261228: an ordinary call there runs them and one with the judge's flags does not. Neither is signed in there, so it costs nothing, and the user's own settings are not touched.
3. Changed: the Test Case holds. A number that is not among `look_ups` is passed over and the decision stands. The design's API table, 7.3 and 7.5 say so.
4. Changed: 7.3 names the path (`_left`, through `leave_case`) for decisions switched off meanwhile, and 7.5 tests it. A judgement that comes back after its time still changes nothing, which is 320's behavior.
5. Changed: 5.2 names `cost_in` and `failure_words` as users of the one reader, and 5.3 tests both on output of several lines.
6. Changed: 8.2 says how the bytes are decoded and what no output means, and 8.7 tests half a character and no output.
7. Changed: `judge_input` gains a required `repos` (8.4), `_decide` gives it (8.5), and 8.7 tests the hook's prompt.
8. Changed: 3.1 and 3.2 record the real output first and list it in the README.
9. Changed: six.
10. Changed: the wording's change goes into section 11's commit.
11. Rejected: both sentences are in `320-arch.stand-in.md` already (the cost limit as the exception under "The judge", and the plans "as files" under the replay). They were changed with the design, so no task is left.
12. Changed: 9.3 says that `show` prints a result's look-ups and `done`, and 9.4 tests it.
13. Changed: 9.4 tests both rules, and that the judge gets the limit that was given.
14. Changed: 9.2 is the judgement in the past, 9.3 what a run is asked and keeps. The later tasks of the section are renumbered.
15. Changed: 10.2 is cut. Its turn with two `--ask` is in 8.7, beside the killed look-up; `already_done` is in 8.9.
16. Changed: 1.9 asks for found, found nothing and unknown of each look-up.
17. Changed: `table.py` holds D5's limits, and `models.py` only the 20, which the door's request needs too, and D8's bounds. The design's D5 says so. No look-up's function reads a limit, so `files.py` needs none.
18. Changed: 3.3 says it, and 3.6 tests a slice with only a design.
19. Changed: 8.3 makes the update. pyright covers the live tests, so the commit before 8.10 would not have passed.
20. No change: a pinned text is covered by the rule on mechanical updates.
21. No change: twenty answers of 2,000 characters are the 40,000. That arguments have no bound was decided in the design's review.
22. Covered by 15.
23. No change: 11.1 points at D9, which has the pass lines and the baseline.
24. No change: the step says which key to set in a throwaway config.
25. No change needed.
26. No change needed.
27. No change needed.
28. No change: they are small, and their order is clear.
29. No change: the file has one place.
30. No change: as 23.
31. Changed: 10.2 names what is new there, `--judge-cost`.
32. No change: 1.7 has the Test Case, whose expected result says it.
33. No change: 1.1 states it, and 4.3 reads the sources in the server.
34. Changed: the fact now says that the four functions take no keywords.
35. No change needed.
36. No change needed.
