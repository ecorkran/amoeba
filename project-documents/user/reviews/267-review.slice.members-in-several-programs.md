---
docType: review
layer: project
reviewType: slice
slice: members-in-several-programs
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/267-slice.members-in-several-programs.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: ec4e22473b564df72b64a808b2824443770355d6
reviewedBlob: 9592797df25f38a1055cee3a9308a3f21c582056
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/267-slice.members-in-several-programs.md"
    chars: 35617
    sha256: d78ac495efccece5da6d5b71f0963856d8cb083d220dc0fbce8674ff5f834e4f
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 49496
    sha256: 8643cba9b658a00a9e4d52ebd16a7e11d7d56246844af3bec17187145bed2601
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/store/migrations.py"
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "src/amoeba/store/schema/012_members_by_name.sql"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
  - "src/amoeba/store/schema/016_join_by_code.sql"
  - "src/amoeba/store/programs.py"
  - "src/amoeba/operations/rm.py"
  - "src/amoeba/operations/steps/models_pause.py"
  - "src/amoeba/operations/steps/sources.py"
  - "src/amoeba/operations/caller.py"
  - "src/amoeba/operations/release_notes.py"
  - "src/amoeba/operations/set_up_checks.py"
  - "src/amoeba/store/adoption.py"
  - "docs/store-contract.md"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/operations/set_up_remove.py"
  - "src/amoeba/mcp/message_tools.py"
  - "src/amoeba/operations/status_models.py"
  - "src/amoeba/operations/list_view.py"
  - "tests/operations/test_send_note.py"
  - "tests/readable_home.py"
  - "src/amoeba/operations/standing_fit.py"
  - "src/amoeba/store/standing.py"
  - "tests/operations/test_rm.py"
  - "project-documents/user/slices/261-slice.members-by-name.md"
  - "tests/hub/test_hub_lifecycle.py"
  - "tests/store/test_migrations.py"
  - "tests/store/test_schema.py"
  - "tests/hub/test_adopt_begin.py"
  - "tests/mcp_server/test_message_tools.py"
  - "docs/program-rules.md"
  - "src/amoeba/store/models.py"
  - "src/amoeba/store/sql.py"
  - "src/amoeba/operations/set_up_models.py"
  - "src/amoeba/operations/add.py"
  - "src/amoeba/operations/set_up.py"
  - "src/amoeba/operations/send_note.py"
  - "src/amoeba/operations/list_registry.py"
  - "tests/store/test_acting_machine.py"
  - "src/amoeba/operations/adopt_local.py"
  - "src/amoeba/operations/local_store.py"
  - "docs/cli-contract.md"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep REFERENCES members|REFERENCES dependency_pairs|program_id, project_id|UNIQUE \\(program_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep CREATE (UNIQUE )?INDEX|CREATE TRIGGER|RENAME TO|DROP TABLE|CREATE TABLE|CREATE VIEW in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep members|dependency_pairs in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep def (member_from_row|upsert_member|members_of|get_pair|upsert_pair|remove_pair|remove_member|standing_reaching|answers_since|settled_since|pairs_consumed_by|note_recipients|find_caller|acting)\\b|class (Member|Transaction)\\b|ACTIVE_MEMBER\\s*[:=]|REREGISTER_MEMBER\\s*[:=]|STORE_TABLES|class TableKind|D\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep member_of_other_program|MEMBER_OF_OTHER_PROGRAM|NOT_IN_PROGRAM|program_required|not_a_member|member_has_open_questions|member_removed|sources_too_large|PauseSourcesReply|ChangeSubject|class RejectCode|class SetUpProblemCode in /Users/manta/source/repos/manta/amoeba/src"
  - "grep program_id in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep program_id in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep members\\.program_id|m\\.program_id|program_id\\s*=\\s*\\?|dependency_pairs|memberships in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def (find_member_for_removal|first_checkout_on|pm_precedent|note_recipients|read_program_sources|find_caller|standing_fit|answers_since|settled_since|acting_machine_id)\\b|def .*note_recipient|class NotInProgram in /Users/manta/source/repos/manta/amoeba"
  - "grep member_of_other_program|MEMBER_OF_OTHER_PROGRAM|already belongs|belongs to program|other program in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION|door_version|door version in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep thirteen|twelve|record tables?|membership|own members|program note|sender|to-program|to_program in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep ^#+ |group in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep to_program|program in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/send_note.py"
  - "grep program note|own members|program's members|members of the program|of the program in /Users/manta/source/repos/manta/amoeba"
  - "grep class ChangeSubject|class ChangeVerb|PROGRAM = |MEMBER = |CHECKOUT = |DEPENDENCY = |PAIR = |MEMBERSHIP in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/set_up_models.py"
  - "grep note|send|member in /Users/manta/source/repos/manta/amoeba/docs/program-rules.md"
  - "grep to_program in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^class (HereEntry|MemberRow|WorkingDirectoryMember|DecisionsRecord|SettledEntry|DependencyRef|DependencyRow|ProviderPair|ProgramRow|ProgramStatus|StandingRow|MemberOut|Member|DependencyPair)\\b|^    program(_id)?: |^    programs:  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep program in /Users/manta/source/repos/manta/amoeba/tests/operations/test_send_note.py"
  - "grep add_argument\\(\\s*\"--(project|program|depends-on|concept|pair|text|to-program|subject|body|id|rules|name|checkout|all|from-backup)\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep restore|def main|\\\"update\\\"|'update'|backup in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep from-backup|from_backup|pre-migration|premigration|before_migration|before a migration|pre_migration in /Users/manta/source/repos/manta/amoeba"
  - "grep \"--(project|depends-on|to-program|concept|pair|rules|text|name)\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep standing|\"status\"|\"inbox\"|\"list\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep INSERT INTO (members|dependency_pairs)|UPDATE members|FROM members|table_info\\(members\\)|table_info\\(dependency_pairs\\)|sqlite_master|members_active|EXPECTED_SCHEMA_VERSION|RECORD_TABLES|STORE_TABLES in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files tests/store/schema_*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep a member of|member of program|Here: |class DependencyRef|class DependencyRow|class ProviderPair|consumed|case \\(|ChangeSubject\\. in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^## |^###  in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "list_files project-documents/user/slices/{26[0-9],27[0-9],320}*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep 267|Program column|D16|step 3 in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep ^## |^### [A-Z]+[0-9]|^### D[0-9]+|^### .*\\bD[0-9]+\\b|^#+ D[0-9]+ in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/261-slice.members-by-name.md"
  - "grep \"Program\"|Program column|def .*program|class .*Column in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep ^### D2|^- 267|^  - 267|dependencies|Program column|table.py in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/269-slice.readable-status-and-list.md"
  - "list_files src/amoeba/cli/render/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep def (add|rm|list_view|list_members)\\b|members_of|program in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep find_member_for_removal|find_member\\(|MEMBER_OF|member_of_other in /Users/manta/source/repos/manta/amoeba/src"
  - "grep program_id|NOT LIKE|table_names|== \\[.*\"members\"|\"dependency_pairs\" in /Users/manta/source/repos/manta/amoeba/tests/store/test_migrations.py"
  - "grep program_id|dependency_pairs|\"members\"|members\\b.*==|TABLES in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema.py"
  - "grep \\\"notes\\\"|notes:|notes: tuple|class InboxResult|class Inbox in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "list_files src/amoeba/operations/{changes,status_closed,decisions_models,pause_context,program_sources,standing_fit,set_up_state,set_up_remove_resolve,send_note,release_notes,list_registry,list_view}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/programs.py"
  - "grep member_of_other_program|not_a_member|unknown_recipient|program_required|empty_program in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep sources\\.(program|members|concept_checkout|precedent|standing|request)\\b|PauseSourcesReply\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 267|members-in-several|Members in several in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep REFERENCES members|REFERENCES programs|CREATE VIEW|CREATE TRIGGER|CREATE INDEX|UNIQUE \\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep EXPECTED_SCHEMA_VERSION|foreign_keys|foreign_key_check|BEGIN in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep INDEX|TRIGGER|members|dependency_pairs in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep removed_at|ADD COLUMN owner_id|ADD COLUMN machine|ADD COLUMN registered in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep STORE_TABLES|TableKind|class TableKind|RECORD|ACTIVE_MEMBER\\b|def acting|def members_of|def upsert_member|REREGISTER_MEMBER|def get_pair|def upsert_pair|def remove_pair|def standing_reaching|def answers_since|def settled_since|def member_from_row|def remove_member|def pairs_consumed_by|def note_reci\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ON members|ON dependency_pairs|ON programs in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep owner_required in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep program_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep MEMBER_OF_OTHER_PROGRAM|member_of_other_program|program_required|PROGRAM_REQUIRED|NOT_IN_PROGRAM|not_in_program|NOT_A_MEMBER|MEMBER_HAS_OPEN_QUESTIONS|MEMBER_REMOVED|SOURCES_TOO_LARGE|class ChangeSubject|class SetUpProblemCode|class RejectCode|class OperationName in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep DOOR_VERSION|door_version in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class PauseSourcesReply|class SetUpRequest|class RemoveRequest|class ProviderPair|class HereEntry|class MemberRow|class WorkingDirectoryMember|class DependencyRef|class DependencyRow|class DecisionsRecord|class SettledEntry|class ProgramRow|class ProgramStatus in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/operations/{set_up,add,rm,status_closed,send_note,pause_context,program_sources,reject_codes,changes}*.py in ."
  - "grep program|Program in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep note_recipients|def pause_sources|def read_program_sources|class PauseSourcesReply|def answers_since|def standing_fit|def send_note|NOT_IN_PROGRAM|class ProviderPair in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MEMBER_OF_OTHER_PROGRAM|member_of_other_program|DOOR_VERSION\\b.*==|== 5|door_version.*5\\b|twelve|thirteen|program_id|\\.program\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep MEMBER_OF_OTHER_PROGRAM|member_of_other_program in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep merge: slice|merge: 26|merge: 27 in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "list_files tests/store/schema_*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep program in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep ^\\s*[0-9]+\\. \\[[x ]\\] \\*\\*\\([0-9]+\\) in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "list_files project-documents/user/slices/2[6-7]*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep \"--to-program\"|\"--depends-on\"|\"--pair\"|\"--concept\"|\"--program\"|\"--project\"|\"--rules\"|\"--note\"|\"--id\"|\"--text\"|\"--from-backup\"|\"--set-aside-local\"|\"empty\"|\"backup\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "list_files scripts/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep def find_member|def find_member_for_removal|def find_caller in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep from.backup|restore|\"update\"|add_argument\\(\"update|add_parser\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep add_parser|add_argument|restore|update|def main|subparsers in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep ^#+ .*(Backup|backup|restore|Restore) in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep program|membership|record table|owner_id|members in /Users/manta/source/repos/manta/amoeba/docs/program-rules.md"
  - "grep ^\\s+program: |^\\s+program_id: |^\\s+programs: |to_program|program: str|program: str \\| None in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep class PauseSourcesReply|class ProgramSources|program|concept|members|checkout in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/models_pause.py"
  - "grep a member of|Here:|HereKind|program in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/here.py"
  - "grep class |program in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_closed.py"
  - "grep EXPECTED_SCHEMA_VERSION|schema_version|== 16|\\b16\\b in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep membership|group|GROUP|record table|owner_id in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep twelve|thirteen|record tables|owner_id|members\\.program_id|program_id in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep pre.migration|pre_migration|before_migration|before the migration|backup_before in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep DROP |rebuild|only add|RECORD_TABLES|STORE_TABLES|len\\(.*TABLES|== 12|== 13|twelve|thirteen in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep TOO_LARGE|too_large|sources_too_large|SOURCES_TOO_LARGE in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep migrate\\(|read_schema_version|schema version|EXPECTED_SCHEMA_VERSION|open_read_only|read_only|mode=ro|immutable in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep backup_store|Store\\.open|open_local_store|open_read_only|def adopt|copy_store|sqlite3\\.connect|\\.backup\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep open_state_store\\(|hand_over\\(|def _open|Store\\.open|_make_copy\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SetUpRequest|AddRequest|RmRequest|input_schema|inputSchema|model_json_schema in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"dependencies\"|\"members\"|\"programs\"|\"standing\"|\"programs\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep \\.program_id\\b|\\.program\\b|program=|member_row|members\\.program in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\.program_id\\b|\\.program\\b|program=|member_row|members\\.program in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep own members|members of the program|program's members|own program|outside a program|of the program in /Users/manta/source/repos/manta/amoeba"
  - "grep to_program|to-program|program note|a program|members of in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep Program column|Programs column|programs column|program column|267 in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/269-slice.readable-status-and-list.md"
  - "grep Program|program in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/registry.py"
  - "grep dependencies|Dependencies in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/269-slice.readable-status-and-list.md"
  - "grep migrate\\(|EXPECTED_SCHEMA_VERSION|migration_files|def migrate_to|range\\( in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep golden|captured|baseline_json|expected_json|\\.json\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep notes in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/inbox.py"
  - "grep \"standing\"|STANDING|\"inbox\"|INBOX in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep program|DOOR_VERSION|door_version|captured|def test_|\\.json in /Users/manta/source/repos/manta/amoeba/tests/test_json_unchanged_269.py"
turns: 169
promptTokens: 13729489
cachedTokens: 13090835
cacheWriteTokens: 638516
completionTokens: 372719
durationSeconds: 1640.8
costUsd: 1.957831
runId: run-20261214-p4-07596907
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: testing
    summary: "Existing tests that the change breaks are not listed, and the design says they pass unchanged"
    location: "tests/operations/test_rm.py:169"
  - id: F002
    severity: concern
    category: operator-walkthrough
    summary: "Operator walkthrough: the migration-failure exit on an unjoined machine assumes a backup the start path never makes"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:403"
  - id: F003
    severity: concern
    category: proportionality
    summary: "Proportionality: edge-case prose repeats Test Cases lines"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:144"
  - id: F004
    severity: concern
    category: testing
    summary: "Raw SQL in tests names `members.program_id` outside the planned sweep"
    location: "tests/hub/test_adopt_begin.py:80"
  - id: F005
    severity: concern
    category: architecture
    summary: "D5 says nothing can raise `MEMBER_OF_OTHER_PROGRAM`, but `rm` raises it and picks its program from `Member.program_id`"
    location: "src/amoeba/operations/rm.py:242"
  - id: F006
    severity: concern
    category: architecture
    summary: "`rm --pair` \"as today\" is wrong for a cross-program pair, and `rm --concept` with no program is ambiguous"
    location: "tests/operations/test_rm.py:196"
  - id: F007
    severity: concern
    category: architecture
    summary: "The sender refusal `not_in_program` refuses a call that works today, and its justification is false"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:204"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F008
    severity: concern
    category: architecture
    summary: "Rule 5 changes 261 D7 step 3 without saying so"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:175"
    conflictsWith: "project-documents/user/slices/261-slice.members-by-name.md"
  - id: F009
    severity: concern
    category: migration
    summary: "The `members` rebuild keeps columns by name only, so `COLLATE NOCASE` on `name` can be lost, and nothing would catch it"
    location: "src/amoeba/store/schema/012_members_by_name.sql:15"
  - id: F010
    severity: concern
    category: operator-walkthrough
    summary: "Operator walkthrough: the door bump's consequences are missing"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:397"
  - id: F011
    severity: concern
    category: state
    summary: "A mistyped `--program` on the join path creates a program nothing can delete"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:177"
  - id: F012
    severity: concern
    category: docs
    summary: "The doc scope leaves out the error codes the docs name"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:53"
  - id: F013
    severity: concern
    category: state-model
    summary: "A removed member's rows are defined two conflicting ways, so the revival test cannot pass"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:181"
  - id: F014
    severity: concern
    category: testing
    summary: "Existing tests that pin counts and the 269 JSON captures are not listed"
    location: "tests/store/test_store_tables.py:59"
  - id: F015
    severity: concern
    category: implementation-order
    summary: "Implementation step 1 cannot leave the suite passing"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:436"
  - id: F016
    severity: concern
    category: interface
    summary: "The quoted change line cannot be printed from the change model"
    location: "src/amoeba/operations/set_up_models.py:173"
  - id: F017
    severity: concern
    category: verification
    summary: "The walkthrough names a member the fixture does not have"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:354-363"
  - id: F018
    severity: concern
    category: undo
    summary: "An adopted laptop's store is migrated during adoption, so `leave` returns a store the previous release cannot open"
    location: "src/amoeba/operations/local_store.py:115"
  - id: F019
    severity: concern
    category: state-exit
    summary: "A program left with no members has no exit"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:408"
  - id: F020
    severity: concern
    category: structure
    summary: "The size criterion cannot hold for files the design edits"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:334"
  - id: F021
    severity: concern
    category: inventory
    summary: "The consumer inventory has the wrong count and omits callers"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:258"
  - id: F022
    severity: concern
    category: architecture-alignment
    summary: "D7 renames results that the architecture says stay as they are"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:216"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F023
    severity: concern
    category: scope-alignment
    summary: "Status text drops the per-program view the plan asks for"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:227"
    conflictsWith: "project-documents/user/architecture/260-slices.the-hub.md"
  - id: F024
    severity: concern
    category: dependencies
    summary: "The dependency list omits 269, and the integration criteria need 263 and 264"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:65"
  - id: F025
    severity: concern
    category: contract
    summary: "MCP tool inputs change, which the design says they do not"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:272"
  - id: F026
    severity: note
    category: walkthrough
    summary: "Walkthrough: the fixture's lint member is named `linter`"
    location: "tests/readable_home.py:65"
  - id: F027
    severity: note
    category: components
    summary: "The component table omits `cli/render/table.py`"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:86"
  - id: F028
    severity: note
    category: accuracy
    summary: "\"23 source files\" does not match the code"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:258"
  - id: F029
    severity: note
    category: accuracy
    summary: "`note_recipients` is `release_note_recipients`"
    location: "src/amoeba/operations/release_notes.py:62"
  - id: F030
    severity: note
    category: dependencies
    summary: "269 is a prerequisite and is missing from the dependencies"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:65"
  - id: F031
    severity: note
    category: integration
    summary: "The 271 overlap claim and \"nothing else changes\" are wrong"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:251"
  - id: F032
    severity: note
    category: consumer-contract
    summary: "`status -j` repeats runs, questions and messages under each program"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:226"
  - id: F033
    severity: note
    category: testing
    summary: "A migration failure has no Test Case line"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:249"
  - id: F034
    severity: note
    category: code-structure
    summary: "\"Files stay inside the size guide\" cannot hold as written"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:334"
  - id: F035
    severity: note
    category: docs
    summary: "The store contract's owner paragraph and \"thirteen\" will not match"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:276"
  - id: F036
    severity: note
    category: integration
    summary: "\"Provides to 320\" names a slice with no entry"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:302"
  - id: F037
    severity: note
    category: metadata
    summary: "The frontmatter date is in the future"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:13"
  - id: F038
    severity: note
    category: naming
    summary: "`note_recipients` does not exist; the function is `release_note_recipients`"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:206"
  - id: F039
    severity: note
    category: documentation
    summary: "The docs do not say a program note is for the program's own members"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:441"
  - id: F040
    severity: note
    category: documentation
    summary: "The store contract counts owner tables and record tables in two ways"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:276"
  - id: F041
    severity: note
    category: scope
    summary: "If 271 takes 017, more than the number changes"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:251"
  - id: F042
    severity: note
    category: decision-gap
    summary: "`rm --concept` with no program is undefined for a caller in several programs"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:184"
  - id: F043
    severity: note
    category: performance
    summary: "The new pair key drops an index that release notes use"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:137"
  - id: F044
    severity: note
    category: clock
    summary: "The new store functions take `now` from the caller"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:156"
  - id: F045
    severity: note
    category: nfr
    summary: "The answer deadline is not restated for the per-program reads"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:208"
  - id: F046
    severity: note
    category: risk
    summary: "A member in two programs now needs both concept checkouts on the run's machine"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:412"
  - id: F047
    severity: note
    category: consumer
    summary: "`status -j` counts each question once per program"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:226"
  - id: F048
    severity: note
    category: metadata
    summary: "The frontmatter date is ahead of today"
    location: "project-documents/user/slices/267-slice.members-in-several-programs.md:13"
---

# Review: slice — slice 267

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.9283 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 27 findings | $1.0259 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 28 → 25 findings | $0.0036 |

## Findings

### [CONCERN] Existing tests that the change breaks are not listed, and the design says they pass unchanged

Design line 262 says the registration, send, release, standing and answering tests "pass with only those fields changed." They do not. Each of these asserts behaviour the design removes or changes, and none appears in Test Cases or the Migration Plan:
- `tests/operations/test_add.py:188`: `add --program` on a registered member is refused `member_of_other_program`. D4 makes it a join.
- `tests/operations/test_rm.py:166-170`: members of two programs removed together are rejected. D4 (line 181) removes each from every program.
- `tests/operations/test_rm.py:174-178`: `rm NAME --program` on a member of another program expects `member_of_other_program`. D5 (line 198) makes it `not_a_member`.
- `tests/operations/test_rm.py:196-199`: a cross-program pair is refused. See the `rm --pair` finding below.
- `tests/operations/test_set_up_checks.py:77-84`: tests the check D5 deletes (line 192).
- `tests/store/test_programs.py:213`: expects the `StoreIntegrityError` that D3 deletes.
- `tests/store/test_schema.py:25-47` and `:104`: an exact table set that `memberships` makes fail.

Fix: name each test with its new expectation or its deletion, and add `test_schema.py` to the Migration Plan's list.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The "behaviour kept" claim is false, and existing tests pin the refusals it removes" (tests/operations/test_rm.py:169)

Line 262 says that where every member is in one program, every command keeps its result apart from the D7 fields. The design changes that. `add --program P` on a single-program member now joins instead of refusing (lines 177, 192, 268). `rm NAME --program P` for a non-member now returns `not_a_member` instead of `member_of_other_program` (line 198). A program note from outside the program is now refused (line 204). Existing assertions of `MEMBER_OF_OTHER_PROGRAM` at `tests/operations/test_add.py:188`, `test_rm.py:169,177,199` and `tests/operations/test_set_up_checks.py:84` fail on behaviour, not on field names. List them, and drop the claim.

### [CONCERN] Operator walkthrough: the migration-failure exit on an unjoined machine assumes a backup the start path never makes

Start (line 397) upgrades with `uv tool install --force amoeba-ai` and says an unjoined machine migrates on its next command. The backup is taken by `scripts/update_live.py update`, according to that script's header (lines 20-35), and `restore` needs that backup. So after a 017 that succeeds but is wrong, the named exit "`scripts/update_live.py restore` on a machine that is not joined" does not exist. A failed migration rolls back (`migrations.py:138-153`), so only a bad success needs an exit. Fix: take a backup before the local migration, or name an exit that exists.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A non-joined machine's migration has no backup on the path the operator is told to run" (project-documents/user/slices/267-slice.members-in-several-programs.md:397)

The operator's start is `uv tool install --force amoeba-ai`, after which a non-joined machine migrates on its next command (line 397). The only backup named is taken by `scripts/update_live.py update` (line 260), which is "the release's last step". The failure exit at line 403 uses `update_live.py restore`, which needs that backup. The project rule for migrations says a backup is taken first, with a restore path (AGENTS.md, Amoeba Design Rules). Make the operator path run `update_live.py update`, or say how a bad migration on such a machine is undone.

### [CONCERN] Proportionality: edge-case prose repeats Test Cases lines

These passages restate behaviour that the Test Cases section already pins. Cut each to its rule and point it at the Test Cases line:
- Lines 144-147 (readers treat the pairs as one, `changes` `consumed`, release note once) repeat Test Cases line 381.
- Line 198 repeats lines 375-376.
- Line 208 (shared concept files, the shared character budget, the missing concept naming its program) repeats lines 384-385. The character-budget sentence has no Test Case line, so add one or cut it.
- Lines 183-185 repeat line 380.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Prose duplicates test cases and restates project rules" (project-documents/user/slices/267-slice.members-in-several-programs.md:208)

Cut these, or reduce them to the test lines they duplicate:
- the reader rules in D2 (lines 144-147), which Test Cases line 381 already states;
- the shared character budget and dedupe prose in D6 (line 208), which lines 384-385 state;
- the SQL rule in D3 (line 164), which the repo rules already state;
- the last bullet of Special Considerations (line 442), which restates the rule on real use.

D7 presents the same members three ways (lines 226-231). Keep the one `status` already uses.

### [CONCERN] Raw SQL in tests names `members.program_id` outside the planned sweep

The Migration Plan (line 258) sweeps tests only through the shared seeding helpers. The mitigation (lines 419-420) greps `src/` and runs the store tests. Three test sites use the column directly at the current schema, and they fail when 017 lands with no compile error:
- `tests/hub/test_adopt_begin.py:80-85`: `INSERT INTO members (project_id, program_id, ...)`.
- `tests/mcp_server/test_message_tools.py:264-266` and `:281-283`: `SELECT program_id FROM members`.

`tests/store/test_schema_holds_no_mirrored_state.py:83` pins `members.program_id`. The "no file names `members.program_id`" requirement (line 330) covers only `src/`. Fix: extend that check to `tests/`, and list these sites.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D5 says nothing can raise `MEMBER_OF_OTHER_PROGRAM`, but `rm` raises it and picks its program from `Member.program_id`

Design line 192 deletes the check in `set_up_checks.py:80-88` and says "nothing can raise it." `rm.py:242` raises the same code, inside `_program_of` (lines 205-247). That function chooses one program from `stored.program_id`, found through `find_member_for_removal` (`caller.py:62-72`). `_remove_request` (lines 261-276) then sends a single `program`. D4 (line 185) keeps "rm works on one program" and D4 (line 181) removes `rm NAME` from every program, but the design never says what replaces `_program_of` and `_remove_request` for a member in several programs. D3 also lists no store read that returns a pair's programs, which D4 (line 183) needs. Fix: name the rewritten functions and the pair-program read, and remove the "nothing can raise it" sentence.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `rm --pair` "as today" is wrong for a cross-program pair, and `rm --concept` with no program is ambiguous

Design line 183 says a pair in no program gives `unchanged`, "as today." Today a pair whose members are in different programs is refused `member_of_other_program` (`test_rm.py:196-199`, `rm.py:235-246`). The design changes that to `unchanged` without saying so. Line 184 says `rm --concept` with no `--program` means the program "by rule 3 or 4." Rule 4 (line 174) names no program and refuses only `add`'s `--depends-on` and `--concept`, so an operator cannot tell whether `rm --concept` on a multi-program member is refused. Fix: state the cross-program change, and state the `rm --concept` result under rule 4.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The sender refusal `not_in_program` refuses a call that works today, and its justification is false

Line 441 says `docs/program-rules.md` and the `send` tool description already make a program note "for the program's own members." They do not. `program-rules.md` has no such sentence. The tool description (`src/amoeba/mcp/message_tools.py:61-69`) says "for every other member of that program," and `cli-contract.md:1187` says it "reaches the program's active members except the sender." `send_note.py:79-97` has no sender check, so a member of Q can send a note to P today. The plan (line 222) lists the sender rule, but the architecture's "Daily use does not change... results stay as they are" (line 40) is not amended for it. Fix: remove the false justification, then either record the exception against line 40 or drop the refusal. Also, `not_in_program` is already the value of `HereKind.NOT_IN_PROGRAM` (`status_models.py:280`), with a different meaning. Pick a distinct string.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Rule 5 changes 261 D7 step 3 without saying so

261 D7 step 3 (line 303) registers a removed member "in the program it was in unless `--program` says otherwise," so `--program` replaces. Rule 5 here returns the member to every program its rows name, and `--program` joins one more. The design cites 261 step 3 as its source. Fix: state that rule 5 overrides 261 D7 step 3, and say what changes in 261.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `members` rebuild keeps columns by name only, so `COLLATE NOCASE` on `name` can be lost, and nothing would catch it

`members.name` is declared `TEXT COLLATE NOCASE` (012 line 15), and name lookup depends on it ("in any case," `caller.py:54`). Line 247 says to rebuild with "every current column but `program_id`." The Risk mitigation (line 419) compares only index and trigger names. A rebuilt column without the collation would stop a name typed in another case from matching. `dependency_pairs` (line 246) gets no column list at all, so its `owner_id` column (011 line 71), its `consumed` CHECK and its `provider_id <> consumer_id` CHECK are unspecified. Fix: specify the DDL for both tables, and add a Test Cases line: a name typed in another case is found after 017.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Operator walkthrough: the door bump's consequences are missing

The architecture's upgrade walkthrough (260 lines 272-276) lists what a door change does. Old one-shot calls refuse. An open session's old `amoeba-mcp` returns the message until restarted. A pause hook on a machine not yet upgraded fails, and its run shows as "a paused run with no record," with the command to handle it. The design bumps the door (D8, line 237), but its walkthrough covers only the session case, and it does not say the hub is upgraded before its clients. Fix: add the pause-hook failure with its exit, and state the order (hub first, then each machine).

Reviewer: haiku-xhigh, run 1

### [CONCERN] A mistyped `--program` on the join path creates a program nothing can delete

Line 177 says `add --program ID` on a registered member creates ID "as today" if it does not exist. Today that join is refused, so a typo now silently creates an empty program. Line 408 says an empty program stays, and no command deletes it. AGENTS.md's "every state has an exit" rule is not met. Fix: refuse an unknown program on the join path with `unknown_program_problem` (`reject_codes.py`, already used by `send` at `send_note.py:86`), and either name an exit for an empty program or state why it is bounded.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The doc scope leaves out the error codes the docs name

Line 53 limits doc changes to "where it names a changed field," but error codes are not fields. `docs/cli-contract.md:203` and `:242-244` name `member_of_other_program`, and the rejection vocabulary (lines 1131-1142) has neither `program_required` nor `not_in_program`. Success criterion line 335 requires the four documents to match the code, which this scope does not reach. Fix: list the vocabulary and `add`/`rm` text in `cli-contract.md`, and add a criterion that no document names `member_of_other_program`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A removed member's rows are defined two conflicting ways, so the revival test cannot pass

`rm NAME` with no `--program` (line 181) removes the member "from every program". Leaving a program deletes that program's row (lines 157, 195), and only the last row stays (line 196). So a member in P and Q that is removed keeps only Q. D1 says a removed member "keeps its rows" (line 134), and the test at line 373 expects it to come back "in both". Decide whether whole-member removal keeps every row. If it does, removal must not run `leave_program` per program, and the test line must match the rule.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Existing tests that pin counts and the 269 JSON captures are not listed

These fail once `memberships` is a record table or D7 renames a field:
- `test_store_tables.py:59` asserts `len(RECORD_TABLES) == 12`.
- `tests/store/test_acting_machine.py:44-47` holds a hardcoded `RECORD_TABLES` tuple, used at lines 189 and 192-208.
- `tests/test_json_unchanged_269.py` (lines 35-66) compares captured `-j` documents for `status` and the list subjects. D7 changes `program` to `programs` in those documents.

Line 332 says only the STORE_TABLES tests need covering. Name these tests and say the 269 baselines are recaptured.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Implementation step 1 cannot leave the suite passing

Step 1 (line 428) adds migration 017, which drops `members.program_id`. The store's member SQL still selects it (`src/amoeba/store/sql.py:57-64`), so store tests fail as soon as step 1 lands. Line 436 says steps 1 and 2 "must land together", which contradicts "Each step leaves the suite passing" in the same paragraph. Merge steps 1 and 2, or state the order.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The quoted change line cannot be printed from the change model

`Change.line` is `verb subject detail` (`set_up_models.py:173-175`). A record with `ChangeSubject.MEMBERSHIP` (line 191) would print `added membership lint to program trading`. The design quotes `added lint to program trading` at lines 191, 355 and 362. Either give the record a subject that prints as "program", or change the rendering, and say which.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The walkthrough names a member the fixture does not have

The fixture's `lint` member is named `linter` (`tests/readable_home.py:65`, checkout `repos/linter`). So `list members` prints `linter` where line 354 expects `lint`. The quoted outputs at lines 355, 362 and the `lint` rows are wrong. `--project lint` works only because `find_member` falls back to the id (`src/amoeba/operations/caller.py:53-59`). Step 5 runs `inbox` "in the lint checkout", but no step gives that path or a `cd`. Step 8 says "With `--program trading` it is added" without running it, so step 9's "no longer has the pair" has no pair to remove. Fix the fixture reference, the path and the outputs, and make step 8 a real step.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An adopted laptop's store is migrated during adoption, so `leave` returns a store the previous release cannot open

The local opener runs `Store.open`, which migrates (`local_store.py:101-115`), and adoption opens the store through it. After 267, the copy that `amoeba leave` restores is at schema 17. The previous release refuses it, as the design's own test line 391 and `src/amoeba/store/migrations.py:102-108` show. Lines 403 and 405 give no way back to the previous release for an adopted laptop. Say so, or stop adoption from migrating the set-aside copy.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A program left with no members has no exit

Line 408 defers the empty program: it "stays, with no command that deletes it... outside this slice." The project's design rules say every state has an exit and that nothing is deferred to a later slice (AGENTS.md, Amoeba Design Rules). The state predates this slice, but the rule has no exception for old states. Give it an exit in this slice, or record why it is bounded.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The size criterion cannot hold for files the design edits

Line 334 requires files to stay inside the size guide. These files are already over ~300 lines and the design changes them: `src/amoeba/store/sql.py` 519, `operations/steps/models_pause.py` 375, `operations/set_up_resolve.py` 338, `operations/status.py` 332, `operations/set_up_models.py` 319, `operations/status_models.py` 315, `store/programs.py` 313, `operations/add_member.py` 307. Line 89 moves only the new membership code into new modules. Name the splits, or drop the criterion for these files.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The consumer inventory has the wrong count and omits callers

Line 258 says the member's program is read in 23 source files, "the table names them". The table names 40 existing source files (lines 80-87). A grep for program reads in `src/amoeba` finds 43. Missing from the table are `cli/render/listing.py` (`covered_program(view.programs)`), `cli/render/dispatch.py` (`render_members(program=...)`), `operations/status.py:241` (a member-to-one-program map), and `cli/render/table.py`, which slice 269 says 267 changes (269 slice, line 309). The plan's risk line says "about 150 references in 26 files". Reconcile the counts and add the missing files.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D7 renames results that the architecture says stay as they are

The architecture's first design goal says "The operations, their names and their results stay as they are", with bare `list` as the only named exception (arch line 40). D7 renames `program` in `HereEntry`, `MemberRow`, `WorkingDirectoryMember`, `DecisionsRecord`, `SettledEntry` and `ClosedNowEntry`. D4 and D5 add refusals (`program_required`, `not_in_program`). Amend that goal in the architecture, or carve 267 out, before building.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Status text drops the per-program view the plan asks for

Plan 267 (line 223) says `list` and `status` "show a member under each of its programs". D7 says `status` text "prints each member's rows once", with the programs in one cell, and adds a counting rule ("What needs you counts a question once"). Keep the per-program grouping `status` already has (`src/amoeba/operations/status_models.py:235-237`), or record the change with the Project Manager.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The dependency list omits 269, and the integration criteria need 263 and 264

The frontmatter (lines 6-9) and Prerequisites (line 65) list 260, 261 and 266. The design builds on 269: its Program column (269 slice line 59), the `list dependencies` table (269 line 130), and its Consumes section (line 310). The integration criteria (lines 339-340) need the two-machine fixture and adoption, which are 263 and 264. The plan entry lists only 260 and 261, so this is an omission, not a contradiction. Add 263, 264 and 269.

Reviewer: haiku-xhigh, run 2

### [CONCERN] MCP tool inputs change, which the design says they do not

Line 272 says MCP tool inputs are unchanged. The MCP `add` tool takes `AddRequest` (`src/amoeba/mcp/tools.py:50`), and `AddRequest.bulk` is a `SetUpRequest` (`src/amoeba/operations/add.py:60`). D5 makes `SetUpRequest.program` optional and adds `remove.memberships`, so the add tool's schema changes. The change is additive, but `docs/mcp-server.md` has to say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough: the fixture's lint member is named `linter`

`MEMBER_NAMES` gives lint the name `linter` (`readable_home.py:65`), and `insert_member` stores it (line 224). The commands still work with `lint`, because `find_member` accepts ids. But the expected output `added lint to program trading` (line 355), the `lint` rows (lines 356 and 362) and `removed lint from program trading` (line 362) would print `linter`, since the change detail is `member.name` (`set_up.py:156`). Line 357 calls `status -j .here` "unchanged," but D7 renames that field to `programs`. Fix: use `linter` in the expected text, and correct line 357.

Reviewer: haiku-xhigh, run 1

### [NOTE] The component table omits `cli/render/table.py`

269 says "267 changes the Program column through" `cli/render/table.py` (269 line 309), and that file exists. The table lists `here.py`, `scope.py`, `registry.py` and `registration.py` but not `table.py`. Fix: add it, or say the change is in `registry.py`.

Reviewer: haiku-xhigh, run 1

### [NOTE] "23 source files" does not match the code

`grep program_id` over `src/amoeba` finds 25 non-schema `.py` files, all of which the table names. The table names about 38 files, and the plan (`260-slices` line 238) says 26. Fix: state one count and the grep that produced it.

Reviewer: haiku-xhigh, run 1

### [NOTE] `note_recipients` is `release_note_recipients`

Line 206 names `note_recipients`. The function is `release_note_recipients`. Its loop returns one entry per pair (`release_notes.py:92-94`), so the "once per consumer" change is needed. Fix: use the real name.

Reviewer: haiku-xhigh, run 1

### [NOTE] 269 is a prerequisite and is missing from the dependencies

The design consumes 269's Program column and status layout (line 310) and changes them, but Prerequisites (line 65) and the frontmatter (lines 6-9) omit 269. 269's own frontmatter lists 267 (269 line 9). Fix: add 269 to Prerequisites and reconcile the two frontmatters.

Reviewer: haiku-xhigh, run 1

### [NOTE] The 271 overlap claim and "nothing else changes" are wrong

The plan says 271 "is next" (`260-slices` line 348). 271 adds `--said` to `send` (plan line 342), a table and its migration, a config key, and a record table. So line 311 ("does not overlap") is wrong for `send`, the store contract and the record count. Line 251 says that if 271 takes 017, "nothing else changes," but the schema_16 fixture and the store-contract count (line 276) change too.

Reviewer: haiku-xhigh, run 1

### [NOTE] `status -j` repeats runs, questions and messages under each program

In JSON, the member and its runs, questions and messages appear once per program, so a consumer that counts or sums double counts. The plan (line 223) asks for the member under each program, so the repetition is intended. State it as the JSON contract, and say which counts are per program.

Reviewer: haiku-xhigh, run 1

### [NOTE] A migration failure has no Test Case line

Line 249 relies on `migrate`'s rollback for a destructive rebuild. Add a Test Cases line: a migration whose `foreign_key_check` fails leaves the store at 16 with every row. If `tests/store/test_migrations.py` already covers the rollback, cite it.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Files stay inside the size guide" cannot hold as written

`store/sql.py` is already 519 lines and `store/programs.py` 313, against a guide of about 300. The design adds code to `rm.py` and `set_up_*`. Say which files are already over and are left as they are.

Reviewer: haiku-xhigh, run 1

### [NOTE] The store contract's owner paragraph and "thirteen" will not match

`docs/store-contract.md:461-471` lists `sessions` among the record tables with `owner_id` and leaves out `checkouts`. `STORE_TABLES` has 12 RECORD tables (`adoption.py:39-61`), so line 276's "thirteen record tables" follows `STORE_TABLES`, but it would sit beside that paragraph. `memberships.owner_id` also belongs under the `ownership` group (`test_schema_holds_no_mirrored_state.py:193-237`), not `membership`. State which count, and where.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Provides to 320" names a slice with no entry

320 has no slice doc, and the plan mentions it only in passing (lines 117 and 260). The contract cannot be checked. Mark it provisional.

Reviewer: haiku-xhigh, run 1

### [NOTE] The frontmatter date is in the future

`dateUpdated: 20261214` is after today's date, 2026-12-13.

Reviewer: haiku-xhigh, run 1

### [NOTE] `note_recipients` does not exist; the function is `release_note_recipients`

The function is `release_note_recipients` (`src/amoeba/operations/release_notes.py:62`). It returns one consumer per pair (lines 92-94), so a consumer with two pairs appears twice. That is the change D2 asks for. Name the function that changes.

Reviewer: haiku-xhigh, run 2

### [NOTE] The docs do not say a program note is for the program's own members

Special Considerations says `docs/program-rules.md` and the `send` tool description already say this. They do not. `docs/cli-contract.md:1187-1188` says a note reaches the program's members except the sender, with no rule about who may send. The doc change is needed and is in scope, but the claim that it exists is wrong.

Reviewer: haiku-xhigh, run 2

### [NOTE] The store contract counts owner tables and record tables in two ways

`docs/store-contract.md:461-471` says "the twelve tables that hold records", then "the owner is on thirteen tables" (it counts `checkouts`). STORE_TABLES has 12 record tables today, and line 276 says "thirteen record tables". Pick one count and state the definition in the contract.

Reviewer: haiku-xhigh, run 2

### [NOTE] If 271 takes 017, more than the number changes

Line 251 says "nothing else changes". The fixture `schema_16.py`, `test_migration_017.py`, `EXPECTED_SCHEMA_VERSION`, the schema-17 refusal test (line 391) and the walkthrough all carry the number. Line 311 says 271 "does not overlap", but the plan has 271 as the next slice (plan line 348).

Reviewer: haiku-xhigh, run 2

### [NOTE] `rm --concept` with no program is undefined for a caller in several programs

Line 184 says the program comes "by rule 3 or 4". Rule 4 names no program. D5 (line 190) would refuse the call with `program_required`, but D4 should say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] The new pair key drops an index that release notes use

