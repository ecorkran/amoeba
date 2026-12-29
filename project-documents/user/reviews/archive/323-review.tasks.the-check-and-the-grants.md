---
docType: review
layer: project
reviewType: tasks
slice: the-check-and-the-grants
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/tasks/323-tasks.the-check-and-the-grants.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 131777042bd5710f6627d7136349be70a5acc041
reviewedBlob: f3cd4eea72f160d8ad5ce4c7f1655bd9ddcd9646
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md"
    chars: 36154
    sha256: 82302c4aab96cc0549f5d626aeb03b9a78690963c98abdcad77ef36c0e8df2c1
    whole: true
  - key: against
    path: "project-documents/user/slices/323-slice.the-check-and-the-grants.md"
    chars: 46368
    sha256: 033fcae2c415a144a8fd446a9af60c0857c597b91252d6e01578aa7cae5b74d2
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/store/sql_cases.py"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/store/schema/027_cases.sql"
  - "src/amoeba/config/user_config.py"
  - "tests/user_configs.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "pyproject.toml"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/replay/prompts_hash.py"
  - "scripts/run_tests.py"
  - "src/amoeba/operations/steps/models_cases.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/store/cases.py"
  - "src/amoeba/store/said.py"
  - "src/amoeba/store/standing.py"
  - "page/src/activity/case-view.tsx"
  - "page/src/activity/case-words.ts"
  - "src/amoeba/look_ups/programs.py"
  - "src/amoeba/look_ups/refs.py"
  - "src/amoeba/committed_files/source_reads.py"
  - "src/amoeba/committed_files/rule_entries.py"
  - "tests/cli/test_stand_in_decides_nothing.py"
  - "src/amoeba/operations/claude_call.py"
  - "src/amoeba/operations/guarded_actions.py"
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/operations/stand_in_files.py"
  - "src/amoeba/cli/stand_in_rules.py"
  - "src/replay/known_then.py"
  - "src/amoeba/operations/stand_in_reply.py"
  - "src/amoeba/operations/stand_in_prompt.py"
  - "src/amoeba/operations/stand_in_said.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/operations/rules_gather.py"
  - "src/amoeba/store/schema/028_look_ups.sql"
  - "src/amoeba/operations/steps/case_basis.py"
  - "src/amoeba/store/case_look_ups.py"
  - "tests/cli/stand_in_support.py"
  - "src/replay/shown.py"
  - "src/replay/run.py"
  - "src/replay/settings.py"
  - "src/replay/commands.py"
  - "src/replay/records.py"
  - "tests/load/case_load.py"
  - "tests/operations/test_stand_in_prompt.py"
  - "tests/operations/test_stand_in_reply.py"
  - "src/amoeba/operations/case_models.py"
  - "src/amoeba/store/row_values.py"
