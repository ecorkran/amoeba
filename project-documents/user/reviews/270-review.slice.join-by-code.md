---
docType: review
layer: project
reviewType: slice
slice: join-by-code
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/270-slice.join-by-code.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 0cba6cb4f5df5cc51217b83e2cb3ea2b92829ff8
reviewedBlob: f988452bf7db6f1acb3a15bc97c6e2879406fb22
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/270-slice.join-by-code.md"
    chars: 35000
    sha256: c62007f076b7d22dbd84184a076891a351d555cd12f51a70c849808803d09913
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 49016
    sha256: 21fdf4dbf1ccf4af731fcadde41b0225b7fb0f8e681fc4f8a28c4616399464ed
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/wiring.py"
  - "src/amoeba/wire/join_line.py"
  - "src/amoeba/wire/__init__.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/wire/fingerprint.py"
  - "src/amoeba/wire/address.py"
  - "src/amoeba/client/errors.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/hub/admin.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/sql_machines.py"
  - "src/amoeba/hub/hub_log.py"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/hub/adoption_load.py"
  - "src/amoeba/hub/adoption.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/client/trust.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/wiring_adopt.py"
  - "src/amoeba/client/adopt.py"
  - "src/amoeba/cli/join_command.py"
  - "src/amoeba/cli/adopt_command.py"
  - "src/amoeba/cli/hub_commands.py"
  - "scripts/hub_setup.py"
  - "docker/compose.example.yaml"
  - "src/amoeba/hub/hub.yaml.example"
  - "tests/wire/test_join_line.py"
  - "tests/hub/join_support.py"
  - "tests/hub_fixture.py"
  - "src/amoeba/store/migrations.py"
  - "tests/wire/test_times.py"
  - "src/amoeba/hub/start.py"
  - "src/amoeba/client/client_file.py"
  - "src/amoeba/cli/main.py"
  - "tests/hub/test_hub_config.py"
  - "tests/scripts/test_hub_setup.py"
  - "src/amoeba/cli/render/machines.py"
  - "tests/hub/start_support.py"
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "tests/wire/test_address.py"
  - "src/amoeba/store/store.py"
