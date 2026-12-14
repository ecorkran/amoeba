---
docType: review
layer: project
reviewType: tasks
slice: members-in-several-programs
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/267-tasks.members-in-several-programs.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 26920c0dad85e8d31b83cb1bd87015edbf2542d8
reviewedBlob: 580db9ca19616be157728d24f374c6bae6e8c34a
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/267-tasks.members-in-several-programs.md"
    chars: 35510
    sha256: b882b5c41ae12b7c0ed6ab2aac313876d871dfa5649cdd5a5f27452a359b6212
    whole: true
  - key: against
    path: "project-documents/user/slices/267-slice.members-in-several-programs.md"
    chars: 44125
    sha256: 6dddc132061af5180a387ac2b748d17bea5fe894beae0d7cf1648d1436c0eecc
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "src/amoeba/store/schema/012_members_by_name.sql"
  - "tests/store/test_members_queried_in_one_place.py"
  - "tests/test_json_unchanged_269.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/list_view.py"
  - "tests/store/test_migrations.py"
  - "tests/operations/test_set_up_validation.py"
  - "tests/operations/test_rm.py"
  - "tests/operations/test_add.py"
  - "src/amoeba/operations/rm.py"
  - "src/amoeba/operations/set_up_checks.py"
  - "src/amoeba/operations/set_up.py"
  - "src/amoeba/operations/status_models.py"
  - "src/amoeba/operations/set_up_models.py"
  - "tests/operations/test_send_note.py"
  - "tests/store/schema_15.py"
  - "src/amoeba/operations/set_up_remove.py"
  - "src/amoeba/operations/send_note.py"
  - "tests/operations/test_set_up_checks.py"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
  - "src/amoeba/store/sql.py"
  - "tests/cli/test_terminal_errors.py"
  - "tests/wire/test_times.py"
  - "src/amoeba/operations/steps/models_pause.py"
  - "src/amoeba/operations/steps/sources.py"
  - "src/amoeba/store/decisions.py"
  - "src/amoeba/store/settled.py"
  - "src/amoeba/store/standing.py"
  - "src/amoeba/operations/program_sources.py"
  - "src/amoeba/operations/pause_context.py"
  - "src/amoeba/operations/changes.py"
  - "src/amoeba/operations/release_notes.py"
  - "src/amoeba/cli/render/registry.py"
  - "tests/store/test_member_removal.py"
  - "tests/store/test_programs.py"
  - "src/amoeba/operations/status.py"
  - "tests/store/test_migration_005.py"
  - "tests/store/test_migration_004.py"
  - "src/amoeba/operations/set_up_state.py"
  - "src/amoeba/operations/add.py"
  - "src/amoeba/operations/set_up_resolve.py"
  - "tests/scripts/test_update_live.py"
  - "CHANGELOG.md"
  - "project-documents/user/architecture/260-arch.the-hub.md"
  - "src/amoeba/store/store.py"
  - "src/amoeba/store/schema/006_messages.sql"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep EXPECTED_SCHEMA_VERSION|def migrate|def migration_files|foreign_key_check in src/amoeba/store/migrations.py"
  - "grep STORE_TABLES|TableKind|RECORD in src/amoeba/store/adoption.py"
  - "grep member_of_other_program|MEMBER_OF_OTHER_PROGRAM|MemberOfOtherProgram|belongs to another program in /Users/manta/source/repos/manta/amoeba"
  - "grep members|dependency_pairs in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep INDEX|TRIGGER in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep def |ACTIVE_READS|members in /Users/manta/source/repos/manta/amoeba/tests/store/test_members_queried_in_one_place.py"
  - "grep DOOR_VERSION\\s*[:=]|DOOR_VERSION in /Users/manta/source/repos/manta/amoeba"
  - "grep def insert_member|def insert_|program_id|def row_counts|memberships|TABLES in /Users/manta/source/repos/manta/amoeba/tests/store/seed.py"
  - "grep DECISIONS_PROGRAM_CLAUSE|_SELECT_DECISIONS|SELECT_SETTLED_SINCE|SELECT_MEMBERS_OF|ACTIVE_MEMBER\\b|SELECT_PAIR|UPDATE_PAIR|DELETE_PAIR|INSERT_MEMBER|REREGISTER_MEMBER|SELECT_PAIRS|PAIR_SUBSELECT|ACTIVE_MEMBER = in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep DOOR_VERSION: Final|DOOR_VERSION = |== 5|= 5$|CAPTURED_DOOR_VERSION in /Users/manta/source/repos/manta/amoeba"
  - "grep COLUMN_REASONS|def test_|members|memberships|store-contract in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep twelve|thirteen|RECORD|== 2[0-9]|len\\( in /Users/manta/source/repos/manta/amoeba/tests/store/test_store_tables.py"
  - "grep DOOR|door|5|6 in /Users/manta/source/repos/manta/amoeba/tests/wire/test_times.py"
  - "list_files tests/{readable_baseline.py,readable_home.py,fixtures/before_269/*,live_settings.py,ast_strings.py,store/schema_15.py,store/schema_16.py,store/test_migration_017.py,store/test_migrations.py,scripts/test_update_live.py,hub/test_hub_empty.py,hub/test_adopt.py,hub/test_members_door.py,hub/test_adopt_be\u2026 in ."
  - "grep (FROM|INTO|UPDATE|JOIN)\\s+members\\b|members\\.program_id|program_id FROM members|MEMBER_OLD_COLUMNS in /Users/manta/source/repos/manta/amoeba"
  - "grep \\.program_id\\b|program=member|program_id=member|member\\.program in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class |member: |members: |concept_checkout|program: |programs in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/models_pause.py"
  - "grep ^class (HereEntry|MemberRow|WorkingDirectoryMember|DecisionsRecord|SettledEntry|ClosedNowEntry|DependencyRef|DependencyRow|ProviderPair|ProgramStatus|ProgramRow|StandingRow|MemberPlan|SetUpRequest|RemoveRequest|SetUpProblem|SettledQuestion|DecisionRow|ChangeSubject|RejectCode|SetUpProblemCode|PauseS\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep WRAPPED_DETAIL_CODES|def here_entry|def resolve_scope|def standing_fit|def set_up_remove_resolve|def _member_of_program|def working_directory_of|def members_view|def sole_program|def _program_of|def _remove_request|def _add_one|def _write_member|def _write_concept|def _working_entry|def clear_concep\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep RejectCode|SetUpProblemCode|RemoveRequest|ClosedNowEntry|SettledEntry|MemberRow|DependencyRow|def test_|CONTRACT|cli-contract in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep message_rejections|CHECK in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/006_messages.sql"
  - "grep testpaths|addopts|norecurse|ignore|live in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep clear_concept_command in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_a_member_in_a_second_program_is_refused|def test_.*second_program|StoreIntegrityError|def test_.*(removed|program) in /Users/manta/source/repos/manta/amoeba/tests/store/test_programs.py"
  - "grep RECORD_TABLES|_inserts|def _inserts|memberships|members in /Users/manta/source/repos/manta/amoeba/tests/store/test_acting_machine.py"
  - "grep a member needs|program|TABLES|def test_ in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema.py"
  - "grep migrate\\(|EXPECTED_SCHEMA_VERSION|def _|def test_|MEMBER_OLD_COLUMNS|schema_1[0-9]|read_schema_version\\(.*\\) == in /Users/manta/source/repos/manta/amoeba/tests/store/test_migrations.py"
  - "grep migrate\\(|EXPECTED_SCHEMA_VERSION|program_id|MEMBER_COLUMNS in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep XDG|environ|HOME|state|config|amoeba-here|def |trading|tools|linter in /Users/manta/source/repos/manta/amoeba/tests/readable_home.py"
  - "grep ^def |XDG|environ|readable_home|before_269|BASELINE_DIR =|git in /Users/manta/source/repos/manta/amoeba/tests/readable_baseline.py"
  - "list_files tests/{live/program,live/notes,live/answering,live/pause/test_status_walkthrough_live.py,load} in ."
  - "list_files tests/live/program/*.py in ."
  - "list_files tests/live/notes/*.py in ."
  - "list_files tests/load/**/*.py in ."
  - "grep def test_|class |ServerProcess|older|upgrade|DOOR in /Users/manta/source/repos/manta/amoeba/tests/hub/test_call.py"
  - "grep ^def |^class  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/programs.py"
  - "grep belongs to one program|The reach read|program_id. is bound|A member belongs|Backups and restore|one program in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep pre-migration|backup_dir|from.backup|def _backup in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^class |program_id: str in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/models.py"
  - "grep def standing_reaching|program_id|^\\\"\\\"\\\"|^[A-Z_]+: Final|reach in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/standing.py"
  - "grep program_concept|program_members|program this project belongs|belongs to in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering"
  - "grep ^## |Unreleased in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep upsert_member\\(|get_pair\\(|upsert_pair\\(|remove_pair\\(|standing_reaching\\(|pairs_consumed_by\\(|pairs_provided_by\\(|pairs_of\\(|members_of\\(|member_from_row\\(|answers_since\\(|settled_since\\(|decisions_since|list_decisions|DECISIONS_PROGRAM in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {src/amoeba/operations/set_up_remove_resolve.py,src/amoeba/operations/rm.py,src/amoeba/operations/rm_request.py,src/amoeba/operations/set_up_programs.py,src/amoeba/operations/changes.py,src/amoeba/operations/release_notes.py,src/amoeba/operations/send_note.py,src/amoeba/mcp_server/message_tools.py,s\u2026 in ."
  - "grep def acting|class StoreRowError|def _recipients|def release_note_recipients|def assemble|def _assemble|to_program|EMPTY_PROGRAM|empty_program|def row_counts|rejected: |rejected: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep acting in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def row_counts|memberships|program|RECORD|TABLES in /Users/manta/source/repos/manta/amoeba/tests/operations/set_up_support.py"
  - "grep upsert_member\\(|insert_member\\(|seed_member\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep upsert_member\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep INSERT INTO members|upsert_member|insert_member|seed_member in /Users/manta/source/repos/manta/amoeba/tests/store/message_support.py"
  - "grep upsert_member\\(|insert_member\\(|seed_member\\(|upsert_program\\(|insert_program\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep reregister in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep to_program|def test_|insert_membership|program_id in /Users/manta/source/repos/manta/amoeba/tests/operations/test_send_note.py"
  - "grep \\.program\\b|program=|programs in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def |^[A-Z_]+ *[:=]|^class  in /Users/manta/source/repos/manta/amoeba/tests/ast_strings.py"
  - "grep runs prune|runs list|sq runs in /Users/manta/source/repos/manta/amoeba"
  - "grep every program|Program\"|\"Programs\"|Here: |Members:|Dependencies:|\"Program\"|Program column|def here_line|def _here in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep prune|--yes in /Users/manta/source/repos/manta/amoeba/CLAUDE.md"
  - "grep working_directory_of\\(|here_entry\\(|resolve_scope\\(|set_up_state\\.|_apply\\(|apply_set_up\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep consum|DEPENDENCY|def apply_removal|def check_removal|remove_pair|record|ChangeSubject\\. in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/set_up_remove.py"
  - "grep schema|migrat|EXPECTED|INSERT INTO members|def _|def test_ in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep rules_from|CHECK in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/005_member_rules_from.sql"
  - "grep class ResolvedRequest|class ResolvedRemoval|program_id: str|program: str|program_id: str \\| None in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/set_up_resolve.py"
  - "grep Which member|^\\| `add`|^\\| `rm`|^\\| `send`|^```|^##  in /Users/manta/source/repos/manta/amoeba/docs"
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep members in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep EXPECTED_SCHEMA_VERSION|older than its store|DOOR_VERSION in /Users/manta/source/repos/manta/amoeba"
  - "grep INDEX|TRIGGER in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep EXPECTED_SCHEMA_VERSION|foreign_keys|foreign_key_check|def migrate|def migration_files|older than|TableKind\\.|STORE_TABLES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/store/schema_*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep program_id in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep (INTO|FROM|UPDATE|JOIN) members\\b|members\\.program_id|member\\.program_id|\\.program_id\\b.*member|Member\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep \\[\"program\"\\]|\"program\":|\\.program\\b|'program'|\\bprogram= in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION|CAPTURED_DOOR_VERSION|door_version in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION *(=|: Final)|== 5\\b|BASELINE_DIR *=|def capture|older than|upgrade amoeba-ai in /Users/manta/source/repos/manta/amoeba"
  - "grep door_version\"|hub_door_version\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269"
  - "grep DOOR_VERSION|door in /Users/manta/source/repos/manta/amoeba/tests/wire"
  - "grep older than its store|StoreSchemaError|EXPECTED_SCHEMA_VERSION \\+|schema_meta.*VALUES|UPSERT_SCHEMA|== EXPECTED|== 16|== 15 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep NEWER_SCHEMA_VERSION *(=|:) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ACTIVE_READS|def test_|sql\\.py|members in /Users/manta/source/repos/manta/amoeba/tests/store/test_members_queried_in_one_place.py"
  - "grep record|RECORD|22|13|12 in /Users/manta/source/repos/manta/amoeba/tests/store/test_store_tables.py"
  - "grep RECORD_TABLES|_inserts|members|programs in /Users/manta/source/repos/manta/amoeba/tests/store/test_acting_machine.py"
  - "grep TABLES|\"members\"|\"programs\"|def test_ in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema.py"
  - "grep def insert_member|def row_counts|def seed_all|def build_schema_1[0-9]_store|def test_a_member_in_a_second_program|StoreIntegrityError|another program|member_of_other_program|MEMBER_OF_OTHER in /Users/manta/source/repos/manta/amoeba"
  - "grep class SetUpProblemCode|class RejectCode|class ChangeSubject|def unknown_program_problem|WRAPPED_DETAIL_CODES|def clear_concept_command|open_questions|class SetUpProblem\\b|class RemoveRequest|class SetUpRequest|class MemberPlan|reregister|class DependencyRef|class DependencyRow|class ProviderPair|cla\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep CREATE VIEW|CREATE TEMP|sqlite_master in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def _assemble|def assemble|read_program_sources|max_chars|ProgramSources|passages\\.assemble in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^def |^class |program in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/set_up.py"
  - "list_files {tests/operations/test_settle_step.py,tests/operations/gather_rig.py,tests/operations/program_rig.py,tests/hub/test_adopt.py,tests/hub/test_hub_empty.py,tests/hub/test_call.py,tests/hub/test_access.py,tests/store/seed_all.py,tests/store/seed.py,tests/store/message_support.py,tests/readable_home.py,t\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep def resolve_scope|def here_entry|here_entry|def _member_of_program|def working_directory_of|def standing_fit|def members_view|def release_note_recipients|def pairs_consumed_by|def pairs_provided_by|def answers_since|def settled_since|def find_member_for_removal|def find_caller in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^def |^class |^[A-Z_]+ *(:|=) in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/standing_fit.py"
  - "grep BASELINE_DIR|__main__|write_text|def main|COLUMN_REASONS|every program|Programs|\"Program\"|pre-migration in /Users/manta/source/repos/manta/amoeba"
  - "grep to_program|program=|sender|not_in|def test_ in /Users/manta/source/repos/manta/amoeba/tests/operations/test_send_note.py"
  - "grep def open_message_store|def message_deps|PROGRAM|SENDER|insert_member|upsert_member|program_id in /Users/manta/source/repos/manta/amoeba/tests/store/message_support.py"
  - "grep PROGRAM *=|SENDER|DIRECTORY *=|def _seed|outside in /Users/manta/source/repos/manta/amoeba/tests/operations/test_send_note.py"
  - "grep def empty_records|def copy|reversed|DEFER_FOREIGN_KEYS|def record_counts|DELETE FROM|for name in|sorted\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep \\.program_id\\b|program_id= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"--to-program\"|\"--note\"|\"--subject\"|\"--depends-on\"|\"--all\"|\"inbox\"|\"standing\"|norecursedirs|testpaths|\\[Unreleased\\]|linter|trading-data in /Users/manta/source/repos/manta/amoeba"
  - "grep collect_ignore|tests/live|live in /Users/manta/source/repos/manta/amoeba"
  - "grep PROGRAM|TRADING|TOOLS|program in /Users/manta/source/repos/manta/amoeba/tests/readable_home.py"
  - "grep MEMBER_COLUMNS|MEMBER_OLD_COLUMNS|OldMember\\(|program_id, |migrate\\(|monkeypatch.setattr\\(migrations|EXPECTED_SCHEMA_VERSION\\b.*= in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep setattr\\(migrations, \"(EXPECTED_SCHEMA_VERSION|migration_files)\"|^def _|^def test_|MEMBER_COLUMNS_008|members = f in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep ^CREATE TABLE|REFERENCES members in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep XDG|HOME|environ|amoeba-here|def build|def main|local/state|config/amoeba in /Users/manta/source/repos/manta/amoeba/tests/readable_home.py"
  - "grep class ResolvedRequest|program_id: str|concept_given|def resolve_request|def _working_entry|def rejected|def malformed_result|def rejected_result|def single_member_request in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep belongs to one program|The reach read|project_id\\b.*\\| *Owner|program_id.*bound|migration \\`01[0-9]\\`|member_of_other_program|sender|`--program` in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep def acting|def member_from_row|def _MEMBER_COLUMNS|_MEMBER_COLUMNS *=|_MEMBER_INSERT_COLUMNS *=|REREGISTER_MEMBER|INSERT_MEMBER|SELECT_MEMBERS_OF|SELECT_PAIR|UPDATE_PAIR|DELETE_PAIR in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep DELETE FROM members|DELETE FROM programs|DELETE FROM dependency_pairs in /Users/manta/source/repos/manta/amoeba"
  - "grep def open_local_store|def open_store|migrate\\(|foreign_keys in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep def open_local_store|def live\\b|def live\\(|build_schema_1[01]_store\\(store_path|OldMember\\( in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep INTO dependency_pairs|INSERT INTO memberships|insert_pair\\(|def insert_pair in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep upsert_member\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep program_concept|program_members|a program this project belongs to|description: in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/answering.yaml"
  - "grep sender_not_in_program|program_required|unknown_program|Daily use|members-in-several|267 in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture"
  - "grep (?i)daily use|does not change in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-arch.the-hub.md"
  - "grep (?i)daily in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep (?i)267|members in several|one program|sender in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-arch.the-hub.md"
  - "grep \"inbox\"|INBOX *=|\"standing\"|STANDING *= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def open_local_store|def open_store|def _open in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep RejectCode|SetUpProblemCode|RemoveRequest|ClosedNowEntry|SettledEntry|MemberRow|DependencyRow|model_fields|__members__ in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
