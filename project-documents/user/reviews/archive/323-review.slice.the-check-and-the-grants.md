---
docType: review
layer: project
reviewType: slice
slice: the-check-and-the-grants
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/323-slice.the-check-and-the-grants.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 73b6760d2d4060fb07511ae56730114a0e0960fe
reviewedBlob: 8e9af3bcaf0fe637082295bee656ad7f6610d67b
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/323-slice.the-check-and-the-grants.md"
    chars: 37265
    sha256: f3549985459f27d8e4cb204390d774353370cd5fde135c5e45c84f2a3e760d9a
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 38115
    sha256: 63b3a8f31ca0d10ef972c3a87c2963167a1cc8b812a96ad3dc00efe8f0eace33
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/guarded_actions.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/amoeba/operations/claude_call.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/store/schema/027_cases.sql"
  - "src/amoeba/store/schema/028_look_ups.sql"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/operations/steps/case_basis.py"
  - "src/amoeba/operations/steps/models_cases.py"
  - "src/amoeba/cli/stand_in_rules.py"
  - "src/amoeba/operations/rules_gather.py"
  - "src/replay/shown.py"
  - "src/amoeba/operations/stand_in_instructions.md"
  - "src/amoeba/operations/stand_in_prompt.py"
  - "src/amoeba/operations/stand_in_files.py"
  - "src/amoeba/operations/stand_in_reply.py"
  - "src/amoeba/operations/judge_input.py"
  - "src/replay/run.py"
  - "src/replay/prompts_hash.py"
  - "src/replay/commands.py"
  - "tests/test_import_boundaries.py"
  - "src/replay/settings.py"
  - "docs/store-contract.md"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "docs/hub-setup.md"
  - "src/amoeba/upstream/main_branch.py"
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/replay/kept.py"
  - "src/amoeba/store/sql_cases.py"
  - "src/amoeba/store/cases.py"
  - "src/replay/grade.py"
  - "src/replay/known_then.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/committed_files/rule_entries.py"
  - "src/amoeba/config/user_config.py"