The old primary key `(provider_id, consumer_id)` served `pairs_provided_by` (`src/amoeba/store/sql.py:167-169`), which release notes read. The new key `(program_id, provider_id, consumer_id)` does not. The store is small, so say so, or add an index on `provider_id`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The new store functions take `now` from the caller

`add_membership` and `leave_program` take `now` as a parameter. Architecture line 66 says a hub call never takes the time from the client, and line 307 names this pattern for removal. Say that the hub's engine supplies it (`src/amoeba/operations/set_up.py:207`).

Reviewer: haiku-xhigh, run 2

### [NOTE] The answer deadline is not restated for the per-program reads

The architecture requires an `answer` to fit inside the MCP call deadline (arch line 129). D6 adds one read per program on the answer path. Restate the target, or say the reads stay within it.

Reviewer: haiku-xhigh, run 2

### [NOTE] A member in two programs now needs both concept checkouts on the run's machine

A missing concept checkout declines the run (line 208; Test Cases line 385). That is a new decline for a member that worked before, and the Technical Risks section does not list it.

Reviewer: haiku-xhigh, run 2

### [NOTE] `status -j` counts each question once per program

`status -j` lists runs, questions and messages under each program. Only the text output counts a question once (line 227). A JSON consumer that sums across programs counts it twice.

