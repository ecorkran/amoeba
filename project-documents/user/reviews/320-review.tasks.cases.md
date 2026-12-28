---
docType: review
layer: project
reviewType: tasks
slice: cases
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/320-tasks.cases.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 75f0a7a3745c44ec724ae4a04768439f21d737bd
reviewedBlob: b4741b9115baed6b451018347fd1b632deb34945
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/320-tasks.cases.md"
    chars: 36143
    sha256: 692294f003d6c9be7ac7ce4f61dc5abf6e07d02a1ac7a28f89adb6f6ee07c1d7
    whole: true
  - key: against
    path: "project-documents/user/slices/320-slice.cases.md"
    chars: 44379
    sha256: 0953d31d02f266f6c6c444e115ce261607417db4cc6c144b8dddcd1196faa565
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/answering/values.py"
  - "src/amoeba/answering/settings.py"
  - "src/amoeba/answering/passage_types.py"
  - "src/amoeba/answering/standing_passages.py"
  - "src/amoeba/answering/passages.py"
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/answering/import_follow.py"
  - "src/amoeba/answering/rule_dedup.py"
  - "src/amoeba/answering/rule_entries.py"
  - "src/amoeba/answering/rule_imports.py"
  - "src/amoeba/answering/request_passage.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/wiring.py"
  - "tests/test_json_unchanged_269.py"
  - "tests/store/schema_24.py"
  - "tests/hub/test_schema_24_start.py"
  - "src/amoeba/store/sql_activity_sources.py"
  - "src/amoeba/store/__init__.py"
  - "src/amoeba/config/__init__.py"
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/operations/here.py"
  - "tests/transcript_entries.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/served_runners.py"
  - "src/amoeba/wire/times.py"
  - "tests/wire/test_times.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/cli/stand_in_report.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "scripts/run_tests.py"
  - "tests/cli/test_stand_in_standing.py"
  - "src/amoeba/cli/render/simple.py"
  - "src/amoeba/cli/render/commands.py"
  - "project-documents/ai-project-guide/file-naming-conventions.md"
  - "pyproject.toml"
  - "src/amoeba/operations/caller.py"
  - "src/amoeba/store/activity_position.py"
  - "src/amoeba/store/schema/025_user_messages.sql"
