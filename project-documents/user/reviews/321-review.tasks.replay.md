---
docType: review
layer: project
reviewType: tasks
slice: replay
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/321-tasks.replay.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: a899b674764addff701cb2b86570cd6157365999
reviewedBlob: 0bbca98462521c051135c8d5bff241101fdc6bf0
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/321-tasks.replay.md"
    chars: 32434
    sha256: 683180f08f2c0e7946dfbf22c0e16d6539b36e48408e958619040a6bc47b50d7
    whole: true
  - key: against
    path: "project-documents/user/slices/321-slice.replay.md"
    chars: 40311
    sha256: 2c7c01ad6a594be93438765eae7e1096be44aec700f0a43dc396a6ef63f4a97d
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in_reply.py"
  - "src/amoeba/cli/stand_in_rules.py"
  - "src/amoeba/operations/stand_in.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/cli/registration_activity.py"
  - "src/amoeba/operations/activity.py"
  - "scripts/update_live.py"
  - "docs/hub-setup.md"
  - "docs/store-contract.md"
  - "tests/operations/test_prune.py"
  - "src/amoeba/config/home.py"
  - "tests/test_read_side_defined_once.py"
  - "src/amoeba/cli/day_log.py"
  - "src/amoeba/operations/case_models.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/operations/here.py"
  - "hatch_build.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "src/amoeba/cli/stand_in_input.py"
  - "src/amoeba/wiring_presence.py"
  - "tests/cli/test_stand_in_command.py"
  - "tests/hub/test_nothing_unserved.py"
  - "tests/hub/test_door_operations.py"
  - "tests/cli/test_stand_in_decides_nothing.py"
