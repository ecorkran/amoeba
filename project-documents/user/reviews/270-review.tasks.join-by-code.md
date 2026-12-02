---
docType: review
layer: project
reviewType: tasks
slice: join-by-code
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/270-tasks.join-by-code.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 650ccbfc69cd2df38ddc62644f2e8937992032b1
reviewedBlob: 8088e3836946566133e6e2a04025eb8e7856a9bd
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/270-tasks.join-by-code.md"
    chars: 36810
    sha256: c97f4729b056eab4bb42a0fb1f40cadf9f36820739c303527c888320346ea4fa
    whole: true
  - key: against
    path: "project-documents/user/slices/270-slice.join-by-code.md"
    chars: 41878
    sha256: f9b93625dbe76101ebb4013b36f9b26add51bfa9b29c02b21318b2e42b144329
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/wire/address.py"
  - "src/amoeba/wire/fingerprint.py"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/client/errors.py"
  - "src/amoeba/client/call.py"
  - "tests/client/test_session_headers.py"
  - "tests/hub/test_door_client.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/sql_machines.py"
  - "src/amoeba/hub/admin.py"
  - "src/amoeba/cli/hub_commands.py"
  - "tests/cli/render/test_machines.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/hub/hub_log.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/wire/join_line.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/wiring_adopt.py"
  - "src/amoeba/cli/join_command.py"
  - "scripts/hub_setup.py"
  - "tests/hub/join_support.py"
  - "tests/hub/in_process_hub.py"
  - "tests/test_ci_gates_load.py"
  - "src/amoeba/store/migrations.py"
  - "tests/store/schema_14.py"
  - "src/amoeba/hub/calls.py"
  - "project-documents/user/architecture/260-arch.the-hub.md"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/operations/name_by_id.py"
  - "tests/hub/test_access.py"
  - "tests/scripts/test_hub_setup.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/hub/adoption_load.py"
  - "tests/test_contract_docs.py"
  - "docs/store-contract.md"
  - "tests/store/test_migration_014.py"
  - "src/amoeba/client/adopt.py"
  - "src/amoeba/hub/adoption.py"