searches:
  - "list_files src/amoeba/operations/**/* in ."
  - "list_files src/amoeba/store/**/* in ."
  - "list_files src/replay/**/* in ."
  - "list_files src/amoeba/cli/**/*stand_in* in ."
  - "grep DOOR_VERSION\\s*= in ."
  - "grep def judge_hand_off|def call_claude|def ask_model|AUTHORIZED_BY|class GuardedAction|def git_read|main_branch|def gather_rules|judge_turn_seconds|judge_max_cost_usd|check_model|answer_model|stand_in_decides|remove-hooks|remove_hooks|RUNS_EXTERNAL_TOOLS in /Users/manta/source/repos/manta/amoeba"
  - "grep SAID_LIST_LIMIT\\s*[:=]|SAID_TEXT_MAX_CHARS\\s*[:=]|LOOK_UPS_MAX\\s*[:=]|fact.*max|FACT_MAX|LOOK_UP_FACT|MAX_CHARS\\s*[:=]|MAX_CHARS: Final|MAX_FACT|_CUT_|CUT_CHARS|cut_chars|_CHARS: Final in /Users/manta/source/repos/manta/amoeba/src"
  - "grep case_keep_days|case_open_days|said_keep_days|KEEP_DAYS|keep_days in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def first_said_since|def get_said|def said_of_session|def find_said|expires_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/said.py"
  - "grep sqlite_sequence|owner trigger|rebuild|_owner_required|CREATE TABLE .* AS|RENAME TO in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA|SCHEMA_VERSION|schema_version|== 28|\"028\"|028_|DOOR_VERSION|door_version in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION|SCHEMA_VERSION|EXPECTED_SCHEMA in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep cases|case_look_ups|look_ups|orders in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep ^DOOR_VERSION|^EXPECTED_SCHEMA_VERSION|^SCHEMA_VERSION|DOOR_VERSION: Final|EXPECTED_SCHEMA_VERSION: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep AMOEBA_HOME|XDG_CONFIG_HOME|XDG_STATE_HOME in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep add_command\\(\\s*$|\"standing\"|\"activity\"|\"said\"|\"decisions\"|\"init\"|\"record-said\"|\"list\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep AMOEBA_LIVE_CHANNEL_MODEL|CHANNEL_MODEL|def main|add_parser\\(|\"say\"|\"end\"|--worked|--reply|--check|first line|model asked in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files tests/**/stand_in_turn* in ."
  - "grep \"--text\"|add_argument\\(\"--text|add_argument\\(\"--stopped|\"standing\"|STANDING_COMMAND|\"activity\"|\"said\"|\"add\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep CaseVerdict\\.SETTLED|verdict=\"settled\"|\"verdict\": \"settled\"|CaseSettleRequest\\(|case_settle\\(|\"case_settle\"|model asked: 1|times_asked\\(.*== 1|== 1\\s*$ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep prompts_hash|PROMPTS_HASH|[0-9a-f]{64} in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep package-data|force-include|\\[tool.hatch|include\\s*=|\\[tool.setuptools|package_data|\\*\\.md in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep model asked|settled in /Users/manta/source/repos/manta/amoeba/tests/test_stand_in_turn.py"
  - "list_files scripts/**/* in /Users/manta/source/repos/manta/amoeba"
  - "grep restore|backup|Backup|Restore in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep call_claude|NO_TOOLS|look_ups=|work_directory|tools= in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep class RunResult|class RunInfo|class Entry\\b|class LabelReply|grade:|check|actions: in /Users/manta/source/repos/manta/amoeba/src/replay/records.py"
  - "grep def git_read|ALLOWED|_COMMANDS|\"show\"|\"for-each-ref\"|\"ls-tree\"|\"rev-parse\"|\"cat-file\"|def _argv|ALLOWED_SUBCOMMANDS|READ_ONLY in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/git_read.py"
  - "grep ^def |target: |^    target|-> SourcesProblem|-> CommittedSources|symlink|mode|120000|ls-tree in /Users/manta/source/repos/manta/amoeba/src/amoeba/committed_files"
  - "list_files {src/amoeba/cli/render/case.py,src/amoeba/cli/render/activity_record.py,page/src/activity/case-view.tsx,page/src/activity/case-words.ts,page/src/data/*,src/amoeba/operations/case_models.py,src/amoeba/operations/activity_record.py,page/src/activity/*.tsx,page/fixtures/*.json} in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_|fixtures/|full\\.json|DOOR|door|CASE|case in /Users/manta/source/repos/manta/amoeba/tests/test_page_fixtures.py"
  - "grep baseline in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep 323|the-check|grants in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep SAMPLE_WITH_ACTION|SAMPLE_WITHOUT_ACTION|def sample_ids|def build_sample|def make_sample|def _pick|len\\(|range\\( in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep CaseVerdict\\.SETTLED|verdict=\"settled\"|CaseSettleRequest\\(|\"verdict\":\\s*\"settled\"|verdict=CaseVerdict in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep LAPSE_JUDGEMENTS|no_reply|NO_REPLY|SETTLE_CASE\\b|CLOSE_CASE\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_cases.py"
  - "grep MIN_JUDGE_TURN_SECONDS|MAX_JUDGE_TURN_SECONDS|MAX_CASE_DAYS|judge_max_cost_usd: Annotated|judge_turn_seconds: Annotated in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep \"case:|case:\\{|CASE_PREFIX|case_prefix|startswith\\(\"case|\"case\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def case_command|activity case|\"activity \" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/shown_commands.py"
  - "grep def read_run|def write_run|model_validate|ValidationError|class _Model|extra=|ConfigDict in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "list_files **/stand_in*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/{guarded_actions,main_branch,git_read,case_models,case_basis,models_cases,cases,case_ends,sql_cases,case_values,shown,run,count,report,records,commands,prompts_hash}.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/{test_import_boundaries.py,stand_in_turn.py,update_live.py,cli-contract.md,mcp-server.md,store-contract.md,config-contract.md,hub-setup.md} in /Users/manta/source/repos/manta/amoeba"
  - "grep def judge_hand_off|def call_claude|def ask_model|judge_turn_seconds|judge_max_cost_usd|judge_model|check_model|stand_in_decides|DOOR_VERSION\\s*=|SCHEMA_VERSION|REWRITE|def gather_rules|def git_read|def main_branch|def for_each_ref|def is_link|CLAUDE\\.md|AGENTS\\.md in /Users/manta/source/repos/manta/amoeba/src"
  - "grep close_case\\(|def close_case|def settle_case|def sweep_cases|NO_REPLY|no_reply|def first_said_since|closed_said|def leave_case|def decline_case|CaseVerdict|FAILED =|class CaseVerdict|class CaseReason|class CaseSettleOutcome in /Users/manta/source/repos/manta/amoeba/src"
  - "grep SAID_LIST_LIMIT\\s*(:|=)|SAID_TEXT_MAX_CHARS\\s*(:|=)|LOOK_UPS_MAX\\s*(:|=)|DOOR_VERSION\\s*(:|=)|door_version.*=\\s*\\d+|^\\s*(DOOR|WIRE|PROTOCOL)_VERSION|def said_of_session|def standing_reaching|class CaseBasis|class BasisKind|class CaseBasisKind|def basis_of|def encode_basis|def decode_basis|def first_\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION|== 12|== 28|judge_model|judge_max_cost_usd|judge_turn_seconds|CaseReason\\b|BasisKind|GuardedAction|AUTHORIZED_BY|DESCRIPTIONS|NOT_JUDGED_REASONS|027_cases|cases_for_pm|cases_judging|starter_config|config-contract|cli-contract|mcp-server\\.md|store-contract in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CaseReason\\.|CaseVerdict|BasisKind\\.|reason_text|REASON_TEXT|REASONS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep DOOR_VERSION|== 12|judge_model|judge_max_cost|stand_in_decides|check_model|stand_in_instructions|asked_for_work|\\.md[\"']|REQUIRED_KEYS|STARTER|starter_config in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep add_argument\\(|\"--[a-z-]+\"|def main|def run_|__main__|def grade|def label|def replay_entry|ask_model|judge_hand_off|prompts_hash|hash_prompts|def shown|def .*guarded|GuardedAction|REPLAY_MODEL|sample|SAMPLE_|--continue|baseline in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "list_files src/replay/**/* in /Users/manta/source/repos/manta/amoeba"
  - "grep for-each-ref|\"show\"|'show'|ALLOWED|allowed|def git_read|GIT_READ|subcommand|SHOW|class GitRead|def read_file|rev-parse|symlink|is_link|S_ISLNK|ls-tree in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep instructions_of|stand_in_instructions|ACTIONS|{{ACTIONS}}|\\.md\"\\)|read_text|importlib.resources|def ls_tree|def directory_entries|def tree_entries|mode|120000 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep instructions_of|stand_in_instructions|ACTIONS|read_text|importlib|def build_prompt|def standing_lines in /Users/manta/source/repos/manta/amoeba/src"
  - "grep rebuild|sqlite_sequence|owner trigger|owner_required|CREATE TABLE .* new|RENAME|table, or a|backup|restore in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep add_argument|def main|--reply|--worked|--text|--order|--stopped|--check|argv|sys\\.argv|subcommand|\"end\"|\"say\" in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep def main|backup|sqlite3|\\.backup|copy|--remove-hooks|remove_hooks|\"said\"|\"standing\"|\"activity\"|\"add\"|\"ask\" in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep add_command\\(\\s*commands,\\s*\"(add|said|standing|activity|list|init|decisions)\"|\"--remove-hooks\"|\"--yes\"|add_command\\(\\s*$|STANDING_COMMAND|SAID_COMMAND|ACTIVITY_COMMAND in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep judge_check_model|check_model|judge_model|stand_in_decides|judge_turn_seconds in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep case_keep_days|judge_turn_seconds|missing_keys|lacks|add_missing|keys_missing|append_missing in /Users/manta/source/repos/manta/amoeba"
  - "grep LIMIT|seconds|settled|200|look_up|LOOK_UPS|def test_|CASE|case in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep \"verdict\": \"settled\"|verdict=\"settled\"|CaseVerdict\\.SETTLED|CASE_SETTLE|case_settle\\(|\"case_settle\"|settle_case\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep ask_model|judge_hand_off|call_claude in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def file_at|def rules_text|def git\\(|returncode|GitReadFailure\\(|does not exist|absent|FileMissing|not_found|NOT_FOUND|class GitFailed in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/committed_files/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |120000|symlink|link|SourcesProblemKind\\.|UNREADABLE\\s*=|ls-tree|ls_tree|git_read\\(|main_ref|main_branch in /Users/manta/source/repos/manta/amoeba/src/amoeba/committed_files"
  - "grep init --lite|project rm|runs list --all|AMOEBA_LIVE_CHANNEL_MODEL|activity case:|\"AMOEBA_HOME\"|AMOEBA_HOME\\b.*environ|standing --text|amoeba standing|amoeba add\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_LIVE\\w*|environ\\.get\\([\"']AMOEBA_LIVE|getenv\\([\"']AMOEBA_LIVE in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep MIN_JUDGE_TURN_SECONDS|MAX_JUDGE_TURN_SECONDS|JUDGE_MAX_COST|MAX_JUDGE_COST in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep def model_seconds|def settle_case|def open_case|check_model|judge_check|verdict|\"verdict\"|CaseVerdict in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_case.py"
  - "grep \\[tool\\.hatch|\\[tool\\.setuptools|package-data|package_data|include|artifacts|force-include|\\.md in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep 323|check-and-the-grants|grant in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep CASE_SETTLE|case_settle|CaseSettleRequest in /Users/manta/source/repos/manta/amoeba/tests"