searches:
  - "list_files src/**/*.py in ."
  - "list_files project-documents/user/architecture/* in ."
  - "list_files scripts/* in ."
  - "list_files docs/*.md in ."
  - "list_files tests/**/*.py in ."
  - "grep join_line|JoinLine|JoinError|normalize_fingerprint|join line|join-line|parse_join|join_line_text in /Users/manta/source/repos/manta/amoeba"
  - "grep join_line|JoinLine|JoinError|normalize_fingerprint|join line|join-line|parse_join in /Users/manta/source/repos/manta/amoeba"
  - "grep join_line|JoinLine|JoinError|normalize_fingerprint|join line|parse_join in /Users/manta/source/repos/manta/amoeba/src"
  - "grep join_line|JoinLine|JoinError|normalize_fingerprint|join line|parse_join in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep join_line|JoinLine|JoinError|normalize_fingerprint|join line|parse_join in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files src/amoeba/{client,hub,wire,cli}/*.py in ."
  - "list_files src/amoeba/store/*machine*.py in ."
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files src/amoeba/store/*adopt*.py in ."
  - "grep EXPECTED_SCHEMA_VERSION\\s*[:=]|create_app\\(|container_name|^\\s+hub:|services:|def .*update|add_parser|add_subparsers|\"restore\"|\"update\" in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION|door_version=5|== 5|DoorTimes\\(|CALL_BOUND|RETRY_SECONDS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CONNECT_SECONDS|RETRY_SECONDS|DOOR_VERSION\\b.*==|assert DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep <line>|join <line>|adopt <line>|a line from|the line|join line|join_line|jointed|<address>,<fingerprint>|the invite's line in /Users/manta/source/repos/manta/amoeba/src"
  - "grep JOIN_COMMAND|JOIN_SET_ASIDE_COMMAND|set_aside_local|--set-aside-local in /Users/manta/source/repos/manta/amoeba/src"
  - "grep REFUSAL_STATUS|list\\(RefusalCode\\)|for code in RefusalCode|len\\(RefusalCode|\\.routes|routes\\)|SERVED_OPERATIONS\\)|status_code == 404|== 404 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep 270|join-by-code|join by code|invite_minutes|missing key|hub init|hub_setup in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep invite_minutes|hub.yaml|missing|adds|hub_setup|machines shows|code waiting|waiting code in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/265-slice.hub-basics.md"
  - "grep def (update|restore|backup)|backup|config\\.yaml|CONFIG_|STATE_|store_path|BACKUP in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep __notes__|add_note|OPERATIONAL_ERRORS|def main|except OPERATIONAL|sys.exit|EXIT_OPERATIONAL|EXIT_ERROR in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def run_in|def run\\(|subprocess|Popen|sys.executable|-m\", \"amoeba|\\[.*amoeba.*\\] in /Users/manta/source/repos/manta/amoeba/tests/hub_fixture.py"
  - "grep class InProcessHub|def join|def invite|line_for|def __init__|door_version|DoorTimes|UploadTimes in /Users/manta/source/repos/manta/amoeba/tests/hub/in_process_hub.py"
  - "grep _refuse_if_closed|def write\\(|def read\\(|def call_scope|LocalStoreClosedError|closed_mark in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep hub_setup|join_line|join line|invite\\b.*join_line|\"join_line\"|hub\\.yaml\\.example|invite_minutes in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep join|invite|eight|8 keys|keys|EXPECTED|== \\{|set\\(|hub\\.yaml|example in /Users/manta/source/repos/manta/amoeba/tests/hub/test_hub_config.py"
  - "grep join|invite|hub\\.yaml|example|compose|line in /Users/manta/source/repos/manta/amoeba/tests/test_container_files.py"
  - "grep join|invite|line|print|--invite|fingerprint|token|stdout|out\\b in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_hub_setup.py"
  - "grep join|hub\\.yaml|hub_setup|invite|example in /Users/manta/source/repos/manta/amoeba/tests/test_wheel_contents.py"
  - "grep def write_hub_yaml|hub\\.yaml|backup_hours|hub_logs_kept in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def check_laptop|def client_file_path|CLIENT_FILE|client\\.yaml|PINNED|pinned_cert|NO_STORE|no local store|not found|does not exist|store_path\\.exists|exists\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep invite_machine\\(|SET_TOKEN_HASH|INSERT_MACHINE\\b|hash_token\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|schema_version.*== 15|== 15\\b|\\(15\\)|version == 15|, 15\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep join_line|join line|JoinLine|JoinError|normalize_fingerprint|line_for|parse_join|join_line_text in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/architecture/260-slices* in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/{wire,hub,client,store,cli}/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files {scripts,tests,docker,docs}/**/* in /Users/manta/source/repos/manta/amoeba"
  - "grep join_line|join line|JoinLine|JoinError|normalize_fingerprint|line_for\\b|parse_join in /Users/manta/source/repos/manta/amoeba/src"
  - "grep join_line|join line|JoinLine|JoinError|normalize_fingerprint|line_for\\b|parse_join in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep join_line|join line|JoinLine|normalize_fingerprint|line_for\\b in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep DOOR_VERSION|EXPECTED_SCHEMA_VERSION|hashlib\\.scrypt|maxmem|invite_minutes|DEFAULT_HUB_PORT|with_default_port|MAX_CALL_BYTES in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/{hub,wire,client,store}/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep class RefusalCode|class Refuser|def handle_call|def parse_reply|def result_of_reply|class DoneReply|def is_machine_name|HUB_FAULT|DOOR_VERSION_REFUSED|MALFORMED_CALL|BAD_TOKEN|class CallRequest|lock in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/store/schema/* in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|create_app\\(|def refusal_line|def hub_machines|read_hub_machines|INSERT_HUB_MACHINE|RENAME_LOCAL_MACHINE in /Users/manta/source/repos/manta/amoeba"
  - "grep join_line|JoinLine|JoinError|normalize_fingerprint|line_for|format_join_line|parse_join_line|join line in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep create_app\\(|handle_call\\(|def serve|hub_log_max_bytes|refusal_line in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION == |schema_version.*15|== 15\\b|\\(15\\)|\"015_|015_adoption|version == 15 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep EXPECTED_SCHEMA_VERSION|== 15|\\b15\\b.*schema|schema.*\\b15\\b|015_adoption|MIGRATIONS_PACKAGE in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep &lt;line&gt;|<line>|join line|a line from|the line in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files **/test_hashlib.py in /Library/Frameworks/Python.framework/Versions"
  - "grep scrypt\\(.*maxmem|maxmem=|memory limit in /Users/manta/source/repos/manta/amoeba"
  - "grep maxmem|memory limit|2\\*\\*17|n=2 ?\\*\\* ?1[4-9]|scrypt\\( in /Library/Frameworks/Python.framework/Versions/3.13/lib/python3.13/test/test_hashlib.py"
  - "grep scrypt in /Library/Frameworks/Python.framework/Versions/3.13/lib/python3.13/test/test_hashlib.py"
  - "grep maxmem in /Library/Frameworks/Python.framework/Versions/3.13/lib/python3.13"
  - "grep class InProcessHub|class .*Hub\\b|def tokens|self\\.tokens|tokens\\[|invite|join_line|def join|def invite in /Users/manta/source/repos/manta/amoeba/tests/hub_fixture.py"
  - "grep class InProcessHub|hub_log_max_bytes|invite_minutes|hub_logs_kept|\"backups_kept\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep backup_hours in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_.*(join|invite|machines|adopt)|hub\\.yaml in /Users/manta/source/repos/manta/amoeba/scripts/hub_setup.py"
  - "grep 270|join-by-code|join by code|invite_minutes|code in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep hub init|missing key|key the example|adds a missing|invite_minutes|eight keys in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep add_parser\\(|add_command\\(|\\\"update\\\"|\\\"restore\\\"|'update'|'restore'|def main in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep def not_empty_message|hub empty|amoeba hub empty|join <line>|JOIN_SET_ASIDE_COMMAND|JOIN_COMMAND in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep __notes__|add_note|except .*OPERATIONAL_ERRORS|OPERATIONAL_ERRORS|def run_main|EXIT_OPERATIONAL|exit_code_for in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep container_name|service|hub:|image:|command:|ports:|-\\s*\"?\\d+:8443|volumes in /Users/manta/source/repos/manta/amoeba/docker/compose.example.yaml"
  - "grep DOOR_VERSION|CONNECT_SECONDS|RETRY_SECONDS|door version 5|\"5\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep hub_setup|join line for|invite_minutes|unreachable after|\\bjoin <line>|::1 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep hub_setup|join line for|join <line>|::1|def test_ in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_hub_setup.py"
  - "grep join <line>|::1|join line in /Users/manta/source/repos/manta/amoeba/tests/store/test_closed_mark.py"
  - "grep hub_setup|join line for|invite_minutes|unreachable after|join <line>|::1 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def run_in|subprocess|def run_cli|def main\\(|main\\(\\[ in /Users/manta/source/repos/manta/amoeba/tests/hub_fixture.py"