turns: 194
promptTokens: 21260120
cachedTokens: 20625247
cacheWriteTokens: 634663
completionTokens: 383208
durationSeconds: 1678.6
costUsd: 2.332285
runId: run-20261214-p5-c1ada2c2
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: coverage
    summary: "Direct `upsert_member` seeds get no membership row"
    location: "tests/operations/pause_support.py:197"
  - id: F002
    severity: concern
    category: under-specified
    summary: "The no-program request path through the checks is unspecified"
    location: "src/amoeba/operations/set_up_resolve.py:87"
  - id: F003
    severity: concern
    category: sequencing
    summary: "`_in_scope` reads a field 2.5 removes, and section 2 does not name it"
    location: "src/amoeba/operations/list_view.py:254"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Task 5.2 tests a field that 5.3 adds"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:219"
  - id: F005
    severity: concern
    category: design-consistency
    summary: "The `unknown_program` gate contradicts D4 for bulk files"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:260"
  - id: F006
    severity: concern
    category: proportionality
    summary: "Task 5.6 asks for one function that will exceed the size guide"
    location: "src/amoeba/operations/rm.py:205"
  - id: F007
    severity: concern
    category: coverage
    summary: "One design Test Case has no covering task"
    location: "src/amoeba/store/migrations.py:102"
  - id: F008
    severity: concern
    category: scope
    summary: "The `PauseBeginReply.member` wire change is unlisted"
    location: "src/amoeba/operations/steps/models_pause.py:349"
  - id: F009
    severity: concern
    category: commits
    summary: "Commit markers sit after every top-level section"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:75"
  - id: F010
    severity: concern
    category: proportionality
    summary: "Section 2 is too large for one task"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:77"
  - id: F011
    severity: concern
    category: sequencing
    summary: "Section 2's per-task Checks rule contradicts section 2's own commit note"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:57"
  - id: F012
    severity: concern
    category: existing-tests
    summary: "`tests/scripts/test_update_live.py:111` breaks at migration 017 and no task names it"
    location: "tests/scripts/test_update_live.py:108-112"
  - id: F013
    severity: concern
    category: design-gap
    summary: "A multi-program member's `depends_on` has no defined shape in the working-directory result"
    location: "src/amoeba/operations/set_up_models.py:231"
  - id: F014
    severity: concern
    category: sql
    summary: "Dropping the program column leaves `ORDER BY` ordinals and positional readers wrong"
    location: "src/amoeba/store/sql.py:455-477"
  - id: F015
    severity: concern
    category: design-conflict
    summary: "`list dependencies` gains a Program column on single-program stores, against D7"
    location: "src/amoeba/cli/render/registry.py:156"
  - id: F016
    severity: concern
    category: enforcement
    summary: "The 2.10 scan misses the alias form the code uses today"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:132"
  - id: F017
    severity: note
    category: ambiguity
    summary: "The schema-16 fixture approach contradicts itself"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:71"
  - id: F018
    severity: note
    category: ambiguity
    summary: "The reason given for copy order is wrong"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:82"
  - id: F019
    severity: note
    category: under-specified
    summary: "The `memberships` owner trigger text is not given"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:82"
  - id: F020
    severity: note
    category: ambiguity
    summary: "Line 251 conflicts with line 259 on `member_of_other_program`"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:251"
  - id: F021
    severity: note
    category: ambiguity
    summary: "The step 13 wording in 9.1 is unclear"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:310"
  - id: F022
    severity: note
    category: existing-tests
    summary: "The design's `test_send_note.py` row names no existing test"
    location: "tests/operations/test_send_note.py:279"
  - id: F023
    severity: note
    category: existing-code
    summary: "`CAPTURED_DOOR_VERSION` is 4 today, not 5"
    location: "tests/test_json_unchanged_269.py:22"
  - id: F024
    severity: pass
    category: verified
    summary: "The D9 DDL and migration order match schema 16"
    location: "src/amoeba/store/schema/001_baseline.sql:19-41"
  - id: F025
    severity: pass
    category: coverage
    summary: "Success criteria and the design's test cases are covered"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:315"
  - id: F026
    severity: note
    category: uncategorized
    summary: "L461 (a schema-17 store opened by the previous release) is covered by an existing test"
    location: "tests/cli/test_terminal_errors.py:32-41"
  - id: F027
    severity: note
    category: uncategorized
    summary: "The owner trigger for `memberships` is not written anywhere"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:82"
  - id: F028
    severity: note
    category: uncategorized
    summary: "The copy-before-trigger rationale in 2.1 is wrong"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:82"
  - id: F029
    severity: note
    category: uncategorized
    summary: "`tests/store/test_member_removal.py:245-253` pins the refusal D3 deletes, and no task names it"
    location: "tests/store/test_member_removal.py:245"
  - id: F030
    severity: note
    category: uncategorized
    summary: "`docs/store-contract.md:66` will state a false migration count after 2.1"
    location: "docs/store-contract.md:66"
  - id: F031
    severity: note
    category: uncategorized
    summary: "`status`'s closed-now mapping keeps one program per member"
    location: "src/amoeba/operations/status.py:240"
  - id: F032
    severity: note
    category: uncategorized
    summary: "The concept refusal's problem code is unspecified, and a test pins it"
    location: "tests/operations/test_rm.py:250-259"
  - id: F033
    severity: note
    category: uncategorized
    summary: "The `test_set_up_validation.py:61` reversal is `program_required`, not only \"no longer malformed\""
    location: "tests/operations/test_set_up_validation.py:61"
  - id: F034
    severity: note
    category: uncategorized
    summary: "Live tests in 9.2 are beyond the design's success criteria"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:312"
  - id: F035
    severity: pass
    category: uncategorized
    summary: "Every success criterion has a task"
    location: "project-documents/user/tasks/267-tasks.members-in-several-programs.md:378"
  - id: F036
    severity: pass
    category: uncategorized
    summary: "Migration 017's DDL, indexes and triggers match schemas 001, 011 and 012"
    location: "src/amoeba/store/schema/012_members_by_name.sql:19-27"
  - id: F037
    severity: pass
    category: uncategorized
    summary: "The architecture amendment the context summary relies on is in place"
    location: "project-documents/user/architecture/260-arch.the-hub.md:40"