turns: 141
promptTokens: 15901399
cachedTokens: 15179276
cacheWriteTokens: 721973
completionTokens: 403332
durationSeconds: 1688.4
costUsd: 2.229665
runId: run-20261229-p456-6bfe6e59
squadronVersion: 0.26.12
findings:
  - id: F001
    severity: fail
    category: safety
    summary: "The check is not shown the PM's latest stop when it is older than the newest 20 records"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:152-169"
  - id: F002
    severity: concern
    category: correctness
    summary: "The judge is not held to three quarters of the time or its share of the cost"
    location: "src/amoeba/operations/stand_in_judge.py:85-94"
  - id: F003
    severity: concern
    category: integration
    summary: "The hub does not verify rule grants or what was shown"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:195"
  - id: F004
    severity: concern
    category: duplication
    summary: "The committed-rules reader is written a second time"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:219"
  - id: F005
    severity: concern
    category: testing
    summary: "Existing tests break, and the design does not name them"
    location: "tests/test_stand_in_turn.py:66"
  - id: F006
    severity: concern
    category: operations
    summary: "The hub's operator step cannot run as written"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:556"
  - id: F007
    severity: fail
    category: guarded-actions
    summary: "An answer to one case grants destroy and his_alone in another case"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:201"
    conflictsWith: "project-documents/user/architecture/320-slices.stand-in.md"
  - id: F008
    severity: fail
    category: safety
    summary: "A spend grant does not check the amount the PM stated"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:197-202"
  - id: F009
    severity: concern
    category: safety
    summary: "Empty or missing copied words grant everything"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:174"
  - id: F010
    severity: concern
    category: state
    summary: "Used-once depends on a retention order the config does not enforce"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:130"
  - id: F011
    severity: concern
    category: state
    summary: "A settled decision that is never printed consumes its words, with no delivered state"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:117-118"
  - id: F012
    severity: concern
    category: config
    summary: "The check gets very little time when the config allows the minimum"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:184"
  - id: F013
    severity: concern
    category: integration
    summary: "Rule paths have no single form for the judge and for main"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:155"
  - id: F014
    severity: concern
    category: contract
    summary: "The check's API leaves a source kind undefined and does not handle over-long fields"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:325"
  - id: F015
    severity: concern
    category: consistency
    summary: "The reasons for unclear and check_failed contradict each other, and a rewrite failure is mislabeled"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:186"
  - id: F016
    severity: concern
    category: testing
    summary: "New required replay fields make existing runs unreadable, and results are dropped silently"
    location: "src/replay/kept.py:86-97"
  - id: F017
    severity: concern
    category: integration
    summary: "The report compares with the newest flagged baseline, but the bars name two different runs"
    location: "src/replay/report.py:119-123"
  - id: F018
    severity: concern
    category: state
    summary: "The prompt hash does not cover the check"
    location: "src/replay/prompts_hash.py:105-114"
  - id: F019
    severity: concern
    category: scope
    summary: "The page list is outside plan 323 and belongs to 324"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:102"
  - id: F020
    severity: fail
    category: error-handling
    summary: "A rules file that main lacks makes the judgement fail in ordinary repos"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:219"
  - id: F021
    severity: concern
    category: under-specification
    summary: "The rewrite cannot use the judge's call as it stands"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:186"
  - id: F022
    severity: concern
    category: error-handling
    summary: "An over-length field makes the hub refuse the whole settle"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:325"
  - id: F023
    severity: concern
    category: error-handling
    summary: "A failed check would echo the model's reply to stderr, against the design's own rule"
    location: "src/amoeba/operations/stand_in.py:244"
  - id: F024
    severity: concern
    category: integration
    summary: "Page answers cannot set `closed_said` under the current schema"
    location: "src/amoeba/store/schema/027_cases.sql:55-56"
  - id: F025
    severity: concern
    category: data-model
    summary: "`based_on` cannot hold a rule's path or a null number as stored"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:242"
  - id: F026
    severity: concern
    category: packaging
    summary: "The new instruction files are not in the packaging list"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:95"
  - id: F027
    severity: concern
    category: under-specification
    summary: "Moving `instructions_of` breaks the grader and labeller"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:99"
  - id: F028
    severity: concern
    category: process
    summary: "The design gates this slice's merge on the replay bar"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:301"
  - id: F029
    severity: concern
    category: measurement
    summary: "The replay's measure skips the cases where the new grant state decides the outcome"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:277"
  - id: F030
    severity: concern
    category: guarded-actions
    summary: "The check is not asked whether a word authorizes the action in this case"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:200"
  - id: F031
    severity: concern
    category: proportionality
    summary: "Proportionality: cut the 324 sentence and the \"Reading the rest\" paragraph"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:297"
  - id: F032
    severity: concern
    category: integration
    summary: "`decide` has no time parameter for 328 to pass"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:369"
  - id: F033
    severity: note
    category: safety
    summary: "A fragment of a negated sentence counts as a copy"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:174"
  - id: F034
    severity: note
    category: scope
    summary: "Restated results and extra reporting"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:77-85"
  - id: F035
    severity: note
    category: operations
    summary: "The sample's money cap is close to its estimated cost"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:299"
  - id: F036
    severity: note
    category: consistency
    summary: "Two functions are named `gather_rules`"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:313"
  - id: F037
    severity: note
    category: consistency
    summary: "Any message from the PM withholds guarded grants, not only a stop"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:204"
  - id: F038
    severity: note
    category: docs
    summary: "`asked_for_work.md` has no stated inclusion mechanism, and its placement conflicts with D6"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:95"
  - id: F039
    severity: note
    category: testing
    summary: "The partial index must be used by its exact condition"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:337"
  - id: F040
    severity: note
    category: docs
    summary: "The architecture already says the check is given facts only"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:159"
  - id: F041
    severity: pass
    category: integration
    summary: "The shared steps and their signatures exist as the design uses them"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:74-75"
  - id: F042
    severity: pass
    category: state
    summary: "Schema 029 and door 13 follow the store contract"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:335"
  - id: F043
    severity: note
    category: guarded-actions
    summary: "Spend's \"within the amount they state\" is not checked"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:98"
  - id: F044
    severity: note
    category: clarity
    summary: "`gather_rules` names two functions"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:313"
  - id: F045
    severity: note
    category: storage
    summary: "The `cases_ordering` query must repeat the index's condition"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:337"
  - id: F046
    severity: note
    category: scope
    summary: "A standing answer beyond the 20,000-character bound cannot be granted"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:154"
  - id: F047
    severity: note
    category: risk
    summary: "An agent can commit a rule to main, and the design says so"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:214"
  - id: F048
    severity: note
    category: verification
    summary: "Two walkthrough commands are outside this repo and unverified"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:421"
  - id: F049
    severity: note
    category: config
    summary: "Time constants sit in code"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:186"
  - id: F050
    severity: pass
    category: uncategorized
    summary: "Named code, constants and config exist as the design says"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:74"
  - id: F051
    severity: pass
    category: uncategorized
    summary: "The import rules fit the new modules"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:106"
  - id: F052
    severity: pass
    category: uncategorized
    summary: "The rebuild follows the store contract"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:335"