searches:
  - "list_files src/amoeba/answering/*.py in ."
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files src/amoeba/committed_files/** in ."
  - "list_files tests/store/schema_*.py in ."
  - "list_files tests/hub/test_schema_*.py in ."
  - "list_files tests/load/**/*.py in ."
  - "list_files tests/live/**/*.py in ."
  - "list_files src/amoeba/cli/stand_in*.py in ."
  - "grep amoeba\\.answering|from \\.\\.?answering|from amoeba import answering in /Users/manta/source/repos/manta/amoeba/src"
  - "grep from amoeba\\.answering[\\w.]* import (\\([^)]*\\)|[^\\n(]+) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep amoeba\\.answering|from amoeba import answering in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def rules_choice|rules_choice\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep read_committed_sources|source_reads in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/test_wheel_contents.py in ."
  - "list_files tests/answering/*.py in ."
  - "list_files tests/**/test_list_rules.py in ."
  - "list_files tests/**/test_standing*.py in ."
  - "list_files tests/cli/**/stand_in*.py in ."
  - "list_files tests/**/test_stand_in*.py in ."
  - "list_files tests/**/test_turn_decisions.py in ."
  - "list_files tests/**/test_mark_read*.py in ."
  - "grep STAND_IN_TIMEOUT|TICK_BOUND_SECONDS\\s*[:=]|TICK_TIMES\\s*[:=]|OPERATIONAL_ERRORS\\s*[:=]|DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|STEP_CALLS\\s*[:=]|STEP_MODELS\\s*[:=]|STEP_FUNCTIONS\\s*[:=]|WRITING_STEPS\\s*[:=]|def steps_for|class StepDocumentError|def fresh_user_entries|def standing_reaching\u2026 in ."
  - "grep STAND_IN_TIMEOUT|^def |^JUDGE_|^LOG_DIR_NAME|^REASON_|^MAX_DECISIONS|^[A-Z_]+: Final|^[A-Z_]+ = |^from |^import  in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep STAND_IN_TIMEOUT|^def |^JUDGE_|^LOG_DIR_NAME|^REASON_|^[A-Z_]+ = |^from amoeba|^import  in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_said.py"
  - "grep STAND_IN_TIMEOUT|stand_in_command|^def |^[A-Z_]+ = |^from amoeba in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/claude_hooks.py"
  - "grep ^def |^[A-Z_]+ = |^[A-Z_]+: Final|^from amoeba|REASON_PREFIX|REASON_SUFFIX|MAX_DECISIONS|def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/turn_decisions.py"
  - "grep ^def |^[A-Z_]+ = |^[A-Z_]+: Final|^from amoeba|REASON_PREFIX|REASON_SUFFIX in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep ^def |^[A-Z_]+ = |^[A-Z_]+: Final|^from amoeba in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_report.py"
  - "grep gather_standing|ask_model|JUDGE_MODEL|JUDGE_TIMEOUT|LOG_DIR_NAME|_reaching|_place\\b|_session_records|gather_said|read_verdict|stand_in\\.judge\\b|may_decide|turn_decisions|stand-in|stand_in/ in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files tests/{store/test_store_tables.py,store/seed_all.py,store/table_dump.py,store/test_vocabulary_pinning.py,store/test_schema_holds_no_mirrored_state.py,store/activity_random.py,store/test_activity_plans.py,store/test_activity_filters.py,store/test_decisions.py,store/test_migrations.py,hub/test_adoptio\u2026 in ."
  - "list_files tests/{browser/**/*.py,hub/test_schema_24_start.py,hub/test_across_machines.py,store/test_said_not_precedent.py,operations/test_said_not_precedent.py,operations/test_activity_unread.py,store/test_activity_unread.py,operations/test_decisions_cases.py} in ."
  - "list_files {src/amoeba/store/{migrations.py,store.py,vocabulary.py,adoption.py,said.py,message_sweep.py,decisions.py,standing.py,activity.py,sql_activity.py,sql_activity_sources.py,activity_lines.py,activity_position.py},src/amoeba/hub/adoption_load.py,src/amoeba/operations/{prune.py,served_runners.py,mark_rea\u2026 in ."
  - "grep ^(EXPECTED_SCHEMA_VERSION|DOOR_VERSION|TICK_BOUND_SECONDS|OPERATIONAL_ERRORS|WRITING_STEPS|STEP_CALLS|STEP_MODELS|STEP_FUNCTIONS|STORE_TABLES|RECORD_TABLES|COPY_RUNTIME_TABLES|TICK_TIMES|SAID_LIST_LIMIT|ACTIVITY_READS_PER_CYCLE|MAX_CALL_SECONDS|MAX_TICK_SECONDS)\\b.*|^class (StepDocumentError|Activit\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^(EXPECTED_SCHEMA_VERSION|DOOR_VERSION|TICK_BOUND_SECONDS|OPERATIONAL_ERRORS|WRITING_STEPS|STEP_CALLS|STEP_MODELS|STEP_FUNCTIONS|STORE_TABLES|TICK_TIMES|SAID_LIST_LIMIT|ACTIVITY_READS_PER_CYCLE|MAX_CALL_SECONDS|MAX_TICK_SECONDS|TICKING|REPORTING)\\b.* in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep STEP_CALLS|STEP_MODELS|STEP_FUNCTIONS|len\\(|== 25|== 26|DOOR_VERSION|def test_|OPERATIONAL_ERRORS|StepDocumentError in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "grep STEP_CALLS|STEP_MODELS|STEP_FUNCTIONS|def test_|WRITING_STEPS|step in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_steps_load.py"
  - "grep _removable_log|prune_after_days|def prune|stand-in|LOG_DIR|logs in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/prune.py"
  - "grep ^def |^class |sweep_due|sweep\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/message_sweep.py"
  - "grep def decisions|def run_decisions|def mark_read|def run_mark|through|moved|cases|def read_through|def unread in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def acting_machine_name|def owner_for|def find_caller|def is_entry_id|def is_session_directory|def clean_line|def said_of_session|def fresh_user_entries|def get_standing|def get_said|class HereCaller|class HereNotAProject|def standing_reaching|def seed_every_event|def seed_all|def say_record|def sai\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep CHECK|CHECK \\(|check_|def test_ in /Users/manta/source/repos/manta/amoeba/tests/store/test_vocabulary_pinning.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep mark.read|mark_read|--through|--unread|through|cases in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "list_files src/amoeba/cli/render/*.py in ."
  - "list_files page/src/{activity,data}/**/* in ."
  - "list_files {docs/*.md,CHANGELOG.md,page/fixtures/*.json,page/dev/*} in ."
  - "grep ^from amoeba|^import amoeba|^\\s+from amoeba in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep amoeba|import|values|settings|passages|__all__ in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/__init__.py"
  - "grep ^from amoeba|^import amoeba|^    from amoeba in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering"
  - "grep pm_marker|TRIGGER|owner_id|CREATE TABLE IF NOT EXISTS said|CREATE TABLE said in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep RENAME_SAID_MACHINE|RENAME_MESSAGE_MACHINE|said_records|def load|def _rename|local in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/adoption_load.py"
  - "grep machine_is_known|class .*Facts|def machine_is_known|known_machines|sendMarkRead|markRead in /Users/manta/source/repos/manta/amoeba"
  - "grep load|browser|markers|addopts|testpaths|-m |pytest in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_|^import|^from|pytest.mark|DOOR_VERSION|upgrade in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_load.py"
  - "grep load|hub-a-h|rest in /Users/manta/source/repos/manta/amoeba/scripts/run_tests.py"
  - "grep starter|def |_KEYS|bounds|MAX|MIN|prune_after_days|judge|stand_in|check|raise|class  in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep prune_after_days|hub_|stand|judge|log|timeout|prune in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/starter_config.yaml"
  - "grep steps_for\\(|LastReply\\(|clock|class UnreadAnswers|earliest|StepDocumentError|OPERATIONAL_ERRORS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep decisions|mark_read|activity|cases in /Users/manta/source/repos/manta/amoeba/tests/mcp_server"
  - "grep unread|UNREAD|ACTIVITY_READS|activity in /Users/manta/source/repos/manta/amoeba/tests/load/page_readers.py"
  - "grep decisions|mark_read|activity|instructions|description|== \\d+|len\\( in /Users/manta/source/repos/manta/amoeba/tests/mcp_server"
  - "grep ^def |KINDS|len\\(|== \\d+|ActivityKind|ActivityEvent|SOURCES|unread in /Users/manta/source/repos/manta/amoeba/tests/operations/test_activity_events.py"
  - "grep answering|committed|packages|amoeba/|\\.py\"|values|settings|passages|source_reads|rule_ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep packages|include|\\[tool.hatch|\\[tool.setuptools|wheel in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep 27|14|RECORD|len\\(|== 2[0-9]|== 1[0-9] in /Users/manta/source/repos/manta/amoeba/tests/store/test_store_tables.py"
  - "grep HereCaller\\(|HereNotAProject\\(|def here\\(|def project_of|def caller_of|def who_is_here in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep here|LastReply|def _send|def record_said_command|def _caller|here_for|HereCaller in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/record_said_command.py"
  - "grep stand.in|stand_in|LOG_DIR|DOOR_VERSION|STEP_CALLS|STEP_MODELS|STEP_FUNCTIONS|EXPECTED_SCHEMA_VERSION|== 26|== 10\\b|door_version.*== 10|\\b26\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^## Unreleased|^## \\[?Unreleased|^## Update|^### Update|^## Update|def contained_popen|hide_input_in_errors|half|expected number in /Users/manta/source/repos/manta/amoeba"
  - "grep def steps_for|def _load|def hub_empty|add_missing|missing_keys|starter_config|def init in /Users/manta/source/repos/manta/amoeba"
  - "grep hide_input_in_errors|half the|at least half|expected_calls|expected number in /Users/manta/source/repos/manta/amoeba"
  - "grep hub.init|hub_init|HUB_INIT|def hub_init|fill_missing|starter in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep fill_missing|starter|write_starter|config in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init.py"
  - "grep 0\\.5|/ 2\\b|// 2\\b|\\* 0\\.5|minimum|at least|expected|half in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep def stand_in_feedback|REASON_PREFIX|REASON_SUFFIX|prun in /Users/manta/source/repos/manta/amoeba"
  - "grep cf_run|CfRun|run_cf|def _cf in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def test_|cli-contract|mcp-server|store-contract|config-contract|hub-setup|DOOR|door|for .* in|assert in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep normalized_citations|is_standing_source|STANDING_SOURCE_PREFIX|validate_repo_relative_path|GLOB_WILDCARD|PassageKind|ModelAlias|RulesPath\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep unread|unreadable|could not be read|decided nothing|def test_ in /Users/manta/source/repos/manta/amoeba/tests/cli/test_stand_in_said.py"
  - "list_files src/amoeba/answering/*.py in ."
  - "list_files src/amoeba/store/schema/* in ."
  - "grep from amoeba\\.answering|import amoeba\\.answering|from \\.\\.answering|from \\.answering in src/amoeba"
  - "list_files tests/committed_files/** in ."
  - "list_files tests/store/schema_*.py in ."
  - "grep ^(def |class |[A-Z_][A-Za-z_0-9]* = |[A-Z_][A-Za-z_0-9]*: |from |import ) in src/amoeba/answering"
  - "grep amoeba\\.(store|config|upstream|operations|cli) in src/amoeba/answering"
  - "grep ^from amoeba|^import amoeba|^    from amoeba in src/amoeba/config"
  - "grep from amoeba\\.answering\\.passages import|from amoeba\\.answering import in src/amoeba/operations/program_sources.py"
  - "grep STAND_IN_TIMEOUT|JUDGE_MODEL|JUDGE_TIMEOUT_SECONDS|LOG_DIR_NAME|^def (judge|ask_model|gather_standing|_reaching|_place|_session_records|run_stand_in|report_turn_end|may_decide|hands_off|reason_for|amoeba_command|record_text|turn_decisions|fresh_user_entries|find_caller|standing_reaching|said_of_sess\u2026 in src/amoeba"
  - "grep DOOR_VERSION|EXPECTED_SCHEMA_VERSION|STORE_TABLES|pins? (25|26)|len\\(STEP_CALLS\\)|25 in tests/wire/test_times.py"
  - "list_files tests/cli/*stand_in* in ."
  - "list_files tests/**/test_*{decisions,mark_read,activity_unread,activity_filters,said_not_precedent,activity_plans,page_vocabulary,page_fixtures,json_unchanged}*.py in ."
  - "grep OPERATIONAL_ERRORS|StepDocumentError in src/amoeba"
  - "grep STEP_CALLS|len\\(|== 2[5-9]|WRITING_STEPS in tests/wire/test_protocol.py"
  - "grep . in src/amoeba"
  - "grep json_unchanged|269 in tests/test_json_unchanged_269.py"
  - "list_files .github/workflows/* in ."
  - "grep tests/load|load in .github"
  - "grep _removable_log|CALLS_LOG_DIR_NAME|prune_after_days|def prune|stand in src/amoeba/operations/prune.py"
  - "list_files tests/{store/seed_all.py,store/table_dump.py,store/test_store_tables.py,store/test_schema_holds_no_mirrored_state.py,store/test_vocabulary_pinning.py,store/activity_random.py,store/test_adoption*.py,hub/test_schema_24_start.py,hub/test_adoption_load.py,user_configs.py,process_containment.py,transcri\u2026 in ."
  - "list_files {docs/store-contract.md,docs/config-contract.md,docs/cli-contract.md,docs/mcp-server.md,docs/hub-setup.md,CHANGELOG.md,scripts/update_live.py,scripts/run_tests.py,starter_config.yaml,src/amoeba/config/starter_config.yaml,src/amoeba/mcp/instructions.py,src/amoeba/mcp/tools.py,src/amoeba/cli/render/*.\u2026 in ."
  - "list_files page/{src/activity/**,src/data/**,fixtures/*,dev/*,package.json} in ."
  - "list_files tests/{browser/**,live/**,load/**,operations/test_said_not_precedent.py,operations/test_rules_gather.py,operations/test_list_rules.py,test_wheel_contents.py,committed_files,operations/test_every_case_exits.py,operations/test_case_steps*.py,cli/test_stand_in_case.py,hub/test_cases_across_machines.py} in ."
  - "grep markRead|mark_read|cases_previous|read_through|sendMarkRead in page"
  - "grep ACTIVITY_READS_PER_CYCLE|MAX_CALL_SECONDS|MAX_TICK_SECONDS|half|// 2|/ 2|TICKING|REPORTING in tests/load"
  - "grep def machine_is_known|class CaseFacts|class .*Facts|def event_text|def unread_count|def unread\\b in src/amoeba"
  - "grep load|Unreleased|pre-migration in scripts/run_tests.py"
  - "list_files src/amoeba/cli/{registration_arguments.py,parser.py,commands.py,activity.py} in ."
  - "grep outcome in src/amoeba/store/schema/026_answers_without_outcome.sql"
  - "grep INSERT INTO answers|INSERT INTO questions|outcome in tests/store"
  - "grep pre-migration|schema_24|SCHEMA|assert|def test in tests/hub/test_schema_24_start.py"
  - "grep def |TABLES|DROP|DELETE|ALTER|cases|pm_marker|last_seen in tests/store/table_dump.py"
  - "grep 4_?000|12_?000|\\b200\\b|MAX_.*CHARS|_CUT|BOUND in src/amoeba/operations"
  - "grep def sweep_due|def sweep\\b|def said_record|def contained_popen|Unreleased in src"
  - "grep Unreleased in CHANGELOG.md"
  - "grep missing|add_missing|setdefault|starter in scripts/update_live.py"
  - "grep \\b(12_000|12000|200|4_000|4000)\\b in src/amoeba"
  - "grep class (ActivityKind|ActivityEvent)|CASE|QUESTION|ANSWER\\b|= \\\"activity\\\"|StrEnum in src/amoeba/store/vocabulary.py"
  - "grep \\bCHECK\\b.*\\(|def test_|VOCAB|read|CHECK in tests/store/test_vocabulary_pinning.py"
  - "grep record|marker|questions|pm_marker|def test in tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep def rules_choice|rules_choice in src"
  - "grep amoeba\\.answering|answering/|packages|committed|\"amoeba\"|src/amoeba in tests/test_wheel_contents.py"
  - "grep def acting_machine_name|def owner_for|RENAME_SAID_MACHINE|def add_missing|def fill_missing_keys in src"
  - "list_files tests/**/{test_passages*,test_source_reads*,test_import_follow*,test_rule_*,rules_reads_support*,test_rules_choice*,test_member_answering*}.py in ."
  - "list_files tests/**/*{rule_entries,import_follow}*.py in ."
  - "grep ^def test_|^from amoeba|^import |JUDGE_|LOG_DIR|gather_standing|_reaching|_place|_session_records|ask_model|monkeypatch|patch\\( in tests/cli/test_stand_in_standing.py"
  - "grep JUDGE_|LOG_DIR|STAND_IN|ask_model|stand_in_command|stand_in_said|gather_|from amoeba\\.cli\\.stand_in|def test_ in tests/live/stand_in"
  - "grep JUDGE_MODEL|JUDGE_TIMEOUT|LOG_DIR_NAME|STAND_IN_TIMEOUT|gather_standing|_session_records|ask_model in tests"
  - "grep EXPECTED_SCHEMA_VERSION|== 26\\b|== 10\\b|== 25\\b|len\\(ActivityKind|len\\(ActivityEvent|len\\(SOURCES|len\\(STORE_TABLES|RECORD_TABLES\\)|len\\(RECORD|DOOR_VERSION in tests"
  - "grep quoted in full|rests on the user's standing|standing_quote|\\bquote\\b in tests/cli/test_stand_in_standing.py"
  - "grep \\bcases?\\b|case_|pm_marker|last_seen in docs/store-contract.md"
  - "grep ^def (decisions|run_decisions|mark_read|fresh_user_entries|seed_every_event|render_decisions|mark_read_command|read_through|unread)\\b|class UnreadAnswers|earliest|clock in src"
  - "grep def seed_every_event|def seed_|^def |activity_random in tests/store"
  - "list_files src/amoeba/store/{sql_activity*.py,activity*.py,decisions.py,mark*.py} in ."
  - "grep def decisions\\(|def run_decisions|def mark_read\\(|class UnreadAnswers|def read_through|def unread_count|def activity_unread|def unread\\(|seed_every_event|def run_mark_read|mark_read\\( in src"
  - "grep seed_every_event in tests"
  - "grep \\\"(lint|typecheck|test|build)\\\"|pyright|ruff in page/package.json"
  - "grep pyright|ruff|pytest in pyproject.toml"
  - "grep decisions\\(|mark_read\\( in tests"
  - "grep stand|stand-in|STAND|log in tests/operations/test_prune.py"
  - "grep ^def test_|stand_in|decisions|one.switch|switch in tests/hub/test_one_switch.py"
  - "grep \\bPassage\\b|Passage\\(|format_utc|PassageSet|PmAnswer|StandingAnswer|add_request_passage|render_passages|ProgramSources|standing_chars|GLOB_WILDCARD|check_citations|CitationProblem|add_standing_passages|RulesChoice|AnswererSettings in src/amoeba/answering/passages.py"
  - "grep steps_for|def steps_for in src/amoeba"
  - "grep stand_in_command|STAND_IN in src/amoeba/cli/claude_hooks.py"
  - "grep mark_read|mark-read|through in src/amoeba/cli/registration_arguments.py"
  - "grep earliest in src/amoeba/store/decisions.py"
  - "grep 27|14|STORE_TABLES|RECORD in tests/store/test_store_tables.py"
  - "grep ^#+ |Update|what is stored|stored about you in docs/hub-setup.md"
  - "grep docType: tasks|tasks in project-documents/ai-project-guide"
  - "grep docType|tasks|lld|interfaces|dependencies|projectState|usageByModel|costUsd in project-documents/ai-project-guide/file-naming-conventions.md"
  - "grep prune|stand-in|logs in docs/store-contract.md"
  - "grep def stand_in_feedback|REASON_PREFIX|REASON_SUFFIX in tests/transcript_entries.py"
  - "grep ALTER TABLE messages|CREATE TABLE|NOT NULL|messages in src/amoeba/store/schema/025_user_messages.sql"
  - "grep source|said_records|DEFAULT in src/amoeba/store/schema/025_user_messages.sql"
  - "grep INSERT INTO said_records|INSERT INTO messages|INSERT INTO pm_marker|INSERT INTO machine_rules in tests/store"
  - "grep import|__all__ in src/amoeba/answering/__init__.py"
  - "grep def test_|^from|^import in tests/committed_files"
  - "grep class (DecisionsResult|MarkReadResult|DecidedRecord|DecisionRecord)\\b in src/amoeba"