---

# Review: tasks — slice 267

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.9870 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $1.3428 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 18 → 16 findings | $0.0025 |

## Findings

### [CONCERN] Direct `upsert_member` seeds get no membership row

Under D3, `upsert_member` writes the member row only, and 2.4 (line 100) removes its program parameter. Section 2.8 (lines 118–120) covers `tests/store/seed.py` and names `program_rig.py` and `gather_rig.py`. Five more files call `upsert_member` directly and nothing names them: `tests/operations/pause_support.py:197`, `tests/mcp_server/presence_rig.py:135`, `tests/cli/test_pause_cli.py:117`, `tests/store/test_member_removal.py:203, 226, 247` and `tests/store/test_message_cascade.py:112`. After 2.4, each seeded member has no membership, so program reads return nothing. The rule at line 58 covers the signature change but not the missing row. Name these files in 2.8 and say each adds a membership after its `upsert_member`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Direct `upsert_member` callers in tests are not covered" (src/amoeba/store/programs.py:185)

D3 (design line 172) makes `upsert_member` write the member row only. Nineteen test call sites in eight files then expect a membership they no longer get. Examples: `tests/store/test_member_removal.py:226-241` asserts `members_of(TOOLS)` after the call, and reads `member.program_id` at :237. The others are `tests/store/test_programs.py` (nine calls: lines 91, 136, 144, 172, 180, 205, 215, 259, 311), `tests/store/test_acting_machine.py:142,241`, `tests/store/test_message_cascade.py:112`, `tests/cli/test_pause_cli.py:117`, `tests/mcp_server/presence_rig.py:135`, `tests/operations/pause_support.py:197` and `tests/operations/gather_rig.py:117`. Line 119 routes only `insert_member` through a membership insert. Say whether these callers switch to `insert_member` or add `add_membership` after `upsert_member`, and name the files.