Reviewer: haiku-xhigh, run 2

### [NOTE] The frontmatter date is ahead of today

`dateUpdated: 20261214`; today is 2026-12-13.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 27561 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 169
- Tokens — prompt / cached / cache write / completion / reasoning: 13729489 / 13090835 / 638516 / 372719 / not computed
- Duration: 1640.8 s
- Cost: $1.96
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Resolved 20261213 in `267-slice.members-in-several-programs.md`, with matching edits to `260-arch.the-hub.md` and `260-slices.the-hub.md`. No issue was filed and nothing was deferred.

- F001 (tests the change breaks): Decided. The "pass unchanged" claim is removed. The Migration Plan has a table of each existing test and its new expectation, and a bullet saying what changes on a single-program store.
- F002 (no backup on an unjoined machine): Decided. The walkthrough's Start updates an unjoined machine with `scripts/update_live.py update`, which backs up first. A failed migration rolls back and needs no restore. A new "Going back a release" bullet says which machines have a backup and which do not.
- F003 (prose repeats Test Cases): Applied. The reader rules in D2, the edge prose in D5 and D6, the SQL-rule bullet in D3 and the last Special Considerations bullet are cut. Test Cases gains the character-budget line.
- F004 (raw SQL in tests): Applied. The Migration Plan lists the four test sites, and the grep criterion covers `tests/` as well as `src/`.
- F005 (`rm` raises the code and picks the program): Decided. D4 names the replacement of `rm._program_of` and `_remove_request` and each case it builds, D3 adds `programs_of_pair`, and D5 deletes the code with both places that raise it.
- F006 (`rm --pair` across programs, `rm --concept`): Decided. D4 states that a pair whose members share no program is now `unchanged`, and that `rm --concept` with no program on a member in several is `program_required`. One Test Cases line each.
- F007 (sender refusal): Decided. The refusal stays, because the slice plan asks for it. The false justification is removed, the code is renamed `sender_not_in_program`, the architecture's "Daily use does not change" goal is amended to name it, and the three documents gain the sentence.
- F008 (rule 5 against 261 D7 step 3): Decided. Rule 5 now keeps 261's step: with `--program` the returning member is in that program only. The one extension, several old programs when no `--program` is given, is stated. 261 is not changed.
- F009 (`COLLATE NOCASE` and unspecified DDL): Applied. D9 gives the full DDL of both rebuilt tables, read from a schema-16 store. The migration test compares the definitions, and Test Cases has the other-case name line.
- F010 (door bump consequences): Applied. The walkthrough states the order (hub first, then each machine) and what a one-shot call, an open session and a pause hook do on a machine still behind, with the exit.
- F011 (typo makes a program): Decided. `add --program` on a registered member refuses an unknown program with `unknown_program` and the known ids. State Management says why an empty program is bounded. The plan entry is edited.
- F012 (error codes in the docs): Applied. The scope lists the `cli-contract.md` sections and code lists, and a criterion says no document names `member_of_other_program`.
- F013 (removed member's rows): Decided. Removing a member whole deletes no membership row; `leave_program` is only for a member that stays in another program. State Management, D1, D3 and D5 say so, with a Test Cases line.
- F014 (count pins and 269 captures): Applied. `test_store_tables.py`, `test_acting_machine.py` and `test_json_unchanged_269.py` are in the Migration Plan table, the last as recaptured.
- F015 (step 1 cannot pass): Applied. Steps 1 and 2 are merged into one store step.
- F016 (change line): Decided. The record's detail is `NAME in program ID`, so the model prints `added membership NAME in program ID` and `removed membership NAME in program ID`. Every quoted line is changed.
- F017 (walkthrough fixture): Applied. The walkthrough uses `linter` and its checkout path, step 5 has its `cd`, the pair is added in its own step, and a step shows the unknown-program refusal.
- F018 (adopted laptop after `leave`): Decided. The walkthrough says a handed-over store that was migrated stays on this release or a later one, as with every earlier migration. No code is added.
- F019 (empty program): Decided. No delete command is added. State Management records why it is bounded, and F011 closes the new way of making one.
- F020 (size criterion): Decided. The criterion applies to new files and functions. Component Structure lists the eight files already over the guide, which are left as they are.
- F021 (inventory): Applied. The wrong count is removed, the table is named as the inventory, and `cli/render/listing.py`, `dispatch.py` and `table.py` are added. The plan's risk line is corrected.
- F022 (renamed results against the architecture): Applied. The architecture's goal is amended to name 267's changes, and D7 points at it.
- F023 (status text per program): Decided. `status` keeps its per-program grouping in text and in `-j`. The one-row-per-member rule and the count-once rule are removed.
- F024 (dependencies): Applied. 263, 264 and 269 are in the frontmatter, Prerequisites and the plan entry.
- F025 (MCP inputs): Applied. API Contracts says the `add` tool's `bulk` schema gains an optional `program` and `remove.memberships`, and that `docs/mcp-server.md` says so.
- F026 (note, `linter`): Corrected with F017. The `status -j` step now shows the renamed field.
- F027 (note, `table.py`): Corrected with F021.
- F028 (note, "23 source files"): Corrected with F021. The count is removed.
- F029 (note, function name): Corrected to `release_note_recipients`.
- F030 (note, 269 missing): Corrected with F024.
- F031 (note, 271 overlap): Corrected. Integration Points says what both slices touch, and D9 lists everything that carries the number.
- F032 (note, `status -j` repetition): No separate change. D7 now states the repetition and that counts are per program, from F023.
- F033 (note, migration failure test line): No change. A note, and it asks for added material.
- F034 (note, size guide): Corrected with F020.
- F035 (note, store contract counts): Corrected. The text no longer says "thirteen record tables carry `owner_id`". It says the counts follow `STORE_TABLES`, and puts `memberships.owner_id` under the ownership group.
- F036 (note, 320): Corrected. Marked provisional.
- F037 (note, date): Corrected. `dateUpdated` is 20261213.
- F038 (note, function name): Same as F029.
- F039 (note, false claim about the docs): Corrected with F007. The claim is removed and the sentence is listed as a doc change.
- F040 (note, store contract counts): Same as F035.
- F041 (note, 271 and the number): Same as F031.
- F042 (note, `rm --concept`): Resolved with F006.
- F043 (note, pair index): No change. A note asking for added material; the store is small.
- F044 (note, `now` from the caller): No change. The engine on the hub supplies it, as it does for removal today.
- F045 (note, answer deadline): No change. A note asking for added material.
- F046 (note, both concept checkouts): No change. The case has its Test Cases line.
- F047 (note, question counted per program): Same as F032.
- F048 (note, date): Same as F037.