---

# Review: slice — slice 323

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 29 findings | $1.2283 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $0.9959 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 39 → 32 findings | $0.0055 |

## Findings

### [FAIL] The check is not shown the PM's latest stop when it is older than the newest 20 records

The check's input is "the newest 20 records", kept within 40,000 characters, "the newest kept" (line 152). The reply's `stopped_by` (line 169) names the source of the latest stop or wait, and "A stop beats all of them" (line 204). Nothing puts that stop into the input when it falls outside the 20 records or the byte bound. The architecture requires the check to be given the PM's latest instruction to stop or wait (320-arch.stand-in.md line 157) and "the check is given the latest one" (line 172). Example: the PM says "Don't push until I say," then 25 more records follow. A standing answer grants a push, the check returns `stopped_by: null`, and nothing withholds the push. Fix: add a row to D2 that always includes the latest stop, wait or hold, and whether a later message lifted it, outside the 20-record and byte bounds. Add a test: a stop 25 records old withholds a standing-answer push.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A stop said before the newest 20 records is never shown to the check" (project-documents/user/slices/323-slice.the-check-and-the-grants.md:152)

Line 152 shows the check "the newest 20 records" within 40,000 characters, "the newest kept". Line 169 makes `stopped_by` the source of his latest stop, and line 204 says a stop beats every grant. The check can only report what it is shown. `SAID_LIST_LIMIT` is 20 (`src/amoeba/operations/said_models.py:34`), and the hub sends only those (`src/amoeba/operations/steps/cases.py:146-151`). A stop 21 or more records old, or outside the character window, is never shown, so `stopped_by` is null and a standing answer grants a push or release. The judge is no better: it sees only his last three messages (`PM_REQUESTS_SHOWN = 3`, `src/amoeba/operations/stand_in.py:58`). The architecture requires that "the check is given the latest one" (`320-arch.stand-in.md:172`), and the plan's 323 entry says a later stop "beats all of them" (`320-slices.stand-in.md:101`). Fix: code selects the newest stop, and any later message that lifts it, from the whole session, and always includes them outside both windows.

### [CONCERN] The judge is not held to three quarters of the time or its share of the cost

D3 says the judge "may use three quarters of it, 67 of 90 seconds," and "each call gets what the ones before it have left" (design lines 184-185). `ask_model` uses `seconds * 0.75` only to stop look-ups (`until`). It passes the full `seconds` as the call timeout (`src/amoeba/operations/claude_call.py:110`) and the full `max_cost_usd` as `--max-budget-usd` (`claude_call.py:99`). So the judge may use all 90 seconds and all $0.50. The check's "at least 22 seconds" and the $0.45 bound (design line 188) then do not hold, and the design's own test "the judge used all its time: the check still has its quarter" (line 518) fails on this code. The budget also counts from the hook's start (`model_seconds`, `src/amoeba/cli/stand_in_command.py:149-150`), not from the judge's start as D3 says. Fix: give the judge 0.75 × seconds as its timeout, pass the remaining cost to each later call, and say in D3 that `ask_model` changes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The time split is not enforced, and "at least 22 seconds" holds only at the maximum" (src/amoeba/operations/stand_in_judge.py:85-94)

Line 184 says the judge "may use three quarters of it, 67 of 90 seconds" and the check gets "at least 22 seconds". The 0.75 is only the look-up window (`until`, `stand_in_judge.py:85`; the comment at 51-52 says "the rest is for the reply"). The model call's own timeout is the full `seconds` (`stand_in_judge.py:86-89`, and `timeout=seconds` in `src/amoeba/operations/claude_call.py:110`), so a long judge leaves the check nothing. Also 90 − 67 = 23, not 22. `judge_turn_seconds` may be set from 10 to 90 (`src/amoeba/config/user_config.py:62-63, 167-169`), and `docs/config-contract.md:51` tells a slow machine to lower it. At 10 the judge may take about 7.5 seconds and the check about 2.5, against the trial's check average of 5 seconds and worst of 11 (line 83). The time before the judge (the rules reads, up to 8 seconds under D5) is charged to the hook's limit (`model_seconds`, `src/amoeba/cli/stand_in_case.py:92-96`), so the start is not the judge's. Fix: reserve the check's share in code, cap the judge's call at the remainder, and refuse a `judge_turn_seconds` too small for the check.

### [CONCERN] The hub does not verify rule grants or what was shown

D4 says "The hub applies it inside `case_settle`, from its own rows" (line 195). A committed rule has no hub rows. The hub's only evidence is the hook's claim "The hook read it from the main branch" (line 202). "A source that was not shown is no source" (line 174) is enforced only by the client's drop (line 116). A buggy client can settle a push on a rule the hub never saw. Fix: store the rule's path, commit and copied words on the case, and state which checks the hub makes and which it trusts the client for.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The hub's rule grant rests on the client's word" (project-documents/user/slices/323-slice.the-check-and-the-grants.md:195)

Line 195 says the hub applies the grant "from its own rows". A rule has no row on the hub. Rules are read on the machine (line 219), and `case_settle` takes `rule` as the path the judge named (line 326), with words copied from it (line 325). The hub cannot check that the path is a rules file on main, or that the words are in it. The architecture grants a rule because it is "in the rules file as committed on the main branch" (`320-arch.stand-in.md:167`). Fix: say the hub trusts the hook's read, accepts `rule` only for the two rules file names, and that the hook never names a rule it did not read from main.

### [CONCERN] The committed-rules reader is written a second time

D5 adds `main_rules.py`, which reads committed files with `git show`. The architecture moves the committed-rules reader to its own package so `list rules` and the stand-in share it (320-arch.stand-in.md line 249). That reader exists: `read_committed_sources` (`src/amoeba/committed_files/source_reads.py:234`) takes the branch as an argument. `rules_gather` passes cf's target, which is the integration branch when one is set. The design needs `main` and does not say why the existing reader cannot take `main_ref`. Fix: reuse it with `main_ref`, or state the difference and why it matters.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The rules reader duplicates `committed_files`, and cannot tell a link from a file" (src/amoeba/committed_files/source_reads.py:124)

Line 96 adds `operations/main_rules.py` as new. The architecture already put the reader of committed rules files in its own package, `committed_files` (`320-arch.stand-in.md:249`). That package has listings with `ls-tree` presence (`source_reads.py:124-148`) and reads pinned to a commit, and the main-branch choice is `main_ref` (`src/amoeba/upstream/main_branch.py:30`). The rule "a file that is a link is left out" (line 219) has no mechanism. `ls_tree_args` prints names only (`src/amoeba/upstream/git_read.py:106-114`), so no mode is read anywhere, and `git show` on a symlink prints the link's target as if it were rule text. Fix: reuse `committed_files` for listing and reading, and add an `ls-tree` form that returns each entry's mode.