### [CONCERN] The no-program request path through the checks is unspecified

`ResolvedRequest.program_id` is `str` (line 87). `check_request` calls `members_of(transaction, program_id)` (set_up_checks.py:76–78) and `check_removal(transaction, program_id, …)` (lines 98–104). `_member_of_program` reads `member.program_id` (set_up_remove.py:44–51). Task 5.2 (lines 217–220) makes `SetUpRequest.program` optional and names `_write_concept`, the pair writes, `_working_entry` and `rejected`, but not these checks. Say what each check does when there is no program: `remove.members` needs only a member row (line 227), and `members_after` has no program to read.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The optional-program change does not name the carrier type or the checks that read it" (src/amoeba/operations/set_up_resolve.py:86)

5.2 makes `SetUpRequest.program` optional and names `_write_concept`, `_working_entry` and `rejected`. It does not name `ResolvedRequest.program_id: str` (set_up_resolve.py:87), filled from `request.program` at :238. `check_request` (set_up_checks.py:63-115) and `check_removal` (set_up_remove.py:118-137) take a `str` and use it in `get_program`, `members_of`, `_member_problems` and `_concept_problems`. Say that these take `str | None`, and what each check does without a program: a whole removal needs only a member row (5.3), and the depends_on and concept checks run only after `program_required`.

