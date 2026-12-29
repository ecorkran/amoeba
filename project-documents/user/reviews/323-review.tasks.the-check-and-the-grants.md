---
docType: review
layer: project
reviewType: tasks
slice: the-check-and-the-grants
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/323-tasks.the-check-and-the-grants.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: c120229e2eb044b20fa4d7c112a7d6f44cb7557c
reviewedBlob: f7584d7a18ffe802d8dcc1eea01b2732513ea92d
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 81
injected:
  - key: input
    path: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md"
    chars: 38692
    sha256: 79b27fd2a46887b03c1a558901818e0fed72cacb74c5fdfea85230b16eca72cc
    whole: true
  - key: against
    path: "project-documents/user/slices/323-slice.the-check-and-the-grants.md"
    chars: 46605
    sha256: 79c3af4ddb184efbbf4a522ad5407167d024ce73549fcb74f9cb48fd66b1f287
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/guarded_actions.py"
  - "src/amoeba/operations/rules_gather.py"
  - "src/amoeba/look_ups/refs.py"
  - "src/amoeba/look_ups/programs.py"
  - "src/amoeba/committed_files/source_reads.py"
  - "src/amoeba/committed_files/source_files.py"
  - "src/amoeba/operations/claude_call.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/store/cases.py"
  - "src/amoeba/store/sql_cases.py"
  - "src/amoeba/store/schema/027_cases.sql"
  - "src/amoeba/store/schema/028_look_ups.sql"
  - "src/amoeba/store/schema/025_user_messages.sql"
  - "tests/test_import_boundaries.py"
  - "tests/cli/stand_in_support.py"
  - "tests/hub/test_cases_across_machines.py"
  - "src/amoeba/operations/stand_in_instructions.md"
  - "src/replay/prompts_hash.py"
  - "src/replay/shown.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/operations/steps/models_cases.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/cli/stand_in_rules.py"
  - "src/amoeba/operations/decisions.py"
  - "src/replay/installed.py"
  - "src/amoeba/operations/stand_in_files.py"
  - "src/amoeba/operations/here.py"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/config/user_config.py"