turns: 215
promptTokens: 16997379
cachedTokens: 16316753
cacheWriteTokens: 680470
completionTokens: 409072
durationSeconds: 1609.0
costUsd: 2.206434
runId: run-20261228-p456-00571084
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: concern
    category: coverage
    summary: "The MCP success criterion has no test task"
    location: "tests/mcp_server/test_call_tool.py:117"
  - id: F002
    severity: concern
    category: clarity
    summary: "Task 4.4's second bullet is a fragment with no verb"
    location: "project-documents/user/tasks/320-tasks.cases.md:151"
  - id: F003
    severity: concern
    category: completeness
    summary: "Task 9.1 never registers the two new activity sources in `SOURCES`"
    location: "src/amoeba/store/sql_activity_sources.py:74"
  - id: F004
    severity: concern
    category: coverage
    summary: "Task 7.7 omits the hook test files the design names, and one reversed assertion is unnoted"
    location: "tests/cli/test_stand_in_command.py:157"
  - id: F005
    severity: concern
    category: sequencing
    summary: "The hook's `here` lookup is never named once `_place` is removed"
    location: "src/amoeba/cli/stand_in_command.py:106"
  - id: F006
    severity: concern
    category: coverage
    summary: "Design Test Case \"a number the judge names that it was not shown\" has no named test"
    location: "tests/cli/test_stand_in_said.py:203"
  - id: F007
    severity: concern
    category: correctness
    summary: "Task 3.1's schema-26 fixture fails on the `said_records.source` column"
    location: "tests/store/schema_24.py:80"
  - id: F008
    severity: concern
    category: contract
    summary: "Task 8.7 changes mark_read's result without its Zod schema"
    location: "page/src/data/write-schemas.ts:42"
  - id: F009
    severity: concern
    category: contract
    summary: "Contract documents are separated from the results they document"
    location: "project-documents/user/tasks/320-tasks.cases.md:293"
  - id: F010
    severity: concern
    category: test-coverage
    summary: "Task 7.7 drops the standing-quote tests"
    location: "tests/cli/test_stand_in_standing.py:196"
  - id: F011
    severity: concern
    category: correctness
    summary: "The unshown-number rule cannot be met as planned"
    location: "project-documents/user/tasks/320-tasks.cases.md:185"
  - id: F012
    severity: concern
    category: test-coverage
    summary: "The browser tests in 11.2 have no run criterion"
    location: "project-documents/user/tasks/320-tasks.cases.md:307"
  - id: F013
    severity: concern
    category: cli
    summary: "Task 8.6 misattributes the \"which marker moved\" text"
    location: "src/amoeba/cli/render/simple.py:90"
  - id: F014
    severity: concern
    category: boundaries
    summary: "The precedent list would reject decisions.py's new import"
    location: "tests/test_import_boundaries.py:378"
  - id: F015
    severity: concern
    category: requirement-gap
    summary: "The load requirement omits the unread-activity reads"
    location: "project-documents/user/tasks/320-tasks.cases.md:310"
  - id: F016
    severity: concern
    category: commit-cadence
    summary: "Task 12.1's code is committed under a docs message"
    location: "project-documents/user/tasks/320-tasks.cases.md:333"
  - id: F017
    severity: concern
    category: proportionality
    summary: "Section 7 is too large for one commit"
    location: "project-documents/user/tasks/320-tasks.cases.md:202"
  - id: F018
    severity: concern
    category: scope
    summary: "Task 7.9 defers removal of the old day logs to slice 321"
    location: "project-documents/user/tasks/320-tasks.cases.md:233"
  - id: F019
    severity: note
    category: outward-action
    summary: "Task 1.1 publishes text naming the project to a public repository"
    location: "project-documents/user/tasks/320-tasks.cases.md:76"
  - id: F020
    severity: note
    category: completeness
    summary: "Task 2.1 leaves out the private regex that `is_standing_source` uses"
    location: "src/amoeba/answering/standing_passages.py:24"
  - id: F021
    severity: note
    category: clarity
    summary: "Task 2.5 says no test's assertions changed, but 2.4 rewrites the boundary rules"
    location: "project-documents/user/tasks/320-tasks.cases.md:91"
  - id: F022
    severity: note
    category: completeness
    summary: "Task 2.9 does not say where the tests of the store- and config-bound names go"
    location: "tests/answering/test_standing_passages.py"
  - id: F023
    severity: note
    category: clarity
    summary: "Task 2.10's \"`upstream` and `store` may not\" is ambiguous"
    location: "project-documents/user/tasks/320-tasks.cases.md:100"
  - id: F024
    severity: note
    category: completeness
    summary: "Task 3.1 says to migrate \"with the same helper\", but the helper is fixed at 24"
    location: "tests/store/schema_24.py:44"
  - id: F025
    severity: note
    category: coverage
    summary: "Task 3.6 defers the joined-laptop \"no_reply\" case to 4.2, which has no such case"
    location: "project-documents/user/tasks/320-tasks.cases.md:131"
  - id: F026
    severity: note
    category: clarity
    summary: "Task 4.3's decline bullet does not say the state becomes `for_pm`"
    location: "project-documents/user/tasks/320-tasks.cases.md:147"
  - id: F027
    severity: note
    category: clarity
    summary: "Task 6.2 cites State Management for `expires_at`, which is not there"
    location: "project-documents/user/tasks/320-tasks.cases.md:182"
  - id: F028
    severity: note
    category: coverage
    summary: "Task 7.4's \"no cost (Test Case)\" is not one of the design's Test Cases"
    location: "project-documents/user/tasks/320-tasks.cases.md:211"
  - id: F029
    severity: note
    category: accuracy
    summary: "Task 7.6 misplaces where several names live"
    location: "src/amoeba/cli/stand_in_command.py:85"
  - id: F030
    severity: note
    category: proportionality
    summary: "Task 7.6 bundles six changes, and the file repeats design formulas"
    location: "project-documents/user/tasks/320-tasks.cases.md:215"
  - id: F031
    severity: note
    category: coverage
    summary: "Test `test_json_unchanged_269.py` is named by the design and missing from the task file"
    location: "tests/test_json_unchanged_269.py:35"
  - id: F032
    severity: note
    category: code-structure
    summary: "Two near-limit files take the new code without a placement"
    location: "src/amoeba/cli/parser.py:125"
  - id: F033
    severity: note
    category: completeness
    summary: "Task 8.7 and 10.5 leave out the page's `sendMarkRead` and its schema"
    location: "page/src/data/writes.ts:109"
  - id: F034
    severity: note
    category: clarity
    summary: "Task 10.3 names `test_activity_unread.py` without saying it already exists"
    location: "tests/operations/test_activity_unread.py"
  - id: F035
    severity: note
    category: clarity
    summary: "Task 10.6 says only \"The contracts follow\""
    location: "project-documents/user/tasks/320-tasks.cases.md:293"
  - id: F036
    severity: note
    category: coverage
    summary: "Task 11.3 omits the unread-activity read the design names"
    location: "tests/load/page_readers.py:215"
  - id: F037
    severity: note
    category: scope
    summary: "Task 11.2 adds a phone-width check the design does not ask for"
    location: "project-documents/user/tasks/320-tasks.cases.md:307"
  - id: F038
    severity: note
    category: commit
    summary: "Task 12.3's commit bundles the test harness under a `docs:` message"
    location: "project-documents/user/tasks/320-tasks.cases.md:333"
  - id: F039
    severity: note
    category: coverage
    summary: "Existing contract-doc and pinned tests are not named, though the mechanical rule covers them"
    location: "tests/test_contract_docs.py:185"
  - id: F040
    severity: pass
    category: verified
    summary: "The D1 move matches the code"
    location: "src/amoeba/answering/values.py:14"
  - id: F041
    severity: pass
    category: verified
    summary: "The counts and constants the tasks rely on are right"
    location: "src/amoeba/store/adoption.py:40"
  - id: F042
    severity: pass
    category: verified
    summary: "Load tests are already gated by CI, so 11.3 needs no CI task"
    location: "scripts/run_tests.py:37"
  - id: F043
    severity: pass
    category: verified
    summary: "The config and hub setup paths the tasks cite exist"
    location: "src/amoeba/hub/init.py:186"
  - id: F044
    severity: note
    category: privacy
    summary: "Task 1.1 publishes project text to a public repository"
    location: "project-documents/user/tasks/320-tasks.cases.md:76"
  - id: F045
    severity: note
    category: clarity
    summary: "test_said_not_precedent.py already exists"
    location: "tests/operations/test_said_not_precedent.py:1"
  - id: F046
    severity: note
    category: completeness
    summary: "decisions_models.py is not named"
    location: "src/amoeba/operations/decisions_models.py:101"
  - id: F047
    severity: note
    category: test-mechanics
    summary: "The answering boundary needs an allow list"
    location: "tests/test_import_boundaries.py:31"
  - id: F048
    severity: note
    category: completeness
    summary: "Judgement has no cost or seconds fields"
    location: "src/amoeba/operations/stand_in.py:120"
  - id: F049
    severity: note
    category: clarity
    summary: "Task 6.2 has a garbled phrase"
    location: "project-documents/user/tasks/320-tasks.cases.md:183"
  - id: F050
    severity: note
    category: clarity
    summary: "The CaseFacts location is ambiguous"
    location: "src/amoeba/store/activity_lines.py:39"
  - id: F051
    severity: note
    category: test-coverage
    summary: "Several hook test files are not named in 7.7"
    location: "tests/cli/test_stand_in_said.py:1"
  - id: F052
    severity: note
    category: clarity
    summary: "7.6 places constants under the wrong file"
    location: "src/amoeba/cli/stand_in_command.py:85"
  - id: F053
    severity: note
    category: operations
    summary: "The walkthrough cleanup must run after a failed step"
    location: "project-documents/user/tasks/320-tasks.cases.md:338"
  - id: F054
    severity: note
    category: proportionality
    summary: "The sweep, closing and prune query-plan test is beyond the criteria"
    location: "project-documents/user/tasks/320-tasks.cases.md:160"
  - id: F055
    severity: note
    category: clarity
    summary: "The code-facts line on steps_for omits a keyword"
    location: "src/amoeba/cli/record_said_command.py:240"
  - id: F056
    severity: pass
    category: verified
    summary: "The D1 move closes cleanly"
    location: "src/amoeba/answering/passages.py:387"
  - id: F057
    severity: pass
    category: verified
    summary: "Load tests are already gated in CI"
    location: "scripts/run_tests.py:37"
  - id: F058
    severity: pass
    category: verified
    summary: "The pinned counts and versions match the plan"
    location: "tests/wire/test_protocol.py:143"