turns: 158
promptTokens: 13980230
cachedTokens: 13392658
cacheWriteTokens: 587426
completionTokens: 356615
durationSeconds: 1575.6
costUsd: 1.845479
runId: run-20261202-p4-6887aabf
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: architecture
    summary: "The door version is raised for an added route, contrary to the architecture's door rule"
    location: "project-documents/user/slices/270-slice.join-by-code.md:270"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F002
    severity: concern
    category: architecture
    summary: "A lost reply to `/join` is not repeated safely, contrary to the architecture's repeat rule"
    location: "project-documents/user/slices/270-slice.join-by-code.md:195"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F003
    severity: concern
    category: consistency
    summary: "The consumer list omits files that still name or import the join line"
    location: "project-documents/user/slices/270-slice.join-by-code.md:271"
  - id: F004
    severity: concern
    category: error-handling
    summary: "D6's error-notes mechanism does not exist in the CLI"
    location: "src/amoeba/cli/main.py:117-120"
  - id: F005
    severity: concern
    category: consistency
    summary: "D6 says a failed join \"removes\" the saved certificate, but the code restores the previous one"
    location: "src/amoeba/client/join.py:85-89"
  - id: F006
    severity: concern
    category: testing
    summary: "Existing tests that the design's changes break are not listed"
    location: "tests/wire/test_protocol.py:80-81"
  - id: F007
    severity: concern
    category: integration
    summary: "The store contract of `invite_machine` changes, and many callers depend on it"
    location: "src/amoeba/store/machines.py:199-214"
  - id: F008
    severity: concern
    category: architecture
    summary: "`result_of_reply` needs a `ClientFile` the exchange doesn't have, and the retry loop would be copied a third time"
    location: "src/amoeba/client/call.py:119-121"
  - id: F009
    severity: concern
    category: error-handling
    summary: "The design's 404 rule needs the client to read a status, which the door forbids"
    location: "src/amoeba/wire/protocol.py:250-259"
  - id: F010
    severity: concern
    category: specification
    summary: "The scrypt call probably fails without `maxmem`, and the HMAC input encoding is unspecified"
    location: "project-documents/user/slices/270-slice.join-by-code.md:138"
  - id: F011
    severity: concern
    category: observability
    summary: "The refused-join log line cannot carry the cause the design requires"
    location: "src/amoeba/hub/call_refusals.py:43-48"
  - id: F012
    severity: concern
    category: error-handling
    summary: "`::1` is accepted by the existing parser, and the address-error path is not specified"
    location: "src/amoeba/wire/address.py:27-35"
  - id: F013
    severity: concern
    category: testing
    summary: "The `JoinCodeCost` seam cannot reach the subprocess fixtures"
    location: "tests/hub_fixture.py:213-228"
  - id: F014
    severity: concern
    category: integration
    summary: "`create_app` needs a new parameter, and its callers are not listed"
    location: "src/amoeba/hub/app.py:65-70"
  - id: F015
    severity: concern
    category: error-handling
    summary: "The `/join` write path has no failure handling"
    location: "project-documents/user/slices/270-slice.join-by-code.md:183-187"
  - id: F016
    severity: concern
    category: testing
    summary: "Test Cases has no line for an unreachable address"
    location: "project-documents/user/slices/270-slice.join-by-code.md:385-407"
  - id: F017
    severity: concern
    category: walkthrough
    summary: "Verification step 3 cannot run without a terminal"
    location: "project-documents/user/slices/270-slice.join-by-code.md:363-369"
  - id: F018
    severity: concern
    category: walkthrough
    summary: "Verification step 7's preconditions are not met"
    location: "project-documents/user/slices/270-slice.join-by-code.md:379"
  - id: F019
    severity: concern
    category: state
    summary: "The key-adder rewrites a kept `hub.yaml` in place, so a killed run has no exit but a person editing the file"
    location: "project-documents/user/slices/270-slice.join-by-code.md:262"
  - id: F020
    severity: concern
    category: proportionality
    summary: "Proportionality: the key-adder duplicates 265, and some pieces can be cut"
    location: "project-documents/user/slices/270-slice.join-by-code.md:262"
    conflictsWith: "project-documents/user/slices/265-slice.hub-basics.md"
  - id: F021
    severity: concern
    category: architecture-alignment
    summary: "The exchange is a call with no token, which the architecture rules out"
    location: "project-documents/user/slices/270-slice.join-by-code.md:275"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F022
    severity: concern
    category: internal-consistency
    summary: "An expired code is refused before the lock, so the \"clear it\" branch can never run"
    location: "project-documents/user/slices/270-slice.join-by-code.md:186"
  - id: F023
    severity: concern
    category: scope
    summary: "A plan success criterion is changed without a departure"
    location: "project-documents/user/slices/270-slice.join-by-code.md:324"
    conflictsWith: "project-documents/user/architecture/260-slices.the-hub.md"
  - id: F024
    severity: concern
    category: failure-modes
    summary: "Exchange failure handling is incomplete, and the first retry bullet describes a path the code does not take"
    location: "project-documents/user/slices/270-slice.join-by-code.md:229"
  - id: F025
    severity: concern
    category: nfr
    summary: "The new route's lock and latency are not restated against the architecture's load-test requirement"
    location: "project-documents/user/slices/270-slice.join-by-code.md:333"
  - id: F026
    severity: concern
    category: proportionality
    summary: "The verification walkthrough and Success Criteria repeat the Test Cases, and some mechanisms can be cut"
    location: "project-documents/user/slices/270-slice.join-by-code.md:340"
  - id: F027
    severity: note
    category: state
    summary: "`hub machines` becomes a write, so it fails during an adoption load"
    location: "project-documents/user/slices/270-slice.join-by-code.md:92"
  - id: F028
    severity: note
    category: state
    summary: "A killed `join` leaves a saved certificate with no client file"
    location: "project-documents/user/slices/270-slice.join-by-code.md:129"
  - id: F029
    severity: note
    category: security
    summary: "`--code` puts the one-time code in shell history and the process list"
    location: "project-documents/user/slices/270-slice.join-by-code.md:201"
  - id: F030
    severity: note
    category: consistency
    summary: "Under `-j`, a terminal prompt for the code may land on stdout"
    location: "project-documents/user/slices/270-slice.join-by-code.md:208"
  - id: F031
    severity: note
    category: specification
    summary: "The exchange's time bound is not restated"
    location: "project-documents/user/slices/270-slice.join-by-code.md:229"
  - id: F032
    severity: note
    category: specification
    summary: "Some adoption-load details are missing from D3"
    location: "project-documents/user/slices/270-slice.join-by-code.md:172"
  - id: F033
    severity: note
    category: consistency
    summary: "The port 8443 is written in three places"
    location: "project-documents/user/slices/270-slice.join-by-code.md:83"
  - id: F034
    severity: note
    category: walkthrough
    summary: "The upgrade command in the operator walkthrough differs from the one the hub prints"
    location: "project-documents/user/slices/270-slice.join-by-code.md:449"
  - id: F035
    severity: pass
    category: architecture
    summary: "Dependency directions hold"
    location: "project-documents/user/slices/270-slice.join-by-code.md#component-structure"
  - id: F036
    severity: note
    category: existing-code
    summary: "`split_address` accepts an unbracketed IPv6 address, so test case line 391 fails"
    location: "src/amoeba/wire/address.py:27-31"
  - id: F037
    severity: note
    category: existing-code
    summary: "Per-cause logging needs a change to the refusal line"
    location: "project-documents/user/slices/270-slice.join-by-code.md:193"
  - id: F038
    severity: note
    category: state
    summary: "A killed join leaves two states the design does not name"
    location: "project-documents/user/slices/270-slice.join-by-code.md:129"
  - id: F039
    severity: note
    category: architecture-alignment
    summary: "The join reply carries no work flag, against architecture line 187"
    location: "project-documents/user/slices/270-slice.join-by-code.md:195"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F040
    severity: note
    category: architecture-alignment
    summary: "Architecture line 86 says hub.yaml holds only serving-process keys, but `invite_minutes` is read by an admin command"
    location: "project-documents/user/slices/270-slice.join-by-code.md:269"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F041
    severity: note
    category: under-specification
    summary: "The fingerprint salt is named as both text and raw bytes"
    location: "project-documents/user/slices/270-slice.join-by-code.md:138"
  - id: F042
    severity: note
    category: under-specification
    summary: "Two argparse and prompt details are unspecified"
    location: "project-documents/user/slices/270-slice.join-by-code.md:208"
  - id: F043
    severity: note
    category: walkthrough
    summary: "Verification step 3 needs a terminal"
    location: "project-documents/user/slices/270-slice.join-by-code.md:365"
  - id: F044
    severity: note
    category: walkthrough
    summary: "The operator walkthrough covers only an upgrade, not a clean start"
    location: "project-documents/user/slices/270-slice.join-by-code.md:445"
  - id: F045
    severity: note
    category: integration
    summary: "Interfaces Required names the wrong module for two items"
    location: "project-documents/user/slices/270-slice.join-by-code.md:72"