searches:
  - "list_files src/amoeba/wire/*.py in ."
  - "list_files src/amoeba/store/**/*.sql in ."
  - "list_files src/amoeba/client/*.py in ."
  - "list_files src/amoeba/hub/*.py in ."
  - "list_files src/amoeba/cli/*.py in ."
  - "list_files src/amoeba/store/*.py in ."
  - "list_files src/amoeba/*.py in ."
  - "list_files src/amoeba/operations/*.py in ."
  - "grep EXPECTED_SCHEMA_VERSION|^DOOR_VERSION|class RefusalCode|REFUSAL_STATUS|def split_address|def parse_join_line|def format_join_line|class JoinError|class JoinLine|def normalize_fingerprint|def fingerprint|def is_machine_name|def done_reply|def parse_reply|class DoneReply|CALL_PATH_PREFIX|ADOPT_UPLOAD_\u2026 in src/amoeba"
  - "grep invite_machine|SET_TOKEN_HASH|INSERT_MACHINE_NO_TOKEN|SELECT_MACHINES|hash_token|def list_machines|def remove_machine|def the_owner|class MachineRow in src"
  - "grep invite_machine in tests"
  - "grep JoinError|JoinLine|parse_join_line|format_join_line|join_line|normalize_fingerprint|line_for in src scripts tests"
  - "grep JoinError|JoinLine|parse_join_line|format_join_line|join_line|normalize_fingerprint|line_for in ."
  - "grep JoinError|JoinLine|parse_join_line|format_join_line|join_line|normalize_fingerprint|line_for in src"
  - "grep JoinError|JoinLine|parse_join_line|format_join_line|join_line|normalize_fingerprint|line_for in tests"
  - "grep join_line|JoinError|normalize_fingerprint|JOIN_COMMAND|join <line>|adopt <line>|<line>|join line in scripts"
  - "list_files tests/**/{test_fingerprint,test_join_line,test_address,test_protocol,test_hub_log,test_hub_config,test_admin,test_join,test_adopt,test_trust,test_exchange,test_adoption_load,test_hub_setup,test_terminal_errors,test_door_load,test_no_cf_under_write_lock,test_machines,test_times,test_migration_014,tes\u2026 in ."
  - "list_files tests/**/{schema_14,schema_15,start_support,join_support,call_support,in_process_hub,tls_server,adopt_support,two_homes,ways,lock_probe,join_relay,join_support,hub_fixture,work_support,store_open,readable_baseline,stand_in}*.py in ."
  - "list_files **/hub.yaml.example in ."
  - "list_files **/{compose.example.yaml,hub-setup.md,cli-contract.md,config-contract.md,store-contract.md,260-arch.the-hub.md,260-slices.the-hub.md,README.md} in ."
  - "list_files tests/fixtures/**/* in ."
  - "grep result_of_reply|certificate_error|_attempt\\b|_unreachable|_refusal\\b|NoReplyError|pinned_context in tests"
  - "grep from amoeba\\.store\\.machines import|invite_machine\\b in tests"
  - "grep MachineRow|list_machines|SELECT_MACHINES|machines\\(|admin\\.machines|code:|token:  in tests"
  - "grep MachineRow\\(|TOKEN_BYTES|from amoeba\\.hub\\.admin import|admin\\.machines|\\bmachines\\(|Invited\\(|invite\\( in tests"
  - "grep def _check_without_store|door_version|Amoeba door|upgrade|loading|def handle_call|def _run|with _CALL_ORDER|class CallRequest|def _malformed|MALFORMED_CALL in src/amoeba/hub/calls.py"
  - "grep create_app\\(|refusal_line\\(|\\.refuse\\(|for_exception\\( in src"
  - "grep create_app\\(|refusal_line\\(|from amoeba\\.hub\\.calls import|_CALL_ORDER|CALL_ORDER in tests"
  - "grep error: |def _run|except OPERATIONAL|OPERATIONAL_ERRORS|EXIT_OPERATIONAL|__notes__|add_note in src/amoeba/cli/main.py"
  - "grep join|line|--id|--code|address|parser\\.add_argument|nargs in src/amoeba/cli/adopt_command.py"
  - "grep def invite|invite|join|line in scripts/hub_setup.py"
  - "grep join_line|join line|invite|--invite in tests/scripts"
  - "grep def write_hub_yaml|address: |bind:|backups_kept|hub_log_max|def invite|def join|tokens|def __init__|invite -j|\"join\"|\\\"-j\\\"|token|hash_token|machine_for_token in tests/hub_fixture.py"
  - "grep def test_|hub.yaml|store-contract|config-contract|machines|PRAGMA|table_info|column in tests/test_contract_docs.py"
  - "grep \\b15\\b|== 15|EXPECTED_SCHEMA_VERSION|read_schema_version|schema_14|schema_version in tests"
  - "grep pytest|tests/load|load|markers|addopts|testpaths|ignore|deselect in .github"
  - "grep \\[tool\\.pytest|addopts|testpaths|markers|ignore|norecursedirs|\\[tool\\.ruff|\\[tool\\.pyright|typeCheckingMode|version = |^version in pyproject.toml"
  - "grep MAX_CALL_SECONDS|CLIENTS|range\\(16\\)|16|def test_|invite|join|line_for|write_lock_is_held in tests/load/test_door_load.py"
  - "grep write_hub_yaml|\"backup_hours\"|hub_logs_kept|hub_log_max_bytes|backups_kept in tests"
  - "grep def write_lock_is_held|def build_rig|def machine_with_token|def write_hub_yaml|def line_for|def machine\\( in tests"
  - "grep join <line>|adopt <line>|join '<line>'|join line|join_line|<line>|amoeba join|amoeba adopt in src/amoeba"
  - "grep join|line|fingerprint|JoinError in src/amoeba/wire/__init__.py"
  - "grep join|Join|line|fingerprint|adopt in tests/test_import_boundaries.py"
  - "grep join|line|invite|fingerprint in tests/test_contract_docs.py"
  - "grep join line|join <line>|invite_minutes|join by code|join-by-code|270|amend in project-documents/user/architecture"
  - "grep join line|join <line>|<line>|join_line in project-documents/user/architecture/260-arch.the-hub.md"
  - "grep join line|join <line>|<line>|join_line|JoinError|fingerprint|invite_minutes|upgrade in docs"
  - "grep join line|join <line>|<line>|join_line|hub.yaml.example|address in README.md"
  - "grep join line|join <line>|<line>|join_line in docs/hub-setup.md"
  - "grep SELECT_HUB_MACHINES|INSERT_HUB_MACHINE|RENAME_LOCAL_MACHINE|class HubMachine|def read_hub_machines|def values|def pinned_context|def fetch_certificate|WAYS_ON|result_of_reply|certificate_error|def _attempt|def upload|def not_empty_message|JOIN_AGAIN_ADVICE in src/amoeba"
  - "grep len\\(RefusalCode\\)|REFUSAL_STATUS|== 10|== 11|RefusalCode\\) in tests/wire/test_protocol.py"
  - "grep normalize_fingerprint|fingerprint\\( in tests"
  - "grep . in src/amoeba/wire/protocol.py"
  - "grep def open\\b|def read\\(|def write\\(|BEGIN|_refuse_if_closed|def _refuse|LocalStoreClosedError|loading|busy_timeout|journal_mode in src/amoeba/store/store.py"
  - "grep ^#+ .*machines|`machines`|backups_kept|backup_hours|hub\\.yaml in docs"
  - "grep def _example|\"[a-z_]+\": |_EXAMPLE|keys|nine|eight in tests/hub/test_hub_config.py"
  - "grep XDG_|AMOEBA_HOME|environ|expanduser|Path\\.home|HOME in src/amoeba/config/home.py"
  - "grep OPERATIONAL_ERRORS|HubRefusedError|HubUnreachableError|HubCertificateError|ClientFileError|UploadSourceError|JoinError|AdoptStoreError in src/amoeba/wiring.py"
  - "grep ^ in src/amoeba/wire/protocol.py"
  - "grep slice 26[89]|268|269 in .git/logs/HEAD"
  - "grep AMOEBA_HOME|HOME=|XDG in tests/cli/test_terminal_errors.py"
  - "grep merge: slice 26[0-9] in .git/logs/HEAD"
  - "grep (slice 26[0-9]|26[0-9]-slice|26[89]\\.) in .git/logs/HEAD"
  - "grep RefusalCode|every refusal|refusal code in tests"
  - "grep JoinError|join_line|parse_join_line|JoinLine|def test_ in tests/wire/test_address.py"
  - "grep JoinError|join_line|parse_join_line|format_join_line|JoinLine|normalize_fingerprint in /Users/manta/source/repos/manta/amoeba"
  - "grep invite_machine in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/schema/*.sql in /Users/manta/source/repos/manta/amoeba/src"
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*[:=]|hub\\.yaml\\.example in /Users/manta/source/repos/manta/amoeba"
  - "grep JoinError|join_line|parse_join_line|format_join_line|JoinLine|normalize_fingerprint in /Users/manta/source/repos/manta/amoeba/src"
  - "grep JoinError|join_line|parse_join_line|format_join_line|JoinLine|normalize_fingerprint in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep join_line|JoinError|parse_join_line|format_join_line|normalize_fingerprint in /Users/manta/source/repos/manta/amoeba/scripts"
  - "list_files project-documents/user/architecture/*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep invite|join in /Users/manta/source/repos/manta/amoeba/scripts/hub_setup.py"
  - "list_files tests/**/test_hub_setup*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/{test_fingerprint,test_join_code,test_exchange,test_join_exchange,test_machine_invites,test_migration_016,test_trust,test_adoption_load,test_terminal_errors,test_door_load,test_no_cf_under_write_lock,test_hub_log,test_protocol,test_hub_config,test_times,test_admin,test_join,test_adopt,test_\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/{schema_14,schema_15,tls_server,in_process_hub,call_support,join_support,join_relay,start_support,adopt_support,two_homes,ways,lock_probe,hub_fixture,store_open,readable_baseline}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/admin.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    [a-z_]+:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/machines.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    [a-z_]+:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_machines.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    [a-z_]+:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/app.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    def |^    [A-Z_]+ =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/hub_log.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/call_refusals.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/fingerprint.py"
  - "grep read_hub_machines|SELECT_HUB_MACHINES|RENAME_LOCAL_MACHINE|INSERT_HUB_MACHINE|_CALL_ORDER|CALL_ORDER in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|^    def |raise |except |certificate_error|result_of_reply|_unreachable|_refusal in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/call.py"
  - "grep certificate_error|result_of_reply|_attempt|NoReply|send\\( in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/client/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep result_of_reply|certificate_error|_unreachable|_refusal\\(|_version_mismatch|pinned_context|fetch_certificate in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep except |error: |def _run|exit|return [0-9]|OPERATION|USAGE|_ERRORS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/main.py"
  - "grep between=|between\\)|def between|\\.join\\(|adopt\\(|client_join|wiring_door\\.join|wiring_adopt\\.adopt in /Users/manta/source/repos/manta/amoeba"
  - "grep len\\(RefusalCode\\)|REFUSAL_STATUS|create_app\\(|refusal_line\\(|EXPECTED_SCHEMA_VERSION|== 15|== 14|nine|eight keys|= 8$|== 8\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_|store-contract|config-contract|hub\\.yaml|machines|migration|015|EXPECTED in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep 015|EXPECTED_SCHEMA|schema version|machines` table|^#+ .*machines|token_hash in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep invite_machine|migrate_to|EXPECTED_SCHEMA|patch.setattr\\(migrations|schema_14|SCHEMA_FOURTEEN in /Users/manta/source/repos/manta/amoeba/tests/store/test_migration_014.py"
  - "grep invite_machine\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep join[_ ]line|<line>|adopt <line>|join <line>|\\bline\\b.*(join|adopt)|(join|adopt).*\\bline\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep join[_ ]line|<line>|JoinLine|parse_join_line in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep def build_rig|class HubRig|class InProcessHub|def write_hub_yaml|class FixtureHub|def invite\\(|def join\\(|def tokens|tokens:|def write_lock_is_held|def line_for|def code_for|DoorTimes|def __init__|def make_server|def serve_tls|class TlsServer|def start in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def |^class |^[A-Z_]+ *[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/times.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/trust.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/errors.py"
  - "grep load|pytest|uv run|markers|addopts|testpaths|norecurse|ignore in /Users/manta/source/repos/manta/amoeba"
  - "grep MAX_CALL_SECONDS|def test_|invite|join|hub\\.join|hub\\.invite in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_load.py"
  - "grep 270|join-by-code|join line|cut.off|recover|invite in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-arch.the-hub.md"
  - "list_files {docs/hub-setup.md,docs/cli-contract.md,docs/config-contract.md,README.md,docker/compose.example.yaml,src/amoeba/hub/hub.yaml.example,tests/hub/test_admin.py,tests/hub/test_join.py,tests/hub/test_adopt.py,tests/hub/test_adopt_cut_off.py,tests/hub/test_adoption_load.py,tests/client/test_*.py,tests/lo\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep MachineRow\\(|machine_with_token|code_for|store_schema|schema_15 in /Users/manta/source/repos/manta/amoeba"
  - "grep cut.off|killed|hub empty|amoeba hub empty|recover in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \"init\"|hub init|load_hub_config\\(|hub_file in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep amoeba\\.client|amoeba\\.hub|FORBIDDEN|forbidden|boundary in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep between|client_join\\.join|client\\.join\\.join|monkeypatch.*\\bjoin\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep join|invite|line|adopt in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep amoeba\\.(client|hub|store|wiring|cli|operations)|FORBIDDEN|PACKAGE|def test_|startswith|allowed|module in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep door version|raise|join line|amended 20261202 in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep ^version\\s*=|^__version__|0\\.2\\.1[0-9] in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