---

# Review: tasks — slice 320

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 31 findings | $1.1375 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $1.0674 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 21 → 18 findings | $0.0015 |

## Findings

### [CONCERN] The MCP success criterion has no test task

Design line 436 requires that `decisions`, `activity`, "the two MCP tools" and the page list the same cases, and that marking read clears them. Task 8.7 changes only the descriptions and the instructions sentence. Nothing adds a case assertion to the MCP tests, though `test_call_tool.py`, `test_presence_serving.py` and `test_stdio_smoke.py` already call `decisions` and `mark_read`. Name one of those files under 8.5 or 10.3.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The MCP listing criterion has no test" (project-documents/user/tasks/320-tasks.cases.md:257)

Design success criterion (line 436) says the two MCP tools list the same cases as the CLI and page. 8.7 changes only the tool descriptions and docs. Walkthrough step 8 covers the CLI and page, so no task or step checks that the MCP `decisions`, `mark_read` or `activity` return cases. Add a test in 8.5 and 9.5 that the MCP operations list and clear them.

### [CONCERN] Task 4.4's second bullet is a fragment with no verb

"The first record of the conversation written since a moment whose entry is not on a list, read in `store/said.py`." "A moment" is undefined. D5 gives the moment (the case's opening) and the list (`seen_entries`). A junior AI cannot implement the close-on-his-writing rule from this text. Rewrite it with a verb, the opening time, and `seen_entries`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The closing read in 4.4 is unclear" (project-documents/user/tasks/320-tasks.cases.md:151)

"The first record of the conversation written since a moment whose entry is not on a list, read in `store/said.py`" has no verb and names no function. It is the D5 rule for a message written while the judge works. Rewrite it as: add a read in `store/said.py` that returns the first record of this conversation written after the opening whose entry is not in `seen_entries`, or none.

### [CONCERN] Task 9.1 never registers the two new activity sources in `SOURCES`

Task 9.1 creates `store/sql_activity_cases.py` with two sources. `SOURCES` at :74 holds one source per `ActivityEvent`, in order, and a test pins it. Task 9.1 says nothing about joining that tuple. The file is 274 lines, and the rules name it as near the limit, so the wiring should be stated explicitly.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 9.1 does not register the two sources in SOURCES" (src/amoeba/store/sql_activity_sources.py:74)

9.1 creates `store/sql_activity_cases.py` with "two sources" but never says to add them to `SOURCES`. `tests/store/test_activity_plans.py:130` requires one source per event, in order, so the suite fails until both are listed. The file is at 266 non-empty lines, so the entries are all it should take.

### [CONCERN] Task 7.7 omits the hook test files the design names, and one reversed assertion is unnoted

Task 7.7 says "the hook's tests, as the design's Technical Requirements list them, file by file", then names only `stand_in_support.py`, the deletion of `test_stand_in_standing.py`, the new `test_stand_in_case.py`, the times, and the live test (320-tasks.cases.md:222–227). The design's Technical Requirements (320-slice.cases.md:449–454) also name `test_stand_in_command.py`, `test_stand_in_report.py` and `test_stand_in_report_door.py`, which patch `ask_model` and `gather_standing` (test_stand_in_command.py:157–158, test_stand_in_report.py:63–64, test_stand_in_report_door.py:87, 93). They also name `test_stand_in_said.py`, which patches `ask_model`, `LOG_DIR_NAME` and `JUDGE_TIMEOUT_SECONDS` (:92, :109, :265). Its test at :244, `test_records_that_cannot_be_read_are_a_line_and_the_judgement_is_made`, pins the behaviour D2 reverses. The file's rule requires each such test to be noted under its task, and nothing is noted.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The hook's `here` lookup is never named once `_place` is removed

Data Flow step 4 has the hook ask `cf` for the directory's project and send `here` to `case_open`. Task 7.6 removes `_place` (320-tasks.cases.md:221), and no task names what replaces it. The codebase already has the call: `gather_caller(Path(cwd), cf_run)` in `operations/here.py:84`, with `cf_run` defaulting to `subprocess.run`, as `report_turn_command.py:280` and `record_said_command.py:175` do. It raises `ContextForgeError` on a `cf` failure, which must become `unjudged: member_unknown` with `here: null`. Task 7.5 or 7.6 should name the call, its default and that mapping.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Design Test Case "a number the judge names that it was not shown" has no named test

The design's Test Cases (320-slice.cases.md:574) require no basis stored for an unshown number and the decision standing. Task 6.6 tests only the hub's "a number not held" case, which is a different case. The hook side, where 7.6 sends a number only when it was shown, has no test in 7.7. The existing test that covers this behaviour, `test_a_number_that_was_not_shown_leaves_the_verdict_standing` at :203, is not named for adaptation.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 3.1's schema-26 fixture fails on the `said_records.source` column

3.1 says to insert "what schema_24.py inserts" by plain SQL. Migration 025 rebuilt `said_records` with `source TEXT NOT NULL CHECK (source IN ('session','page'))` and no default, plus a CHECK that a session row has `session_id`, `machine` and `directory` (`src/amoeba/store/schema/025_user_messages.sql:138-148`). The said-record insert in `schema_24.py` (lines 80-85) omits `source`, so at schema 26 it fails with a NOT NULL error. 3.1 should say the said rows get `source = 'session'`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 8.7 changes mark_read's result without its Zod schema

The rule at line 62 requires the Zod schema in the same task as a result that gains a key. 8.4 adds `cases_previous` and `cases_current` to mark_read's result, but 8.7 names only the page fixtures' `markRead` body. The schema is `markReadResultSchema` (`write-schemas.ts:42-43`), and `page/fixtures/fixtures.test.ts:75` validates the fixtures against it. `page/src/testing/page-hub.ts:62` also hand-builds a mark_read body. 8.7 should name these files.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Contract documents are separated from the results they document

Line 62 puts the contract document in the same task as the result key. 8.3–8.4 change the decisions and mark_read results and document them in 8.7. 9.1–9.2 change activity and document it in 9.6. 10.2 adds unread keys, and 10.6 says only "The contracts follow", naming no file. Each doc belongs in the task that changes its result, and 10.6 should name `docs/cli-contract.md` and `docs/mcp-server.md`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 7.7 drops the standing-quote tests

Lines 196–232 pin two behaviors. A decision that rests on a standing answer carries that answer quoted in full, with the `amoeba list standing` pointer. A number that matches no answer adds no quote. D10 (design line 276) keeps "the text it adds today", so the behavior stays. 7.7 deletes the file and says only its reach cases move to 6.6. Nothing moves these two tests, and 7.6 never says how the agent-facing quote is built from `based_on` in the new flow.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The unshown-number rule cannot be met as planned

Design line 574 requires that a number the judge names but was not shown adds no basis. The API (line 315) says the hook sends numbers it "was shown", and the hub checks only that it "holds nothing for" the number (line 318). The case row stores no shown set, so the hub would store a basis for a number it holds but never showed. 6.3 repeats only the hub's "not there" check, and no 7.7 test covers the hook sending only shown numbers. The shown numbers need storing at the opening and checking at settling, with a test on each side.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The browser tests in 11.2 have no run criterion

11.2 lists browser tests with no `Success:` line. The commit marker at line 315 checks "the whole uv run pytest suite", but `pyproject.toml:92` sets `--ignore=tests/browser`, so the bare run never executes them. Only 12.5 runs them. 11.2 needs "Success: `uv run pytest tests/browser -k case` passes".

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 8.6 misattributes the "which marker moved" text

8.6 says `mark_read_command` text "says which marker moved". That function (`src/amoeba/cli/render/commands.py:54`) only builds the command string. The "moved: marker X -> Y" line comes from `render_mark_read` (`simple.py:95`), which the task never names, and it has no line for the cases marker. The task should name `render_mark_read` and say how the cases marker prints.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The precedent list would reject decisions.py's new import

`PRECEDENT_MODULES` includes `decisions.py`, and `SAID_READERS` (lines 371–375) applies to every module in that list. 8.3 requires `operations/decisions.py` to import `store.cases`. Adding `store.cases` to `SAID_READERS`, as the said rule would suggest, fails that test. 8.5 should give the cases rule its own tuple and apply it to `pause_context.py` and `standing*.py` only.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The load requirement omits the unread-activity reads

The design's Load requirement (line 445) says the page readers also read unread activity and the kind `case`. 11.3 names only the kind case. `tests/load/page_readers.py:68` defines `ACTIVITY_READS_PER_CYCLE`, and the unread read should be added there.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 12.1's code is committed under a docs message

12.1 adds `tests/stand_in_turn.py` and its test, but the commit at line 333 is labeled `docs: describe cases for the hub's operator`. Code under test shares a docs commit. 12.1 should be committed on its own with a test label, or moved into the section 7 commit.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Section 7 is too large for one commit

Section 7 holds about 30 checkboxes across nine tasks and roughly ten files, covering the model call and its fixture, the turn order, the old test deletion, the docs and the prune change. Split 7.1–7.4 (turn_decisions, reason_for, ask_model with its envelope fixture) into a commit of their own, before 7.5–7.8.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 7.9 defers removal of the old day logs to slice 321

7.9 keeps the old `stand-in` day logs. Without that carve-out, `_removable_log` (`src/amoeba/operations/prune.py:93-112`) would delete them once they pass `prune_after_days`, since its default answers `_older`. The removal is left to 321. The design gives the reason (321 reads them, design line 414), and the exit rule accepts a named cleanup. The Amoeba "No deferral" rule still says a review that finds a deferral rejects it. The PM should decide whether this is a dependency or a deferral. This review treats it as a concern, not a rejection.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 1.1 publishes text naming the project to a public repository

`gh issue create` on another organisation's public repository is irreversible, and the text names the project "Amoeba". The design's Development Approach authorises the filing, and the two Squadron requests were filed the same way. Confirm the text holds nothing private before the step runs.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2.1 leaves out the private regex that `is_standing_source` uses

`is_standing_source` calls `_STANDING_SOURCE`, a private regex built from `STANDING_SOURCE_PREFIX`. Task 2.1 moves the two public names "with their definitions" but does not name the regex. Task 2.2 does list private helpers for its own moves.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2.5 says no test's assertions changed, but 2.4 rewrites the boundary rules

`tests/test_import_boundaries.py` changes its rules in 2.4 (the `answering`, `config` and `committed_files` entries). That is a design change, not a moved-test assertion. The 2.5 check should say which assertions are expected to change.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2.9 does not say where the tests of the store- and config-bound names go

Task 2.9 sends the tests of the five `committed_files` modules and the moved `passages` functions to `tests/committed_files/`. Tests of names moving to `store/answer_values.py` and `config/setting_types.py` have no stated destination. Examples are `is_standing_source` in `test_standing_passages.py` and `normalized_citations` in `test_passages.py`. They stay with imports changed unless the task says otherwise.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2.10's "`upstream` and `store` may not" is ambiguous

It is unclear whether this means they may not import `answering` or may not import `committed_files`. The design means the first, but the phrasing reads either way.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 3.1 says to migrate "with the same helper", but the helper is fixed at 24

`migrate_to_twenty_four` hard-codes `SCHEMA_TWENTY_FOUR`. The task needs a helper that takes a version, or a copy for 26.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 3.6 defers the joined-laptop "no_reply" case to 4.2, which has no such case

Design Test Case 580 says a judgement under way on a laptop that joins a hub reads as `no_reply`. Task 3.6 asserts only the stored state, and says the reading is "in 4.2". Task 4.2 tests the generic past-`judge_by` read but not the joined-laptop case. Name it in 4.2 or 3.6.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 4.3's decline bullet does not say the state becomes `for_pm`

The design's State Management table says a declined `settled` becomes `for_pm`, and its time of change moves. The bullet gives only the reason and the new `closes_at`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 6.2 cites State Management for `expires_at`, which is not there

"The other two times as State Management says": State Management gives `closes_at` but not `expires_at`. The `expires_at` rule (opening plus `case_keep_days`) is in D8.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 7.4's "no cost (Test Case)" is not one of the design's Test Cases

The design says a reply without a cost gives a null cost (`case_settle`). It does not say the judgement fails. The task's label is wrong, and the expected outcome is not stated.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 7.6 misplaces where several names live

Task 7.6 lists `gather_standing`, `_reaching`, `_place`, `JUDGE_MODEL`, `JUDGE_TIMEOUT_SECONDS` and `LOG_DIR_NAME` under `cli/stand_in_said.py`. They are in `stand_in_command.py` (lines 85–89, 106, 128, 154). Only `_session_records` is in `stand_in_said.py` (:82). The numbers and the dialog list live in `operations/stand_in_said.py`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 7.6 bundles six changes, and the file repeats design formulas

7.6 covers the flow, the print rule, the report gating, the failure line, the `stand_in_said` cleanup and the removal of old functions. Split the removal into its own item with its tests named. The file also restates D3's formulas in 6.2, 7.5 and 7.7 (`judge_by`, the model's time, `90 + 2 × TICK_BOUND_SECONDS + 2`), though its Context says tasks do not repeat the design. Point to D3 and D8 instead.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test `test_json_unchanged_269.py` is named by the design and missing from the task file