---

# Review: slice — slice 270

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $0.9388 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 27 findings | $0.9010 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 38 → 26 findings | $0.0057 |

## Findings

### [CONCERN] The door version is raised for an added route, contrary to the architecture's door rule

Architecture line 124 says the door number "changes only when an existing call changes in a way an older client cannot use; an added call or field does not change it." The design adds `POST /join` and raises `DOOR_VERSION` from 5 to 6 (lines 85, 270). Every joined machine is then refused until it upgrades (operator step 1, line 449). The slice plan asks for the raise (`260-slices.the-hub.md`, 270 entry, "The door"), so the conflict is between the plan and the architecture, and the design follows the plan without listing a departure (lines 258–262). The plan's criterion that a pre-upgrade client "still has its next call served" (`260-slices.the-hub.md`, line 306) is silently reworded at line 324 to "served once the client is upgraded." State the reinterpretation, and either amend architecture line 124 or record the cost as a departure.

Also raised in run 2: "The door version rises for an added call, against the architecture's door rule" (project-documents/user/slices/270-slice.join-by-code.md:270)

Reviewer: haiku-xhigh, run 1

### [CONCERN] A lost reply to `/join` is not repeated safely, contrary to the architecture's repeat rule

Architecture line 64 says "a repeated call is safe" and that the hub keeps each writing call's result under the call id. Architecture line 128 says a repeat "returns that result." The architecture names only the two adoption calls as exceptions. The design keeps no result for `/join` (line 195), so a repeat after a lost reply returns `join_refused` (line 229), and the token stays on the hub with no client holding it. The reasoning at line 195 is sound, but the departure is not listed (lines 258–262). List it and amend architecture lines 64 and 128 for this call.

Also raised in run 2: "The exchange keeps no result, so a repeat after a lost reply is refused, not answered" (project-documents/user/slices/270-slice.join-by-code.md:195)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The consumer list omits files that still name or import the join line

Line 271 lists the consumers. These files are not on it and still say `join <line>`, `adopt <line>` or "join line" in user-facing text, or import the module being deleted:
- `src/amoeba/wiring.py:55` imports `JoinError`, and `:107` lists it in `OPERATIONAL_ERRORS`, which maps it to exit 3.
- `src/amoeba/wire/__init__.py:4` says "the join line". The purity test (line 256) fails on it.
- `src/amoeba/hub/adoption.py:69-77`: `not_empty_message` tells the operator to run `amoeba join <line> --set-aside-local` and `amoeba adopt <line>`. D6 appends a sentence (line 220) but leaves these.
- `src/amoeba/client/call.py:85,177` (`bad_token` and certificate messages).
- `src/amoeba/client/adopt.py:57` (`WAYS_ON`).
- `src/amoeba/client/client_file.py:29-31` (`JOIN_AGAIN_ADVICE`).
- `src/amoeba/operations/adopt_local.py:37-38`, used in the laptop's adoption rejections.
- `src/amoeba/store/store.py:280-281`, the closed-store error.
- `src/amoeba/hub/start.py:53`, the new-certificate notice.

Add each to the consumer list and Component Structure. Line 308 ("unchanged apart from the three columns") also understates the adoption message changes.

Also raised in run 2: "Stale `join <line>` wording survives in messages the design does not list" (src/amoeba/store/store.py:280)

Reviewer: haiku-xhigh, run 1

### [CONCERN] D6's error-notes mechanism does not exist in the CLI

Line 219 says "the CLI's error boundary prints an exception's notes after its message." The boundary writes only `error: <type>: <message>` (lines 117–120). `add_note` and `__notes__` are not used anywhere in `src/`. `cli/main.py` is also missing from Component Structure. Either add that change to the list, or put the sentence in the exception's message text.

Also raised in run 2: "D6's notes mechanism never reaches the user" (src/amoeba/cli/main.py:117-120)

Reviewer: haiku-xhigh, run 1

### [CONCERN] D6 says a failed join "removes" the saved certificate, but the code restores the previous one

Line 215 says a failure after the exchange "removes the saved certificate … as today." Line 210 says a failure on a re-join "puts the previous certificate back." The code restores `previous` (`client/join.py:35-39`, `85-89`) and removes only when there was none. Removing on a re-join would leave the old client file pointing at a certificate that is gone. State both cases, and add a test for a later failure on a re-join. Line 403 covers only a refused exchange.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Existing tests that the design's changes break are not listed

- `tests/wire/test_protocol.py:80-81` asserts `set(REFUSAL_STATUS) == set(RefusalCode)` and `len(RefusalCode) == 10`. `JOIN_REFUSED` breaks both.
- `tests/wire/test_times.py:19-30` pins `(5, 3, 10, 30, 0.5, 43, 600, 300)`. The bump to 6 breaks it.
- `tests/hub/test_hub_config.py:36-37` asserts `len(KEYS) == 8`. `invite_minutes` breaks it.
- `tests/scripts/test_hub_setup.py:87` expects the join line in output, and `:90-98` expects a kept `hub.yaml` with only `address` to be byte-for-byte unchanged. The key-adder changes that by design.
- `tests/wire/test_join_line.py:49-54` is the only test of `fingerprint()`, which the design keeps (line 87). Deleting the file (line 256) drops it.

None of these is on the consumer list (line 271) or in D9. Name each with its new expectation, and move the fingerprint test to a surviving file.