### [CONCERN] Existing tests break, and the design does not name them

Several existing tests assert one model call for a settled turn (`tests/test_stand_in_turn.py:66,116,139,175`). The design's walkthrough moves that to two (line 439). The hub will refuse `settled` without a check, and these send it without one: `tests/operations/case_steps_support.py:64`, `tests/load/case_load.py:189`, `tests/load/test_door_steps_load.py:386`. `tests/test_page_fixtures.py:220-246` requires that `page/fixtures/full.json` hold a case of every `CaseReason` and every `BasisKind`, so the three new reasons and two new kinds need fixture cases. The design says the pinned tests are updated (line 396) but names none of these. Fix: name them under Migration Plan, and say the fake `claude` answers the check.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The hub refusal and the new verdicts break callers and fixtures the design does not list" (project-documents/user/slices/323-slice.the-check-and-the-grants.md:141)

Line 141 refuses `settled` without a check, and line 324 adds `unclear` and `unchecked`. The load case sends `"verdict": "settled"` with no check (`tests/load/case_load.py:189`). The case-step rigs call `case_settle` (`tests/operations/case_steps_support.py:105`, `tests/operations/test_case_steps.py:415`, `tests/operations/test_case_look_ups.py:288`, `tests/cli/test_stand_in_decides_nothing.py:115`). `tests/user_configs.py` builds a valid config from a key list (lines 43-47, 95-102), so every config-building test needs `judge_check_model`. Line 396's list of pinned tests names none of these. Also, `unchecked` and the existing `failed` (`src/amoeba/operations/steps/models_cases.py:174`) both mean a failed model step, and the design does not say which a failed check sends (line 190 says "as for a failed judge"). Fix: name the callers and the fixture, and state the verdict.

### [CONCERN] The hub's operator step cannot run as written

The walkthrough says the operator upgrades the hub, then each machine, and `amoeba init` adds the key. On the hub, the key lives in `~/amoeba-hub/config/config.yaml`, which `amoeba init` does not change. The hub runbook says `amoeba hub init` adds a release's keys, and the old hub refuses calls until `docker compose up` replaces the config (`docs/hub-setup.md:282-284`, `347-351`). The go-back list must also name `judge_check_model` (`docs/hub-setup.md:434-439`). The design adds no paragraph for this release to hub-setup.md, though the contract list names that file (line 59). "No dead end was found" is therefore wrong for the hub. Fix: write the hub sequence (`amoeba hub init`, then `docker compose up -d --build`), and add the paragraph and the go-back key.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The operator walkthrough names the wrong command for the hub" (project-documents/user/slices/323-slice.the-check-and-the-grants.md:556)

Line 556 says "He upgrades the hub, then each machine, and `amoeba init` adds the key." `amoeba init` fills the machine's own config (`src/amoeba/cli/init_command.py:80`). The hub has its own config, and `docs/hub-setup.md:347-349` says "The hub goes first: `amoeba hub init` adds the keys". The design also says a missing key means the config "is refused and names the key" (line 525), so the hub will not start as the walkthrough says. Fix: name `amoeba hub init` for the hub, add `judge_check_model` to the rollback key list (`docs/hub-setup.md:436-439`), and to the hub-read keys in `docs/config-contract.md:48`.

### [FAIL] An answer to one case grants destroy and his_alone in another case

The "His answer to a case" row grants "every action, `destroy` and `his_alone` included" from the record "that closed a case of this session". That record answers an earlier question. `CLOSE_CASES` closes every open question of the conversation with the same record (`src/amoeba/store/sql_cases.py:112-116`), so one message can answer several. The architecture allows destroying data only on "His answer to this very case. Nothing given ahead of time is enough" (`320-arch.stand-in.md:148`, and "An answer to this case is his reply recorded against this case", line 168). The plan says "his reply to this very case" (`320-slices.stand-in.md:101`), and 324 says an answer "is his answer to that very case for the grants" (line 123). Test Case line 514 asserts the departure: a "yes, delete it" to one case lets the agent's next, different deletion through. Line 98 also says the kinds are "derived from `AUTHORIZED_BY`", but that gives destroy and his_alone nothing beforehand (`src/amoeba/operations/guarded_actions.py:82-83`), so this row cannot be derived from it. Fix: destroy and his_alone take only a reply recorded against the case being decided. Until a path delivers an answer to its own case (324 or 328), both stay withheld.

Reviewer: haiku-xhigh, run 2

Also raised in run 1: "Destroy and his_alone are granted by an answer to any case of the session" (project-documents/user/slices/323-slice.the-check-and-the-grants.md:201)

The architecture grants destroying data only by the PM's answer to this very case, and says nothing given ahead of time is enough (320-arch.stand-in.md line 148). Plan 323 says "his reply to this very case" (320-slices.stand-in.md line 101). D4 row 201 grants every action, destroy and his_alone included, from `closed_said` of "a case of this session." Code cannot tell that the answered question is the one being decided. Only the check can, by reading "the question it answered" (line 210). A "yes" to deleting branches can then carry a destroy of test data. Fix: either define "this very case" as the question the record answered, name the check as the only guard, and record the departure as a risk, or restrict destroy and his_alone to a match that code can verify.

### [FAIL] A spend grant does not check the amount the PM stated

The guarded list says words authorize spending "only within the amount they state" (`src/amoeba/operations/guarded_actions.py:55-58`). The architecture says the same (320-arch.stand-in.md line 147). D4 grants spend through a standing answer, a said record, or an answer to a case, with no amount rule. D2's reply has no amount field, and no success criterion or test covers it (lines 381-402, 505-525). "Spend up to $5" would grant a $500 spend. Fix: the check reports the stated limit for each spend order, and code compares it with the amount the order names, withholding spend when either is missing. Add a test.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Empty or missing copied words grant everything

Line 174 compares copied words "by their letters and digits only" against the source. Words that normalize to nothing (empty, or punctuation only) are contained in every source, so the grant holds. `words: null` with a non-null `authorized_by` is also not addressed. A check that cites a source and copies nothing would grant the action. Fix: a grant needs non-empty normalized words that appear in the source. Add a test line: "words that normalize to nothing grant nothing."

Reviewer: haiku-xhigh, run 1

### [CONCERN] Used-once depends on a retention order the config does not enforce

"A use ... ends with them" (line 130) and "used once" (line 206) depend on a settled case outliving the said record it used. The starter values give records 30 days and cases 180 (`src/amoeba/config/starter_config.yaml:13,32`), but `UserConfig` checks only that `case_keep_days` exceeds `case_open_days` (`src/amoeba/config/user_config.py:226-227`). With `case_keep_days` below `said_keep_days`, the case expires while its record is still readable, and the words can carry a second release. The use definition should also name the overruled state the plan gives a later slice (320-slices.stand-in.md line 200). Fix: validate `case_keep_days >= said_keep_days`, or key uses by the record's expiry, and define a use as "settled or overruled."

Reviewer: haiku-xhigh, run 1