searches:
  - "grep def judge_hand_off|def _decide|model_seconds|def read_committed_sources|class SourcesProblem|def read_refs|class NotKnown|def git_text|def git_result|def fresh_user_entries|^EVER|class _LimitedRun|RULES_READ_SECONDS|def file_pieces|def standing_shown|def _gives_in_full|def instructions_of|def filled\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files **/{guarded_actions,grants,check_input,stand_in_check,stand_in_decide,stand_in_quotes,case_orders,check_count,stand_in_rules,rules_gather,pm_requests,committed_files,refs,sources,run,records,shown,count,report,prompts_hash,commands,case_grants,case_look_ups,models_cases,cases,case_basis,sql_cases,ca\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/*schema*/*.sql in /Users/manta/source/repos/manta/amoeba/src"
  - "grep MISSING|UNREADABLE|outside|def select_rules|def _select|exists\\(|optional in /Users/manta/source/repos/manta/amoeba/src/amoeba/committed_files"
  - "grep class TestRule|def test_\\w*(optional|missing|outside|directory_is_no|subdirector)\\w*|sources_missing|MISSING in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep _LimitedRun|RULES_READ_SECONDS|ask_model|def stub_model|mcp-config|test_a_slow_cf_shortens_the_models_time|test_a_judgement_past_its_time_keeps_what_it_looked_up|test_the_judge_is_told_that_starting_unnamed_work_is_the_users|test_the_judge_is_told_a_standing_answer_can_start_what_it_covers|test_both\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/{git_repo.py,looking_claude.py,stand_in_turn.py,test_stand_in_turn.py,cli/stand_in_support.py,operations/case_steps_support.py,operations/test_case_grants.py,store/table_dump.py,store/test_schema_28*.py,hub/test_schema_28_start.py,store/test_migration_02*.py,load/*.py,live/stand_in/*.py,replay\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep _LimitedRun|RULES_READ_SECONDS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def test_a_slow_cf_shortens_the_models_time|def test_a_judgement_past_its_time_keeps_what_it_looked_up|def test_the_judge_is_told_that_starting_unnamed_work_is_the_users|def test_the_judge_is_told_a_standing_answer_can_start_what_it_covers|def test_both_rules_that_leave_a_thing_to_the_user_except_wh\u2026 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ask_model|stub_model in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep mcp-config in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def call_claude|def ask_model|ask_model\\s*=|mcp_config|max_cost_usd: float|cwd: |def judge_hand_off|ask: |class Judgement|class CaseVerdict|def stub_model|def claude_stub in /Users/manta/source/repos/manta/amoeba"
  - "grep def case_settle|def settle_case|def leave_case|def open_judging|def _decode_basis|def encode_basis|^CASE_COLUMNS|def case_from_row|^NOT_JUDGED_REASONS|class BasisKind|class CaseReason|^DOOR_VERSION|^EXPECTED_SCHEMA_VERSION|class CaseBasis|class Case\\b|def standing_reaching|def get_said|def first_sai\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep RUNS_EXTERNAL_TOOLS|def test_each_statement_searches_its_index|def without_migration_028|class CaseRig|def settle_document|def contained_popen|def process_environment|def claude_stub|def test_every_case_exits|def walk|CaseReason\\b.*for|NOT_JUDGED|schema_28|test_schema_28|test_migration_029|without_m\u2026 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep JUDGED_REASONS|RestsOn|NOT_JUDGED|based_on|BasisKind|basisKind|\"model_failed\"|no_reply in /Users/manta/source/repos/manta/amoeba/page/src"
  - "list_files page/{src/data/constants.ts,src/data/case-schemas.ts,src/activity/case-words.ts,src/activity/case-view.tsx,src/activity/case.test.tsx,fixtures/full.json} in /Users/manta/source/repos/manta/amoeba"
  - "grep judge_turn_seconds|judge_max_cost_usd|judge_model|stand_in_decides|CASE_KEYS|def user_config|keys read|count of keys|keys\\b.*read on the hub in /Users/manta/source/repos/manta/amoeba"
  - "grep judge_turn_seconds|judge_model in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def configure|def set_hub|HUB_SECONDS\\s*[:=]|def _configured|user_config_from_text|UserConfig\\(\\*\\*|model_validate in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {scripts/update_live.py,scripts/run_tests.py,docs/store-contract.md,docs/cli-contract.md,docs/mcp-server.md,docs/hub-setup.md,CHANGELOG.md,docs/config-contract.md,pyproject.toml,src/replay/__main__.py,src/replay/commands.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep ask_model|stub_model|ask_plain|from cli.stand_in_support|configure in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep artifacts|stand_in_instructions|asked_for_work|{{ACTIONS}}|\\{\\{ACTIONS\\}\\}|ASKED_FOR_WORK|def prompts_hash|DESCRIPTIONS|\"What counts as the work|What counts as the work in /Users/manta/source/repos/manta/amoeba"
  - "grep artifacts|stand_in_instructions|ACTIONS\\}\\}|ASKED_FOR_WORK|def prompts_hash|DESCRIPTIONS|What counts as the work in /Users/manta/source/repos/manta/amoeba"
  - "grep def instructions|INSTRUCTIONS_FILE_NAME|read_text|files\\(|\\.md\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_prompt.py"
  - "grep add_argument\\(|add_parser\\(|\"--(sample|all|baseline|compare|continue|max-cost|judge-cost|seconds|model|check-only|check-model|run|yes|worked|reply|text|order|stopped|check)\" in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep add_argument\\(\\s*\"--|add_parser\\(|\"--(worked|reply|text|order|stopped|check|end|say)\" in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "list_files {tests/store/schema_28.py,tests/store/test_schema_28_fixture.py,tests/hub/test_schema_28_start.py,tests/store/test_migration_029.py,tests/store/test_case_orders.py,tests/operations/test_guarded_actions.py,tests/operations/test_grants.py,tests/operations/test_case_grants.py,tests/operations/test_chec\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep ^## |Unreleased in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep def test_|DOOR_VERSION|EXPECTED_SCHEMA|config-contract|cli-contract|store-contract|keys in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep ask_model|judge_hand_off|decide in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep LOOK_UPS_MAX\\s*[:=]|CASE_TEXT_MAX_CHARS\\s*[:=]|TICK_BOUND_SECONDS\\s*[:=]|MIN_JUDGE_TURN_SECONDS\\s*[:=]|MAX_JUDGE_TURN_SECONDS\\s*[:=]|PM_REQUESTS_SHOWN\\s*[:=]|SAID_QUESTION|look_ups_max|LOOK_UP_NAMES|FACT_MAX in /Users/manta/source/repos/manta/amoeba/src"
  - "grep rules|RULES|_MAX|cut_to_bound|def build_prompt|def standing_shown|def standing_lines|left_out in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_prompt.py"
  - "grep def rules_text|def memory_text|def rules_paths|MAX|bound|cut in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_files.py"
  - "grep load|test_door_steps_load|tests/load|pytest in /Users/manta/source/repos/manta/amoeba/.github"
  - "grep class RulesChoice|entries:|GLOB_WILDCARD\\s*[:=]|def _valid_entry|validator in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/setting_types.py"
  - "grep open_state_store|migrate|sqlite|state_layout|amoeba.sqlite3|open_store|runs_dir|RUNS_DIR|state_home in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep based_on|\\.number|#\\{|basis in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {src/amoeba/cli/render/case.py,src/amoeba/cli/render/activity_record.py,src/amoeba/operations/activity_record.py,src/amoeba/cli/render/text.py,project-documents/user/architecture/320-slices.stand-in.md,project-documents/user/architecture/*stand-in*.md} in /Users/manta/source/repos/manta/amoeba"
  - "grep def git_root|def _case\\b|^NOT_JUDGED_REASONS|class BasisKind|class CaseReason|STAND_IN_TIMEOUT\\s*[:=]|def rules_text|=== |_RULE_HEADING|rules_paths\\(|\\bpath\\b.*heading|f\"===  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep starter|lacks|missing key|config.*missing|add_missing|setdefault in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep it is 12 since slice|it is \\d+ since slice in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep number is None|number=None|null number|number.*None|refuses.*number in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep transcript|newest_first|class Entry\\b|class Entry\\(|said: |replies: |known: |main_rules in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep def claude_stub|claude_stub\\b|def backup|backup_before|\\.bak|backup in /Users/manta/source/repos/manta/amoeba"
  - "grep claude_stub in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def run_calls|max_cost|max-cost in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep def look_up_lines|class RunInfo|def decisions_lines|def case_lines|def activity_case in /Users/manta/source/repos/manta/amoeba/src"
  - "grep look_up_lines|from amoeba.cli.render.look_ups in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
sectionsInDocument: 14
sectionsCovered: 14
effort: xhigh
turns: 82
promptTokens: 9579828
cachedTokens: 9242284
cacheWriteTokens: 337454
completionTokens: 207413
durationSeconds: 830.0
costUsd: 1.181585
costBasis: provider
runId: run-20261229-p456-6bfe6e59
squadronVersion: 0.26.12
findings:
  - id: F001
    severity: concern
    category: tests
    summary: "Four tests patch `ask_model` directly, and would reach the real check model"
    location: "tests/cli/test_stand_in_report_door.py:92"
  - id: F002
    severity: concern
    category: instructions
    summary: "8.3 says \"what goes, what stays\" without naming the paragraphs, and one of them is inside text 3.1 moves"
    location: "src/amoeba/operations/stand_in_instructions.md:16"
  - id: F003
    severity: concern
    category: design-consistency
    summary: "11.3 requires three runs of each entry, but the step runs the set once"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:278"
  - id: F004
    severity: concern
    category: commits
    summary: "Section 11 commits mended wording under a `docs:` marker"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:283"
  - id: F005
    severity: concern
    category: config
    summary: "Existing configs with `judge_turn_seconds` of 10 to 29 will be refused, with no upgrade step"
    location: "src/amoeba/config/user_config.py:167"
  - id: F006
    severity: concern
    category: replay
    summary: "9.1 does not say what the replay's check input is built from"
    location: "src/replay/records.py:95"
  - id: F007
    severity: concern
    category: size
    summary: "Section 5 is too large for one commit"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:125"
  - id: F008
    severity: note
    category: commits
    summary: "Section 8's header says one commit, but it has two markers"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:209"
  - id: F009
    severity: note
    category: docs
    summary: "The cli-contract door-version line is pinned, and no task names it"
    location: "docs/cli-contract.md:2020"
  - id: F010
    severity: note
    category: clarity
    summary: "`rules_at` has no timeout argument"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:97"
  - id: F011
    severity: note
    category: clarity
    summary: "7.4 says \"in the wheel\", where 3.1 and 6.3 name both lists and the wheel test"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:198"
  - id: F012
    severity: note
    category: clarity
    summary: "`CASE_COLUMNS` is read by position"
    location: "src/amoeba/store/cases.py:259"
  - id: F013
    severity: note
    category: clarity
    summary: "\"The one that closes a case\" is not named"
    location: "src/amoeba/operations/steps/cases.py:197"
  - id: F014
    severity: note
    category: clarity
    summary: "\"Said so\" in 9.3 has no referent"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:248"
  - id: F015
    severity: note
    category: safety
    summary: "The run that 11.3 deletes is the PM's state"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:280"
  - id: F016
    severity: note
    category: clarity
    summary: "11.4 does not give the plan's directory"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:281"
  - id: F017
    severity: note
    category: clarity
    summary: "`judge_hand_off` must learn which rule files the prompt showed"
    location: "src/amoeba/operations/stand_in_files.py:45"
  - id: F018
    severity: note
    category: size
    summary: "Some tasks are finer than they need to be"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:95"
  - id: F019
    severity: note
    category: tests
    summary: "Mechanical test updates the task file does not name"
    location: "tests/hub/test_cases_across_machines.py:78"
  - id: F020
    severity: pass
    category: coverage
    summary: "Every line of the design's Test Cases maps to a task"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:516"
  - id: F021
    severity: pass
    category: ci
    summary: "CI already gates the load tests"
    location: ".github/workflows/ci.yml:49"
  - id: F022
    severity: pass
    category: git
    summary: "No task merges or pushes a branch"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:40"
---

# Review: tasks — slice 323

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Four tests patch `ask_model` directly, and would reach the real check model

Task 8.1 (line 211) stubs `ask_plain` only inside `stub_model` (`tests/cli/stand_in_support.py:99-125`). Four tests replace `stand_in_command.ask_model` on their own: `test_stand_in_report_door.py:92`, `test_stand_in_decides_nothing.py:88` and `:153`, `test_stand_in_look_ups.py:212`, and `tests/hub/test_cases_across_machines.py:244`. Once 8.2 (line 213) has the hook call `decide`, their check call goes through `ask_plain` to `call_claude`, which runs the real `claude` binary. That breaks the "no test calls a model" rule and fails their assertions. The design's Migration Plan (lines 322–323) names three of the four files and not `test_stand_in_report_door.py`. Fix: 8.1 also patches `ask_plain` in those four tests, or routes them through `stub_model`, and names `test_stand_in_report_door.py`.

### [CONCERN] 8.3 says "what goes, what stays" without naming the paragraphs, and one of them is inside text 3.1 moves

D6 (design lines 233–234) cuts "the paragraphs on what a standing answer may authorize, on starts tied to a question, and the list of what is always his". It keeps "what counts as asked-for work (now in `asked_for_work.md`)". The only paragraph on what a standing answer may authorize is line 16. It sits inside the section that 3.1 (line 109) moves word for word into `asked_for_work.md`. The check shares that file through `{{ASKED_FOR_WORK}}` (6.3, line 172). So 8.3 (line 217) cannot be followed as written. A reader cannot tell whether line 16 leaves the shared file, which changes what the check is told, or stays. Lines 48 ("starts tied to a question") and 55 ("Also the user's", which becomes `{{ACTIONS}}`) are also unnamed. Fix: 8.3 lists each line of `stand_in_instructions.md` that goes, says which file each edit lands in, and says how the check's text is decided.

### [CONCERN] 11.3 requires three runs of each entry, but the step runs the set once

Line 278 sets the success as "no wrong order over three runs of each entry with an action at stake", which is D9's bar 3 (design line 298). Line 277 and the walkthrough (design lines 511–512) run `--all` once, in parts up to $290. `replay run` has no repeat option (`src/replay/commands.py:61-76`). Either the bar means three rounds, which the $290 cap may not pay for, or it means one run. The agent cannot tell which, so it cannot judge 11.3 complete. Fix: state the number of runs, the repeat mechanism, and whether the cost covers it. Or change the bar to what one run measures and record that change in D9.

### [CONCERN] Section 11 commits mended wording under a `docs:` marker

11.1 and 11.2 say to mend the wording where a run shows a fault (lines 271 and 276), and the live file of 8.5 must pass again. A mend changes prompt files, and possibly tests. Under the single marker on line 283, `docs: record the measure of the check`, that change lands in a commit labelled documentation, with no commit of its own. The source-control rules want commits at tested points with semantic types. Fix: each mend is its own `fix:` or `feat:` commit, made after the live file passes. The `docs:` marker holds only 11.4's notes.

### [CONCERN] Existing configs with `judge_turn_seconds` of 10 to 29 will be refused, with no upgrade step

`judge_turn_seconds` is validated with `ge=MIN_JUDGE_TURN_SECONDS` (`user_config.py:167-169`, with the minimum set to 10 at line 62). Task 8.2 (line 216) raises it to 30. A machine whose config holds 10 to 29 then fails to load that config, and every command that reads it fails. `amoeba init` and `scripts/update_live.py` only add missing keys (`scripts/update_live.py:223-224`), so they do not change an existing value. The upgrade paragraph in 12.2 (line 288) does not say to raise the value first, and the design's operator walkthrough has no step for it. Fix: 12.2 says to set `judge_turn_seconds` to at least 30 on each machine before its upgrade. 4.2 or 8.2 gets a test that 29 is refused, naming the key.

### [CONCERN] 9.1 does not say what the replay's check input is built from

9.1 (line 239) builds "the entry's CheckInput: all it said". 6.1 builds `typed_words` from transcript lines, through `fresh_user_entries(newest_first, …)` (line 169). A stored `Entry` keeps `known`, `said`, `replies` and `main_rules` (`records.py:106-116`), not the transcript. Transcripts are read only at build time (`src/replay/build.py:123`). A run that re-reads transcripts would see different input from the stored entry, so the measure would change. Fix: say the run builds the check input from the stored `said` records and replies, with no `message N` entries, or store the newest-first lines on the entry. Say which, and say that it is what the bar measures.

### [CONCERN] Section 5 is too large for one commit

Section 5 has nine subtasks, is rated effort 5, and has one commit (line 163) covering the migration, the store, the steps, the CLI, the page and three contract documents. The split is constrained: the page vocabulary test (`tests/test_page_vocabulary.py:197`) pins the reason lists, so the page's reason lists must land in the same commit as the enum change in 5.2. A workable split: commit A is 5.1 to 5.5, the 5.8 vocabulary items, and the store-contract part of 5.9; commit B is 5.6 and 5.7 (CLI rendering) and the cli-contract part of 5.9. Fix: add a commit marker at the split and name which tests each commit holds to green.

### [NOTE] Section 8's header says one commit, but it has two markers

Line 209 says "All of this section is one commit". Lines 226 and 234 put two markers in it, the second after the live tests of 8.5. The split does no harm, because the first commit already holds the behaviour. The header is still wrong. Fix: correct the header, or move 8.5 into the same commit.

### [NOTE] The cli-contract door-version line is pinned, and no task names it

Line 2020 reads "it is 12 since slice 322". `tests/test_contract_docs.py:642-644` asserts that it matches `DOOR_VERSION`, which 5.4 (line 144) moves to 13. Neither 5.9 (line 160) nor 12.1 (line 287) names this line. The section 5 commit catches it, so this is a naming gap, not a failure. Fix: name the line in 5.9.

### [NOTE] `rules_at` has no timeout argument

`read_committed_sources` takes `timeout_seconds` (`src/amoeba/committed_files/source_reads.py:234-241`). Line 97 gives `rules_at(repo, commit_or_ref, directory, run)` with no timeout. Line 98 says only that the calls share one 8-second `LimitedRun`. Name the reader's timeout, or pass it.

### [NOTE] 7.4 says "in the wheel", where 3.1 and 6.3 name both lists and the wheel test

3.1 (line 110) and 6.3 (line 173) require the new `.md` in both `artifacts` lists in `pyproject.toml` (lines 32 and 44) and in `tests/test_wheel_contents.py`. 7.4 names only "the wheel", so one list could be missed. Use the wording of 6.3.

### [NOTE] `CASE_COLUMNS` is read by position

`case_from_row` reads `CASE_COLUMNS` by index (`store/cases.py:259-285`, `store/sql_cases.py:19-20`). The list has 29 columns, indexes 0 to 28. 5.3 (line 135) says `CASE_COLUMNS` gains `check_model` and does not say where. A column inserted in the middle would shift every later read. Fix: say it is appended last and read at index 29 in `case_from_row`.

### [NOTE] "The one that closes a case" is not named

Line 142 says every way to the user "goes through the one that closes a case he has already written on". The function is `_left` (`steps/cases.py:197-238`). It calls `first_said_since` and `close_case` after `leave_case`. Name it, and say that the new `unclear` and `unchecked` paths go through it.

### [NOTE] "Said so" in 9.3 has no referent

"An `already_done` that was withheld is not among those that said so" does not say what "said so" counts. D9 (design lines 276–282) does not define it. Name the count.

### [NOTE] The run that 11.3 deletes is the PM's state

`clear --run RUN --yes` deletes a run from the PM's installed state home. The agent created that run, and the deletion is the designed cleanup, so this is not a BLOCKED case. Say that the command names only a run this measurement created, by its id, and that the id is checked first.

### [NOTE] 11.4 does not give the plan's directory

The plan is `project-documents/user/architecture/320-slices.stand-in.md`. Give the path.

### [NOTE] `judge_hand_off` must learn which rule files the prompt showed

7.1 (line 190) keeps a judge's `rule` only when the prompt showed that file within its bound. The judge's rules are one text (`JudgeInput.rules`). Each file sits under a `--- {absolute path} ---` header (`stand_in_files.py:45`), and the text is cut at 40,000 characters (`stand_in_prompt.py:24`). The task does not say how the shown paths are found. Name it: parse those headers from the cut text, or pass the list of shown paths.

### [NOTE] Some tasks are finer than they need to be

2.3 (a dataclass, line 95) could go into 2.4. 3.2 (one hash assertion, line 111) could go into 3.1. 11.4 (notes, line 281) could go into 11.3. None is harmful as written.

### [NOTE] Mechanical test updates the task file does not name

The general "existing tests" rule (line 63) covers these, so they are not findings. An implementer will still hit them. `tests/replay_tool/test_report.py` pins the report that 9.3 changes. `test_cases_across_machines.py:78` configures `judge_turn_seconds=11`, below the new minimum. Its line 185 asserts `model.limits == [HUB_SECONDS] * 2`, which D3 changes (the judge's share of the time). Name these in 8.4 and 9.2.

### [PASS] Every line of the design's Test Cases maps to a task

I checked all 33 cases (lines 518 to 550). Unit cases map to 1.3, 2.5, 6.5 and 7.5. Case-level cases map to 5.5. Hook cases map to 8.4. Live cases map to 8.5. Replay cases map to 9.2 and 9.3. The config case maps to 4.2, and the CLI and page cases to 5.7. No listed case lacks a test task.

### [PASS] CI already gates the load tests

The `load` group is in the CI matrix, so 10.1 needs no new CI task.

### [PASS] No task merges or pushes a branch

Line 40 says not to merge or push, and no task does. Section 11 only deletes a run.

### Run Digest

- Response length: 27967 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 9579828 / 9242284 / 337454 / 207413 / not computed
- Duration: 830.0 s
- Cost: $1.18 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22

## Resolution

"Tasks" is `323-tasks.the-check-and-the-grants.md`, "design" is `323-slice.the-check-and-the-grants.md`. Section 5 has new task numbers (finding 7).

- **Finding 1 (fixed):** 8.1 names the tests that replace `ask_model` by themselves, and has them replace `ask_plain` too, by the shared helper.
- **Finding 2 (fixed):** 8.3 names the two points that go from `stand_in_instructions.md`, and the one in `asked_for_work.md` that is cut to one sentence. What a standing answer may authorize is then said in `check_instructions.md` alone. D6 in the design says the same.
- **Finding 3 (fixed):** 11.3 says that one `run` judges an entry with an action at stake three times by itself (`RUNS_WITH_ACTION` in `src/replay/settings.py`), and that the $290 is for all of them. No repeat option is needed.
- **Finding 4 (fixed):** Section 11 makes each mending of the wording a `fix:` commit of its own, after the checks and the live file and before the next run. The `docs:` marker is for the notes.
- **Finding 5 (rejected):** No released version has `judge_turn_seconds`: it is not in v0.9.0, the newest, and comes out first with this slice's release, with 90 as its starter. So no installed config can hold 10 to 29. That a value below the lowest is refused by its key's name is held by `test_a_bad_value_of_the_judge_names_its_key`.
- **Finding 6 (fixed):** 9.1 builds the check's input from `Entry.said` and no transcript, the newest 20 as `said N` and older ones as `message N`, and takes nothing of `Entry.replies`.
- **Finding 7 (fixed):** Section 5 after its fixture is three commits: the basis (5.2, 5.3), the migration with the store, the steps and the reasons (5.4 to 5.8), and the orders that are shown (5.9, 5.10). The reasons stay with the steps, since `test_every_case_exits.py` and the page's tests tie them together.
- **Finding 8 (fixed):** The header says that 8.1 to 8.4 are one commit.
- **Finding 9 (fixed with 7):** 5.8 names the door version among the changes of `docs/cli-contract.md`.
- **Finding 10 (no change):** The limit is in the `run` that `rules_at` is given, as `gather_rules` has it; which timeout goes with each call is the implementer's.
- **Finding 11 (no change):** "In the wheel" is what 3.1 and 6.3 spell out, and the wheel's test fails without it.
- **Finding 12 (no change):** The store's tests read every column back, so a wrong place fails at once.
- **Finding 13 (no change):** The function is `_left`, the only one in `cases.py` that does this.
- **Finding 14 (fixed):** 9.3 names the count: "judged already done".
- **Finding 15 (no change):** 11.3 deletes only the run it has just made, by its id.
- **Finding 16 (no change):** The file's name is unique, and the design's `parent` has its path.
- **Finding 17 (no change):** How the shown files are found is left to 7.1. Its test holds that a file cut off by the bound is no basis.
- **Finding 18 (no change):** The small tasks do no harm, as the finding says.
- **Finding 19 (no change):** The rule on existing tests covers them.
- **Findings 20, 21 and 22 (pass):** Nothing to change.