Also raised in run 1: "Fixtures that write `hub.yaml` from literal dicts will fail every `invite`" (tests/hub_fixture.py:160-182)
Also raised in run 2: "Existing tests that the new key and the new script behaviour break are missing from the test plan" (tests/hub/test_hub_config.py:36)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The store contract of `invite_machine` changes, and many callers depend on it

`invite_machine(transaction, name, token_hash, now)` is both the admin's invite and the seeding helper in many test files (`tests/hub/call_support.py:141-142`, `tests/store/test_machines.py:48-60`, `tests/store/test_migration_014.py`, and a long list under `tests/operations/`). `test_machines.py:60` asserts that a re-invite replaces the hash. D3 (line 169) makes invite null the hash and store a key, and the design's store API (line 89) is `set_invite` and related functions. The design doesn't say whether `invite_machine` is kept, renamed, or changed. If it is kept for seeding, rename it so that its name doesn't say "invite", and state that the contract is unchanged.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `result_of_reply` needs a `ClientFile` the exchange doesn't have, and the retry loop would be copied a third time

Line 72 lists `result_of_reply` as an interface to reuse. Its signature takes a `ClientFile` (`call.py:119-121`), which does not exist during the exchange. The retry loop is inline in `call()` (`call.py:228-249`) and repeated in `client/adopt.py:222-245`. The new `client/exchange.py` (line 94) would be a third copy of the attempt and retry logic, which breaks the repository's no-duplication rule. Extract one attempt-and-retry function used by `call`, `upload` and the exchange, and make result handling independent of `ClientFile`.

Also raised in run 2: "The new client exchange would duplicate the retry loop" (project-documents/user/slices/270-slice.join-by-code.md:94)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design's 404 rule needs the client to read a status, which the door forbids

Line 230 and Test Case line 398 require an old hub's 404 to fail at once, not after the retry time. `parse_reply` says the status "is never read, so a proxy's error page cannot be taken for an answer." `call.py:1-6` says the client "goes by the reply's body." An old hub's 404 carries no `Amoeba-Door-Version` header, because the header is added only on Amoeba's own replies (`hub/app.py:56-62`). The design must say which signal it uses, most likely the absence of that header on a non-reply, and say that this exception applies only to the exchange.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The scrypt call probably fails without `maxmem`, and the HMAC input encoding is unspecified

N=2^17 and r=8 need 128·N·r = 128 MiB. CPython's `hashlib.scrypt` passes `maxmem=0` through to OpenSSL, whose default cap is 32 MiB, so the call should raise unless `maxmem` is passed. The design lists the scrypt parameters as constants (lines 164, 330) without it. I could not run this here. Confirm it with one call, and add a `SCRYPT_MAXMEM` constant. Separately, the nonce is 32 random bytes (line 139), but the body carries 64 hex characters (line 278). The design does not say whether the HMAC input is the raw bytes or the hex text, or how the labels are encoded. Two independently written sides could disagree.

Also raised in run 2: "The scrypt call has no memory limit, and the default is likely too small for N=2^17, r=8" (project-documents/user/slices/270-slice.join-by-code.md:138)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The refused-join log line cannot carry the cause the design requires

Line 193 promises one log line per refused join with a cause from `unknown_machine`, `no_code`, `expired`, `wrong_code` or `tries_used_up`. `Refuser.refuse` logs `code.value` and the machine name only (`call_refusals.py:47`, `hub_log.py:39-46`), and every join refusal is `join_refused`. The design does not say how the cause reaches the log. It also does not say whether the fifth wrong try logs `wrong_code` or `tries_used_up` (line 187). After that, the sixth attempt logs `no_code`. Add a cause parameter to `refusal_line`, and define the fifth try's cause.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `::1` is accepted by the existing parser, and the address-error path is not specified

Test Case line 391 expects `::1` with no brackets to be a bad address. `split_address("::1")` rpartitions at the last colon and returns host `:` and port 1 with no error. `with_default_port` as written (line 206) adds a port only when there is no colon or there is a bracket, so it leaves `::1` alone. `ClientFile`'s validator (`client_file.py:43-47`) would then store `::1`, and connections would go to host `:`. A `ValueError` from `split_address` is also not in `OPERATIONAL_ERRORS` (`wiring.py:105-114`), so the "exit 3" in line 392 needs an explicit conversion the design doesn't name. Reject text with more than one colon and no brackets in `with_default_port`, and convert the `ValueError` to a typed error.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `JoinCodeCost` seam cannot reach the subprocess fixtures

The two-machine fixture runs `amoeba` as a subprocess (`run_in`, `contained_popen([amoeba_script(), ...])`). A frozen dataclass passed as a Python argument cannot reach it. Line 254 says the seam keeps the suite from paying a quarter second and 128 MiB per join. That holds only for `InProcessHub` tests. Every join and invite in the subprocess fixture pays the real cost. Choose a mechanism that reaches subprocesses, or drop the claim.

Also raised in run 2: "The JoinCodeCost seam cannot reach the subprocess fixtures" (project-documents/user/slices/270-slice.join-by-code.md:254)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `create_app` needs a new parameter, and its callers are not listed

`create_app(handle, clock, upload, door_version)` must take the join handler. Callers are `cli/hub_commands.py:156-158` and `tests/hub/in_process_hub.py:92`. Component Structure (line 91) and D4 (line 179) say only "a third route." The lock D4 reuses (line 187) is `_CALL_ORDER` in `hub/calls.py:355`, which is module-private. Name the signature change, its callers, and how the lock is shared.

Also raised in run 2: "The consumer list omits modules that import the deleted API or call changed signatures" (project-documents/user/slices/270-slice.join-by-code.md:271)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `/join` write path has no failure handling

D4 names outcomes for its checks but not for failures during the write. Three are unhandled. First, `store.write()` and `call_scope()` refuse with `LocalStoreClosedError` while the adoption load holds its `loading` mark (`store/store.py:182`, `260-276`; `hub/adoption_load.py:91-93`). Second, busy timeouts and I/O errors. Third, on the client, a certificate that changes between `fetch_certificate` and the `/join` connection raises `HubCertificateError`, which is never retried (`call.py:234-237`). `handle_call` maps exceptions through `Refuser.for_exception` (`hub/calls.py:336-344`), and the design doesn't say the join route does the same. Expected behaviour: the transaction rolls back, the code stays unspent, the refusal is `hub_error` or `hub_fault`, and the client shows which. Add these to D7 and Test Cases.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Test Cases has no line for an unreachable address