### [CONCERN] `_in_scope` reads a field 2.5 removes, and section 2 does not name it

Line 106 makes `SettledQuestion.program_id` a `programs` tuple. `_in_scope` reads `item.program_id` for the `settled --program` filter. Section 2.6 (lines 108–112) names only the settled entry at `list_view.py:259`. The filter is named in 4.1 (line 181), which comes after the section-2 commit, so section 2 breaks at its own commit. Add `_in_scope` to 2.6.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 5.2 tests a field that 5.3 adds

Line 219 lists `remove.memberships` among the requests that need a program, and line 220 says tests cover "each of those cases". `RemoveRequest.memberships` is added in 5.3 (line 223). The 5.2 test for that case cannot be written in order. Move that case into 5.3.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `unknown_program` gate contradicts D4 for bulk files

Line 260 refuses an unknown program only "when the request has members and none of them is created or brought back". D4 rule 1 (slice line 182) says a registered member's `--program` must exist, so a typo cannot make a program. Under line 260, a bulk file with one new member and one registered member joining a mistyped program is accepted. The new member creates the typo program and the registered member joins it. Make the gate per member: a registered member naming a program that does not exist gets `unknown_program`, even when a new member is in the same request. The text as written contradicts D4.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 5.6 asks for one function that will exceed the size guide

Line 240 replaces `_program_of` and `_remove_request` with one function covering the member, pair and concept cases. `_program_of` alone is 43 lines (`rm.py:205–247`) and covers only the member case. Line 61 says new functions stay inside the size guide. Split by case into `operations/rm_request.py`: one function each for members, pairs and concept.