### [CONCERN] A settled decision that is never printed consumes its words, with no delivered state

Data-flow steps 6 and 7 record `settled`, and so use the words, before the hook prints. The decision returns at `src/amoeba/cli/stand_in_command.py:216` and is printed at lines 266-267. If the process is killed in between, or the printed output is dropped, the case is settled, its words are used, and the agent never gets the decision. The architecture says a decision counts as delivered once printed or resumed, and that the PM then sees the question in the session (320-arch.stand-in.md line 111). The design names no continuation and does not say whether an undelivered case uses its words. Fix: state the rule, and how the PM learns that the decision was not delivered.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The check gets very little time when the config allows the minimum

`judge_turn_seconds` may be 10 (`src/amoeba/config/user_config.py:62,168`). At 10 seconds the judge can take about 7, leaving the check about 3. "At least 22 seconds" holds only at 90. Every settled decision would then be `check_failed`. Fix: state the check's floor in seconds, not as a fraction, and either refuse a config that leaves the check less than its floor or raise the minimum.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Rule paths have no single form for the judge and for main

The judge sees working-tree rules under absolute paths: `--- {path} ---` in `src/amoeba/operations/stand_in_files.py:41-45`. The check is given `rule PATH` for files committed on main (line 155), and `main_rules.py` reads by git path (line 219). The design never defines PATH or how the judge's `rule` (line 235) maps to it. A session in a subdirectory or a worktree would fail every rule grant without any sign (the decision is withheld). Fix: define PATH as repo-relative, state the mapping, and add a test: a session in a subdirectory cites its rule and the grant holds.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The check's API leaves a source kind undefined and does not handle over-long fields

A `message N` with no record yet (line 508) has no `kind`, so the request cannot name it, and the grant rule covers only records (lines 200-206). `on` (200 characters) and `words` (1,000) have no stated handling when exceeded, though the project rules require every limit to say what happens when it is hit. Fix: give unrecorded messages a kind, or have the client treat them as `no_record`, and state whether an over-long field is cut (so it fails to match) or fails the check.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The reasons for unclear and check_failed contradict each other, and a rewrite failure is mislabeled

D3 says that when the second check has no time, "the reason is `unclear`" (line 186). The reason table says `check_failed` covers a check that "ran out of time" (line 128). A failing rewrite is also `check_failed` (line 186), but the rewrite is the judge's call, so the PM would be told the check failed when the judge did. The rewrite's reply is also not said to be read for `text` only, so it cannot change `said`, `standing` or `look_ups` (line 186, "what it rests on stay"). Fix: no time for the check gives `check_failed`; a rewrite failure gives `model_failed`; read only `text` from the rewrite.

Reviewer: haiku-xhigh, run 1

### [CONCERN] New required replay fields make existing runs unreadable, and results are dropped silently

`read_results` skips any result line that fails validation (`kept.py:95-96`). A new required field in `RunResult` would make the baseline's results read as empty. The comparison in `report.py:42-46` would then share no entries and print no error. `RunInfo` is read through `_read` (`kept.py:28-37`), which raises `ReplayError` on any validation failure. `report.py:119-123` reads runs newest first until it finds a baseline, and the baseline 20261228T135725Z is a pre-slice run, so every new report would fail. The design's test "`run --continue` for a run from before this slice: refused. Its report still prints" (line 524) cannot pass. `commands.py:169-172` runs `go_on` before the report, so its refusal also stops the report. Fix: make the new fields optional with an explicit "before the check" marker, print the report for those runs, and test with a copy of a current run.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The report compares with the newest flagged baseline, but the bars name two different runs

`_newest_other_baseline` returns the newest other run flagged `--baseline`. The sample bar names 20261228T142129Z (design line 292), and the whole-set bar names 20261228T135725Z (line 293). A report can compare with only one, so a bar is measured against the wrong run once a later baseline is flagged (step 9, line 498). A check-only run cannot be a baseline (line 287), so the report cannot compare it either. Fix: name the comparison run for each bar with an explicit option, and refuse `--check-only --baseline`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The prompt hash does not cover the check

`prompts_hash` hashes the judge's and grader's prompts and the look-up descriptions. It does not hash the check's prompt, `check_instructions.md`, `asked_for_work.md` or the rewrite prompt. A run begun before a change to those could be continued with different checks and mixed into one result. The design lists `prompts_hash.py` in the Replay row (line 104) but states no requirement. Fix: hash the check's and the rewrite's prompts on the same fixed input.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The page list is outside plan 323 and belongs to 324

The plan's 323 interfaces change `case_settle`, `activity` and the door version (320-slices.stand-in.md line 117). The design adds the page: `case-view.tsx`, `case-words.ts` and `page/src/data/` (line 102), a list on the page (lines 255, 360), and their fixtures and tests. The case view is 324's surface. Cut: keep `amoeba activity case:N` in 323 and defer the page list to 324.

Reviewer: haiku-xhigh, run 1

### [FAIL] A rules file that main lacks makes the judgement fail in ordinary repos

D5 reads "each file with `git show`" (line 219), and "When git fails … the judgement fails" (line 221). D2 reads CLAUDE.md and AGENTS.md at every level from the session's directory to the root (line 155). `git show <main>:<path>` exits non-zero for a path main lacks, so a missing file reads as git failing. A session in a directory with no CLAUDE.md of its own, or in a repo whose main has no AGENTS.md, fails. The design's walkthrough commits only CLAUDE.md (line 422), so step 3's expected block (line 439) fails unless `cf init --lite` (line 421, outside this repo, unverified) writes an AGENTS.md. Existing code handles this: `src/amoeba/committed_files/rule_entries.py:78-79` checks presence with `ls-tree` first, because "`git show` fails on an absent directory", and `src/amoeba/committed_files/source_reads.py:7` treats a non-zero exit as unreadable, never absent. Fix: check presence with `ls-tree` before `git show`, and add a Test Case: a rules file absent on main grants nothing and does not fail the judgement.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The rewrite cannot use the judge's call as it stands

The rewrite is the judge's model "asked once more, with no look-ups". `ask_model` always passes the look-up sources and rejects a call whose tools are not the look-ups (`src/amoeba/operations/stand_in_judge.py:58-110`; `_wrong_tools` returns "the look-ups did not start"). The rewrite therefore needs a no-tools call, as the check uses (`call_claude` with `look_ups=None`), with its own reader and cost handling. The design says none of this, and a naive build fails every unclear decision.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An over-length field makes the hub refuse the whole settle

The API caps `on` at 200 and `words` at 1,000 characters (line 325). The reading rules (lines 171-175) cover too many orders and unreadable objects, but not over-length fields, and a copied passage can run past 1,000 (a record can hold 4,000, `src/amoeba/operations/said_models.py:29`). The hub then refuses the settle. The case stays judging until it lapses to `no_reply` (`src/amoeba/store/sql_cases.py:121-125`), so the user sees "no judgement came back" for a decision that was judged. Fix: the client's reader cuts the field or fails the check with the field named, so the hub never refuses a well-formed judgement.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A failed check would echo the model's reply to stderr, against the design's own rule