D7's first bullet (line 229) covers no reply: repeat for the retry time, then fail naming the address, with nothing saved. A mistyped address or a hub that is down is normal use, and operator step 6 (line 454) depends on it. Add the line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Verification step 3 cannot run without a terminal

Step 3 runs `join 127.0.0.1 --id desktop` and waits at `# code: <typed>`. With no terminal, D5 (line 208) and Test Case line 390 make it exit 2 and name `--code`. An agent or CI run cannot complete it as written. Give `--code` in the step, and keep the prompt as a separate step run under a pseudo-terminal.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Verification step 7's preconditions are not met

Step 7 says "with a record on the hub from step 3." Step 3 writes no record: a join adds a machine row, which `store/adoption.py:51` lists as `HUB_KEPT` and not counted, and `decisions` only reads. The hub stays empty, so adopt is not rejected with `hub_not_empty`. Also, `$WORK/laptop2` has no local store, and `check_laptop` rejects `no_store` before any network call (`operations/adopt_local.py:97-98`). Create a record and a store first, or expect `no_store`.

Also raised in run 2: "Verification walkthrough step 7 cannot run as written" (project-documents/user/slices/270-slice.join-by-code.md:379)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The key-adder rewrites a kept `hub.yaml` in place, so a killed run has no exit but a person editing the file

`scripts/hub_setup.py` is stdlib-only (lines 3–4), so it has no YAML parser. Line 262 appends missing keys to a kept file. A kill part-way leaves a partial key line. The next run sees no `invite_minutes` and appends again, leaving a stray key that `HubConfig` rejects (`hub_config.py:45`, `extra="forbid"`). The design gives no line-detection rule and no exit except editing the file. Write the whole file to a temporary name and rename it, as 265's plan says for `hub init` (`260-slices.the-hub.md`, line 154), and state the top-level key rule.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Proportionality: the key-adder duplicates 265, and some pieces can be cut

The plan gives "adds config keys a release requires" to 265's `hub init` (`260-slices.the-hub.md`, line 174). The design takes it forward because 270 may build first. That means a line-level YAML editor in a stdlib-only script, plus its tests. Cut options: the start error already names the missing key (`load_hub_config`), so hub-setup.md can give the one-line addition for upgrades, and the key-adder and its test can go. `cli/code_prompt.py` (line 98) is a separate module for one `input()` call and can be inlined into `join_command.py`. The purity grep test (line 256) can be a one-time check instead of a permanent test.

Also raised in run 2: "The hub_setup missing-key step is wider than this release needs and conflicts with 265's contract" (project-documents/user/slices/270-slice.join-by-code.md:262)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The exchange is a call with no token, which the architecture rules out

Architecture line 120 says "Every call carries the token; a call without a valid one is refused and logged." The exchange carries none (no `Authorization` header, line 275). The plan accepts this exception (260-slices line 293), but neither "Departures" nor the design names it, and architecture line 120 needs the same amendment.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An expired code is refused before the lock, so the "clear it" branch can never run

Step 4 refuses a code whose end time has passed with no lock. Step 5 (line 187) takes the lock to "clear an expired code", but only codes that passed step 4 reach step 5, so that branch is unreachable. The state table says an expired row is "cleared by the next exchange" (line 125), and the test case at line 396 says a wrong try against an expired code "clears it and counts nothing". Both need a write that step 4 forbids. Fix: test expiry under the lock in step 5 and keep the plain read for unknown machine and no code, or drop the exchange from lines 125 and 396.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A plan success criterion is changed without a departure

Plan line 306 says "A fixture client joined before the upgrade still has its next call served after it." Design line 324 serves it only "once the client is at version 6", so the call is refused until upgraded. Finding 1 makes the design's reading follow, but the plan's wording is not met and "Departures" does not list it. Record it, and align the plan's wording with the design.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Exchange failure handling is incomplete, and the first retry bullet describes a path the code does not take

D7 covers no reply, a non-door answer, and a wrong hub proof. Not covered:
- The exchange's other door refusals: `door_version`, `malformed_call` and `hub_fault` (`wire/protocol.py:166-180`). `result_of_reply` would raise them, but the design says nothing about them.
- A certificate mismatch at the POST. `client/call.py:234-237` raises `HubCertificateError` and never retries. The exchange must do the same, and the design should say so.
- Bullet 1 says "nothing at the address" is retried for the retry time. But `fetch_certificate` runs first (Data Flow step 2, line 112). It makes one connection with a connect timeout and no retry (`client/trust.py:37-64`), so the failure arrives in about the connect time. Walkthrough step 6 (line 454) says "unreachable after the retry time". Make both match the code.

Each needs one line in D7 and one test case.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The new route's lock and latency are not restated against the architecture's load-test requirement

Architecture line 290 says network code needs a load test that asserts a bound on call time and that no tick is starved. The exchange takes the process-wide `_CALL_ORDER` for every code-waiting machine (line 187; `hub/calls.py:355`). The design says only that the existing load test "still passes." Restate a target for `/join` (lock hold: one plain read and one write, no scrypt on the hub), and say whether the existing load test covers it or a join is added to it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The verification walkthrough and Success Criteria repeat the Test Cases, and some mechanisms can be cut

- Verification Walkthrough steps 4–6 and 8 restate Functional Requirements 317–319 and 322–323 and Test Cases 396–397. Keep step 2 and the commands; reduce the rest to pointers.
- The Operator Walkthrough (445–460) covers the same flows.
- Special Considerations 442–443 repeat D4's log rules.
- The Migration Plan store bullet (268) restates `scripts/update_live.py` (`main`, lines 605–612), so it can be a pointer.
- `code_expires_at` in `hub machines` JSON (line 246) has no consumer the design names. Drop it, and keep the text line `code: until <time>`.
- `cli/code_prompt.py` (line 98) is one small function. Inline it in `cli/join_command.py`.

Each cut shrinks the diff without losing coverage.

Reviewer: haiku-xhigh, run 2

### [NOTE] `hub machines` becomes a write, so it fails during an adoption load

`hub machines` is read-only today (`hub/admin.py:96-99`). Clearing expired codes in a write transaction makes it fail with `LocalStoreClosedError` while the `loading` mark is set (`store/store.py:182`). The window is short and the failure is loud, so it is not data loss. Say so, or read first and write only when an expired code exists.