turns: 185
promptTokens: 12460396
cachedTokens: 11860605
cacheWriteTokens: 599651
completionTokens: 366764
durationSeconds: 1552.8
costUsd: 1.790699
runId: run-20261202-p5-ec636e9a
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: coverage
    summary: "7.1's grep success check cannot pass: stale join-line strings remain in files no task names"
    location: "src/amoeba/cli/hub_commands.py:71"
  - id: F002
    severity: concern
    category: coverage
    summary: "\"Nothing saved\" for the relay, the wrong hub proof and the certificate mismatch is never tested end to end"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:200"
  - id: F003
    severity: concern
    category: coverage
    summary: "`invite` on a hub without `invite_minutes` has no test"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:214"
  - id: F004
    severity: concern
    category: coverage
    summary: "The \"no token and no fingerprint\" criterion is not asserted for `scripts/hub_setup.py`"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:259"
  - id: F005
    severity: concern
    category: docs
    summary: "The bad-token message still tells the user to run `amoeba join` with no arguments"
    location: "src/amoeba/hub/calls.py:357"
  - id: F006
    severity: concern
    category: existing-code
    summary: "2.3 says to insert with `INSERT_MACHINE_NO_TOKEN`, which is also the local-machine insert"
    location: "src/amoeba/store/sql_machines.py:14"
  - id: F007
    severity: concern
    category: sequencing
    summary: "5.3 leaves `wiring_door.join`'s `between` hook with no parameter, though 5.2 now passes it the probe"
    location: "src/amoeba/wiring_door.py:210"
  - id: F008
    severity: concern
    category: sequencing
    summary: "5.3 puts the no-terminal check inside a reader that runs after the local-store checks"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:222"
  - id: F009
    severity: concern
    category: docs
    summary: "The store contract keeps three statements the slice makes false, and 8.1 names none of them"
    location: "docs/store-contract.md:699"
  - id: F010
    severity: concern
    category: sequencing
    summary: "The walkthrough in 9.2 cannot run as written"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:296"
  - id: F011
    severity: concern
    category: granularity
    summary: "Tasks 5.2 to 5.4 have no success criterion, and nothing checks them until 5.7"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:215"
  - id: F012
    severity: concern
    category: process
    summary: "Task 0.1 edits the design but no commit point covers the edit"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:62"
  - id: F013
    severity: concern
    category: granularity
    summary: "Section 5 bundles too much into one task"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:230"
  - id: F014
    severity: note
    category: existing-code
    summary: "`test_access.py` pins \"re-invite gives a new token\", which D3 reverses, and no task names it"
    location: "tests/hub/test_access.py:96"
  - id: F015
    severity: note
    category: coverage
    summary: "Other modules pass `hub.invite()`'s return value to `join` and are not named"
    location: "tests/hub/test_sessions_modes.py:146"
  - id: F016
    severity: note
    category: granularity
    summary: "Section 5 is one commit of eight subtasks and about 40 bullets"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:208"
  - id: F017
    severity: note
    category: process
    summary: "0.1's clean-tree precondition does not hold yet"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:60"
  - id: F018
    severity: note
    category: docs
    summary: "9.2's walkthrough setup is not runnable as written"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:296"
  - id: F019
    severity: note
    category: docs
    summary: "\"(its old token has ended)\" is wrong for a machine that has no token"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:213"
  - id: F020
    severity: note
    category: scope
    summary: "`join --address` still saves `::1` without the bracket check"
    location: "src/amoeba/client/join.py:106"
  - id: F021
    severity: note
    category: scope
    summary: "`--id` or `--code` with `--address` is not a usage error"
    location: "src/amoeba/cli/join_command.py:75"
  - id: F022
    severity: note
    category: error-handling
    summary: "End of input at the code prompt is not specified"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:222"
  - id: F023
    severity: note
    category: existing-code
    summary: "`NoReplyError` is called private but is imported across modules"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:183"
  - id: F024
    severity: note
    category: existing-code
    summary: "`tests/wire/test_address.py` pins `JoinError` from `parse_join_line`, and 4.3 does not name it"
    location: "tests/wire/test_address.py:40"
  - id: F025
    severity: note
    category: docs
    summary: "2.5 describes the current `hub.yaml` pin as nine keys"
    location: "tests/hub/test_hub_config.py:36"
  - id: F026
    severity: note
    category: existing-code
    summary: "`TOKEN_BYTES` stays imported in `admin.py` after 5.1"
    location: "src/amoeba/hub/admin.py:39"
  - id: F027
    severity: pass
    category: coverage
    summary: "CI already gates `tests/load`; 6.2 needs no CI task"
    location: ".github/workflows/ci.yml:40"
  - id: F028
    severity: pass
    category: existing-code
    summary: "The existing-code claims in the Context Summary check out"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:37"
  - id: F029
    severity: pass
    category: docs
    summary: "8.2's architecture check holds"
    location: "project-documents/user/architecture/260-arch.the-hub.md:119"
  - id: F030
    severity: note
    category: existing-code
    summary: "`TOKEN_BYTES` and `secrets` in `admin.py` become unused once 5.1 lands"
    location: "src/amoeba/hub/admin.py:39"
  - id: F031
    severity: note
    category: process
    summary: "The load test has no named CI gate"
    location: ".github/workflows/ci.yml:40"
  - id: F032
    severity: note
    category: coverage
    summary: "Task 5.6 does not say how `FixtureHub.join` gets the code"
    location: "tests/hub_fixture.py:317"
  - id: F033
    severity: note
    category: existing-code
    summary: "Task 2.5 says `test_hub_config.py` \"pins nine keys\"; it pins eight today"
    location: "tests/hub/test_hub_config.py:37"
  - id: F034
    severity: note
    category: existing-code
    summary: "Task 4.3 moves `JoinError` but names only one test module that imports it"
    location: "tests/wire/test_address.py:12"
  - id: F035
    severity: note
    category: docs
    summary: "The output \"(its old token has ended)\" is wrong for an existing machine with no token"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:213"
  - id: F036
    severity: note
    category: docs
    summary: "The adoption recovery messages do not carry the step D6 adds"
    location: "src/amoeba/client/adopt.py:56"
  - id: F037
    severity: note
    category: granularity
    summary: "Task 7.2 is a one-line deletion that could move into 5.8"
    location: "project-documents/user/tasks/270-tasks.join-by-code.md:272"