Design line 447 names this test as one that is updated. It already substitutes `DOOR_VERSION` by field path, so it may need no change. The task should say so, or name the change.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two near-limit files take the new code without a placement

`cli/parser.py` is 294 lines. Task 8.6 adds `--cases-through` there, and the design puts the mark-read arguments in `cli/registration_arguments.py`. Task 5.1 adds five keys and their bounds to `config/user_config.py`, which is 276 lines. Neither task says where the code goes.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 8.7 and 10.5 leave out the page's `sendMarkRead` and its schema

`sendMarkRead(through: number)` changes to take both numbers. Its caller is `page/src/activity/UnreadPart.tsx:38`. The result schema `markReadResultSchema` (`page/src/data/write-schemas.ts:43`) must gain the new keys under the general result-key rule. Task 10.5 names none of these.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10.3 names `test_activity_unread.py` without saying it already exists

The file exists under `tests/operations/`. The task should say to extend it, so the implementer does not create a duplicate.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10.6 says only "The contracts follow"

It does not name the files or the changes. Name `docs/cli-contract.md` and `docs/mcp-server.md` and the unread fields.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 11.3 omits the unread-activity read the design names

Design line 445 says the page readers also read unread activity and the kind `case`. The task names only the kind. The reader already reads unread answers (`read_activity`, lines 215–221), so the case count must join that read.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 11.2 adds a phone-width check the design does not ask for