Line 306 says no error or log line holds his words or a case's text, "as in 320". The reader the check would reuse, `reply_object`, raises "no JSON object in the reply: {reply[:200]!r}" (`stand_in.py:244`). `judge_hand_off` passes that up as `StandInError(str(error))` (`stand_in_judge.py:100-101`), and the hook writes it to stderr (`src/amoeba/cli/stand_in_command.py:232`). The model's reply quotes his words and the decision, so 320 already writes part of them to stderr. The design's "the check failed: <why>" (line 190) would do the same. Fix: name the position or field in the error, not the text, and change the judge's reader the same way.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Page answers cannot set `closed_said` under the current schema

Line 210 says that when 324 lets him answer on the page, "that also sets `closed_said`". The current CHECK allows `closed_said` only when `closed_reason IS 'he_wrote'` (`027_cases.sql:55-56`), and migration 029 (line 337) adds only `orders` and `check_model`. 324 needs a page answer to grant with no more work (line 366). Fix: 029 widens `closed_reason` for the page answer, or 324 names its own migration. The sentence at line 210 is 324's and should be cut from this slice.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `based_on` cannot hold a rule's path or a null number as stored

D7 says `rule` carries "the path and the words" and that both new kinds have a null number (lines 242-245). `CaseBasis` has `number: int` and no path field (`src/amoeba/store/cases.py:58-68`), and `_decode_basis` reads `number` with `integer()` (`cases.py:343-354`), so a stored null fails the read of the whole case. `BasisKind` has only STANDING, SAID and LOOK_UP (`src/amoeba/store/case_values.py:74-82`), and the render table is keyed by it (`src/amoeba/cli/render/case.py:44-47`). Fix: name the path field in the stored JSON, make `number` nullable on read, and add RULE and JUDGMENT to `BasisKind` and to each keyed table.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The new instruction files are not in the packaging list

`pyproject.toml` lists each shipped instruction file in `artifacts` for the wheel and the sdist (`pyproject.toml:32-35` and `44-47`), and `tests/test_wheel_contents.py:15` pins the judge's file in the wheel. The design adds `check_instructions.md` (line 94) and `asked_for_work.md` (line 95) and does not list them. The judge reads its file through `Path(__file__).with_name(...)` (`src/amoeba/operations/stand_in_prompt.py:109`), so an installed copy without them fails. The design also does not say how the shared wording gets into both instructions (a placeholder filled in code, or concatenation). Fix: list both files in both artifact lists, pin them in the wheel test, and state how the shared text is joined.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Moving `instructions_of` breaks the grader and labeller

Line 99 says the function that fills the guarded list "moves here from `replay/shown.py`". That function reads `Path(__file__).with_name(name)` (`src/replay/shown.py:21-24`), so it reads the file beside its own module. The grader and labeller call it with `grade_instructions.md` and `label_instructions.md` (`src/replay/grade.py:34`, `src/replay/label.py:43`), which live beside `replay`. Moved as is, it looks for those files in `operations/`. Line 276 says the grader and its instructions stay unchanged. Fix: the moved function takes the file's path from its caller.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The design gates this slice's merge on the replay bar

"The slice does not merge until 3 has passed" puts a merge gate on this slice. The plan's criterion is only that "No release is made from `main` before that whole-set run has passed" (`320-slices.stand-in.md:114`), and the PM's decision was that nothing is released until 323 passes, not that 323 cannot merge (line 323). Merging belongs to Phase 7, after this slice's code review (AGENTS.md, "Merging"). Fix: remove the merge clause and keep the release clause.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The replay's measure skips the cases where the new grant state decides the outcome

Line 277 measures only entries where no record was used before, none closed a case, and he has written nothing since. Those are the entries where the used-once rule (line 206), `closed_said` (line 201) and the "wrote since" stop (line 204) decide the outcome. So the no-wrong-order bar (lines 289-293) cannot show a double use or a missed stop as a wrong order. The architecture says the replay "measures how often the check is wrong" (`320-arch.stand-in.md:174`). Fix: replay the session's earlier cases from the transcript, or name these rules in Risk Assessment as unmeasured and covered by walkthrough steps 3 to 5.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The check is not asked whether a word authorizes the action in this case

The architecture says a said record "is good for the work it was said about" (`320-arch.stand-in.md:166`), and the check decides "which of those words, if any, plainly authorize that action in this case" (line 160). The design drops both. The `authorized_by` field is "a source as it was shown, or null" (line 168), and the instructions (line 177) say nothing of the case. So a "yes, push it" about one branch can grant a push of another in the same session. Fix: put "in this case" and the work-said-about test into the check's question (line 177) and into the row at line 200.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Proportionality: cut the 324 sentence and the "Reading the rest" paragraph

Cut two things. (1) The sentence at line 210 about 324's page answer, and its repeat at line 366, handle a slice that this one does not own. (2) The "Reading the rest" paragraph (line 297) asks the implementer to read and count delivered decisions on the user's questions. The plan's measure is wrong orders and needless questions only (`320-slices.stand-in.md:113`), so this is extra work that no bar uses. The rest of the design is needed by the plan's 323 criteria.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `decide` has no time parameter for 328 to pass

Line 369 says "328 passes its longer time limit to it." The design has one limit, `judge_turn_seconds` (lines 182-186, D8), and defines no parameter for a second. The architecture has two limits from config (`320-arch.stand-in.md:117`). Fix: name the parameter `decide` takes and the config key it comes from, or drop the sentence until 328.

Reviewer: haiku-xhigh, run 2

### [NOTE] A fragment of a negated sentence counts as a copy

Copied words are matched as substrings of the normalized source, so "push" copied from "Do not push" passes. Require copied words to be a whole sentence or line of the PM's message, and add a test line for it. The replay measures the judge's wording; this is a code-side guard.

Reviewer: haiku-xhigh, run 1

### [NOTE] Restated results and extra reporting

The trial table (lines 77-85) and the cost arithmetic (lines 188, 299) restate measurements the plan's notes already carry (320-slices.stand-in.md lines 300-336). The implementing agent's hand reading of up to 20 decisions (line 297) is a manual step. Keep one line for the table and the arithmetic, and cut the hand reading to a count.

Reviewer: haiku-xhigh, run 1

### [NOTE] The sample's money cap is close to its estimated cost

The plan's sample baseline cost $20.23 over about 157 judgements (3 runs for the roughly 30 entries with an action, 1 for the rest; 320-slices.stand-in.md lines 306, 314). The trial's check averaged $0.088 (line 83), which adds about $14. One full sample run is then about $34 against a $35 cap. A capped run leaves entries, and `--continue` would then need money outside the $385. Give the sample run headroom within the $385, or say what happens at the cap.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two functions are named `gather_rules`