Reviewer: haiku-xhigh, run 1

### [CONCERN] One design Test Case has no covering task

The design's Test Cases (slice line 461) list a store at schema 17 opened by the previous release. No task names it. The message is raised at `migrations.py:102–109`, and an existing test covers a newer stamp at `tests/store/test_migrations.py:82`. Name that test as covering the case, or add the 17 case to 2.2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `PauseBeginReply.member` wire change is unlisted

`PauseBeginReply.member: Member | None` carries a `Member`, so dropping `Member.program_id` (2.4) changes this step reply. The Context Summary (line 49) names it. The D7 table (slice lines 227–233) does not, and 3.3 (lines 159–165) covers only `PauseSourcesReply`. D8 covers the door version but not this change. Add it to D7 and to 3.3, and name any test that pins this reply's shape.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Commit markers sit after every top-level section

There are nine markers (lines 75, 142, 173, 206, 254, 280, 291, 303, 320), one per section. Sections 1 (fixture only), 7 (tests only) and 8 (docs only) are not separate working points. Section 2's 2.2 needs the fixture, so section 1 can join section 2. Section 7 can join section 6, and section 8 can join section 9. Drop the markers at lines 75, 291 and 303.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Section 2 is too large for one task

Section 2 has 12 subtasks and about 60 bullets across about 40 files (effort 5), and it is one commit. Line 79 explains why it is one commit, but nothing says which suite failures are expected mid-section, so a junior cannot tell a planned red test from a mistake. Split it into 2a (2.1–2.5 and 2.7: schema, store API, `Member`, pairs, standing and decisions) and 2b (2.6 and 2.8–2.12: callers, helpers, tests, docs). State at the end of 2a which tests are expected to fail.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Section 2's per-task Checks rule contradicts section 2's own commit note

Line 57 says every task's checks (format, lint, pyright and the touched area's tests) pass. Line 79 says section 2 is one commit at its end because "nothing between leaves the suite passing". 2.1 sets `EXPECTED_SCHEMA_VERSION` to 17 and drops `members.program_id` while `store/sql.py` still names it, so 2.1 through 2.11 cannot meet line 57. 2.12 then requires "checks pass". Exempt 2.1 to 2.11 from the per-task rule in the rules section, and say they are checked at the section commit.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `tests/scripts/test_update_live.py:111` breaks at migration 017 and no task names it

`lose_a_member` runs `DELETE FROM members WHERE project_id = 'two'` through a store open. Opening runs `migrate` with foreign keys on (src/amoeba/store/store.py:154-157). The store reaches 17, which copies every member into `memberships`, so the delete fails the new foreign key before it reaches the `members 1 != 2` assertion. Line 133 exempts this file from the 2.10 scan, but no task changes it. The rule at line 58 covers signature, name, count and pinned-text changes, not a new foreign key. Add this file to 2.8, with the fix: delete its membership first, or count the membership.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A multi-program member's `depends_on` has no defined shape in the working-directory result

`MemberState.depends_on` holds `DependencyState(provider, consumed)`, built by `member_state` (src/amoeba/operations/set_up_state.py:36-49). Line 109 feeds it `pairs_consumed_by`, and line 154 merges pairs by provider "with the sorted programs" for `working_directory_of`. D7 (design line 233) and 4.1 (lines 179-180) add `program` to `DependencyRef` and `DependencyRow` only, never to `DependencyState`. So a provider in two programs either appears twice with nothing to tell them apart, or appears once with its programs dropped. Add `programs` to `DependencyState`, and add it to the D7 table.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Dropping the program column leaves `ORDER BY` ordinals and positional readers wrong

2.5 (line 106) removes the program column from `SELECT_SETTLED_SINCE` and `_SELECT_DECISIONS`, but names neither the ordinals nor the readers. `SELECT_SETTLED_SINCE` ends `ORDER BY 7 DESC, 3, 4` (sql.py:476), which is out of range once the query has six columns. The readers index by position: `settled.py:64-75` reads `row[0]` through `row[6]`, and `decisions.py:73-80` reads `row[question_end]` and `row[question_end + 1]`. Name the change: `ORDER BY 6 DESC, 2, 3`, and every reader index shifts down one.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `list dependencies` gains a Program column on single-program stores, against D7

4.3 (line 191) says the column appears "when no `--program` was given" and writes that reading into the design. D7 (design line 240) says "when it covers several programs". The design's Migration Plan (line 323) says that on a store where every member is in one program, every other result is what it was. Bare `list dependencies` on a one-program store covers one program but would gain the column. Gate it on the rows spanning more than one program.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The 2.10 scan misses the alias form the code uses today

2.10 scans for `members.program_id`, `SELECT program_id FROM members`, and `INSERT INTO members` or `UPDATE members`. The code reads the column through an alias: `JOIN members AS member_row` with `member_row.program_id` (src/amoeba/store/sql.py:436, 448, 456, 463). An alias read passes the scan, so "No code reads a program from the member row" (design line 391) is not enforced. Add a self-test sample `JOIN members AS m ... m.program_id`, and state that the scan resolves member-table aliases.

Reviewer: haiku-xhigh, run 2

### [NOTE] The schema-16 fixture approach contradicts itself

Line 70 says migrate with the list cut at 16, then insert by plain SQL, which matches `tests/store/schema_15.py:27–33`. Line 71 then says the null-name member is inserted "at schema 11". That is a different build. Keep the first approach and use the drop-and-recreate trigger option the same line allows.

Reviewer: haiku-xhigh, run 1

### [NOTE] The reason given for copy order is wrong

Line 82 says to copy before `members_name_required` is recreated, "the trigger would refuse the copy". The copy writes `members_new`, which has no triggers until D9 step 4 recreates them. The trigger on the old `members` does not fire for that copy. The order is right, but the reason is not. Correct it so an implementer does not reorder the steps for the wrong reason.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `memberships` owner trigger text is not given