"Nothing scrolls sideways at a phone's width" appears in neither the design's UI Specifications nor its Test Cases. Confirm it is wanted, or drop it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 12.3's commit bundles the test harness under a `docs:` message

The marker after 12.3 covers `tests/stand_in_turn.py` and its test from 12.1, plus the docs. The message is `docs: describe cases for the hub's operator`. Give the harness its own marker and a `test:` message.

Reviewer: haiku-xhigh, run 1

### [NOTE] Existing contract-doc and pinned tests are not named, though the mechanical rule covers them

`test_contract_docs.py` pins `len(schema) == 27` and requires every user-config field to be named in `config-contract.md`. `test_instructions.py:66` pins the instructions sentence that 8.7 changes. `test_activity_events.py:266` pins `set(ActivityEvent)`. The mechanical rule covers each of these, but naming them would make the checks visible.

Reviewer: haiku-xhigh, run 1

### [PASS] The D1 move matches the code

`values.py` holds only the moving names, and `GLOB_WILDCARD` is its only non-type name. `passages.py` holds what stays. The 43 importers and the 11-module pause path check out. Task 2.2 keeps `AnswererSettings` in `settings.py` correctly. The reader modules import nothing beyond `upstream`, `answering.settings` and the moved names, so no cycle is created.

Reviewer: haiku-xhigh, run 1