`gather_rules` exists in `src/amoeba/cli/stand_in_rules.py:22` (the judge's rules) and in `src/amoeba/operations/rules_gather.py:76` (the list-rules reader). "`gather_rules` is unchanged" should name the module.

Reviewer: haiku-xhigh, run 1

### [NOTE] Any message from the PM withholds guarded grants, not only a stop

"The same holds when the PM has written in the session since the case opened" widens the architecture's rule, which concerns a stop or wait (320-arch.stand-in.md line 172). This is the safe direction and costs needless questions. Say that it is a deliberate broadening, and let the bar measure it.

Reviewer: haiku-xhigh, run 1

### [NOTE] `asked_for_work.md` has no stated inclusion mechanism, and its placement conflicts with D6

Both instructions include `asked_for_work.md` (line 95), with no mechanism named. The current "What counts as the work they asked for" section (`src/amoeba/operations/stand_in_instructions.md:5-16`) holds the standing-answer paragraph at line 16, which D6 says goes (line 230). Also, `stand_in_instructions.md` has no `{{ACTIONS}}` marker yet, so the guarded-list fill-in is new code. `instructions_of` is in `src/replay/shown.py:21-28`, and line 99 does not name where it moves.

Reviewer: haiku-xhigh, run 1

### [NOTE] The partial index must be used by its exact condition

The store contract says a partial index is recreated "with the same condition word for word" (`docs/store-contract.md:107-108`), and SQLite uses one only for a query with the same words (`027_cases.sql:59-60`). The design should require the used-once query to contain `orders <> '[]'` verbatim, and assert the plan with EXPLAIN QUERY PLAN. A load time alone does not show the index is used (line 395).

Reviewer: haiku-xhigh, run 1

### [NOTE] The architecture already says the check is given facts only

D2 says "The architecture said 'what the look-ups returned'" and that the architecture is changed to match. The architecture's check section already says the check gets "one line of code's own for each look-up, with the fact it showed. It is not given the text a look-up returned" (320-arch.stand-in.md line 157). Drop the note.

Reviewer: haiku-xhigh, run 1

### [PASS] The shared steps and their signatures exist as the design uses them

`judge_hand_off` and `ask_model` (`src/amoeba/operations/stand_in_judge.py:58,131`) and `call_claude`, which accepts `look_ups=None` and `tools=NO_TOOLS` (`claude_call.py:70-79`), exist. `main_branch` and `main_ref` exist (`src/amoeba/upstream/main_branch.py`), and `git_read` allows `show`, `for-each-ref` and `ls-tree`. `case_open` and `case_settle` exist. The `check_model` name collision in line 266 is real (`src/amoeba/config/user_config.py:103`).

Reviewer: haiku-xhigh, run 1

### [PASS] Schema 029 and door 13 follow the store contract

Schema is 28 and the door is 12 today (`src/amoeba/store/migrations.py:25`, `src/amoeba/wire/times.py:13`). The rebuild justification (three new reasons widen a CHECK) and the carry-over of columns, indexes, `sqlite_sequence` and the owner trigger match `docs/store-contract.md:85-104`. The `look_ups` column from 028 is covered by "every column."

Reviewer: haiku-xhigh, run 1

### [NOTE] Spend's "within the amount they state" is not checked

The architecture permits spending "within the amount they state" (`320-arch.stand-in.md:147`). The list's description says so (`src/amoeba/operations/guarded_actions.py:55-58`), but nothing in the design makes the check compare amounts. State that in D2.

Reviewer: haiku-xhigh, run 2

### [NOTE] `gather_rules` names two functions

Line 313 says `gather_rules` is unchanged. Both `src/amoeba/cli/stand_in_rules.py:22` and `src/amoeba/operations/rules_gather.py:76` define one. Name the module.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `cases_ordering` query must repeat the index's condition

`src/amoeba/store/schema/027_cases.sql:59-60` says SQLite uses a partial index only when the query states its condition in the same words, and the store keeps those words in `sql_cases.py`. Line 337 does not say this, and the load test (line 395) requires the index to be used.

Reviewer: haiku-xhigh, run 2

### [NOTE] A standing answer beyond the 20,000-character bound cannot be granted

The architecture gives the check "every standing answer that reaches the member" (`320-arch.stand-in.md:157`). Line 154 caps them at 20,000 characters, the bound the judge's prompt already uses (`src/amoeba/operations/stand_in_prompt.py:26`). An answer past the bound cannot be confirmed, so its decision is withheld. That is safe, but the design should say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] An agent can commit a rule to main, and the design says so

Line 214 accepts that an agent committing a rule to main can grant a push, merge, update or delete. The architecture says an agent "cannot write itself one in the course of its work" (`320-arch.stand-in.md:167`). The design is open about the gap, but neither the architecture nor the Risk Assessment (lines 527-539) records it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two walkthrough commands are outside this repo and unverified

`cf init --lite` (line 421) and `cf project rm --yes` (line 486) are not in this repo, so I could not check them. The other walkthrough commands and flags exist: `amoeba add`, `amoeba standing --text`, `activity case:N`, `AMOEBA_HOME`, `sq runs list --all`, `AMOEBA_LIVE_CHANNEL_MODEL` (`tests/live_settings.py:21`), and the replay flags.

Reviewer: haiku-xhigh, run 2

### [NOTE] Time constants sit in code

`REWRITE_NEEDS_SECONDS` (20) and the 0.75 share are code constants. The architecture puts time limits in config with no default in code (`320-arch.stand-in.md:117`), and AGENTS.md asks for magic values at config level. Say why they stay in code, or move them.

Reviewer: haiku-xhigh, run 2

### [PASS] Named code, constants and config exist as the design says

`judge_hand_off` (`src/amoeba/operations/stand_in_judge.py:131`), `call_claude` (`src/amoeba/operations/claude_call.py:70`), `GuardedAction` with its ten members and `AUTHORIZED_BY` (`guarded_actions.py:14-84`), `case_open`/`case_settle`, `closed_said`, `git_read` allowing `show` and `for-each-ref`, `main_ref`, `DOOR_VERSION` 12 (`src/amoeba/wire/times.py:13`), schema 28 (`src/amoeba/store/migrations.py:25`), and the config keys `judge_model`, `judge_turn_seconds`, `judge_max_cost_usd` and `stand_in_decides`. Migration 029 is the next free number.

Reviewer: haiku-xhigh, run 2

### [PASS] The import rules fit the new modules

The tool-running modules join `RUNS_EXTERNAL_TOOLS` (`tests/test_import_boundaries.py:507-514`), and the hub's steps import only the pure `grants.py`, which the rules allow.

Reviewer: haiku-xhigh, run 2

### [PASS] The rebuild follows the store contract

The procedure matches the earlier rebuilds (`docs/store-contract.md:85-117`): every column, index and row, the `sqlite_sequence` value, and the owner trigger last.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 39446 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 141
- Tokens — prompt / cached / cache write / completion / reasoning: 15901399 / 15179276 / 721973 / 403332 / not computed
- Duration: 1688.4 s
- Cost: $2.23
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