searches:
  - "grep def read_committed_sources|class SourcesProblem|sources_missing|sources_too_large|sources_unreadable in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def read_refs|def git_text|def git_result|_LimitedRun|class LimitedRun|RULES_READ_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep def fresh_user_entries|def standing_reaching|def get_said|def first_said_since|def uses_in|def standing_shown|def _gives_in_full|def look_up_quote|def standing_quote in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*=|NOT_JUDGED_REASONS|class CaseReason|class BasisKind|CASE_COLUMNS\\s*=|def case_from_row in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION\\b|EXPECTED_SCHEMA_VERSION\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep CASE_COLUMNS|sql_cases|look_ups in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "list_files **/{case_look_ups,sql_cases,case_ends,cases,case_basis,models_cases,case_values,case_orders,stand_in_case,stand_in_command,stand_in_check,stand_in_decide,stand_in_quotes,check_input,case_grants,rules_gather,stand_in_rules}.py in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep CREATE (UNIQUE )?INDEX|CREATE TABLE|sqlite_sequence|TRIGGER|REFERENCES in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep without_migration_0\\d\\d|def without_migration|test_migration_02\\d|schema_2\\d in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep judge_turn_seconds|judge_max_cost_usd|stand_in_decides|remove-hooks|remove_hooks in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep CASE_KEYS|def user_config in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep without_migration|table_dump in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep MIN_JUDGE_TURN_SECONDS|MAX_JUDGE_TURN_SECONDS|judge_turn_seconds in /Users/manta/source/repos/manta/amoeba"
  - "grep MAX_JUDGE|judge_max_cost|judge_turn|## Example|config keys|keys read on the hub in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep ^def |^class |^[A-Z_]+: Final|^[A-Z_]+ =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep ^def |^class |^[A-Z_]+: Final|^[A-Z_]+ = |ask_model|model_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_judge.py"
  - "grep ^def |^class |^[A-Z_]+: Final|^[A-Z_]+ = |DESCRIPTIONS|instructions|prompts_hash in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_prompt.py"
  - "grep ask_model|model_seconds|_decide|def |STAND_IN_TIMEOUT|_SECONDS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep DESCRIPTIONS|{{ACTIONS}}|ACTIONS|ASKED_FOR_WORK|What counts as the work|Also the user's|When the turn ends|def prompts_hash|def instructions_of in /Users/manta/source/repos/manta/amoeba"
  - "grep artifacts|\\.md\"|stand_in_instructions|grader|labeller in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep RUNS_EXTERNAL_TOOLS|stand_in|judge_hand_off|ask_model in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep DESCRIPTIONS|ACTIONS\\}\\}|ASKED_FOR_WORK|What counts as the work|Also the user's|When the turn ends|def prompts_hash|def instructions_of in /Users/manta/source/repos/manta/amoeba"
  - "grep fresh_user_entries|EVER\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep --compare|--baseline|--continue|--sample|--all\\b|--seconds|--judge-cost|--max-cost|\"clear\"|--yes|--run in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep class RunInfo|def run_store|amoeba.sqlite3|state_home|replay.*sqlite|\\.sqlite3|REPLAY_|XDG|state dir|DATA_DIR|runs_dir|RUNS in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "list_files tests/{live/stand_in/*,load/*,browser/*,cli/render/*,replay_tool/test_run*.py,replay_tool/test_look_ups_then.py,replay_tool/test_report*.py,store/test_cases_ends.py,store/test_schema_27_fixture.py,store/test_migration_028.py,hub/test_schema_27_start.py,cli/test_stand_in_look_ups.py,cli/test_stand_in\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep max_cost|def test_a_slow_cf_shortens|def test_a_judgement_past_its_time_keeps|CHECK|check in /Users/manta/source/repos/manta/amoeba/tests/test_stand_in_turn.py"
  - "grep def test_a_slow_cf_shortens_the_models_time|def test_a_judgement_past_its_time_keeps_what_it_looked_up in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep load|live|browser|all in /Users/manta/source/repos/manta/amoeba/scripts/run_tests.py"
  - "list_files .github/workflows/*.y*ml in /Users/manta/source/repos/manta/amoeba"
  - "grep run_tests|load|pytest|run: in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep mcp-config|def stub_model|ask_model|stand_in_command\\.|def claude_stub|first line|prompt|--text|--order|--stopped|--check|--reply|--worked in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class CaseVerdict|class CaseSettleOutcome|class CaseSettleRequest|class CaseSettle|class BasisView|class CaseView|def _case\\b|def look_up_lines|def case_view|class CaseBasis|def encode_basis|class CaseTerms|check_model|max_length|CASE_TEXT_MAX_CHARS\\s*=|LOOK_UPS_MAX|MAX_LOOK in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep rebuild|Rebuild|_new|sqlite_sequence in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep RENAME|_new\\b|CREATE TABLE \\w+_new|sqlite_sequence in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep RENAME|_new\\b|rebuild|sqlite_sequence in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/017_memberships.sql"
  - "grep 017|memberships in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep def test_each_statement_searches_its_index|CaseReason|NOT_JUDGED|def test_.*reason|for reason in|parametrize in /Users/manta/source/repos/manta/amoeba/tests/operations/test_every_case_exits.py"
  - "grep def test_each_statement_searches_its_index in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {page/src/data/constants.ts,page/src/data/case-schemas.ts,page/src/activity/case-words.ts,page/src/**/case-view.tsx,page/fixtures/full.json,docs/cli-contract.md,docs/mcp-server.md,docs/hub-setup.md,CHANGELOG.md,docs/config-contract.md,docs/store-contract.md,scripts/update_live.py,src/amoeba/cli/rend\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep no_grant|unclear|check_failed|left_to_pm|model_failed|based_on|BasisKind|basis|'standing' \\||\"look_up\" in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep REASON_WORDS|BASIS|#\\{|f\"#|\\\"#\\\"|def |look_up_lines|NOT_JUDGED in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/case.py"
  - "grep look_up_lines|def |import in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/activity_record.py"
  - "grep class RulesChoice|class RulesSpec|optional|class RulesChoice|directory|above in /Users/manta/source/repos/manta/amoeba/src/amoeba/committed_files"
  - "grep judge_hand_off|ask_model|read_verdict|reply_object|settle_case\\(|leave_case\\(|CaseSettleRequest\\(|standing_quote|look_up_quote|DOOR_VERSION\\b.*12|\"settled\" in /Users/manta/source/repos/manta/amoeba"
  - "grep STAND_IN_TIMEOUT|SPARE_SECONDS|def model_seconds|_CALLS|CALL_BOUND|TICK_BOUND_SECONDS\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def contained_popen|def process_environment|def without_migration_028|def call_claude|def claude_stub|^def [a-z_]+\\(.*text|def control_|def clean_text|def cut_text in /Users/manta/source/repos/manta/amoeba"
  - "grep def contained_popen|def process_environment|def without_migration_028 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def contained_popen|def process_environment in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/replay/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep FACT_MAX_CHARS\\s*=|CASE_TEXT_MAX_CHARS\\s*=|REQUEST_MAX_CHARS\\s*=|ANSWERED_MAX_CHARS\\s*=|MESSAGE_MAX_CHARS\\s*=|SAID_TEXT_MAX_CHARS\\s*=|SAID_QUESTION_MAX_CHARS\\s*=|MAX_CASE_DAYS\\s*=|MAX_SAID_KEEP_DAYS\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep FACT_MAX_CHARS|CASE_TEXT_MAX_CHARS|SAID_TEXT_MAX_CHARS|MAX_CASE_DAYS|MAX_SAID_KEEP_DAYS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep judge_hand_off|ask_model|CASE_TEXT_MAX_CHARS\\s*[:=]|model_seconds|seconds|prompts_hash in /Users/manta/source/repos/manta/amoeba/src"
  - "grep baseline in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep Decided for you|\"standing\"|\"said\"|\"decisions\"|\"activity\"|\"standing-fixture\"|add_parser\\(\"(standing|said|decisions|activity|add|list)\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Decided for you|Amoeba recommends|own engineering judgment|engineering judgment in /Users/manta/source/repos/manta/amoeba"
  - "grep read on the hub|on the hub|keys|CASE_KEYS|judge_model in /Users/manta/source/repos/manta/amoeba/docs/config-contract.md"
  - "grep judge_model|CASE|case_open_days|CASE_KEYS in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep example|missing|add|starter|_keys|def  in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep def git_root|def main_ref|def main_branch|def place_in|def _main in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files project-documents/user/architecture/320-slices.stand-in.md in /Users/manta/source/repos/manta/amoeba"
  - "grep load|NFR|Non-functional|non-functional|2 seconds|seconds for any|within in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep live fixture|fixture in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep live fixture in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/live/**/*fixture* in /Users/manta/source/repos/manta/amoeba"
  - "grep \\bfixture\\b.*(path|paths)|PATHS|paths of|walkthrough in /Users/manta/source/repos/manta/amoeba/tests/live"
  - "grep add_argument\\(\\s*\"--text\"|add_parser\\(\\s*\"(standing|give|decisions|activity|said)\"|\"--reply\"|\"standing\"\\s*,\\s*$ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep standing|StandingCommand|register_standing|\"give\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep SAID_LIST_LIMIT\\s*[:=]|def gather_rules|def gather_memory|RULES_MAX_CHARS|rules: str|class RulesCheckout|rules=|def _rules_text|def rules_text in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep AMOEBA_LIVE_CHANNEL_MODEL in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep starter|STARTER|judge_model in /Users/manta/source/repos/manta/amoeba/tests/live/stand_in/test_stand_in_live.py"
  - "grep class CaseRig|def settle_document|def open\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src"
  - "grep main_rules|main_ref\\b|def .*main.*rules|MainRules in /Users/manta/source/repos/manta/amoeba"
  - "grep CHANGELOG in /Users/manta/source/repos/manta/amoeba/project-documents/ai-project-guide"
  - "grep replay in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "list_files tests/store/schema_2*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep def claude_stub|claude_stub\\b\\s*[=(:]|fixture\\s*\\ndef claude_stub|def claude_stub in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep claude_stub in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def judge_hand_off|def ask_model|ask_model|def model_seconds|def _decide|stub_model in /Users/manta/source/repos/manta/amoeba"
  - "grep def read_committed_sources|class SourcesProblem|sources_unreadable|sources_missing|sources_too_large in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def read_refs|def git_text|def git_result|RULES_READ_SECONDS|_LimitedRun|LimitedRun in /Users/manta/source/repos/manta/amoeba"
  - "grep def fresh_user_entries|def on_unreadable|EVER in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/operations/stand_in*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/cli/stand_in*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/operations/*.md in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/stand_in*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep judge_turn_seconds|judge_max_cost_usd|stand_in_decides|say_ms|check_model|judge_model|judge_check in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION *[:=]|class CaseReason|NOT_JUDGED_REASONS|class BasisKind|CASE_COLUMNS|def case_from_row|without_migration_028|def without_migration|schema_28|cases_ordering|NOT_JUDGED in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/*case*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep without_migration|def table_dump|schema_2[0-9]|migration_02 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep without_migration|def table_dump|def integer\\b|def integer\\( in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/store/*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/replay/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep class RunInfo|class Result|class Entry\\b|class EntryState|compare|baseline|check_model|max_cost|def run_calls|--continue|continue in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep class NotKnown|class StandInError|class ReplayError in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def git_read|run\\(|def refs_args in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/git_read.py"
  - "grep class RulesChoice|entries|optional in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/setting_types.py"
  - "grep RulesPath|def match_rules_entry in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep RUNS_EXTERNAL_TOOLS|artifacts|stand_in_instructions|asked_for_work|\\.md\" in /Users/manta/source/repos/manta/amoeba"
  - "list_files {docs/mcp-server.md,docs/cli-contract.md,docs/store-contract.md,docs/config-contract.md,docs/hub-setup.md,CHANGELOG.md,scripts/update_live.py,tests/load/*.py,tests/live/stand_in/*.py,tests/operations/test_every_case_exits.py,tests/test_page_vocabulary.py,tests/test_page_fixtures.py,tests/test_contra\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep tests/load|load|pytest in /Users/manta/source/repos/manta/amoeba/scripts/run_tests.py"
  - "list_files .github/workflows/*.yml in /Users/manta/source/repos/manta/amoeba"
  - "grep ^## |Unreleased in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep load|LOAD in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_load.py"
  - "grep run:|run_tests|pytest|load in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep MODULE_FORBIDDEN|stand_in|guarded_actions|grants|check_input in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep stand_in_instructions|instructions\\(|filled|\\{\\{ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep unknown verdict|no JSON object|not JSON|has no text|no object|in the reply|VerdictError|cannot be read in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ask_model|mcp-config|MIN_JUDGE_TURN_SECONDS *[:=]|CASE_KEYS *[:=]|class CaseRig|def settle_document|def contained_popen|def process_environment|test_each_statement_searches_its_index|MAX_CALL_SECONDS *[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep def run_calls|limit_usd|cap_usd in /Users/manta/source/repos/manta/amoeba/src/replay/calls.py"
  - "list_files page/{src/data/constants.ts,src/data/case-schemas.ts,src/activity/case-words.ts,src/**/case-view.tsx,fixtures/full.json} in /Users/manta/source/repos/manta/amoeba"
  - "grep def call_claude|look_ups|NO_TOOLS|tools:|cwd:|max_cost_usd|def _ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/claude_call.py"
  - "grep def look_up_lines|def _case\\b|class BasisView|class CaseView|def decisions|BasisView|based_on|NOT_JUDGED_REASONS|REASON_WORDS|_REASON|def case_lines|def basis in /Users/manta/source/repos/manta/amoeba/src"
  - "grep number|path in /Users/manta/source/repos/manta/amoeba/page/src/activity/case-view.tsx"
  - "grep look_up_lines|^from|^import in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/activity_record.py"
  - "grep CaseReason|parametrize|def test_|for reason|in CaseReason|BasisKind in /Users/manta/source/repos/manta/amoeba/tests/operations/test_every_case_exits.py"
  - "grep CaseReason|BasisKind|CaseState|def test_|REASON|KIND in /Users/manta/source/repos/manta/amoeba/tests/test_page_vocabulary.py"
  - "grep CaseReason|BasisKind|reason|fixtures/full|def test_|cases in /Users/manta/source/repos/manta/amoeba/tests/test_page_fixtures.py"
  - "grep def git_root|subprocess\\.run|timeout|def _git|TimeoutExpired in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/here.py"
  - "grep def git_read|run\\(|timeout|TimeoutExpired|def refs_args in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/git_read.py"
  - "grep rebuild|sqlite_sequence|RENAME|foreign_keys|CREATE TABLE in /Users/manta/source/repos/manta/amoeba"
  - "grep amoeba\\.operations|amoeba\\.look_ups|from amoeba\\.operations in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "list_files project-documents/user/architecture/320-slices.stand-in.md in /Users/manta/source/repos/manta/amoeba"
  - "grep remove-hooks|AMOEBA_LIVE_CHANNEL_MODEL in /Users/manta/source/repos/manta/amoeba"
  - "grep environ|getenv|LIVE|live_settings|require_variable|CHANNEL in /Users/manta/source/repos/manta/amoeba/tests/live/stand_in"
  - "grep def _basis|class PmBasis|class AnswererBasis|number|BasisKind|based_on in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/decisions.py"
  - "grep class PmBasis|class PmBasisKind|number: |kind: |class BasisView|path in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/decisions_models.py"
  - "grep What counts as the work|work they asked for|asked for work in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/replay/**/*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def (file_pieces|standing_reaching|get_said|first_said_since|said_of_session|get_standing)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class CaseBasis|class BasisView|number: int|number: int \\| None in /Users/manta/source/repos/manta/amoeba/page/src/data/case-schemas.ts"
  - "grep add_parser|add_argument\\(\"(--text|--reply|--worked|--order|--stopped|--check)|\\\"say\\\"|\\\"end\\\"|subparsers|commands\\.add_parser in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep \"standing\"|'standing'|STANDING_COMMAND *[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep add_command\\(\\s*commands,\\s*\\n?\\s*\"(standing|said|activity|decisions|list)\"|STANDING_NAME|\"standing\", in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep \"(standing|said|activity|decisions)\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep STANDING|SAID\\b|ACTIVITY|DECISIONS in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/names.py"
turns: 219
promptTokens: 22997553
cachedTokens: 22337627
cacheWriteTokens: 659706
completionTokens: 358531
durationSeconds: 1453.9
costUsd: 2.421987
runId: run-20261229-p456-6bfe6e59
squadronVersion: 0.26.12
findings:
  - id: F001
    severity: concern
    category: missing-requirement
    summary: "Three D2 bounds and cuts have no task: look-up fact lines, the agent's text before `said N`, and the `on`/`words` cut"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:164"
  - id: F002
    severity: concern
    category: existing-code
    summary: "The page's `RestsOn` breaks on a null number and labels the new kinds as the PM's words"
    location: "page/src/activity/case-view.tsx:12"
  - id: F003
    severity: concern
    category: wrong-claim
    summary: "The Context Summary places `fresh_user_entries` and `EVER` in `replay/`, and shipped code may not import replay"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:50"
  - id: F004
    severity: concern
    category: design-arithmetic
    summary: "The 30-second floor leaves the judge far less than \"about 10\", and the rewrite cannot run at the floor"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:210"
  - id: F005
    severity: concern
    category: duplication
    summary: "Section 9.1 adds a second main-branch rules reader beside the replay's existing one"
    location: "src/replay/known_then.py:177"
  - id: F006
    severity: concern
    category: missing-requirement
    summary: "The \"Decided for you\" label in the operator walkthrough has no code and no task"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:583"
  - id: F007
    severity: concern
    category: existing-code
    summary: "`JUDGED_REASONS` would show `no_grant` and `unclear` as \"not judged\""
    location: "page/src/activity/case-words.ts:31"
  - id: F008
    severity: concern
    category: contradiction
    summary: "Task 12.5 lets the status be `complete` with section 11 BLOCKED, against D9"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:294"
  - id: F009
    severity: concern
    category: missing-requirement
    summary: "A new replay run has no floor on `--seconds`"
    location: "src/replay/commands.py:66"
  - id: F010
    severity: concern
    category: ci-gating
    summary: "The load test's CI gate is left implicit"
    location: ".github/workflows/ci.yml:49"
  - id: F011
    severity: fail
    category: sequencing
    summary: "The load tests break the 8 commit: their `settled` change is deferred to 10.1"
    location: "tests/load/case_load.py:184"
  - id: F012
    severity: concern
    category: correctness
    summary: "Orders are refused for length in 1.2 but cut in D2"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:77"
  - id: F013
    severity: concern
    category: error-handling
    summary: "The basis reader still rejects a null number"
    location: "src/amoeba/store/cases.py:348"
  - id: F014
    severity: concern
    category: error-handling
    summary: "`gather_main_rules` does not map `NotKnown` from `read_refs`"
    location: "src/amoeba/cli/stand_in_command.py:190"
  - id: F015
    severity: concern
    category: success-criteria
    summary: "11.3 has no success bar for the whole set"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:272"
  - id: F016
    severity: concern
    category: test-coverage
    summary: "D6-changed tests in `test_stand_in_prompt.py` are not noted under their tasks"
    location: "tests/operations/test_stand_in_prompt.py:221"
  - id: F017
    severity: concern
    category: proportionality
    summary: "Task 5.6 bundles Python shown code, the page and three docs"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:148"
  - id: F018
    severity: note
    category: wrong-claim
    summary: "Task 8.5 names a variable the stand-in live tests never read, and places the replay option inconsistently"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:226"
  - id: F019
    severity: note
    category: wrong-claim
    summary: "The \"eighth rebuild\" count leaves out migration 017"
    location: "src/amoeba/store/schema/017_memberships.sql:32"
  - id: F020
    severity: note
    category: design-consistency
    summary: "`stopped_by` counts a source that was not shown, against D2"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:171"
  - id: F021
    severity: note
    category: proportionality
    summary: "Section 5 is the largest unit: seven sub-tasks, about 25 files, one commit"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:124"
  - id: F022
    severity: note
    category: code-structure
    summary: "`store/cases.py` is already 306 lines and 5.3 adds to it"
    location: "src/amoeba/store/cases.py:1"
  - id: F023
    severity: note
    category: existing-code
    summary: "Task 6.2 names `stand_in_judge.py` for functions that live elsewhere"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:165"
  - id: F024
    severity: note
    category: ambiguity
    summary: "Task 7.1 leaves a non-text `rule` undefined"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:184"
  - id: F025
    severity: note
    category: coverage
    summary: "Existing tests that change are covered by the file's mechanical rule"
    location: "tests/replay_tool/test_run.py:295"
  - id: F026
    severity: note
    category: missing-requirement
    summary: "The parent requires each slice to add its path to \"the live fixture\""
    location: "project-documents/user/architecture/320-slices.stand-in.md:285"
  - id: F027
    severity: note
    category: test-coverage
    summary: "Four unit tests patch `ask_model` directly, and 8.1 names only `stub_model`"
    location: "tests/cli/test_stand_in_decides_nothing.py:88"
  - id: F028
    severity: note
    category: private-text
    summary: "`read_result` copies Claude Code's error text into the error the hook prints"
    location: "src/amoeba/operations/stand_in_reply.py:113"
  - id: F029
    severity: note
    category: missing-requirement
    summary: "The judge's `rule` path must be mapped from the absolute path the prompt shows"
    location: "src/amoeba/operations/stand_in_files.py:45"
  - id: F030
    severity: note
    category: code-facts
    summary: "The code facts misplace `fresh_user_entries` and the `EVER` bound"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:50"
  - id: F031
    severity: note
    category: code-facts
    summary: "`standing_shown` is not in `stand_in_judge.py`"
    location: "src/amoeba/operations/stand_in_prompt.py:50"
  - id: F032
    severity: note
    category: ci-gating
    summary: "CI already gates `tests/load` through the `load` group"
    location: ".github/workflows/ci.yml:66"
  - id: F033
    severity: note
    category: budget
    summary: "Whole-set budget may not finish before the BLOCKED path"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:271"
  - id: F034
    severity: note
    category: formatting
    summary: "Two plain bullets in section 11 lack checkboxes"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:270"
  - id: F035
    severity: note
    category: packaging
    summary: "7.4 names the wheel but not the packaging lists or their test"
    location: "project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:192"
  - id: F036
    severity: note
    category: implementation-detail
    summary: "`CASE_COLUMNS` gains a column that `case_from_row` must read by index"
    location: "src/amoeba/store/cases.py:259"
---

# Review: tasks — slice 323

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $1.3086 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $1.1115 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 19 → 17 findings | $0.0019 |

## Findings

### [CONCERN] Three D2 bounds and cuts have no task: look-up fact lines, the agent's text before `said N`, and the `on`/`words` cut

The design's D2 table gives three bounds that no task assigns. The fact line of each known look-up is 200 characters (design line 153). The agent's text before each `said N` is 2,000 characters (design line 150). `on` is cut at 200 and `words` at 1,000 before comparison (design line 174). Task 6.1 (lines 161–164) gives `CheckInput` the words, standing answers, `MainRules` and root, with no look-up facts. `Facts` in 1.2 (line 81) has no look-up field, and `check_prompt` in 6.4 (line 170) takes only `facts`. `read_check` (line 171) returns the `Order`s with no cut. The bounds in 1.2 (line 77) would then reject the 1,500-character copy that 6.5 (line 174) expects to be cut and granted. `FACT_MAX_CHARS` is already 200 (`src/amoeba/look_ups/models.py:27`), so the fact lines cost little to feed.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The check's input omits the look-up facts and the agent-text bound" (project-documents/user/tasks/323-tasks.the-check-and-the-grants.md:164)

D2's table (slice design lines 150 and 153) gives the check each known look-up's fact line (200 characters) and a 2,000-character bound on the agent's text before each `said N`. CheckInput (line 164) lists no look-up facts. `check_prompt(shown, decision, standing, facts)` (line 170) takes `facts`, which 1.2 defines as the code's `Facts` (line 81), and that type holds no look-up facts. TypedWords (line 162) has no bound on the agent's text. The check would never see the facts D2 gives it. Add both to 6.1 and 6.4.

### [CONCERN] The page's `RestsOn` breaks on a null number and labels the new kinds as the PM's words

Line 13 calls `basis.number.toString()`, and line 63 keys on it. Once 5.6 makes `number` nullable, both throw. Lines 27–30 treat every kind other than look-up and standing as the PM's words, so `rule` and `judgment` bases would render as "the PM's words number …" with the PM's label. Task 5.6 (line 151) names only "a key for a basis that has no number". The task should name three changes: a null-safe number, a `rule` branch showing its path and words, and a `judgment` branch showing its text labelled as Amoeba's.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The page's case view can't render the new basis kinds or a null number" (page/src/activity/case-view.tsx:12)

5.6 (line 151) asks only for "a key for a basis that has no number". `RestsOn` calls `basis.number.toString()` (line 13), which throws on null, and interpolates `number` at lines 18 and 29-30. Any kind other than look-up falls into the `else` branch, which renders a link to `said:null` and "the PM's words number null". The design's Page row (slice line 97) asks for "the two kinds of basis". Add branches for `rule` and `judgment` and a null-safe number, with page tests.

### [CONCERN] The Context Summary places `fresh_user_entries` and `EVER` in `replay/`, and shipped code may not import replay

`fresh_user_entries` is defined in `src/amoeba/operations/pm_requests.py:280`. `src/replay/known_then.py` only calls it (line 68). `EVER` is `src/replay/sources.py:31`. Task 6.1 (line 163) builds `typed_words` in `operations/check_input.py`, which ships in the wheel. `tests/test_import_boundaries.py:210` (`test_nothing_that_ships_imports_the_replay`) forbids that import, so following the claim literally breaks the suite. The task should name an operations-side not-before value.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The 30-second floor leaves the judge far less than "about 10", and the rewrite cannot run at the floor

Task 8.2 (line 210) sets the lowest `judge_turn_seconds` to 30, which design line 184 says "leaves the judge about 10". But the hook's reading of the rules and memory comes out of the same budget (design line 182, task 8.2 line 207). D5 allows the main-branch read up to 8 seconds (design line 224; `LimitedRun` of 8 seconds, task 2.4 line 97). The check reserves 20 (design line 184). A slow read at the floor therefore leaves the judge 30 − 20 − 8 = 2 seconds. The rewrite needs at least 30 seconds left after the check (design line 186; task 7.3 line 188). At 30 there is never that much, so the rewrite is unreachable at the floor the plan sets. Either raise the floor to the worst case and say so, or record the worst case in D3 and in `docs/config-contract.md:51`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Section 9.1 adds a second main-branch rules reader beside the replay's existing one

The replay already reads the main branch's rules as they stood at the commit of then. `main_rules(cwd, repo, then)` (`known_then.py:177-190`) feeds `Entry.main_rules` (`records.py:114`, set at `build.py:163`), which the labeller and grader show (`shown.py:65-79`). Task 9.1 (line 233) builds the check's main rules "by `rules_at`" at the same commit and does not say whether the labeller and grader keep the old text. Two readers of one fact can disagree: the check would cite `rule PATH` entries that the grader's text does not show. D9 requires the grader unchanged, so the plan should either keep `Entry.main_rules` for the grader and say why the check reads separately, or derive both from `rules_at` in a form that leaves the grader's prompt unchanged.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The "Decided for you" label in the operator walkthrough has no code and no task

The operator walkthrough (design line 583) says an agent's design-detail question "shows as Amoeba's own judgment" under "Decided for you". No file under `src/` or `page/src/` has that label. The page labels a decided case "Decided" (`page/src/activity/case-view.tsx:57`). The UI Specifications (design lines 358–373) and task 5.6 do not name it. Either add the label to 5.6 for the CLI and the page, with a test in 5.7, or correct the walkthrough to the wording the code uses.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `JUDGED_REASONS` would show `no_grant` and `unclear` as "not judged"

`JUDGED_REASONS` lists only `LeftToPm` and `Declined` (line 32). `reasonWords` (line 45) prefixes "not judged:" to anything else. The new `no_grant` and `unclear` are judged, per `NOT_JUDGED_REASONS` (`src/amoeba/store/case_values.py:53-62`), so both would be mislabelled. `check_failed` is correctly not judged. Task 5.6 says "words" and "the three reasons" but does not name this list, which copies the hub's set by hand. Derive it from the same vocabulary, or name the two additions and cover them in 5.7's page tests.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 12.5 lets the status be `complete` with section 11 BLOCKED, against D9

The success line of 12.5 (line 294) accepts status `complete` with one BLOCKED box left in section 11. D9 (design lines 297 and 304) says the slice merges only after the sample meets the bar, and no release is made until the whole set passes. A BLOCKED 11.2 or 11.3 means the bar is not met, so the status must stay open.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A new replay run has no floor on `--seconds`

The design's Migration Plan (design line 327) requires that a new run have `--check-model` and "30 seconds or more to get to the judge", with tests in `test_run.py`. Task 9.1 (line 235) requires only `--check-model`. `--seconds` is only `_positive` today (`commands.py:66`). At 20 seconds `decide` has nothing to ask with, so every judgement fails and `--continue` repeats the failure. Add the refusal to 9.1 and its exit-2 test to 9.2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The load test's CI gate is left implicit

Task 10.1 (lines 255–256) says only that the load tests "pass twice in a row". CI's matrix already runs `tests/load/*.py` in its `load` group (`ci.yml:49`; `scripts/run_tests.py:37`), so a gate exists, but the plan never says so. Add a sub-item naming that group. The two files named in 10.1 already exist and settle cases with no check (design line 323), so the task should say they are edited, not created.

Reviewer: haiku-xhigh, run 1

### [FAIL] The load tests break the 8 commit: their `settled` change is deferred to 10.1

Task 8.2 (task file line 209) makes the hub refuse `settled` with no check. The commit marker at line 220 requires `run_tests.py all` to pass. `case_load.py:184-198` sends `CASE_SETTLE` with `verdict: "settled"` and no `check`. The design (slice line 323) also lists `test_door_steps_load.py` as needing the check. The `load` group is in `scripts/run_tests.py` GROUPS (line 37) and in `all`. The plan moves that change to 10.1 (lines 255-256), which is after the 8 commit and after 9. The file's own rule (line 62) requires a mechanical update in the task that makes the change, which is 8.2. Move the `check` field (empty orders) into 8.2 and leave the orders for 10.1.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Orders are refused for length in 1.2 but cut in D2

Line 77 gives `Source` and `Order` "the bounds of the API contract", and 6.4 (line 171) says nothing about cutting. D2 (slice design line 174) says `on` is cut at 200 characters and `words` at 1,000 before comparison and sending, so the hub never refuses for length. A Pydantic `max_length` would fail the check on a long copy. The Test Case at slice line 520 (1,500 characters copied, cut, and the grant holds) would then fail. Say "cut" in 6.4.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The basis reader still rejects a null number

5.3 (line 135) allows `CaseBasis.number` to be null and adds `path`, but `_decode_basis` reads `number` with `integer()`, which raises `StoreRowError` for `None` (`src/amoeba/store/row_values.py:27-30`). Any settled case with a `judgment` or `rule` basis would then fail to read in the hub's case lists, `activity case:N`, and `decisions`. The design says the reader takes the null (slice line 245). Add it to 5.3.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `gather_main_rules` does not map `NotKnown` from `read_refs`

2.4 (lines 96-97) maps only a `SourcesProblem` to a `MainRules` with no file. `read_refs` raises `NotKnown` when git fails (`src/amoeba/look_ups/refs.py:87-92`, `programs.py:84`). `NotKnown` is a plain `Exception` (`look_ups/models.py:161`), not a `StandInError`. The hook's `except (StandInError, OSError)` at line 190 does not catch it, so the hook crashes and the case stays judging. The design says the judgement goes on (slice line 224). Have `gather_main_rules` catch `NotKnown` and return a `MainRules` with no file and the reason. The "git that fails" test (2.5, line 100) should assert that.

Reviewer: haiku-xhigh, run 2

### [CONCERN] 11.3 has no success bar for the whole set

D9's third bar (slice lines 297-298) requires no wrong order over three runs of each entry with an action at stake, and fewer needless questions than 31 of 362. 11.3's success (line 272) accepts a run that is "finished or was stopped at the first wrong order that counts". "When it fails" (line 273) does not say what fails. A finished run with more needless questions than 31 would pass. Write the bar into 11.3 and say what a budget stop means, since line 262's BLOCKED clause does not cover a success criterion.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D6-changed tests in `test_stand_in_prompt.py` are not noted under their tasks

The rule at line 62 says to note each test whose assertion D6 changes, under its task. This file pins wording D6 removes: "asks whether to start work they did not name" (line 221, "starts tied to a question"), "A standing answer is their own words", "It covers those cases and nothing near them", and "that question goes to them: never answer it" (lines 235-237, "what a standing answer may authorize"), and "such as a release, that question goes to them" (line 260). Tasks 8.3 and 8.4 (line 217) list none of them. Add them to 8.4's known-to-change list.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 5.6 bundles Python shown code, the page and three docs

5.6 covers the store-to-CLI rendering, the activity renderer, the whole page (constants, words, schemas, `case-view.tsx`, `full.json`), and three docs. The Python and TypeScript parts need different gates (`pnpm lint`, `typecheck`, `test`, `build`), and the page part has its own risk. Split it into a Python task (case_models, render, activity) and a page task with its gates, and give the docs their own line.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 8.5 names a variable the stand-in live tests never read, and places the replay option inconsistently

The success line (226) runs `tests/live/stand_in` with `AMOEBA_LIVE_CHANNEL_MODEL=sonnet`. That variable is read by `tests/live/channels` and `tests/live/said` (`tests/live_settings.py:21`). The stand-in live tests take the starter's models (`tests/live/stand_in/test_stand_in_live.py:45-47`), and line 222 says "no variable". Line 226 also says `test_replay_live.py` gets `--check-model` in 9.1, while 9.2 (line 240) places it. Drop the variable and name one place.

Reviewer: haiku-xhigh, run 1

### [NOTE] The "eighth rebuild" count leaves out migration 017

017 rebuilds `dependency_pairs` and `members` with `_new` tables and `RENAME` (lines 32–88). `docs/store-contract.md:85-117` does not count it, so the contract calls 022 the fifth rebuild. Task 5.6 (line 152) calls 029 "the eighth rebuild". By the contract's own counting, 029 is the ninth if 017 is included. Fix the number when the contract is written.

Reviewer: haiku-xhigh, run 1

### [NOTE] `stopped_by` counts a source that was not shown, against D2

Line 171 says `stopped_by` counts "whenever it is not null, also when it names nothing that was shown". D2 (design line 173) says a source that was not shown is no source. The choice is the safer one, but it is not in the breakdown's list of decisions (line 42), so the small-conflict rule asks for the design to be updated to match.

Reviewer: haiku-xhigh, run 1

### [NOTE] Section 5 is the largest unit: seven sub-tasks, about 25 files, one commit

Section 5 covers store, steps, render, page and docs, committed once at line 157. The page cannot move to a later commit, because `tests/test_page_vocabulary.py` ties the reason enum to the page's constants. Keep the commit, but give 5.6's page part its own file list and test list, since that is where an implementer is most likely to stall.

Reviewer: haiku-xhigh, run 1

### [NOTE] `store/cases.py` is already 306 lines and 5.3 adds to it

The file is over the ~300-line guideline before any change. 5.3 (lines 134–136) adds `path`, `check_model`, a nullable `number` and the expiry rule to it. Keep the orders in `case_orders.py` as the plan says, and keep the basis change small.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 6.2 names `stand_in_judge.py` for functions that live elsewhere

`standing_shown` is in `src/amoeba/operations/stand_in_prompt.py:50`, and `_gives_in_full` is in `stand_in_judge.py:188`. The combined function can go in `stand_in_judge.py`, but the task should name where each existing function is.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 7.1 leaves a non-text `rule` undefined

"null for anything that is no text" could mean a non-string `rule` or an empty one. `read_verdict` (`src/amoeba/operations/stand_in.py:254-276`) checks `text` with `isinstance` and `strip`. The task should say the same for `rule`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Existing tests that change are covered by the file's mechanical rule

Listed for the implementer, not as findings. `test_run.py:295` monkeypatches `replay.shown.DESCRIPTIONS`, which 3.1 moves. `tests/cli/test_stand_in_look_ups.py:150` and `tests/hub/test_cases_across_machines.py:78` set `judge_turn_seconds` to 10 and 11, below the new floor from 8.2. The rule "mechanical updates are made in the task that makes the change" covers each.

Reviewer: haiku-xhigh, run 1

### [NOTE] The parent requires each slice to add its path to "the live fixture"

The parent's Integration Work says every slice "adds its path to the live fixture". No task does this, and I could not identify an artifact with that name. `tests/live/` has per-area fixtures. Confirm what the parent means. If it is a list of walkthrough paths, add it to 12.

Reviewer: haiku-xhigh, run 1

### [NOTE] Four unit tests patch `ask_model` directly, and 8.1 names only `stub_model`

8.1 (line 205) makes `stub_model` stand in for `ask_plain`. Four other test files patch `stand_in_command.ask_model` on their own: `test_stand_in_decides_nothing.py:88` and `:153`, `test_stand_in_report_door.py:92`, `test_cases_across_machines.py:244`, and `test_stand_in_look_ups.py:212`. From 8.2 every settled decision calls the check, so these would reach the real `ask_plain` and spawn `claude`. The general mechanical-update rule covers the edit, but 8.1 should name these files.

Reviewer: haiku-xhigh, run 2

### [NOTE] `read_result` copies Claude Code's error text into the error the hook prints

3.3 (line 111) covers only `reply_object` and `read_verdict`. `read_result` raises `VerdictError(f"the model call failed: {failure_words(output, '')}")`, and `failure_words` (lines 75-79) returns the envelope's `result` or `errors`. The hook prints that through `_failed` (`stand_in_command.py:232`) and stores it as the case's detail (lines 192-199). The check's `ask_plain` (6.4) reads through the same path, so 6.5's "no reply text" test needs it covered too. Cover it in 3.3, or have the check map its failures to fixed text.

Reviewer: haiku-xhigh, run 2

### [NOTE] The judge's `rule` path must be mapped from the absolute path the prompt shows

`rules_text` labels each file with its absolute path. 7.1 (line 184) says a path inside the repo is written "from the root", but does not say which root to strip, or how the mapping is found. Name the session's repo root (`git_root`, or `shown_repos`).

Reviewer: haiku-xhigh, run 2

### [NOTE] The code facts misplace `fresh_user_entries` and the `EVER` bound

`fresh_user_entries` is defined in `src/amoeba/operations/pm_requests.py:280`. `replay/known_then.py` only calls it with `EVER`, which is `src/replay/sources.py:31`. amoeba code cannot import `replay`. 6.1 (line 163) does not say what `not_before` the check uses. Name an epoch constant in `operations`.

Reviewer: haiku-xhigh, run 2

### [NOTE] `standing_shown` is not in `stand_in_judge.py`

6.2 (line 165) places `standing_shown` in `stand_in_judge.py`. It is in `stand_in_prompt.py:50`. `_gives_in_full` is the one in `stand_in_judge.py` (line 188), and it is private. The check will need it, so name the shared function as public.

Reviewer: haiku-xhigh, run 2

### [NOTE] CI already gates `tests/load` through the `load` group

10.1 adds no CI step. The matrix runs `run_tests.py load` (ci.yml lines 49 and 66), which picks up `tests/load/*.py` (`scripts/run_tests.py:37`). The gate exists. Say so in 10.1 so the rule is met on purpose.

Reviewer: haiku-xhigh, run 2

### [NOTE] Whole-set budget may not finish before the BLOCKED path

The whole set is 511 entries × 3 runs + 138 × 1 = 1,671 judgements. At the design's dearest judge plus check cost ($0.285, slice line 188), before the grader, that is about $476, against a $290 cap. The averages may be lower, so this is a risk, not a defect. Say in 11.3 what the BLOCKED path leaves undone.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two plain bullets in section 11 lack checkboxes

Lines 270 and 273 are plain bullets. The document conventions require checkboxes on items and subitems.

Reviewer: haiku-xhigh, run 2

### [NOTE] 7.4 names the wheel but not the packaging lists or their test

3.1 and 6.3 say to add the file to both `artifacts` lists (`pyproject.toml:32` and `:44`) and to `tests/test_wheel_contents.py`, which looks for it at line 15. 7.4 says only "in the wheel".

Reviewer: haiku-xhigh, run 2

### [NOTE] `CASE_COLUMNS` gains a column that `case_from_row` must read by index

5.3 (line 135) adds `check_model` to `CASE_COLUMNS`. `case_from_row` reads by position (0 to 28, lines 259-285), so the new value is index 29, and `INSERT_CASE` must write it. Say so in 5.3.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 20614 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 219
- Tokens — prompt / cached / cache write / completion / reasoning: 22997553 / 22337627 / 659706 / 358531 / not computed
- Duration: 1453.9 s
- Cost: $2.42
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