### [PASS] The counts and constants the tasks rely on are right

`STORE_TABLES` has 27 entries, 14 of them records. `EXPECTED_SCHEMA_VERSION` is 26 (`store/migrations.py:25`). `DOOR_VERSION` is 10 (`wire/times.py:13`). `test_protocol.py:143` pins 25 steps. `OPERATIONAL_ERRORS` excludes `StepDocumentError`. The owner-trigger pattern and `pm_marker` exist where 3.3 says.

Reviewer: haiku-xhigh, run 1

### [PASS] Load tests are already gated by CI, so 11.3 needs no CI task

The `load` group runs `tests/load/*.py`, and `.github/workflows/ci.yml` runs it. The "at least half the expected number" check the task cites exists at `tests/load/session_load.py:251`.

Reviewer: haiku-xhigh, run 1

### [PASS] The config and hub setup paths the tasks cite exist

`hub init` adds missing keys to an existing config (`_plan_config_yaml`), and `scripts/update_live.py:223` does too. `CHANGELOG.md` has `## [Unreleased]` and `docs/hub-setup.md` has `## Update`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1.1 publishes project text to a public repository

The issue text names the project and a future slice. The design says it "holds nothing private", which is the design's assertion, and the Squadron precedent covers this kind of filing. The agent should check the body against the privacy rule before running `gh issue create`.

Reviewer: haiku-xhigh, run 2

### [NOTE] test_said_not_precedent.py already exists

8.5 lists `test_said_not_precedent.py` among the new tests. It exists and needs extending, so the task should say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] decisions_models.py is not named

`DecisionsResult`, which gains `cases`, `cases_read_through` and `cases_marker`, lives here. 8.1 and 8.3 do not name the file.

Reviewer: haiku-xhigh, run 2

### [NOTE] The answering boundary needs an allow list