---

# Review: tasks — slice 270

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.9427 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 18 findings | $0.8468 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 16 → 13 findings | $0.0013 |

## Findings

### [CONCERN] 7.1's grep success check cannot pass: stale join-line strings remain in files no task names

7.1's success line (task file line 271) is `grep -rniE "join[_ ]line|<line>" src scripts` finds nothing. These hits survive every listed task: `cli/hub_commands.py:71` (the `invite` help text, "print its join line"; 5.1 names `_run_invite` only), `cli/join_command.py:32` (the `join` help text, "join a hub with the line"; 5.3 does not name help text), `client/join.py:3` (module docstring; 5.2 does not name it, and 7.1's module list omits this file), `wiring_adopt.py:81` and `wiring_door.py:193` (docstrings with `<line>`; neither 5.3 nor 5.4 names docstrings, and 7.1's list omits both files). Add these to 7.1's list or to the named edits in 5.1 to 5.4.

Also raised in run 2: "Task 7.1's success grep cannot pass where 7.1 ends" (src/amoeba/cli/hub_commands.py:71)

Reviewer: haiku-xhigh, run 1

### [CONCERN] "Nothing saved" for the relay, the wrong hub proof and the certificate mismatch is never tested end to end

The design requires that a relay presenting another certificate leaves no client file and no certificate (design line 346), that a `done` with a wrong hub proof leaves nothing saved (line 347), and that a certificate mismatch at the POST leaves nothing saved (test case, line 428). 4.4 (lines 197 to 200) tests these at exchange level only, where `exchange` saves nothing by construction, and asserts the error type. 5.7 (lines 236 to 248) has no relay, wrong-proof or mismatch case; its one "no file" case is a wrong typed code. Add join-level tests that check the client file and certificate paths after `join`.

Also raised in run 2: "The relay and wrong-hub-proof criteria are tested only at exchange level, not at `join`" (project-documents/user/tasks/270-tasks.join-by-code.md:197)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `invite` on a hub without `invite_minutes` has no test

The design test case (line 437) requires `HubConfigError` naming the key and an unchanged token. 5.1 states the error in its success line only. 2.5 tests `HubConfig` loading, not `invite`, and 5.7 has no bullet for it.

Also raised in run 2: "A Test Case for `invite` with no `invite_minutes` has no test" (project-documents/user/tasks/270-tasks.join-by-code.md:214)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The "no token and no fingerprint" criterion is not asserted for `scripts/hub_setup.py`

The design criterion (line 350) names `scripts/hub_setup.py`. 6.1's test checks the four `invite` lines and the absence of a join line, and nothing else. The risk is low, since hub_setup prints `invite`'s text output, but add the token and fingerprint assertion to 6.1.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The bad-token message still tells the user to run `amoeba join` with no arguments

`BAD_TOKEN_MESSAGE` reads "run `amoeba hub invite` there and `amoeba join` here". Operator walkthrough step 9 makes this reachable in normal use, because an `invite` makes the old token return `bad_token`. After the change, bare `amoeba join` is a usage error. The message is not in the Migration Plan or 7.1's list, and it contains no `join <line>` for the grep to find. Add it to 7.1 with the new form.

Reviewer: haiku-xhigh, run 1

### [CONCERN] 2.3 says to insert with `INSERT_MACHINE_NO_TOKEN`, which is also the local-machine insert

The constant binds three values (name, owner, created_at) and has no code columns. Its other caller, `store/machines.py:111`, is the first-open insert of the `local` machine. 2.3 (line 110) says `set_invite` inserts "with `INSERT_MACHINE_NO_TOKEN` and the code columns". Extending the constant would change the local insert's bind count. Name a new constant for the invite insert.

Reviewer: haiku-xhigh, run 1

### [CONCERN] 5.3 leaves `wiring_door.join`'s `between` hook with no parameter, though 5.2 now passes it the probe

Task 5.2 (line 216) changes `client.join.join` to call `between(probe)`. Task 5.3 (lines 220 to 222) rewrites `wiring_door.join` to call `client_join.join` and says nothing about the hook. Today the closure is `def between() -> None:` (`src/amoeba/wiring_door.py:210`), and `client/join.py:79` calls `between()` with no argument. Once 5.2 lands, that call passes the probe to a zero-argument closure. Pyright strict rejects it, and at runtime every `amoeba join` fails after the exchange has already spent the code. Only 5.4 (line 224) says the adopt closure takes the probe. Add the same instruction to 5.3.

Reviewer: haiku-xhigh, run 2

### [CONCERN] 5.3 puts the no-terminal check inside a reader that runs after the local-store checks

Context line 44 says the CLI catches `--id`, a bad `--code` and "no `--code` and no terminal" before the wiring is called. Task 5.3 contradicts that. Line 220 has `wiring_door.join` call `read_code()` after its hub-home and local-store checks. Line 222 defines `read_code(parser, given)`, which decides the no-terminal case and raises through argparse. So a join on a machine with a local store and no `--code`, on a non-terminal, exits 3 with the local-store error. Slice design line 417 expects exit 2 naming `--code`. Decide that the CLI runs the terminal and shape checks before it calls the wiring, and that the wiring receives a reader that only prompts. Say so in 5.3 and 5.4.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The store contract keeps three statements the slice makes false, and 8.1 names none of them

- `docs/store-contract.md:87` says `EXPECTED_SCHEMA_VERSION` is 15 and ends its migration list at `015_adoption.sql`. Task 2.1 (line 102) adds only the columns.
- `:404` says `token_hash` is null "for a machine with no token (`local`)". After D3, an invited machine is null too.
- `:699` says `amoeba hub invite` writes "a new `token_hash` on an existing one". After the change it writes the code columns and nulls the hash. The exchange's token-hash write has no row in that table at all.
Task 8.1 (line 282) asks only for prose on the three columns. Slice design Integration Requirements (line 364) need the docs to describe the code. Add these to 8.1.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The walkthrough in 9.2 cannot run as written

Step 2 needs a hub home with a `hub.yaml`. `hub/store_open.py:37` to 39 refuses a home without one. Task 9.2 never says how to write it. `hub init` is slice 265, not built (line 11 says so), and nothing else writes a local hub home's `hub.yaml`. `scripts/hub_setup.py` writes one only inside Docker. Step 3 also says `join 127.0.0.1`, which goes to 8443. With a free port, the command for that step is never given. Add a step that copies `hub.yaml.example`, sets `address` and `invite_minutes`, and starts the hub, and say that step 3 uses `127.0.0.1:<port>`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Tasks 5.2 to 5.4 have no success criterion, and nothing checks them until 5.7

Tasks 5.2 (lines 215 to 218), 5.3 (219 to 222) and 5.4 (223 to 226) say what to change but not how to know they are done. Their Success lines are missing, and the existing tests break in between (after 5.1, the invite tests in `test_admin.py` fail). "Checks pass" is therefore false until 5.6 and 5.7. Give each a runnable check, such as pyright clean on the changed module or a named test that passes at that point. Section 5's single commit (line 253) is otherwise unverifiable.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 0.1 edits the design but no commit point covers the edit

Task 0.1 (line 62) edits the design on the target, and its Success line (63) leaves those edits uncommitted. The first `**Commit**:` marker is at line 95, after section 1. The design edit would therefore land inside `feat: add the join code and the default hub port to the wire package`, which breaks "commit only at the markers" and "keep commits semantic". The working tree already shows this task file as modified. Give the design and task edits their own planning commit on the target right after 0.1.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Section 5 bundles too much into one task

Task 5.6 (lines 230 to 234) changes two fixtures, deletes `line_for`, and moves about 20 test modules, the Migration Plan's list at design line 299. It has one grep as its check. Task 5.7 (lines 235 to 248) has 12 test bullets over four files. Split 5.6 into the fixtures (`hub_fixture.py`, `join_support.py`) and the module moves by directory, each with the grep as its check. Split 5.7 by test file. Keep the one commit.

Reviewer: haiku-xhigh, run 2

### [NOTE] `test_access.py` pins "re-invite gives a new token", which D3 reverses, and no task names it

Lines 96 to 97 assert `hub.tokens[FIRST] != old_alpha_token` after `hub.invite(FIRST)`. D3 reverses this, and the existing-tests rule (line 51) permits the change. The file is not in 5.6's list or 5.7's, and the rule requires each changed test to be noted under its task. Note it under 5.6. The assertion at line 98 (`bad_token`) already holds.

Reviewer: haiku-xhigh, run 1

### [NOTE] Other modules pass `hub.invite()`'s return value to `join` and are not named

`hub.invite` now returns a code, not a line. Callers that pass its result to `join` as the address are `tests/hub/test_sessions_faults.py:129`, `tests/hub/test_sessions_modes.py:146,195,200` and `tests/hub/test_hub_lifecycle.py:170`. None is in 5.6's list or the Migration Plan. The "every module that joined by line" rule covers them, and the full suite would catch them, but 5.6's grep check (line 234) would not. Name them.

Reviewer: haiku-xhigh, run 1

### [NOTE] Section 5 is one commit of eight subtasks and about 40 bullets

The header's reason holds: once `invite` stops making a token, the fixtures must move in the same commit, so one commit is right. The section is still the largest unit in the file. Run each subtask's success check as it lands, so a failing step does not leave a long unchecked stretch.

Reviewer: haiku-xhigh, run 1

### [NOTE] 0.1's clean-tree precondition does not hold yet

0.1 requires the design and this task file committed on the target "with no other uncommitted change". The starting git status shows this file modified. The planning commit (one per document, after its review loop) must land before 0.1 runs.

Reviewer: haiku-xhigh, run 1

### [NOTE] 9.2's walkthrough setup is not runnable as written

- `$WORK = $(mktemp -d)` has spaces around `=`, which bash and zsh reject; it should be `WORK=$(mktemp -d)`.
- The hub home needs a `hub.yaml`: copy `src/amoeba/hub/hub.yaml.example`, set `address`, an absolute `backup_dir` under `$WORK`, and `invite_minutes`. 9.2 does not say so, and `amoeba hub init` (265) is not built.
- `state_layout()` reads `AMOEBA_HOME` before `HOME` (`src/amoeba/config/home.py:87`). If the shell sets `AMOEBA_HOME`, the hub and the client share one home. The walkthrough should `unset AMOEBA_HOME`.

Reviewer: haiku-xhigh, run 1

### [NOTE] "(its old token has ended)" is wrong for a machine that has no token

D8 (design line 261) prescribes this wording for any existing machine. A machine whose code expired without a token, or whose token was never spent, would be told a token ended. `set_invite` would need to report whether a token was held, or `invite` would need to read that first.

Reviewer: haiku-xhigh, run 1

### [NOTE] `join --address` still saves `::1` without the bracket check

`change_address` calls `split_address`, which reads `::1` as host `:`, port 1, and accepts it. D5's reason for refusing unbracketed IPv6 applies to `join --address` as well. The design marks that path unchanged (design line 58). Either route it through `with_default_port`'s check or record the exclusion in the design.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--id` or `--code` with `--address` is not a usage error

5.3's usage list (line 221) omits these. Today `--address` with `--set-aside-local` is refused (lines 77 to 79); `--address X --id y` would be silently ignored. Add both as exit 2.

Reviewer: haiku-xhigh, run 1

### [NOTE] End of input at the code prompt is not specified

`read_code` reads one line. Ctrl-D makes `input()` raise `EOFError`, and nothing in 5.3 catches it, so the user sees a traceback. Name the outcome (exit 2, naming `--code`) and add a test in 5.7.

Reviewer: haiku-xhigh, run 1

### [NOTE] `NoReplyError` is called private but is imported across modules

4.1 (line 183) and D7 call it private to `client/call.py`. 4.3 (line 191) has `client/exchange.py` map it to `HubUnreachableError`, so it must be importable. Make it public or have `send` raise a public error.

Reviewer: haiku-xhigh, run 1

### [NOTE] `tests/wire/test_address.py` pins `JoinError` from `parse_join_line`, and 4.3 does not name it

Lines 12 and 40 to 44 import `JoinError` from `amoeba.wire.join_line` and expect `parse_join_line` to raise it. 4.3 (line 193) moves the class and makes the parser raise `ValueError`, naming only `tests/wire/test_join_line.py`. The import is covered by the rule (line 51), but the assertion change should be named under 4.3 too.

Reviewer: haiku-xhigh, run 1

### [NOTE] 2.5 describes the current `hub.yaml` pin as nine keys

The test asserts `len(KEYS) == 8` today, and its module docstring says eight. Line 128 reads as the existing state. Reword it as "changes the pin from eight to nine".

Reviewer: haiku-xhigh, run 1

### [NOTE] `TOKEN_BYTES` stays imported in `admin.py` after 5.1

3.2 (line 150) moves `TOKEN_BYTES` to `hub/join_exchange.py` and says `admin` imports it. 5.1 removes `admin`'s token creation, so the import becomes unused. Say that 5.1 removes it.

Reviewer: haiku-xhigh, run 1

### [PASS] CI already gates `tests/load`; 6.2 needs no CI task

The Tests step is a bare `uv run pytest`, and `addopts` ignores only `tests/live`. `tests/test_ci_gates_load.py` fails if that changes. The design's call-time bound (Technical Requirements) maps to 6.2 and the existing `tests/load/test_door_load.py`.

Reviewer: haiku-xhigh, run 1

### [PASS] The existing-code claims in the Context Summary check out

Verified: `EXPECTED_SCHEMA_VERSION` is 15 (`store/migrations.py:25`); `DOOR_VERSION` is 5 (`wire/times.py:13`); `015_adoption.sql` exists; `RefusalCode` has 10 members and `REFUSAL_STATUS` 10 entries (`wire/protocol.py:166` to `195`); `protocol.py` is 398 lines; `split_address("::1")` returns `(":", 1)`; `invite_machine` has 20 test importers, not 22; `HubConfig` has 8 fields; `_CALL_ORDER` is at `hub/calls.py:355`; `create_app` already has a `door_version` default; `result_of_reply` and `certificate_error` take a `ClientFile`; `machine_with_token` is absent. The `hub/hub.yaml.example` path follows the task's `src/amoeba` prefix convention.

Reviewer: haiku-xhigh, run 1

### [PASS] 8.2's architecture check holds

The architecture amendments are in place (lines 110, 119, 120, 140, 237, 248, 262). Line 119 is an amendment note, and no unamended "join line" remains. `docs/hub-setup.md` still has join-line text at lines 37, 55, 70 and 81, which 8.2 covers.

Reviewer: haiku-xhigh, run 1

### [NOTE] `TOKEN_BYTES` and `secrets` in `admin.py` become unused once 5.1 lands

Task 3.2 (line 150) moves `TOKEN_BYTES` out of `admin.py`, and says `admin` imports it. After 5.1 (line 212), `invite` makes no token, so `TOKEN_BYTES` (line 39) and `import secrets` (line 12) are dead, and ruff F401 fails. Say in 5.1 to drop both.

Reviewer: haiku-xhigh, run 2

### [NOTE] The load test has no named CI gate

The rule asks for a CI wiring task when a load-test task exists. None is needed here, because CI already runs bare `uv run pytest` (`ci.yml:40`), and `pyproject.toml` ignores only `tests/live`, so `tests/load/test_door_load.py` is gated today. Task 6.2 should still say so, so the gate is not left implicit.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 5.6 does not say how `FixtureHub.join` gets the code

`join(self, machine, home_name=None)` takes no code. Line 231 says `join` runs `join <address> --id <machine> --code <code> -j`. The task does not say whether `join` takes the code as an argument, which changes every `hub.join` caller, or whether the fixture keeps the code `invite` returned. Pick one. Storing it beside `tokens` changes fewer callers.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 2.5 says `test_hub_config.py` "pins nine keys"; it pins eight today

The test asserts `len(KEYS) == 8`. Write that it changes from eight to nine.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 4.3 moves `JoinError` but names only one test module that imports it

Modules that import `JoinError` from `amoeba.wire.join_line` are `tests/wire/test_address.py:12`, `tests/hub/test_join.py:26`, `tests/hub/test_set_aside.py:28` and `tests/test_wiring.py:67`. The mechanical rule covers them, but the Context Summary (line 51) says the task that changes a name should note the modules it touched. 4.3 notes only `test_join_line.py`. Add the four, so the commit at line 204 can be checked.

Reviewer: haiku-xhigh, run 2

### [NOTE] The output "(its old token has ended)" is wrong for an existing machine with no token

Slice design D8 (line 261) and task 5.1 print that line for any existing machine. A machine that has a code waiting but no token, such as one whose earlier code expired, is also "existing", and the text is inaccurate for it. Print the token clause only when the row held a hash, or use a neutral word.

Reviewer: haiku-xhigh, run 2

### [NOTE] The adoption recovery messages do not carry the step D6 adds

Slice design D6 (line 233) requires `invite` before the retry in 264's two cut-off recoveries. `WAYS_ON` (`client/adopt.py:56` to 59) and `not_empty_message` (`hub/adoption.py:69` to 77) still tell the user to re-run `join ... --set-aside-local` or `adopt` with no invite step. Task 7.1 only rewords them. The code-used sentence that 5.2 and 5.4 append corrects this at the error, so the gap is small. Adding the step in 7.1 would remove it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 7.2 is a one-line deletion that could move into 5.8

The only caller of `normalize_fingerprint` is `wire/join_line.py` (`src/amoeba/wire/fingerprint.py:23` and its use at `join_line.py:47`). Its only test is in `tests/wire/test_join_line.py`, which 5.8 deletes. 7.2 could be a line in 5.8. This is optional.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 18760 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 185
- Tokens — prompt / cached / cache write / completion / reasoning: 12460396 / 11860605 / 599651 / 366764 / not computed
- Duration: 1552.8 s
- Cost: $1.79
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

- F001 (concern, 7.1's grep cannot pass): fixed. 7.1 now also names the help texts and docstrings 5.1 to 5.4 leave behind: `cli/hub_commands.py`'s `invite` help, `cli/join_command.py`'s help and docstring, `client/join.py`'s docstring, and the `join`/`adopt` docstrings in `wiring_door.py` and `wiring_adopt.py`.
- F002 (concern, "nothing saved" not tested end to end): fixed. 5.8 (`tests/hub/test_join.py`) adds a join-level case for the relay, a wrong hub proof, and a certificate swap at the POST. Each asserts that neither the client file nor the certificate exists afterwards.
- F003 (concern, `invite` without `invite_minutes` untested): fixed. The case is a test in 5.10 (`HubConfigError` naming the key, token hash unchanged). 5.1's success line is now a pyright/ruff check.
- F004 (concern, `hub_setup.py` token/fingerprint not asserted): fixed. 6.1's test also asserts the output holds no token or fingerprint.
- F005 (concern, `BAD_TOKEN_MESSAGE` says bare `amoeba join`): fixed. 7.1 rewords `hub/calls.py::BAD_TOKEN_MESSAGE` to `amoeba join <address> --id <machine>`.
- F006 (concern, `INSERT_MACHINE_NO_TOKEN` is the local insert): fixed. 2.3 uses a new `INSERT_INVITED_MACHINE`; `INSERT_MACHINE_NO_TOKEN` stays as the `local` machine's insert.
- F007 (concern, `wiring_door`'s `between` has no parameter): fixed. 5.3 says the closure takes the probe `ClientFile` and does not use it.
- F008 (concern, no-terminal check runs after the local checks): decided. The CLI runs the `--id`, `--code` shape and no-terminal checks in `run_join`/`run_adopt` before it calls the wiring. The wiring gets a reader that only returns the checked code or prompts. Updated in the Context Summary, 5.3, 5.4 and 5.11, with a 5.11 case for a non-terminal in a home with a local store.
- F009 (concern, store contract keeps false statements): fixed. 8.1 adds schema version 16 with the migration list ending at 016, `token_hash` null for an invited machine, the `hub invite` writers row, and a writers row for the join exchange.
- F010 (concern, 9.2 walkthrough not runnable): fixed. 9.2 adds a set-up step: `unset AMOEBA_HOME`; `WORK=$(mktemp -d)`; write `hub.yaml` from `hub.yaml.example` at the path `hub_file_path()` gives, with bind, port, address, an absolute `backup_dir` and `invite_minutes`; start the hub. Step 3 uses `127.0.0.1:<port>` when the port is not 8443.
- F011 (concern, 5.2 to 5.4 have no success criterion): fixed. 5.1 to 5.6 each have a runnable check (pyright and ruff on the modules changed, or the named test). 5.1 says the suite is red until 5.6 and 5.7 land.
- F012 (concern, 0.1's design edit has no commit point): fixed. A planning commit marker follows 0.1, on the target, before 0.2 branches.
- F013 (concern, section 5 bundles too much): fixed. 5.6 is now the fixtures only. 5.7 moves the existing tests one directory at a time, each with a grep check. The new tests are split by file: 5.8 `test_join.py`, 5.9 `test_adopt.py`, 5.10 `test_admin.py`, 5.11 the new `tests/cli/test_join_cli.py`. The join-line deletion is now 5.12, and there is still one commit.
- F014 (note, `test_access.py` re-invite assertion): no change. It is a NOTE, and the existing-tests rule (D3) already covers it; the implementer notes it under the task.
- F015 (note, modules passing `hub.invite()` to `join`): no change. It is a NOTE and the suite catches these. 5.7's wording now also covers modules that pass `invite`'s result to `join`, as part of the F013 split.
- F016 (note, section 5 is one large commit): no change beyond F011 and F013. Each subtask's check now runs as it lands.
- F017 (note, 0.1's clean-tree precondition): no change. The task file is committed with this resolution, before 0.1 runs.
- F018 (note, 9.2 setup not runnable): fixed with F010. The `WORK=` assignment, the `hub.yaml` set-up and `unset AMOEBA_HOME` are now in 9.2.
- F019 (note, "(its old token has ended)" for a machine with no token): no change. The text is D8's decided wording; the task file states no wrong fact.
- F020 (note, `join --address` accepts `::1`): no change. The design keeps `join --address` unchanged (Excluded scope).
- F021 (note, `--id`/`--code` with `--address` not refused): no change. It is a NOTE asking for added material.
- F022 (note, end of input at the prompt): no change. It is a NOTE asking for added material.
- F023 (note, `NoReplyError` called private): fixed, a wrong fact. The Context Summary now calls it public in `client/call.py`, since `client/exchange.py` imports it.
- F024 (note, `test_address.py` pins `JoinError` from `parse_join_line`): no change. The mechanical-update rule covers it.
- F025 (note, 2.5 calls the current pin nine keys): fixed, a wrong fact. 2.5 now says the pin changes from eight keys to nine.
- F026 (note, `TOKEN_BYTES` import left in `admin.py`): no change. 5.1's new ruff check finds the unused import, and the mechanical rule removes it.
- F027 (pass, CI gates `tests/load`): no change needed.
- F028 (pass, Context Summary claims check out): no change needed.
- F029 (pass, 8.2's architecture check holds): no change needed.
- F030 (note, `TOKEN_BYTES` and `secrets` unused after 5.1): no change. 5.1's ruff check finds both, as for F026.
- F031 (note, load test has no named CI gate): no change. F027 confirms CI already runs `tests/load`.
- F032 (note, how `FixtureHub.join` gets the code): no change. It is a NOTE. `join` calls `invite` and uses what it returns, as it does with the line today.
- F033 (note, "pins nine keys"): fixed with F025.
- F034 (note, 4.3 names one importer of `JoinError`): no change. The mechanical rule covers the other importers, and the implementer notes them under 4.3.
- F035 (note, "(its old token has ended)" wording): no change, same as F019.
- F036 (note, recovery messages lack D6's invite step): no change. It is a NOTE, and the code-was-used sentence from 5.2 and 5.4 already gives the step at the error.
- F037 (note, 7.2 could move into 5.12): no change. It is optional, and the deletion stays with the other clean-up in section 7.

### Follow-up after the pipeline (monitor evaluation)

- F019/F035 reversed: D8 and 5.1 now print `(any earlier token or code has ended)`, which holds for a re-invited machine that never held a token (a user re-inviting after an expired code hits this).
- F021 reversed: `--id` or `--code` with `--address` is a usage error (design D5, 5.3, 5.11), so neither is silently ignored.
- F022 reversed: end of input at the code prompt is a usage error naming `--code`, not an `EOFError` traceback (`cli/main.py` does not catch it); design D5 and Test Cases, 5.3, 5.11.