Reviewer: haiku-xhigh, run 1

### [NOTE] A killed `join` leaves a saved certificate with no client file

Line 129 says "the client keeps nothing until the exchange has passed." A kill between saving the certificate and writing the client file leaves one behind. Nothing reads it without a client file, a new `join` overwrites it, and `leave` removes it. So it has exits, but the claim at line 129 is inaccurate, and the state table (lines 122–127) omits it.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--code` puts the one-time code in shell history and the process list

The Value section (line 39) rightly says the token and fingerprint stay out of shell history. The code, valid for `invite_minutes`, can appear there and in `ps` if `--code` is used. The Risk section (lines 413–421) does not mention it. Note it, and keep the prompt as the documented path.

Reviewer: haiku-xhigh, run 1

### [NOTE] Under `-j`, a terminal prompt for the code may land on stdout

Line 208 says the command prints `code: ` and reads a line on a terminal. It does not say which stream the prompt uses, and `-j` output must stay JSON. State that the prompt goes to stderr.

Reviewer: haiku-xhigh, run 1

### [NOTE] The exchange's time bound is not restated

Architecture lines 128–129 fix the network times as constants, and line 290 requires a load test for network code. D7 says "as a call does" but gives no bound for the exchange, which is the door's `CALL_BOUND_SECONDS` (43 s). Restate it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Some adoption-load details are missing from D3

D3 names the read and the insert. `RENAME_LOCAL_MACHINE` (`store/adoption.py:102-105`) also takes `calling.values` (`hub/adoption_load.py:125-128`), so it changes with the new columns too.

Reviewer: haiku-xhigh, run 1

### [NOTE] The port 8443 is written in three places

`DEFAULT_HUB_PORT` (line 83) is a new constant in `wire/address.py`. `scripts/hub_setup.py:35` has `HUB_PORT = 8443`, and `hub.yaml.example` has the same value. The script cannot import `amoeba`, so some repetition is unavoidable. Say so, so the port is not thought to be defined once.

Reviewer: haiku-xhigh, run 1

### [NOTE] The upgrade command in the operator walkthrough differs from the one the hub prints

Step 1 says `uv tool install --upgrade amoeba-ai`. `UPGRADE_COMMAND` in `wire/protocol.py:368` is `uv tool install --force amoeba-ai`, which is what a refused client is told. Use one of them consistently.

Reviewer: haiku-xhigh, run 1

### [PASS] Dependency directions hold

`wire/join_code.py` imports nothing from `amoeba`, which matches `wire/__init__.py`. Hub and client share only `wire`. The new `store/machine_invites.py` takes times from its caller, as architecture line 66 requires. Prerequisites 260 and 264 are merged (commit `5740102a`).

Reviewer: haiku-xhigh, run 1

### [NOTE] `split_address` accepts an unbracketed IPv6 address, so test case line 391 fails

`"::1".rpartition(":")` gives host `:` and port `1`. The numeric-port and no-space checks pass, so `split_address` accepts it. `with_default_port` (line 206) leaves it alone because the text has a colon. Fix: have `split_address` reject an unbracketed host that contains a colon. That also changes `hub.yaml` and client-file parsing, so say so in the design.

Reviewer: haiku-xhigh, run 2

### [NOTE] Per-cause logging needs a change to the refusal line

`Refuser.refuse` logs only the code and the machine (`hub/call_refusals.py:47`; `hub/hub_log.py:39-46`). D4 needs one of five causes in the same line. That means extending `refusal_line`, whose parameters `tests/hub/test_hub_log.py:77-78` pins. Say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] A killed join leaves two states the design does not name

The `finally` in `client/join.py:85-89` runs for exceptions, not for a killed process. Two windows: (a) after the certificate is saved and before the client file, which leaves a stray certificate with no client file (`leave` removes it, so an exit exists); (b) a re-join killed after the certificate is overwritten, which leaves the old client file pointing at a certificate that may belong to another hub. The exit is a join with a fresh code, which rewrites both. Name both in the State Management table.

Reviewer: haiku-xhigh, run 2

### [NOTE] The join reply carries no work flag, against architecture line 187

Architecture line 187 says every hub reply to any call carries the work flag. The done reply here is `{token, hub_proof}` only. The gap is covered, because `hello` follows and carries the flag. Say so in D4 or under "Departures".

Reviewer: haiku-xhigh, run 2

### [NOTE] Architecture line 86 says hub.yaml holds only serving-process keys, but `invite_minutes` is read by an admin command

Architecture line 86 limits `hub.yaml` to what "only the serving process needs." Line 140 puts `invite_minutes` in `hub.yaml`, and the design follows line 140. Amend line 86, or note the choice under "Departures."

Reviewer: haiku-xhigh, run 2

### [NOTE] The fingerprint salt is named as both text and raw bytes

D1 says the salt holds "the 32 bytes of the certificate's SHA-256". `fingerprint()` returns 64 hex characters (`wire/fingerprint.py:9-20`), and Data Flow (line 105) says "the certificate's fingerprint." Pick one form (raw bytes from `hashlib.sha256(der).digest()` would do) and give a test vector.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two argparse and prompt details are unspecified

- The positional `ADDRESS` and the existing `--address` both become `address` in argparse (`cli/join_command.py:36-48`). Give them distinct destinations.
- The code prompt (line 208) does not say where it goes. With `-j`, a prompt on stdout breaks the JSON. Send it to stderr, or refuse the prompt under `-j`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Verification step 3 needs a terminal

`join` without `--code` and with stdin not a terminal exits 2 (line 208), so step 3 as written needs a person at a terminal. Use `--code` for the lower-case, unhyphenated form, which still tests normalization, and keep the typed prompt as a separate manual check.

Reviewer: haiku-xhigh, run 2

### [NOTE] The operator walkthrough covers only an upgrade, not a clean start

Steps 1–10 start from hammerhead, which already exists. A clean start is `scripts/hub_setup.py --host <host> --invite <machine>` (its output now includes the code), then `amoeba join <host> --id <machine>` on a machine with Amoeba installed. Both work from the code. Write that path out, since the plan leaves `hub init` to replace the script.

Reviewer: haiku-xhigh, run 2

### [NOTE] Interfaces Required names the wrong module for two items

`Refuser` is in `hub/call_refusals.py`, not `hub/app.py`. `result_of_reply` is in `client/call.py` and is not listed as a client interface. Correct the paths.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 27796 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 158
- Tokens — prompt / cached / cache write / completion / reasoning: 13980230 / 13392658 / 587426 / 356615 / not computed
- Duration: 1575.6 s
- Cost: $1.85
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Resolved 20261202 in `270-slice.join-by-code.md`, with amendments to `260-slices.the-hub.md` and `260-arch.the-hub.md`. Findings are in the order of the frontmatter list.

- **F001 (door version raised):** Decided. The door version stays 5; the plan's "The door" bullet and Interfaces line are amended, and the choice is listed under Departures.
- **F002 (lost reply not repeated safely):** Decided. Listed under Departures, D7 says it is the one call whose repeat does not return the first result, and the architecture's repeat rule now names the exception.
- **F003 (consumer list):** Decided. The Migration Plan now lists every `src/` file that imports the join line or names `join <line>` / `adopt <line>` in a message, and every test file, from a fresh search.
- **F004 (error notes do not exist):** Decided. `cli/main.py` is added to Component Structure, and D6 says its boundary is changed to print an exception's notes.
- **F005 (certificate "removed"):** Decided. State Management and D6 now say the certificate is put back to what it was; a test case covers a failed `hello` on a re-join.
- **F006 (broken tests not listed):** Decided. D9 names each test and its new expectation, the fixtures that write `hub.yaml`, and moves the `fingerprint()` test to `tests/wire/test_fingerprint.py`. `test_times.py` is unchanged because of F001.
- **F007 (`invite_machine` contract):** Decided. `invite_machine` is deleted; `set_invite` and `spend_invite` replace it, and the 22 test files seed through `machine_with_token` in `tests/hub/call_support.py` (D3).
- **F008 (`result_of_reply` and the retry loop):** Decided. `call`'s loop becomes `send`, shared with the exchange, and `result_of_reply` takes the address and machine name. Rejected in part: the adoption upload's loop is not folded in, because it streams a body under its own times and is not changed by this slice.
- **F009 (404 rule reads a status):** Decided by cutting the rule. An old hub is treated as no reply, as everywhere on the door, and the unreachable error for this call says to upgrade the hub (D7, test case).
- **F010 (scrypt `maxmem`, encodings):** Decided. Confirmed here that the call fails without `maxmem`; D1 adds `SCRYPT_MAXMEM` and states every byte encoding. A test-vector line is added to Test Cases.
- **F011 (log line cannot carry the cause):** Decided. `refusal_line` and `Refuser.refuse` take an optional cause; the fifth wrong try logs `tries_used_up` (D4, Component Structure, test case).
- **F012 (`::1`, address errors):** Decided. `with_default_port` refuses more than one colon without brackets, and its `ValueError` becomes a `JoinError` (D5, test case).
- **F013 (`JoinCodeCost` cannot reach subprocesses):** Decided by cutting the seam. There is no test-only scrypt setting; tests that need only a token seed it, and real joins pay the real cost (D9).
- **F014 (`create_app` parameter):** Decided. Component Structure names the new argument, its two callers, and `_CALL_ORDER` becoming the public `CALL_ORDER`.
- **F015 (write path has no failure handling):** Decided. D4 routes exceptions through `Refuser.for_exception` with the code unspent; test cases cover the `loading` mark and a changed certificate.
- **F016 (no unreachable test line):** Test. Line added.
- **F017 (step 3 needs a terminal):** Decided. Step 3 uses `--code`; the prompt is its own step for a person at a terminal.
- **F018 (step 7 preconditions):** Cut. The hand-run adoption step is removed; the walkthrough points to the tests that cover it.
- **F019 (key-adder rewrites in place):** Cut with F020; there is no key-adder.
- **F020 (proportionality):** Cut. The key-adder, `cli/code_prompt.py` (now `read_code` in `cli/join_command.py`) and the permanent purity test (now a search in the walkthrough) are removed. The upgrade adds one line to `hub.yaml`, given in `docs/hub-setup.md`; a missing key stops the start and names itself.
- **F021 (call with no token):** Decided. Listed under Departures, and the architecture's token rule now names the exception.
- **F022 (expired branch unreachable):** Decided. Expiry is tested under the lock; the plain read refuses only an unknown machine or null code columns (D4, test case).
- **F023 (criterion changed):** Decided by F001. The criterion is back to the plan's wording.
- **F024 (exchange failures incomplete):** Decided. D7 is rewritten: the fetch fails after the connect time with no retry, other refusals and a certificate mismatch are named, with test cases; operator step 6 matches.
- **F025 (lock and load test):** Decided. Technical Requirements state the lock hold and add one join to `tests/load/test_door_load.py` under its existing bound.
- **F026 (repetition):** Cut in part. Walkthrough steps reduced to pointers, the two Special Considerations lines and the store migration detail removed, the prompt inlined. Rejected: dropping `code_expires_at` from `hub machines -j`, because `-j` is the machine-readable form of what the text shows and the tests read it. The Operator Walkthrough stays; the repo's design rules require it.
- **F027 (note, `hub machines` becomes a write):** Text removed. `hub machines` stays a read and only hides an ended code.
- **F028 (note, killed join leaves a certificate):** Wrong fact corrected in State Management.
- **F029 (note, `--code` in shell history):** No change.
- **F030 (note, prompt stream under `-j`):** No change; left to the task breakdown.
- **F031 (note, time bound):** No change beyond D7 naming `CALL_BOUND_SECONDS`.
- **F032 (note, adoption-load details):** No change.
- **F033 (note, port in three places):** No change; the design does not claim one definition.
- **F034 (note, upgrade command):** The step no longer gives a client upgrade command, because clients need none to keep calling.
- **F035 (pass):** No change.
- **F036 (note, `split_address` accepts `::1`):** Resolved with F012, in `with_default_port` only, so `hub.yaml` and client-file parsing do not change.
- **F037 (note, refusal line):** Resolved with F011.
- **F038 (note, killed join states):** Resolved with F028.
- **F039 (note, no work flag):** No change; `hello` follows and carries it.
- **F040 (note, `hub.yaml` scope):** Wrong fact corrected in the architecture, and listed under Departures.
- **F041 (note, salt form):** Resolved with F010: raw bytes.
- **F042 (note, argparse and prompt details):** No change; left to the task breakdown.
- **F043 (note, step 3 terminal):** Resolved with F017.
- **F044 (note, clean start):** No change.
- **F045 (note, wrong modules):** Corrected in Interfaces Required.