`FORBIDDEN["answering"]` forbids `amoeba.store` and `amoeba.config` by prefix, so "answering may import `store.answer_values` and `config.setting_types` and nothing else" cannot be written into that table. The plan should say to move `answering` to an allow list. `FORBIDDEN["store"]` also lacks `amoeba.answering`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Judgement has no cost or seconds fields

7.4 says `ask_model` returns the judgement "with its cost and time", but `Judgement` has neither field, and the task does not say to add them.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 6.2 has a garbled phrase

"only the answers that reach everything for none" should read: for a directory that is in no member's checkout, only the answers that reach everything.

Reviewer: haiku-xhigh, run 2

### [NOTE] The CaseFacts location is ambiguous

9.1 says "`CaseFacts` in `activity_lines.py`". A file of that name exists in both `store/` and `operations/`, and the `*Facts` classes are in `store/`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Several hook test files are not named in 7.7

`test_stand_in_command.py`, `test_stand_in_report.py`, `test_stand_in_report_door.py` and `test_stand_in_said.py` change with the hook, as the design says. The mechanical rule and D2/D3 cover them, but 7.7 should name them.

Reviewer: haiku-xhigh, run 2

### [NOTE] 7.6 places constants under the wrong file

The sentence lists `JUDGE_MODEL`, `JUDGE_TIMEOUT_SECONDS` and `LOG_DIR_NAME` under `cli/stand_in_said.py`. They live in `stand_in_command.py` (lines 85–89).

Reviewer: haiku-xhigh, run 2

### [NOTE] The walkthrough cleanup must run after a failed step

12.4 says step 11 is done. The cleanup should still run if an earlier step fails.

Reviewer: haiku-xhigh, run 2

### [NOTE] The sweep, closing and prune query-plan test is beyond the criteria

The design requires only that the activity index test (384) covers the two new indexes. The extra query-plan checks in 4.5 are optional.

Reviewer: haiku-xhigh, run 2

### [NOTE] The code-facts line on steps_for omits a keyword

The plan says the client is `steps_for(state_layout(), LastReply(), load_config, TICK_TIMES)`, "as `record_said_command._send` has it". That call also passes `clock=waiting.clock`.

Reviewer: haiku-xhigh, run 2

### [PASS] The D1 move closes cleanly

I checked the 43 importers outside `answering`, and the 11 that remain match D1's pause-path list. The functions that move to `committed_files` use only names that move with them, and `normalized_citations` depends on nothing of ours.

Reviewer: haiku-xhigh, run 2

### [PASS] Load tests are already gated in CI

The `load` group runs `tests/load/*.py`, and `.github/workflows/ci.yml:49` runs that group, so no CI task is needed.

Reviewer: haiku-xhigh, run 2

### [PASS] The pinned counts and versions match the plan

The 25 steps, `DOOR_VERSION` 10 in `wire/times.py:13`, 27 tables with 14 records, schema 26, and `decisions(store, document)` with no clock are all as the plan describes.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 24097 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 215
- Tokens — prompt / cached / cache write / completion / reasoning: 16997379 / 16316753 / 680470 / 409072 / not computed
- Duration: 1609.0 s
- Cost: $2.21
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

The task file is `project-documents/user/tasks/320-tasks.cases.md`. The design did not change. Notes were acted on only where they showed a wrong fact or text to remove.

1. Fixed. 8.7 tests the MCP tools `decisions` and `mark_read` with a case, and 9.6 the tool `activity`, all in `test_call_tool.py` on a real store.
2. Fixed. The bullet in 4.4 now names the read, the time (the case's `opened_at`), the list (`seen_entries`) and its user (6.3).
3. Fixed. 9.1 puts both sources last in `SOURCES`.
4. Fixed. 7.7 names each hook test file, what changes in it, and the two behaviors reversed by D2 and D9.
5. Fixed. 7.6 names `gather_caller`, its `cf_run`, and that a `ContextForgeError` becomes `member_unknown` with `here` null.
6. Fixed. 7.7 has a test for a standing answer and a record that were not shown.
7. Fixed. Confirmed by running it: the rows fail at schema 26 on `said_records.source`. 3.1 now builds the schema-24 store and migrates it to 26, which was tried and keeps every row's foreign keys.
8. Fixed. 8.7 names `page-hub.ts` with the fixtures. `markReadResultSchema` stays as it is: it holds neither of today's marker numbers, since the page reads none. The rule now asks for a Zod change only when the page reads the key.
9. Fixed. The rule now says the same commit, which is what the sections do, and 10.6 names its files and fields.
10. Fixed. The two quote tests move to `test_stand_in_case.py`, and 7.6 says how the quotes are built from the terms.
11. Fixed by the test of finding 6. The hub keeps no list of what was shown: 7.6 already has the hook send only a number that was shown, and the hook is the only caller.
12. Fixed. 11.2 has a success line with its own command.
13. Fixed. 8.6 names `render_mark_read` and gives the form of the cases' line.
14. Fixed. 8.5 says that the rule for cases is one of its own and why it cannot join `SAID_READERS`.
15. Fixed. The unread read is already there; 11.3 now says that seeded cases are part of it and that the kind `case` is a third read.
16. Fixed. 12.1 has its own commit, `test:`.
17. Fixed. 7.1 to 7.4 have a commit of their own, and say what the command passes until 7.6.
18. Rejected. It is a dependency, not a deferral: the slice plan gives 321 the removal, because 321 builds its set from these logs. In this slice nothing writes there any more, so the directory cannot grow.
19. No change. The filing is in the design, whose text was checked for private matter there.
20. No change. A private pattern moves with the function that uses it.
21. Fixed. 2.5 excepts `test_import_boundaries.py`.
22. No change. 2.3 covers it: those tests stay, with their imports changed.
23. Fixed. 2.10 says what `upstream` and `store` may not import.
24. Fixed with finding 7: 3.1 asks for a helper that stops at 26.
25. No change. 4.2 tests the read of any judgement past `judge_by`, and the laptop's is one.
26. No change. The state follows from the design's table, and 3.3's check refuses a reason with any other.
27. Fixed. 6.2 points to D8 for `expires_at`.
28. Fixed. 7.4 no longer calls it a Test Case, and says the cost is null.
29. Fixed. 7.6 says which names go from which file.
30. No change. The removal is a bullet of its own, and the few formulas save a look-up.
31. No change. The rule on existing tests covers it.
32. No change. The rule on files near the limit covers it.
33. No change. 10.5 names `sendMarkRead`; for the schema see finding 8.
34. No change. The task does not call the file new.
35. Fixed with finding 9.
36. Fixed with finding 15.
37. Fixed. The phone-width check is removed; `test_activity_page.py` already has one.
38. Fixed with finding 16.
39. No change. The rule on existing tests covers them.
40. Pass; no change.
41. Pass; no change.
42. Pass; no change.
43. Pass; no change.
44. No change; see finding 19.
45. No change. The task does not call the file new.
46. No change. The design's component table names the file.
47. No change. 2.4 gives the rule, and the test file has a table of allowed imports to put it in.
48. No change. 7.4 says what is returned; how it is carried is the implementer's choice.
49. Fixed. The phrase in 6.2 is rewritten.
50. Fixed. 9.1 says `store/activity_lines.py`.
51. Fixed with finding 4.
52. Fixed with finding 29.
53. No change. 12.4 already runs every step that does not depend on a failed one, and the clean-up depends on none.
54. No change. It is one test, and the indexes were designed for these statements.
55. Fixed. The code fact now has the `clock` argument.
56. Pass; no change.
57. Pass; no change.
58. Pass; no change.