D1 (slice line 145) and D9 step 1 call for a `memberships_owner_required` trigger, but no SQL is given, and 2.1 says "the statements of D9 … as written". Give the trigger text, modelled on `src/amoeba/store/schema/011_hub_and_door.sql:65–68`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Line 251 conflicts with line 259 on `member_of_other_program`

"`member_of_other_program` stays in the code list until 6.4" conflicts with 6.1 (line 259), which deletes `SetUpProblemCode.MEMBER_OF_OTHER_PROGRAM` (`set_up_models.py:190`). The enum goes in 6.1. Only the `docs/cli-contract.md` list (lines 203 and 242) waits for 6.4. Say which list.

Reviewer: haiku-xhigh, run 1

### [NOTE] The step 13 wording in 9.1 is unclear

"Step 13 runs pass or fail" does not say what is meant. Say: run step 13 whatever happened in steps 1 to 12.

Reviewer: haiku-xhigh, run 1

### [NOTE] The design's `test_send_note.py` row names no existing test

The design's Migration Plan (slice line 318) lists `test_send_note.py` as an existing test whose expectation changes. No current test pins that behavior. `test_not_a_member_leaves_no_record` (line 279) covers a sender in no program. The new cases in 3.1 already cover the change, so the design row should say "new test".

Reviewer: haiku-xhigh, run 1

### [NOTE] `CAPTURED_DOOR_VERSION` is 4 today, not 5

4.5 says the constant "is 6". It is 4 today (line 22), and the test swaps it for the current `DOOR_VERSION` (lines 30–32). The constant becomes 6 only through the recapture in 4.5. Say so, so no one sets it before recapturing.

Reviewer: haiku-xhigh, run 1

### [PASS] The D9 DDL and migration order match schema 16

I checked each column of `members` and `dependency_pairs` against migrations 001, 003, 005, 009, 011 and 012. D9's DDL matches, including `rules_from` (`005:9–10`) and `owner_id` on `dependency_pairs` (`011:71`). No trigger body reads `members`, so D9's DROP and RENAME sequence works. `migrate` rolls back and keeps the stamp on failure (`migrations.py:121–156`).

Reviewer: haiku-xhigh, run 1

### [PASS] Success criteria and the design's test cases are covered

Each functional criterion (slice lines 378–387), technical criterion (391–396) and integration criterion (400–402) maps to a named task. The walkthrough is 9.1. The design's migration-table reversals all match the code: `test_add.py:188`, `test_rm.py:166–199` and `:244`, `test_set_up_checks.py:77–84`, `test_set_up_validation.py:61`, `test_programs.py:195–213`, `test_store_tables.py:55–59` and `test_acting_machine.py:44–47`. Every design Test Case has a task except the one in the finding above.

Reviewer: haiku-xhigh, run 1

### [NOTE] L461 (a schema-17 store opened by the previous release) is covered by an existing test

`test_a_newer_store_is_two_plain_lines_at_a_terminal` stamps schema 99 and checks the "this amoeba is older than" message, and `test_migrations.py:181` covers the same path generically. No new test is needed. Name the existing test under 2.2 so the coverage is visible.

Reviewer: haiku-xhigh, run 2

### [NOTE] The owner trigger for `memberships` is not written anywhere

2.1 says to write the statements "with the DDL of D1 and D9 as written". D9 step 1 (design line 254) says "its owner trigger", but neither D1 nor D9 contains the trigger text. Give it in the form of 011: `CREATE TRIGGER memberships_owner_required BEFORE INSERT ON memberships WHEN NEW.owner_id IS NULL BEGIN SELECT RAISE(ABORT, 'memberships: owner_id is required; the store has no acting machine'); END;`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The copy-before-trigger rationale in 2.1 is wrong

The copy writes into `members_new`, which has no triggers; the triggers on the old `members` go with the old table. The order that matters is copy, drop, rename, recreate, which D9 already gives. Correct the reason so a reader does not infer that the trigger is on the copy target.

Reviewer: haiku-xhigh, run 2

### [NOTE] `tests/store/test_member_removal.py:245-253` pins the refusal D3 deletes, and no task names it

`test_an_active_member_in_another_program_is_still_refused` expects `StoreIntegrityError` from `upsert_member` in another program. D3 deletes that refusal, so the test goes with it, as `test_programs.py:195` does under 2.9. The reversed-assertion rule covers it, so this is a note: add it to 2.9 to make the list complete.

Reviewer: haiku-xhigh, run 2

### [NOTE] `docs/store-contract.md:66` will state a false migration count after 2.1

The line says the migrations run `001` to `016` and that `EXPECTED_SCHEMA_VERSION` is 16. After 2.1 it is wrong. 2.11 does not name this sentence. 8.4 would catch it at the end, but naming it in 2.11 keeps the store docs right at the section commit.

Reviewer: haiku-xhigh, run 2

### [NOTE] `status`'s closed-now mapping keeps one program per member

`program_of` maps each project id to one `entry.program_id`, so a member in two programs in scope gets one program in closed-now. 4.1 ("closed_now has one entry per question") and the 4.2 test would catch it. Name the change in 4.1: `program_of` becomes each member's programs.

Reviewer: haiku-xhigh, run 2

### [NOTE] The concept refusal's problem code is unspecified, and a test pins it

5.4 does not say which `SetUpProblemCode` the new concept refusal uses. The current code uses `CONCEPT_MEMBER_NOT_MEMBER` (src/amoeba/operations/set_up_remove.py:107), and `test_rm.py:259` pins it. Say that the code is kept.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `test_set_up_validation.py:61` reversal is `program_required`, not only "no longer malformed"

The case `{"members": [_member()]}` with no program carries an entry that would create a member, so 5.2 refuses it as `program_required`. Line 220 should say so, because the test asserts the code.

Reviewer: haiku-xhigh, run 2

### [NOTE] Live tests in 9.2 are beyond the design's success criteria

The design does not ask for live tests. They are still justified, because 3.3 changes the answering prompt and only a live run exercises it. Keep them, and say why.

Reviewer: haiku-xhigh, run 2

### [PASS] Every success criterion has a task