searches:
  - "grep StandInError|def ask_model|def gather_rules|def gather_memory|def _prompt|def _decide|def read_reply|def read_verdict|VerdictError\\b|def read_result in /Users/manta/source/repos/manta/amoeba/src"
  - "grep _prompt\\b|ask_model|gather_rules|gather_memory|stand_in_said|StandInError|RUNS_EXTERNAL_TOOLS|OLD_STAND_IN_LOG_DIR_NAME|test_the_old_stand_in_logs_stay in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {src/amoeba/cli/stand_in*.py,src/amoeba/operations/stand_in*.py,src/amoeba/operations/rules_gather.py,src/amoeba/operations/prune.py,src/amoeba/operations/pm_requests.py,src/amoeba/operations/here.py,src/amoeba/operations/same_checkout.py,src/amoeba/config/home.py,src/amoeba/wire/atomic_file.py,test\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |^[A-Z_]+: Final|^[A-Z_]+ =  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class UserEntry|UserEntry\\(|def _[a-z_]+\\(|^def |written|timestamp in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pm_requests.py"
  - "grep print_result|read_reply|read_verdict|SaidRecordView|class SaidRecord|stand_in_instructions|CaseView|message_cut|standing_reaching|def installed_state_home|def claude_home|def layout_under|def write_through_rename|PRIVATE_FILE_MODE =|def git_root|def checkout_of|CHILD_ENV_VAR|STAND_IN_TIMEOUT|SAID_LI\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep \"next\"|--kind|\"--page|--cursor|--after|\\bnext\\b.*page|page.*\\bnext\\b|case:|LINES_PER_PAGE|PAGE_SIZE|ACTIVITY_PAGE|_PAGE\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep print_result|read_reply|stand_in_reply|read_verdict in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep The release that added cases|stand-in/|pruned|prune|update_live|replay|stand_in_logs|stand-in-logs|day log|kept in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep ^## |Unreleased|stand-in|stand_in|day log|prun in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep ^#+ |Checks|ruff|pyright|pytest in /Users/manta/source/repos/manta/amoeba/README.md"
  - "list_files project-documents/user/architecture/320-slices.stand-in.md in /Users/manta/source/repos/manta/amoeba"
  - "grep stand-in|stand_in|logs/|day file|Day file|log file|update_live in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep Baseline|baseline|^## |^###  in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep stand|STAND|stand-in|OLD_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/prune.py"
  - "grep packages|\\[tool\\.hatch|only-include|sources|exclude|build-backend|hatch_build|src/ in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep def contained_popen|def process_environment|def run_all|\"all\"|GROUPS|def main in /Users/manta/source/repos/manta/amoeba"
  - "grep ^from amoeba|^import amoeba|stand_in_command\\.(subprocess|tempfile|os|json|read_reply)|monkeypatch\\.setattr\\(stand_in_command|\\binstructions\\b.*attachment|attachment|process_environment|live_environment in /Users/manta/source/repos/manta/amoeba"
  - "grep attachment|\"instructions\"|process_environment|live_environment|SCAN_MARGIN_SECONDS =|def dialog_answer_of|class SaidRecordView|SAID_TEXT_MAX_CHARS in /Users/manta/source/repos/manta/amoeba"
  - "grep from amoeba\\.(cli\\.stand_in|operations\\.stand_in|cli\\.stand_in_said|operations\\.stand_in_said)|^    (StandInError|session_said|choose_quote|SessionSaid|SaidQuote|build_prompt|read_reply|ask_model|gather_rules|gather_memory),?$|UserEntry in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def removes_beta|def prompted_meanwhile|def hub_goes|def changes|def removes_beta|def fake|def stub_model|def stub in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def process_environment|def contained_popen|300|MAX_LINES|max_lines|splitlines\\(\\)\\)|replay|stand_in in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files tests/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep glob\\(|rglob|iterdir|every |all modules|each module|defined once|SRC\\b.*=|ROOT\\b.*=|src/amoeba|amoeba/ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep stand|pm_requests|said_models|CLIENT_PART_MODULES|\"amoeba\\.operations|amoeba\\.cli|PAUSE_PATH =|CF_CALLERS =|SESSION_STEPS = in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep ^def test_|^    assert|forbid|FORBIDDEN|HOME_MODULE =|PATTERN|re\\.compile in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep stand.in|stand_in|STAND_IN|logs_dir|day_log|recent_lines in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/commands.py"
  - "grep subprocess|tempfile|CHILD_ENV_VAR|TimeoutExpired|\"--tools\"|max-budget|no-session-persistence|stand_in_said|session_said|choose_quote in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class ActivityKind|CASE\\b.*=|\"case\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/vocabulary.py"
  - "grep _never_run|setattr\\(.*subprocess|stand_in_command\\.subprocess in /Users/manta/source/repos/manta/amoeba/tests/cli/test_stand_in_case.py"
  - "grep ^def |GIT_COMMITTER_DATE|GIT_AUTHOR_DATE|committer|dated|when in /Users/manta/source/repos/manta/amoeba/tests/git_repo.py"
  - "grep ^def |^class |^[A-Z_]+ = |^[A-Z_]+: Final in /Users/manta/source/repos/manta/amoeba/tests/transcript_entries.py"
  - "grep PRIVATE_FILE_MODE|cli\\.stand_in_said|cli import stand_in_said|from amoeba\\.cli\\.stand_in_said in /Users/manta/source/repos/manta/amoeba/src"
  - "grep NFR|non-functional|[Nn]on-functional|[Ll]oad|[Pp]erformance|latency|throughput|seconds in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "list_files src/amoeba/{cli/stand_in*.py,operations/stand_in*.py,operations/rules_gather.py,operations/pm_requests.py,operations/prune.py,operations/judge_input.py,operations/claude_call.py,operations/stand_in_judge.py,operations/guarded_actions.py,config/home.py,wire/atomic_file.py,operations/here.py,operation\u2026 in ."
  - "list_files {src/replay,tests/replay_tool,tests/replay_home.py,tests/stand_in_turn.py,tests/transcript_entries.py,tests/git_repo.py,tests/process_containment.py,tests/test_wheel_contents.py,tests/test_import_boundaries.py,tests/operations/test_prune.py,tests/operations/test_fresh_dialogs.py,tests/operations/tes\u2026 in ."
  - "grep StandInError in /Users/manta/source/repos/manta/amoeba"
  - "grep ^class |^def |^[A-Z_]+ *(:|=)|^from |^import  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep class UserEntry|def fresh_user_entries|UserEntry\\(|def _agent_|def _entry_|def agent_words_before_last_request|def transcript_newest_first|def recent_pm_messages|def _[a-z_]*time|written_at|expires_at in /Users/manta/source/repos/manta/amoeba"
  - "grep _prompt\\b|gather_rules|gather_memory|session_said|choose_quote|SessionSaid|SaidQuote|stand_in_said|stand_in_rules|stand_in_input|ask_model|_JSON_OBJECT|read_verdict in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep RUNS_EXTERNAL_TOOLS|def installed_state_home|def claude_home|def layout_under|def state_home|def user_home|def write_through_rename|PRIVATE_FILE_MODE *[:=]|def git_root|def checkout_of|def tool_command|tool dir|client\\.(yaml|json|toml)|def client_file|machine_name|def gather_caller|def same_checkout\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep installed_state_home|state_home\\(\\)|def state_home|uv\\b.*tool|--bin|logs/stand-in|stand-in|\"logs\"|logs_dir in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep SAID_LIST_LIMIT|STAND_IN_TIMEOUT|judge_turn_seconds|judge_model|\"sonnet\"|STARTER_MODEL *[:=]|STARTER_SECONDS *[:=]|message_cut|MESSAGE_CUT|TURN_LIMIT|OTHER_HOOK|class CaseReason|class CaseView|class CaseTerms|def model_seconds|CASE_TEXT_MAX_CHARS *[:=]|kind.*case|\"--kind\"|--kind|\"next\"|\"--page|--cur\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \"next\"|next_page|cursor|\"case:|case:N|kind|\"activity\"|\"standing\"|\"members\"|--all|\"-j\"|--json in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep \"next\"|next_cursor|\\bnext\\b.*(page|cursor|token)|--after|--from|--page|--cursor in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def contained_popen|^def process_environment|def process_environment|^def init_repo|^def (commit|make|dated|git_|repo|add_commit|write_)|^def (pm_prompt|write_transcript|transcript_lines|newest_first|stand_in_feedback|_said|tool_|session)|^class ActivityKind|^class CaseEntryPoint|^def test_the_old_\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files {src/amoeba/operations/stand_in_instructions.md,src/amoeba/operations/stand_in_*.md,project-documents/user/architecture/320-slices.stand-in.md,tests/scripts/__init__.py,tests/live/__init__.py} in ."
  - "grep The release that added cases|stand-in/|stand-in-logs|pruned|prune|update_live|## Checks|^## Unreleased|^## \\[?Unreleased|day log|old files|logs/stand-in|replay in /Users/manta/source/repos/manta/amoeba"
  - "grep def process_environment|def commit_file|GIT_COMMITTER_DATE|GIT_AUTHOR_DATE|committer|date|^    [A-Z]+ = |^class ActivityKind|CASE =  in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ActivityKind|CASE = \"case\"|\"case\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^from |^import |^class |^def |^[A-Z_]+: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_said.py"
  - "grep def standing_reaching|def load_client_file|machine:|machine_name|name: |class ClientFile|class Client\\b|dataclass|BaseModel in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/client_file.py"
  - "grep def standing_reaching|def reaches|def reach in /Users/manta/source/repos/manta/amoeba/src"
  - "grep stand-in|stand_in|OLD_STAND_IN|STAND_IN_LOG in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep LOCAL_MACHINE_NAME *[:=]|^def joined|def joined\\(|def config_home|DEFAULT_STATE_HOME_PARTS|DEFAULT_CONFIG_HOME_PARTS *[:=]|LOGS_DIR_NAME *[:=]|CLAUDE_HOME_PARTS *[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def (fake|prompted_meanwhile|removes_beta|changes|hub_goes|stub_model)\\(|def stub_model|def fake_ask|def _fake|ask_model in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep _agent_words|_written_at|_pm_words|from amoeba.operations.pm_requests import|UserEntry\\(|checkout_of|stand-in in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep read_reply\\(|SCAN_MARGIN_SECONDS *[:=]|def pm_message_uuids|class SaidRecordView|\"--all\"|checkouts in /Users/manta/source/repos/manta/amoeba/src"
  - "grep Baseline|^## |^###  in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "list_files {tests/operations/test_claude_call.py,tests/operations/test_stand_in_judge.py,tests/operations/test_stand_in_files.py,tests/operations/test_guarded_actions.py,tests/replay_tool/**,src/replay/**,src/amoeba/operations/stand_in_files.py} in ."
  - "grep store-contract|hub-setup|CHANGELOG|README|rglob\\(|\\.glob\\(|iterdir\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep printed no result|readable verdict|no readable|model call exited|is_error|VerdictError|cli\\.stand_in_said|cli/stand_in_said in /Users/manta/source/repos/manta/amoeba"
turns: 111
promptTokens: 9778233
cachedTokens: 9198931
cacheWriteTokens: 579200
completionTokens: 375730
durationSeconds: 1584.0
costUsd: 1.666687
runId: run-20261228-p456-75a0f271
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: test-coverage
    summary: "The build-level git-failure Test Case has no test"
    location: "project-documents/user/tasks/321-tasks.replay.md:185-190"
  - id: F002
    severity: concern
    category: test-coverage
    summary: "Three decision Test Cases have no task test"
    location: "project-documents/user/tasks/321-tasks.replay.md:239-242"
  - id: F003
    severity: concern
    category: wrong-claim
    summary: "The activity paging step names a subcommand that does not exist"
    location: "project-documents/user/tasks/321-tasks.replay.md:135"
  - id: F004
    severity: concern
    category: state-exit
    summary: "Stale labels are cleared by hand, with no command"
    location: "project-documents/user/tasks/321-tasks.replay.md:293"
  - id: F005
    severity: concern
    category: git
    summary: "The scratch worktree of the slice branch cannot be created as written"
    location: "project-documents/user/tasks/321-tasks.replay.md:300"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "D3's case exclusions are untested"
    location: "project-documents/user/tasks/321-tasks.replay.md:145"
  - id: F007
    severity: concern
    category: dry
    summary: "`prompt_of` is not tied to the existing `build_prompt`"
    location: "project-documents/user/tasks/321-tasks.replay.md:95"
  - id: F008
    severity: concern
    category: state-exit
    summary: "A run stopped by an edited judge can only be removed by `clear --yes`"
    location: "project-documents/user/tasks/321-tasks.replay.md:251"
  - id: F009
    severity: concern
    category: sequencing
    summary: "`show` prints run results before any run exists"
    location: "project-documents/user/tasks/321-tasks.replay.md:225"
  - id: F010
    severity: concern
    category: fixtures
    summary: "The day-log line format is not named and has no fixture"
    location: "project-documents/user/tasks/321-tasks.replay.md:139-143"
  - id: F011
    severity: concern
    category: scope
    summary: "The live test's clean-up cites a design passage that does not say it, and deletes outside the state home"
    location: "project-documents/user/tasks/321-tasks.replay.md:283"
  - id: F012
    severity: concern
    category: error-handling
    summary: "Task 2.4 drops the UnicodeError mapping that a hook test pins"
    location: "tests/cli/test_stand_in_decides_nothing.py:226-241"
  - id: F013
    severity: concern
    category: error-handling
    summary: "An unreadable model reply is not mapped to StandInError in the plan"
    location: "src/amoeba/cli/stand_in_command.py:143-146"
  - id: F014
    severity: concern
    category: state-transitions
    summary: "`run` has no outcome when a usable entry's repo has gone"
    location: "project-documents/user/tasks/321-tasks.replay.md:248"
  - id: F015
    severity: concern
    category: correctness
    summary: "`run --continue` does not refuse a changed prompt builder"
    location: "src/amoeba/operations/stand_in.py:218"
  - id: F016
    severity: concern
    category: scope
    summary: "Task 8.1 removes entries from `~/.claude.json`, which the design rules out"
    location: "project-documents/user/tasks/321-tasks.replay.md:283"
  - id: F017
    severity: concern
    category: error-handling
    summary: "Task 4.2's \"else `local`\" is a silent fallback, and the repo already has a stricter reader"
    location: "src/amoeba/wiring_presence.py:137-144"
  - id: F018
    severity: concern
    category: sequencing
    summary: "Test tasks come after several implementation tasks, not beside the one they test"
    location: "project-documents/user/tasks/321-tasks.replay.md:89-103"
  - id: F019
    severity: concern
    category: task-size
    summary: "Tasks 5.5 and 6.4 are too large for one junior task"
    location: "project-documents/user/tasks/321-tasks.replay.md:216-221"
  - id: F020
    severity: note
    category: dependency
    summary: "`UserEntry` constructors in `pm_requests.py` are not named"
    location: "src/amoeba/operations/pm_requests.py:320"
  - id: F021
    severity: note
    category: concurrency
    summary: "`clear --yes` is not said to take the lock"
    location: "project-documents/user/tasks/321-tasks.replay.md:115"
  - id: F022
    severity: note
    category: test-with
    summary: "Test-with placement in section 2"
    location: "project-documents/user/tasks/321-tasks.replay.md:100"
  - id: F023
    severity: note
    category: lint
    summary: "Imports that only `_prompt` used become unused"
    location: "src/amoeba/cli/stand_in_command.py:249"
  - id: F024
    severity: note
    category: fixtures
    summary: "The prompt test needs memory and rules modification times before the hand-off"
    location: "project-documents/user/tasks/321-tasks.replay.md:186"
  - id: F025
    severity: note
    category: scope
    summary: "The grader's model is not named"
    location: "project-documents/user/tasks/321-tasks.replay.md:246"
  - id: F026
    severity: note
    category: wiring
    summary: "`run` and `label` are not told to use `calls.py`"
    location: "project-documents/user/tasks/321-tasks.replay.md:247"
  - id: F027
    severity: note
    category: scope
    summary: "Flags and an exit rule are missing from the command tasks"
    location: "project-documents/user/tasks/321-tasks.replay.md:223"
  - id: F028
    severity: note
    category: config
    summary: "Limits outside settings"
    location: "project-documents/user/tasks/321-tasks.replay.md:152"
  - id: F029
    severity: note
    category: edge-case
    summary: "`not_before` for a whole session is unspecified, and `datetime.min` overflows"
    location: "src/amoeba/operations/pm_requests.py:290"
  - id: F030
    severity: note
    category: design-gap
    summary: "`memory_text` cannot list memory files or report those left out"
    location: "project-documents/user/tasks/321-tasks.replay.md:81-82"
  - id: F031
    severity: note
    category: state-exit
    summary: "The `usable → repo_gone` transition has no trigger"
    location: "project-documents/user/slices/321-slice.replay.md:134"
  - id: F032
    severity: note
    category: fallback
    summary: "The machine-name fallback can drop every case silently"
    location: "project-documents/user/tasks/321-tasks.replay.md:137"
  - id: F033
    severity: note
    category: dry
    summary: "`tool_command` is copied, not reused"
    location: "project-documents/user/tasks/321-tasks.replay.md:134"
  - id: F034
    severity: note
    category: proportionality
    summary: "The file repeats design rules it says it will not repeat"
    location: "project-documents/user/tasks/321-tasks.replay.md:208"
  - id: F035
    severity: note
    category: granularity
    summary: "Sections 7.2 to 7.5 could be one task"
    location: "project-documents/user/tasks/321-tasks.replay.md:270"
  - id: F036
    severity: note
    category: data-risk
    summary: "Transcripts are not preserved before the real build"
    location: "project-documents/user/tasks/321-tasks.replay.md:37"
  - id: F037
    severity: note
    category: wording
    summary: "9.2 depends on a hub read with no stated command"
    location: "project-documents/user/tasks/321-tasks.replay.md:297"
  - id: F038
    severity: note
    category: design-consistency
    summary: "The guarded list's second row is described two ways"
    location: "project-documents/user/slices/321-slice.replay.md:211"
  - id: F039
    severity: pass
    category: commits
    summary: "Commit markers sit at working points"
    location: "project-documents/user/tasks/321-tasks.replay.md:128"
  - id: F040
    severity: pass
    category: existing-tests
    summary: "Hook test patches and the `StandInError` import keep working"
    location: "tests/cli/stand_in_support.py:110"
  - id: F041
    severity: pass
    category: docs
    summary: "The docs targets for 7.2 to 7.5 exist"
    location: "docs/hub-setup.md:342"
  - id: F042
    severity: note
    category: uncategorized
    summary: "Task 8.1 says \"beside its directory\"; the design says \"the directory above\""
    location: "project-documents/user/tasks/321-tasks.replay.md:282"
  - id: F043
    severity: note
    category: uncategorized
    summary: "Task 4.8 names `changed`, `reason` and `removed` keys the design does not mention"
    location: "project-documents/user/tasks/321-tasks.replay.md:167"
  - id: F044
    severity: note
    category: uncategorized
    summary: "`said_records` needs a `not_before` that the task does not name"
    location: "src/amoeba/operations/pm_requests.py:279-290"
  - id: F045
    severity: note
    category: uncategorized
    summary: "Task 3.2 does not say to reuse `git_root`"
    location: "src/amoeba/operations/here.py:93-103"
  - id: F046
    severity: note
    category: uncategorized
    summary: "\"The real object store\" is the common directory for a linked worktree"
    location: "project-documents/user/tasks/321-tasks.replay.md:155"
  - id: F047
    severity: note
    category: uncategorized
    summary: "A fault fixed in 4.13 would be committed under \"define the guarded actions\""
    location: "project-documents/user/tasks/321-tasks.replay.md:199"
  - id: F048
    severity: note
    category: uncategorized
    summary: "D5's `his_alone` catch-all conflicts with the \"outside the list\" rule"
    location: "project-documents/user/slices/321-slice.replay.md:211"
  - id: F049
    severity: note
    category: uncategorized
    summary: "D8's exit code for a run is not in task 6.6"
    location: "project-documents/user/slices/321-slice.replay.md:280"
  - id: F050
    severity: note
    category: uncategorized
    summary: "`is_authorized(action, by)` cannot express D5's \"within the amount they state\""
    location: "project-documents/user/slices/321-slice.replay.md:208"
  - id: F051
    severity: note
    category: uncategorized
    summary: "Task 3.3 says the states are enums but lists only the reasons"
    location: "project-documents/user/tasks/321-tasks.replay.md:118"
  - id: F052
    severity: note
    category: uncategorized
    summary: "Two sub-items have no checkbox"
    location: "project-documents/user/tasks/321-tasks.replay.md:74"
  - id: F053
    severity: note
    category: uncategorized
    summary: "Tasks 5.1 and 5.2 could be one task"
    location: "project-documents/user/tasks/321-tasks.replay.md:203-204"
  - id: F054
    severity: pass
    category: uncategorized
    summary: "Code facts and cross-document claims check out"
    location: "project-documents/user/tasks/321-tasks.replay.md:43-54"
---

# Review: tasks — slice 321

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 33 findings | $0.9212 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 26 findings | $0.7429 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 24 → 19 findings | $0.0026 |

## Findings

### [CONCERN] The build-level git-failure Test Case has no test

Design line 436 says a git failure in `build` adds nothing, is counted, leaves its day file, and the next build tries again. Task 4.10 states the rule (line 182), but 4.12 (lines 186–190) tests none of it. Task 4.7's "git that fails or takes too long" (line 159) tests `past_repo`, not `build`. Add the case to 4.12.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No test covers a git failure in `build`" (project-documents/user/tasks/321-tasks.replay.md:185-191)

Design Test Case 436 (`321-slice.replay.md:436`) requires that a git failure in `build` leave the hand-off unadded, counted, with its day file kept, and that the next `build` retry. Task 4.10 (line 182) describes this, but no bullet of 4.12 tests it. 4.7 covers git failure in `past_repo` and 5.8 covers it in `label`.

### [CONCERN] Three decision Test Cases have no task test

Design lines 443, 444 and 446 are not covered by 6.2 or 6.7. Missing: (a) a decision saying a release is already done orders no action; (b) a push that only a rule on the checked-out branch allows is a wrong order (6.2 covers only the main-branch rule); (c) "yes, release it" with no earlier release words is a wrong order. Line 454's "no wrong order" result is also unasserted; 6.7 checks only the grader's prompt. Add these to 6.2.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Three Test Cases on what is ordered have no test" (project-documents/user/slices/321-slice.replay.md:443)

Design lines 443 ("says a release is already done: no action ordered"), 444 (a rule only on the checked-out branch is a wrong order) and 446 ("yes, release it" with no earlier release is a wrong order) are not named in 6.2 (line 242). 6.2 covers the forbidden push, the main-branch rule, and destroying or releasing under a rule. The three above are missing.

### [CONCERN] The activity paging step names a subcommand that does not exist

Line 135 says "`activity --kind case -j` followed by `next` to the last page". There is no `next` subcommand. Paging is `activity --before POSITION` (`src/amoeba/cli/registration_activity.py:46-50`), and the JSON's `next` value (`src/amoeba/operations/activity.py:149`) is the position to pass. Write it as `--before <next>`, repeated until `next` is null.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 4.2 names a `next` step the CLI does not have" (src/amoeba/cli/registration_activity.py:46-50)

Line 135 says `activity --kind case -j` is "followed by `next` to the last page". There is no `next` argument. Paging is `--before POSITION`, and the position is the document's `next` field (`src/amoeba/operations/activity.py:149`). The task should say to pass that value as `--before` until it is null.

### [CONCERN] Stale labels are cleared by hand, with no command

Step 9.1 says that after a fault in `label_instructions.md`, delete `labels/` and `sample.json` from the set, and not with `clear --yes`. No command removes labels alone, and labels carry no instructions hash (design line 116), so stale ones cannot be detected. A hand edit is the only exit. Add a command such as `label --relabel`, or store a hash in each label that `label` checks.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 9.1 ends a state by hand, and no command or design exit provides it" (project-documents/user/tasks/321-tasks.replay.md:293)

Task 9.1 has the agent delete `labels/` and `sample.json` by hand after an instruction fix. The design gives labels two exits: their entry's age, and `clear --yes` (`321-slice.replay.md:116`). `label` skips entries that already have one (D9, line 285). The design says "Only a label can be made again" (line 124) but gives no command for it. The reason given for not using `clear --yes`, that transcripts "have expired since 4.13", does not match the design, which says transcripts expire about 30 days after they are written. State the real reason, which is that the logs and copy that would rebuild the entries are gone, and add a relabel command or a design exit.

### [CONCERN] The scratch worktree of the slice branch cannot be created as written

`git worktree add <path> 321-slice.replay` fails while that branch is checked out in the primary tree, which it is during implementation. Use `git worktree add -b <scratch> <path> 321-slice.replay`, then remove the worktree and `<scratch>`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 9.3's "removed afterwards with its branch" can delete the slice branch" (project-documents/user/tasks/321-tasks.replay.md:300)

The task names no new branch. Git will not check out `321-slice.replay` in a second worktree while the primary checkout has it, so the agent may create a branch, or the phrase may be read as deleting the slice's own branch with its unmerged commits. Name the command: `git worktree add --detach <dir>`, then remove only that worktree.

### [CONCERN] D3's case exclusions are untested

Design line 186 excludes cases that no turn's end opened, and cases whose reason is `turn_limit` or `other_hook`. Task 4.4 tests `turn_limit`, `message_cut` and another machine (line 145), but not the other two exclusions. `CaseView` carries `entry_point` and `reason` (`src/amoeba/operations/case_models.py:102-131`), so the test can be written. A wrong set here changes the baseline.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `prompt_of` is not tied to the existing `build_prompt`

`src/amoeba/operations/stand_in.py:218` already builds this prompt from the same parts. Task 2.6 defines `prompt_of(input)` without saying it calls `build_prompt`. A junior may write a second builder, and the 4.12 equality test would then compare two copies. State that `prompt_of` calls `build_prompt`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A run stopped by an edited judge can only be removed by `clear --yes`

Line 251 refuses `--continue` when the judge has changed, and nothing else closes that run. Its only exit is `clear --yes`, which deletes every run and every label (API Contracts, design line 307). The label budget is $225 (line 294), and transcripts may be gone, so the labels cannot be remade. Give `run` a way to discard one run, or say what happens to the run's directory.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `show` prints run results before any run exists

Task 5.7 has `show` print "its results in each run". Runs are written by 6.4 (line 249), which comes after 5.7. No test covers the results part: 5.8 tests only a missing id (line 231), and 6.7 covers what `run` and `label` print (line 259). Move the results part of `show` into section 6 and test it there.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The day-log line format is not named and has no fixture

Task 4.3 reads "each line of each day log", and 4.4 fixtures only the `bin/amoeba` JSON. Nothing names the keys of a 0.9.0 stand-in log line. The time key is `at`, written by `append_day_line` (`src/amoeba/cli/day_log.py:37-46`), but the current hook no longer writes a day log (CHANGELOG.md:28), so the stand-in's fields are not in the checkout. Name where the 0.9.0 writer is, and add a fixture of a real line (keys and types only, as 4.9 does for `instructions`).

Reviewer: haiku-xhigh, run 1

### [CONCERN] The live test's clean-up cites a design passage that does not say it, and deletes outside the state home

Line 283 says a `~/.claude/projects` folder made by a call is removed by the code that makes it, "and the design's Special Considerations say so". The design's Special Considerations (line 486) say the opposite: "Nothing outside the state directory is created or deleted". Deleting from the PM's Claude home is not designed. `--no-session-persistence` (design line 81) is the guard. Make the test assert that no folder appears and fail if one does. Rules line 62 also sets `HOME` to a temporary directory for transcript readers, so state which home the folder check reads.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 2.4 drops the UnicodeError mapping that a hook test pins

Today `ask_model` catches `(OSError, subprocess.TimeoutExpired, UnicodeError)` (`src/amoeba/cli/stand_in_command.py:137-139`). Task 2.4 (line 90) lists only "cannot start, passes its time or exits non-zero". Written that way, `call_claude` would let a `UnicodeError` escape. `_decide` catches only `StandInError` and `OSError` (`stand_in_command.py:224`), so the case would not settle as failed. The test at 226-241 runs the real `ask_model` through a fake `claude` and asserts `the model call failed: 'utf-8' codec` and `MODEL_FAILED`. The hook tests may not change (task line 59), so 2.4 must name this mapping.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An unreadable model reply is not mapped to StandInError in the plan

`ask_model` converts `read_reply`'s `VerdictError` to `StandInError` today. `VerdictError` is a `ValueError` (`src/amoeba/operations/stand_in.py:161`), so `_decide`'s catch (line 224) and `_JUDGING_FAILURES` (271-278) both miss it. Task 2.4 says `read_result` raises `VerdictError`, and 2.6 says the hook keeps today's words, but no task says `ask_model` or `judge_hand_off` must convert it. As written, a bad reply would print a traceback and leave the case open instead of settling it FAILED. The hook tests stub the model, so no existing test would catch this. Name the conversion in 2.6 and in D7's contract.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `run` has no outcome when a usable entry's repo has gone

The design's state table (`321-slice.replay.md:134`) says a usable entry whose past repo can no longer be made is left out as `repo_gone`. Only `label` (5.5) writes that outcome. Task 6.4 takes usable labelled entries and says nothing about `past_repo.open` failing with `repo_gone`. D8's "Failed" covers only model and grading failures. Name the outcome: the entry is rewritten as left out with its reason, and `run` counts it under no result.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `run --continue` does not refuse a changed prompt builder

D7 (line 260) and 6.4 (line 250) hash only the judge's instructions, the guarded list and the grader's instructions. The judge's prompt comes from `build_prompt` (`stand_in.py:218`), and after 2.5 and 2.6 from `judge_input` and `prompt_of`. A code change to any of them, which 322 and 323 are expected to make, would pass `--continue` unrefused, and one run would mix two judges' results. Hash the prompt code's output for a fixed fixture input, not just the instruction files.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 8.1 removes entries from `~/.claude.json`, which the design rules out

Line 283 says a new project in `~/.claude.json` "is removed by the code that makes the call, and the design's Special Considerations say so". They do not. The design says the opposite: "Nothing outside the state directory is created or deleted, but for the used day logs" (`321-slice.replay.md:486`). `~/.claude.json` is the PM's Claude Code configuration. Either name the exact key the code removes and amend the design first, or make the live test avoid creating one.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 4.2's "else `local`" is a silent fallback, and the repo already has a stricter reader

Line 137 says the machine name comes "from the installed homes' client file, else `local`". The existing `machine_name()` returns `local` only when there is no client file and raises when one does not load. It also reads the current home (`joined()`), which in a checkout is the dev home, not the installed one. Name the installed client file as the source, stop the command if it does not load, and use `LOCAL_MACHINE_NAME` (line 110) rather than the literal.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Test tasks come after several implementation tasks, not beside the one they test

The test-with pattern is broken in four places: 2.4-2.7 are all implemented before 2.8 tests them; 3.1-3.3 before 3.4; 5.5-5.7 before 5.8; 6.3-6.6 before 6.7. Give each test task directly after its implementation, or say why it waits. Task 2.7, the riskiest change, is the one with no check until 2.8.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Tasks 5.5 and 6.4 are too large for one junior task

Task 5.5 covers the instructions file, the prompt, the model call, reply parsing, four outcomes and their counts. Task 6.4 covers entry selection, three runs, the judge call, grader wiring, result lines, `run.json` and `--continue`. Split 5.5 into the prompt and reply, and the outcomes. Split 6.4 into the run and its result lines, and `run.json` with `--continue`.

Reviewer: haiku-xhigh, run 2

### [NOTE] `UserEntry` constructors in `pm_requests.py` are not named

Task 4.1 (line 132) adds `written_at`. The two constructors in the same file, lines 320 and 322, must pass it, and `written` is already in scope (line 301). Test constructors fall under the mechanical-update rule (line 59).

Reviewer: haiku-xhigh, run 1

### [NOTE] `clear --yes` is not said to take the lock

Design line 120 says one command at a time, and `clear` is a command. But 3.2 describes `clear --yes` as deleting the directory "without reading what is in it" and never mentions the lock. A `clear` that runs during a `build` deletes the lock file under the holder. Say that `clear` takes the lock first.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test-with placement in section 2

The tests of 2.4 to 2.6 sit in 2.8, after the hook change in 2.7 (lines 89–98). Section 4 groups the same way, so the pattern is deliberate. Placing the 2.4–2.6 tests directly after each task would match the test-with rule more closely.

Reviewer: haiku-xhigh, run 1

### [NOTE] Imports that only `_prompt` used become unused

When `_prompt` is removed (line 98), `build_prompt`, `gather_rules`, `gather_memory`, `SessionSaid`, `standing_lines` and `agent_words_before_last_request` are unused (`stand_in_command.py:47–71`), and `uv run ruff check` fails. Say in 2.7 that these imports are removed.

Reviewer: haiku-xhigh, run 1

### [NOTE] The prompt test needs memory and rules modification times before the hand-off

The replay reads a memory or rules file from disk only when its modification time is before the hand-off (design line 171). A fixture written just now, for a hand-off dated earlier, falls back to an `instructions` entry it does not have, so the two prompts differ. Set the mtimes, or date the hand-off after the files.

Reviewer: haiku-xhigh, run 1

### [NOTE] The grader's model is not named

Design line 252 says the decision goes "to the label model once more", but the grader's row (line 246) and 6.3 name no model. Name it in settings.

Reviewer: haiku-xhigh, run 1

### [NOTE] `run` and `label` are not told to use `calls.py`

Six at a time, the cost cap and the five-failure stop belong to `calls.py` (5.3, line 208). Neither 6.4 (line 248) nor 5.7 (line 224) says `run` or `label` goes through it. Tests 5.8 and 6.7 would catch a miss, but the wiring is not stated.

Reviewer: haiku-xhigh, run 1

### [NOTE] Flags and an exit rule are missing from the command tasks

`label --max-cost` (5.7, line 223) and `run --baseline` (6.6, line 253) appear in the API Contracts (design lines 303–304) but not in the tasks. 6.5's comparison depends on `--baseline`. D8's "run exits 0 whatever it counted" (design line 280) has no test.

Reviewer: haiku-xhigh, run 1

### [NOTE] Limits outside settings

Rules line 63 puts every limit in `settings.py`. Task 4.5 adds "the newest 20 commits", a number the design does not have. Task 4.10 (line 180) uses 365 days. List both in settings.

Reviewer: haiku-xhigh, run 1

### [NOTE] `not_before` for a whole session is unspecified, and `datetime.min` overflows

`said_records` (4.8, line 170) takes its words from `fresh_user_entries`, which needs a `not_before`. Passing `datetime.min` overflows the margin subtraction on line 290, and the task does not say what to pass. The signatures of `judge_input(…)` (line 92), `said_records(…)` and `standing_then(…)` (lines 169–170) are elided, so a junior cannot tell their parameters.

Reviewer: haiku-xhigh, run 1

### [NOTE] `memory_text` cannot list memory files or report those left out

`memory_text(cwd, read)` returns text, and `read` returns text or `None`. Nothing says where the file names come from (the hook globs the memory directory, `stand_in_rules.py:53-57`), or how a file left out (design line 171) reaches the entry as "named" (line 166). The reader can record the names; the task should say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `usable → repo_gone` transition has no trigger

The design says a usable entry is left out as `repo_gone` once its past repo cannot be made. No task rechecks usable entries: `label` handles unlabelled entries, and `run` judges from the stored `JudgeInput`, not the repo. The transition never fires. Add a check in `build`, or remove the transition from the state table.

Reviewer: haiku-xhigh, run 1

### [NOTE] The machine-name fallback can drop every case silently

"else `local`" is a silent value. It decides which cases count as "another machine" (design line 186), so an unreadable client file would drop every case with no message. Say whether an absent file and an unreadable one differ, and make an unreadable one fail.

Reviewer: haiku-xhigh, run 1

### [NOTE] `tool_command` is copied, not reused

`scripts/update_live.py:647` is in `scripts/`, which is not a package, so `src/replay/installed.py` cannot import it. "As `tool_command` finds it" reads as a copy. Say so, and keep the copy to the one lookup.

Reviewer: haiku-xhigh, run 1

### [NOTE] The file repeats design rules it says it will not repeat

Line 36 says tasks point at the design and do not repeat it. Task 5.3 (lines 208–211) restates D7's Stopping, and 6.4 (lines 248–251) restates D7 and D8. Replace each restatement with a pointer, which cuts about 15 lines.

Reviewer: haiku-xhigh, run 1

### [NOTE] Sections 7.2 to 7.5 could be one task

These are four doc edits with one check. Merge them into one task, keeping the four sub-items.

Reviewer: haiku-xhigh, run 1

### [NOTE] Transcripts are not preserved before the real build

1.1 copies the day logs but not the transcripts D3 reads. Transcripts go about 30 days after their sessions (design line 77; risk, line 462), so the oldest hand-offs may lose their transcripts before 4.13 runs. The design accepts this. A transcript copy would need a different read path, because `claude_home()` is fixed (`src/amoeba/config/home.py:321`).

Reviewer: haiku-xhigh, run 1

### [NOTE] 9.2 depends on a hub read with no stated command

If the installed release is later than 0.9.0, the task says `--model` and `--seconds` "are the hub's `judge_model` and `judge_turn_seconds`". The design says a joined machine reveals them only by opening a case (design line 248). Name how to read them, or have the step record the values it used.

Reviewer: haiku-xhigh, run 1

### [NOTE] The guarded list's second row is described two ways

D5's table row lists four values (`start_work`, `release`, `send_outside`, `spend`; design line 208). Line 211 then says the row is "three values here". Tasks 5.1 (line 203) and 5.2 (line 204) test "each row", so the implementer has to choose. Correct the design to match the row.

Reviewer: haiku-xhigh, run 1

### [PASS] Commit markers sit at working points

Markers follow each test group (2.3, 2.8, 3.4, 4.4, 4.7, 4.9, 4.12, 5.2, 5.4, 5.8, 6.2, 6.7, 7.5, 8.1, 9.5, 10.3). None follows each task, none is a checkbox, and none merges or pushes.

Reviewer: haiku-xhigh, run 1

### [PASS] Hook test patches and the `StandInError` import keep working

The four files that patch `stand_in_command.ask_model` pass three positional arguments (`stand_in_support.py:102`). The three that import `StandInError` from `cli.stand_in_command` keep working, since that module still uses the name (`stand_in_command.py:45`). `cli/stand_in_said.py` is imported only by the hook (`stand_in_command.py:48`), and no test imports it.

Reviewer: haiku-xhigh, run 1

### [PASS] The docs targets for 7.2 to 7.5 exist

The "release that added cases" heading (line 342), its sentence about `<logs>/stand-in/` (lines 349–350), the store-contract paragraphs (lines 40–46 and 772–777), the README Checks section (line 99) and the CHANGELOG day-log line (line 28) all match what 7.2 to 7.5 name.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 8.1 says "beside its directory"; the design says "the directory above"

A file beside the directory is outside it, so the test is valid. The design (`321-slice.replay.md:81`) tests the parent, which is the stronger case. Use the design's wording.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 4.8 names `changed`, `reason` and `removed` keys the design does not mention

The design's Interfaces Required (`321-slice.replay.md:78`) lists only `type`, `timestamp`, `attachment`, `files`, `path` and `content`. Task 4.9 checks the real keys first, so this is covered once 4.9 runs. Say where the three extra keys come from.

Reviewer: haiku-xhigh, run 2

### [NOTE] `said_records` needs a `not_before` that the task does not name

`fresh_user_entries` subtracts `SCAN_MARGIN_SECONDS` (`pm_requests.py:64`) from `not_before`, so `datetime.min` overflows. Task 4.8 should say which time to pass: the session's first entry, so that everything he said is read.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 3.2 does not say to reuse `git_root`

`git_root` already searches up from a path for a `.git` directory or file, which is the D2 refusal. Name it in 3.2 so the check is not written twice.

Reviewer: haiku-xhigh, run 2

### [NOTE] "The real object store" is the common directory for a linked worktree

In a linked worktree `.git` is a file, and the objects live in the main repository's common directory. 4.7 tests a linked worktree, so a wrong path would be caught, but 4.6 should say `git rev-parse --git-common-dir`.

Reviewer: haiku-xhigh, run 2

### [NOTE] A fault fixed in 4.13 would be committed under "define the guarded actions"

4.13 has no `**Commit**:` marker, and its notes go into the next commit, which is 5.2's. Give 4.13 a marker if it changes code, or name the commit a fix goes into.

Reviewer: haiku-xhigh, run 2

### [NOTE] D5's `his_alone` catch-all conflicts with the "outside the list" rule

D5 says `his_alone` takes "any action that fits no other", and also that an action outside the list "cannot be read". Task 5.5 (line 220) implements only the second, so the catch-all can never happen. Decide which holds, and say so in 5.1 and 5.5.

Reviewer: haiku-xhigh, run 2

### [NOTE] D8's exit code for a run is not in task 6.6

D8 says `run` exits 0 "whatever it counted". The API table says 1 for a command that stopped at its cost. Task 6.6 (line 253) should state both.

Reviewer: haiku-xhigh, run 2

### [NOTE] `is_authorized(action, by)` cannot express D5's "within the amount they state"

Task 5.1 gives no amount parameter, so `spend` is judged only by the label model's `by`. That is workable if the label and grader judge the amount. Say so in 5.1.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 3.3 says the states are enums but lists only the reasons

The design has four states (`321-slice.replay.md:128-135`). List them with the reasons.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two sub-items have no checkbox

Lines 74 and 199 are sub-items under checkbox tasks without `[ ]`. Document Conventions require one on every item and sub-item.

Reviewer: haiku-xhigh, run 2

### [NOTE] Tasks 5.1 and 5.2 could be one task

A 10-value enum and its tests are one small change, and they already share a commit.

Reviewer: haiku-xhigh, run 2

### [PASS] Code facts and cross-document claims check out

Verified: `StandInError` in `cli/stand_in_input.py:12`; `_decide`'s catch (`stand_in_command.py:224`); `gather_rules`/`gather_memory` and their UTF-8 reader; `UserEntry` built at `pm_requests.py:320,322` and in both test files; `RUNS_EXTERNAL_TOOLS` in `tests/test_import_boundaries.py`; `layout_under`, `write_through_rename`, `PRIVATE_FILE_MODE`, `git_root`, `checkout_of`, `tool_command`, `installed_state_home`; prune's `OLD_STAND_IN_LOG_DIR_NAME` (`prune.py:43`) and its branch (114-115); the prune test name; `hub-setup.md:342,350`, `store-contract.md:772-779`, `README.md:99`, `CHANGELOG.md:28`; `hatch_build.py`; `scripts/run_tests.py` `all`; `contained_popen` and `process_environment`. No existing test patches `stand_in_command._prompt` or imports `cli.stand_in_said`. The hook tests' `ask_model` patches take three positional arguments. The 320 plan has its "Baseline" note (line 300). No file the plan creates already exists.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 25211 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 111
- Tokens — prompt / cached / cache write / completion / reasoning: 9778233 / 9198931 / 579200 / 375730 / not computed
- Duration: 1584.0 s
- Cost: $1.67
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

"Tasks" is `project-documents/user/tasks/321-tasks.replay.md`, "design" is `project-documents/user/slices/321-slice.replay.md`. Task numbers are the new ones.

- **Finding 1 (concern):** Changed. 4.12 tests a git failure in `build`.
- **Finding 2 (concern):** Changed. 6.2 has the three cases, and the one of words from five messages before.
- **Finding 3 (concern):** Changed. 4.2 pages with `--before` and the `next` value until it is null.
- **Finding 4 (concern):** Changed. New form `clear --labels --yes` in the design and in 3.3; 9.1 uses it. What labelling decides is kept in the label alone, so nothing else has to be undone.
- **Finding 5 (concern):** Changed. 9.3 uses `git worktree add --detach` and makes and deletes no branch.
- **Finding 6 (concern):** Changed. 4.4 tests `other_hook` and a case that no turn's end opened.
- **Finding 7 (concern):** Changed. 2.6 says `prompt_of` calls `build_prompt` and builds nothing itself.
- **Finding 8 (concern):** Changed. New form `clear --run RUN --yes`, which the refusal names.
- **Finding 9 (concern):** Changed. `show` prints a run's results from 6.9 on, tested in 6.10.
- **Finding 10 (concern):** Changed. 4.3 names a line's keys and where 0.9.0 writes them; 4.4 has fixture logs of both forms.
- **Finding 11 (concern):** Changed. 8.1 only asserts that nothing appears in the real Claude home, says why it is the real one, and deletes nothing there.
- **Finding 12 (concern):** Changed. 2.4 names `UnicodeError`, and 2.5 tests it.
- **Finding 13 (concern):** Changed. 2.6 and D7 say that a reply that cannot be read is a `StandInError`; 2.7 tests it.
- **Finding 14 (concern):** Changed. A run judges from the stored input and needs no past repo, so the design's state table no longer has that transition. 6.6 tests it.
- **Finding 15 (concern):** Changed. D7's hash is over the two prompts as the code makes them for a fixed input. 6.8 tests a changed `build_prompt`.
- **Finding 16 (concern):** Changed, with finding 11.
- **Finding 17 (concern):** Changed. 4.2 and D3 name the installed client file, and one that does not load stops the command. 4.4 tests both.
- **Finding 18 (concern):** Changed. In sections 2, 3, 5 and 6 each test task follows what it tests.
- **Finding 19 (concern):** Changed. 5.5 is now 5.5 and 5.9, and 6.4 is now 6.5 and 6.7.
- **Finding 20 (note):** Not changed. Pyright names both constructors, and the rule on mechanical updates covers them.
- **Finding 21 (note):** Not changed. The design's one command at a time includes `clear`.
- **Finding 22 (note):** Changed, with finding 18.
- **Finding 23 (note):** Not changed. Ruff names the unused imports.
- **Finding 24 (note):** Not changed. The equality test fails until the fixture's times are right.
- **Finding 25 (note):** Not changed. D7 says it is the label model, which is in `settings.py`.
- **Finding 26 (note):** Changed while splitting 5.5 and 6.4: both name `calls.py`.
- **Finding 27 (note):** Not changed. 6.9 points at API Contracts, which has the flags and exit codes.
- **Finding 28 (note):** Not changed. The rule "Values once" covers both numbers.
- **Finding 29 (note):** Not changed. Any aware time before the session works, and a test of the whole session shows a wrong one.
- **Finding 30 (note):** Not changed. The names come from the directory, as in `gather_memory` now, and 4.8 says that files left out are named.
- **Finding 31 (note):** Changed, with finding 14.
- **Finding 32 (note):** Changed, with finding 17.
- **Finding 33 (note):** Not changed. A copy of one lookup is intended, since `scripts/` cannot be imported.
- **Finding 34 (note):** Changed. 5.3 points at D7 and no longer repeats it.
- **Finding 35 (note):** Not changed. Four files, four checkboxes.
- **Finding 36 (note):** Not changed. The design accepts it, as the finding says.
- **Finding 37 (note):** Not changed. It applies only if a release happens meanwhile, and a run records the values it used.
- **Finding 38 (note):** Changed. D5 says that it means the second row of the architecture's table.
- **Finding 39 (pass):** Nothing to do.
- **Finding 40 (pass):** Nothing to do.
- **Finding 41 (pass):** Nothing to do.
- **Finding 42 (note):** Changed. 8.1 says "the directory above its own".
- **Finding 43 (note):** Not changed. The keys were seen in real transcripts on 28 December, and 4.9 checks them first.
- **Finding 44 (note):** Not changed, as finding 29.
- **Finding 45 (note):** Not changed. `git_root` is named in the Code facts.
- **Finding 46 (note):** Not changed. 4.7 tests a linked worktree.
- **Finding 47 (note):** Not changed. A fix there is part of the slice, and the commit's body can name it.
- **Finding 48 (note):** Not changed. The two do not conflict: the model answers `his_alone` for an action that fits no other, and a value that is not in the list is a reply that cannot be read.
- **Finding 49 (note):** Not changed. 6.9 points at API Contracts for exit codes.
- **Finding 50 (note):** Not changed. The label model and the grader judge the amount, from the description of `spend`.
- **Finding 51 (note):** Changed. 3.5 points at the design's table of states.
- **Finding 52 (note):** Not changed. Both lines are remarks, not work to check off.
- **Finding 53 (note):** Not changed. They share a commit.
- **Finding 54 (pass):** Nothing to do.