Functional criteria (design lines 378-387) map to 2.2, 3.1, 3.2, 3.4, 4.2, 5.5, 5.7 and 6.3. Technical criteria (391-396) map to 2.1, 2.7, 2.10, 2.12, 8.4 and 9.3. Integration criteria (400-402) map to 7.1, 7.2 and 9.3. All other design Test Cases map to a task, and L461 maps to an existing test (see the note above).

Reviewer: haiku-xhigh, run 2

### [PASS] Migration 017's DDL, indexes and triggers match schemas 001, 011 and 012

Migrations 013 to 016 never touch `members`. The four members indexes and triggers in D9 are exactly those created by 011 and 012, and `dependency_pairs_owner_required` (011) is the one trigger on that table. The D9 column order matches the order after migrations 003, 005, 009, 011 and 012.

Reviewer: haiku-xhigh, run 2

### [PASS] The architecture amendment the context summary relies on is in place

"Daily use does not change" already names `program_required`, `unknown_program`, `not_a_member` and the program-note refusal for this slice, so the claim that no task is needed holds. The door-version steps are also right: `DOOR_VERSION` is 5 at src/amoeba/wire/times.py:13, the pin is `tests/wire/test_times.py:30`, and `test_json_unchanged_269.py` substitutes the captured version, so 2.7 breaks nothing before 4.5 recaptures.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 19813 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 194
- Tokens — prompt / cached / cache write / completion / reasoning: 21260120 / 20625247 / 634663 / 383208 / not computed
- Duration: 1678.6 s
- Cost: $2.33
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Task numbers are those of `267-tasks.members-in-several-programs.md`. "Design" is `267-slice.members-in-several-programs.md`.

- F01 (concern, direct `upsert_member` seeds): Fixed. 2.8 names the files and says each adds `add_membership` after the call, except where a test reads only the member row.
- F02 (concern, no-program path through the checks): Fixed. 5.2 lists every type and function that takes an optional program and says what each check does with none.
- F03 (concern, `_in_scope`): Fixed. 2.6 names it and gives its final form; 4.1 no longer repeats it.
- F04 (concern, 5.2 tests a field 5.3 adds): Fixed. The `remove.memberships` case moved to 5.3 and its test to 5.5.
- F05 (concern, `unknown_program` gate in bulk files): Fixed. In 6.1 the check is per registered member, as D4 rule 1 says. 6.3 now expects the mixed bulk file to be refused, where it expected it to be applied.
- F06 (concern, one function in 5.6): Fixed. 5.6 puts one function each for members, pairs and the concept in `operations/rm_request.py`.
- F07 (concern, Test Case with no task): Fixed. 2.2 names the two existing tests that cover it.
- F08 (concern, `PauseBeginReply.member`): Fixed in the design's D8, which now names both replies that carry a `Member`. Not added to D7 or 3.3: D7 lists results, and the change is made in 2.4 and 2.7. No test pins the reply's shape; the tests that build one only use its type.
- F09 (concern, a marker after every section): Rejected. The guide gives a test-infrastructure task its own marker (section 1) and places one after each group of related tasks by default. Sections 7 and 8 each end with the suite passing, and merging them only makes a failure lose more work.
- F10 (concern, section 2 too large): Fixed. It is split into part A (2.1 to 2.5) and part B (2.6 to 2.12), still one commit, and part A's end says which checks pass and which failures are expected. 2.7 is in part B, because the door version does not depend on the store functions.
- F11 (concern, Checks rule against section 2): Fixed. The rule exempts 2.1 to 2.11, which are checked at 2.12.
- F12 (concern, `test_update_live.py`): Fixed. 2.8 names `lose_a_member` and deletes the membership row first.
- F13 (concern, `depends_on` of the working directory): Fixed. `DependencyState` gains `programs` in the design's D7 table and in 3.2, with its test and document line.
- F14 (concern, `ORDER BY` ordinals and positional readers): Fixed. 2.5 gives the new ordinals and reader positions.
- F15 (concern, Program column on single-program stores): Fixed. 4.3 shows the column only when the rows are in more than one program, and 4.4 tests both. Step 9 of the design's walkthrough now uses `--program trading`, since its only pairs are in one program.
- F16 (concern, alias form in the 2.10 scan): Fixed. The scan resolves aliases per file and has a self-test for one.
- F17 (note, fixture approach contradicts itself): Fixed. 1.2 keeps only the drop-and-recreate way.
- F18 (note, reason for the copy order): Fixed. 2.1 gives the order and the right reason.
- F19 (note, owner trigger text): No change. D1 says it is like the other record tables' triggers, and 2.1 points at the file that holds them.
- F20 (note, 5.8 against 6.1): Fixed. 5.8 says it is the document's code list that waits for section 6.
- F21 (note, step 13 wording): Fixed in 9.1.
- F22 (note, the design's `test_send_note.py` row): Fixed. The row says no test exists today and a new one is added.
- F23 (note, `CAPTURED_DOOR_VERSION`): Fixed. 4.5 says it goes from 4 to 6 with the new capture.
- F24 (pass, D9 DDL): No change.
- F25 (pass, criteria and test cases covered): No change.
- F26 (note, L461 has an existing test): Same as F07.
- F27 (note, owner trigger not written): Same as F19.
- F28 (note, copy-before-trigger reason): Same as F18.
- F29 (note, `test_member_removal.py:245`): Fixed. 2.9 deletes it with the other test of the same error.
- F30 (note, migration count in the store contract): No change. A note asking for added material; 8.4 reads that document against the code.
- F31 (note, `status`'s closed-now mapping): No change. 4.1 already says each field holds every program of the member, and 4.2 tests it.
- F32 (note, the concept refusal's code): No change. No task changes the code, and `test_rm.py:259` pins it.
- F33 (note, `test_set_up_validation.py:61`): Fixed. 5.2 says the case becomes `program_required`.
- F34 (note, live tests): No change. 9.2 already says why they are run.
- F35 (pass, success criteria): No change.
- F36 (pass, migration 017): No change.
- F37 (pass, architecture amendment): No change.
