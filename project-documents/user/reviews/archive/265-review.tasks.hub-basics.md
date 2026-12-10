---
docType: review
layer: project
reviewType: tasks
slice: hub-basics
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/tasks/265-tasks.hub-basics.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261209
dateUpdated: 20261209
reviewedSha: cf98849b9e0b33ef532f179e911b321a5fc18ba5
reviewedBlob: 202b7dbf3c3553ac18d243df93a6f4a2966ff78a
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/265-tasks.hub-basics.md"
    chars: 37562
    sha256: a4e4b94a6ba9f1c2d48c636f696c3086b6e7fa345a6ea6977dc0d7c70cb6e7d8
    whole: true
  - key: against
    path: "project-documents/user/slices/265-slice.hub-basics.md"
    chars: 51060
    sha256: 2e39b98bcbd7169ebd992309c6ef9999a8c505ff93298806f502f70135e80e74
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27224
    sha256: 62aa6301e7ed7db2443921b4ac1e450d9146d58fcce0f0d9ab08f8bd0efd2368
    whole: true
filesRead:
  - "src/amoeba/client/call.py"
  - "src/amoeba/client/errors.py"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/config/starter.py"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/cli/init_command.py"
  - "scripts/update_live.py"
  - "tests/test_ci_gates_load.py"
  - "tests/test_container_files.py"
  - "tests/cli/test_version_cli.py"
  - "tests/cli/test_help_format.py"
  - "src/amoeba/wiring.py"
  - "scripts/hub_setup.py"
  - "src/amoeba/wire/atomic_file.py"
  - "docker/compose.example.yaml"
  - "tests/scripts/test_update_live.py"
  - "tests/hub/test_hub_config.py"
  - "docs/config-contract.md"
  - ".dockerignore"
  - "tests/test_import_boundaries.py"
  - "tests/test_wheel_contents.py"
  - "tests/hub/test_admin.py"
  - "src/amoeba/client/client_file.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/wire/protocol.py"
  - ".github/workflows/ci.yml"
  - "tests/cli/test_init_command.py"
  - "src/amoeba/config/home.py"
  - "tests/conftest.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/client/trust.py"
  - "tests/hub/test_joined_entry_points.py"
  - "tests/test_home_access.py"
  - "tests/test_json_unchanged_269.py"
searches:
  - "list_files src/amoeba/{hub,client,config,cli,wire}/*.py in ."
  - "list_files tests/{load,scripts,hub,cli,client}/**/*.py in ."
  - "list_files {.github/workflows/*,.dockerignore,docker/*,scripts/*,tests/test_*.py,tests/user_configs.py,tests/update_live_support.py} in ."
  - "grep HELLO_MACHINE_KEY|HELLO_CALL|UPGRADE_COMMAND|DOOR_VERSION|TICK_TIMES|CONNECT_SECONDS|READ_SECONDS|class DoorTimes|PUBLIC_FILE_MODE|TEMPORARY_SUFFIX|def write_through_rename|def done_reply|class RefusalCode|class HubRefusedError|class ClientFileError|class HubUnreachableError|class HubCertificateErro\u2026 in src"
  - "grep def pinned_context|raise |except |def load_client_file|def read_client_address|def _missing_file|def read_yaml_document|def read_config_text in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/trust.py /Users/manta/source/repos/manta/amoeba/src/amoeba/client/client_file.py /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep def pinned_context|def load_client_file|def read_client_address|raise |except  in /Users/manta/source/repos/manta/amoeba/src/amoeba/client"
  - "grep version|PACKAGE_NAME in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep ^def |^class |^[A-Z_]+(: Final)? ?=|^[A-Z_]+: Final|Steps\\(|@dataclass in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep ^def |^class |^[A-Z_]+(: Final)? ?=|Steps\\(|^import|^from in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep joined|config.yaml|config_path|Steps\\( in /Users/manta/source/repos/manta/amoeba/tests/cli/test_init_command.py"
  - "grep hub_setup|compose\\.example|docker/|usr/share|IMAGE_CONTRACT_DOC|config-contract\\.md in /Users/manta/source/repos/manta/amoeba"
  - "grep load|artifacts|pyyaml|PyYAML|\\\"yaml|dependencies|markers|addopts|testpaths in /Users/manta/source/repos/manta/amoeba/pyproject.toml /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep artifacts|pyyaml|\"PyYAML|dependencies|testpaths|addopts|wheel in pyproject.toml"
  - "grep hello|hub_version|\"machine\"|HELLO|def test_|\\\"work\\\" in tests/hub/test_app.py"
  - "grep hello|HELLO|\"machine\"|\"work\" in tests/hub/test_handle_call.py"
  - "grep \"work\": False|'work': False|\"machine\": \"alpha\", \"work\"|hello.*result|hub_version in tests"
  - "grep artifacts|hub.yaml.example|hub\\.Dockerfile|compose in pyproject.toml"
  - "grep ^def (client_file_path|pinned_cert_path|installed_config_home|installed_state_home|state_home|config_home)|^(CLIENT_FILE_NAME|PINNED_CERT_FILE_NAME|PACKAGE_NAME)|OPERATIONAL_ERRORS|ConfigError in src/amoeba"
  - "list_files tests/{hub_fixture.py,conftest.py,hub/in_process_hub.py,hub/tls_server.py,update_live_support.py,scripts/test_update_live.py,scripts/test_hub_setup.py} in ."
  - "grep def amoeba_home|autouse|HOME in tests/conftest.py"
  - "grep def _operation_reply|def _writes|^def |hello in src/amoeba/hub/calls.py"
  - "grep EXIT_|= [0-9]+$ in src/amoeba/cli/exit_codes.py"
  - "grep add_argument|CONTAINER_UID|SERVE_WAIT|STARTER|COMPOSE|Dockerfile|hub.yaml|def main|print\\( in scripts/hub_setup.py"
  - "grep add_argument|JOIN_COMMAND =|def register_join|add_command in src/amoeba/cli/join_command.py"
  - "grep v0\\.3\\.|0\\.3\\.3 in .git"
  - "list_files .git/{refs/tags/*,packed-refs,HEAD} in ."
  - "grep \\\"standing\\\"|STANDING|\\\"--text\\\"|\\\"list\\\" in src/amoeba/cli"
  - "grep HubConfigError|load_hub_config in src tests"
  - "grep update_live\\.Steps\\( in tests/scripts/test_update_live.py"
  - "grep HubConfigError|load_hub_config in ."
  - "grep ^def test_|CONFIG_CONTRACT|cli-contract|hub-setup|hub_setup|HUB_ACTIONS|hub_commands|UPGRADE in tests/test_contract_docs.py"
  - "grep docker|hub_setup|compose|usr/share|Dockerfile|hub-setup in .github"
  - "grep hub-setup|hub_setup in ."
  - "grep ConfigError|OPERATION_ERRORS = in src/amoeba/operations/errors.py"
  - "grep rm-machine|\"backup\", \"empty\"|hub_action|HUB_COMMAND|register_hub in tests"
  - "grep ConfigError|except|stderr|def terminal_log|state|home in src/amoeba/cli/terminal_log.py"
  - "grep ^#+ .*(Hosting|hub)|hub-setup in README.md"
  - "grep ^#+  in docs/hub-setup.md"
  - "grep \\[\"init\"\\]|run_init|\"init\",|hub image|in the hub image|run `amoeba init`|CLIENT_FILE_NAME|client.yaml in tests"
  - "list_files src/amoeba/{hub,config,wire,client,cli}/*.py in ."
  - "list_files {tests/hub,tests/cli,tests/scripts,tests/client,tests/load,tests/config}/**/*.py in ."
  - "list_files {docker,hub,scripts,docs}/**/* in ."
  - "list_files tests/*.py in ."
  - "list_files src/amoeba/*.py in ."
  - "grep IMAGE_CONTRACT_DOC|usr/share/amoeba|config-contract\\.md in /Users/manta/source/repos/manta/amoeba"
  - "grep HELLO_MACHINE_KEY|HELLO_CALL|def done_reply|DOOR_VERSION|UPGRADE_COMMAND|PUBLIC_FILE_MODE|class RefusalCode in /Users/manta/source/repos/manta/amoeba/src"
  - "grep TICK_TIMES|CONNECT_SECONDS|READ_SECONDS|class DoorTimes|TEMPORARY_SUFFIX|def write_through_rename in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def program_version|PACKAGE_NAME|AmoebaHomeError|def client_file_path|def pinned_cert_path|def installed_config_home|def installed_state_home|CLIENT_FILE_NAME\\s*[:=]|PINNED_CERT_FILE_NAME\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^def call\\(|^def _attempt|OPERATIONAL_ERRORS\\s*[:=]|^def stderr_text|def add_command|def register_init|register_hub\\(|register_init\\(|version=version|add_argument\\(\\s*$|\"--version\"|\"-v\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def call\\(|^def _attempt|^OPERATIONAL_ERRORS|^def stderr_text|^def hub_version|^def _machine_name|^def test_|class TestFixtures|^def _load|^class FakeSteps|^def _join_as|^class Steps|^def install_hooks|^def main|^def installed_version|^def update\\b|^def restore\\b|^def record_installed|^def recorded\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |Steps\\(|_join_as\\(|joined|FakeSteps\\(|^[A-Z_]+\\s*(:\\s*\\w+\\s*)?=|import  in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep ^def test_|^def _|^class |\\.[a-z_]+\\(|^[A-Z_]+:?\\s*= in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_hub_setup.py"
  - "grep Steps\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"machine\": |\\{\"machine\"|\\\"work\\\": False|\\\"work\\\": false|\\\"hub\\\", \\\"serve\\\"|\\\"init\\\"|\\[\\\"init\\\", \\\"serve\\\"|\\\"serve\\\", \\\"invite\\\"|\\\"rm-machine\\\"|\\\"empty\\\"\\] in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep hub_setup|compose\\.example|docker/Dockerfile|dockerignore|config-contract\\.md\\b.*usr|hub-setup\\.md|container_files|IMAGE_CONTRACT_DOC in /Users/manta/source/repos/manta/amoeba"
  - "list_files {.dockerignore,.github/workflows/*.yml,.github/workflows/*.yaml,.gitignore,pyproject.toml} in ."
  - "grep class DoneReply|work: bool|\"work\"|work=|WORK_KEY|\\bwork\\b.*False in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep WORK_REPLY_KEY|WORK_PROBLEM_REPLY_KEY in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep ^def test_|config_path|config\\.yaml|joined|client_file|starter|fill_missing|read_client_address in /Users/manta/source/repos/manta/amoeba/tests/cli/test_init_command.py"
  - "grep fill_missing_keys|write_starter|starter_text|starter_values|_set_up_config|filled_text|hub_config_from_text|load_hub_config|fill_missing_hub|set_address in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep artifacts|\\[tool\\.hatch|\\[tool\\.pytest|addopts|testpaths|markers|\\[tool\\.pyright|strict|include|force-include|hub\\.yaml|starter_config|config-contract|version in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "list_files tests/{hub_fixture.py,hub/in_process_hub.py,hub/tls_server.py,conftest.py,user_configs.py,hub/backup_support.py,hub_clients.py} in ."
  - "grep def amoeba_home|autouse|monkeypatch\\.setenv|HOME|AMOEBA_HOME|def tree|^def |^@pytest in /Users/manta/source/repos/manta/amoeba/tests/conftest.py"
  - "grep ^class |^def |def hello|hello|_operation_reply|monkeypatch in /Users/manta/source/repos/manta/amoeba/tests/hub/in_process_hub.py"
  - "grep ^test_|^def test_ in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep OPERATION_ERRORS\\s*[:=]|^\\s+ConfigError,|ConfigError in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_commands.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep container image|hub image|usr/share|hub.yaml|amoeba hub|hub init|--version|hello in /Users/manta/source/repos/manta/amoeba/docs/config-contract.md"
  - "grep Hosting the hub|hub-setup|uv tool install in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep rm-machine|\"invite\"|\\\"machines\\\", \\\"rm|hub_action|HUB_COMMAND|register_hub in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep joined|config\\.yaml in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-arch.the-hub.md"
  - "grep pythonpath|sys\\.path|rootdir|import-mode in /Users/manta/source/repos/manta/amoeba"
  - "grep refs/tags/v0\\.3\\.3|^[0-9a-f]{40} refs/tags/v0\\.3\\.3 in /Users/manta/source/repos/manta/amoeba/.git/packed-refs"
  - "grep hub_setup|compose\\.example in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {.git/refs/tags/v0.3.3,scripts/__pycache__/*hub_setup*,tests/**/__pycache__/*hub_setup*,tests/**/__pycache__/*container_files*,docker/**/*} in ."
  - "grep \"hello\"|HELLO_CALL|\\\"--version\\\"|'--version'|\\\"-v\\\"|\\[project\\.scripts\\]|^amoeba =  in /Users/manta/source/repos/manta/amoeba"
  - "grep Path\\.home|getuid|os\\.environ|expanduser|\"HOME\"|st_uid|AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep purity|PURE|pure_modules|import_module|def test_ in /Users/manta/source/repos/manta/amoeba/tests/purity.py"
  - "grep from purity|import purity|purity\\.|tests\\.purity in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep state_layout|state_home|config_home|store_path|home|def terminal_log in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/terminal_log.py"
  - "grep def check_usage|state_layout|home in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/registration_arguments.py"
  - "grep --version|\"-v\"|'-v'|installed_version\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def test_|hello|HELLO|Final|dir\\(|__all__|vars\\(|startswith\\(\"HELLO|MACHINE_KEY in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep may have none in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/commands.py"
  - "grep with_work\\(|work_keys|def work_keys|_work_keys|call_work import in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
turns: 156
promptTokens: 10463647
cachedTokens: 9895097
cacheWriteTokens: 568430
completionTokens: 339918
durationSeconds: 1431.5
costUsd: 1.675701
runId: run-20261210-p5-3b93c27b
squadronVersion: 0.25.4
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "First `hub init` with no `--address` writes the example's placeholder address"
    location: "src/amoeba/hub/hub.yaml.example:11"
  - id: F002
    severity: concern
    category: existing-code
    summary: "Mechanical update count for `Steps(...)` is wrong: 12 direct constructions, not two"
    location: "tests/scripts/test_update_live.py:253"
  - id: F003
    severity: concern
    category: sequencing
    summary: "A kill after install, with no `installed-version` record, makes the rerun record the new version as the previous one"
    location: "scripts/update_live.py:650"
  - id: F004
    severity: concern
    category: existing-code
    summary: "Task 6.1's move list leaves out what `FakeSteps` and the joined tests need"
    location: "tests/scripts/test_update_live.py:113"
  - id: F005
    severity: concern
    category: ci
    summary: "CI gating for the new load test is implicit"
    location: "tests/test_ci_gates_load.py:58"
  - id: F006
    severity: concern
    category: error-handling
    summary: "`HubInitRejection` raised before `run_hub`'s `try` would escape as a traceback"
    location: "src/amoeba/cli/hub_commands.py:279"
  - id: F007
    severity: concern
    category: existing-code
    summary: "`load_hub_config` rewrite moves the read outside the `HubConfigError` wrap"
    location: "src/amoeba/hub/hub_config.py:82"
  - id: F008
    severity: concern
    category: error-handling
    summary: "An existing `hub.yaml` lacking `backup_dir` exits 3, not 1"
    location: "src/amoeba/config/starter.py:87"
  - id: F009
    severity: concern
    category: tests
    summary: "No step adds the wheel assertions that 3.1 describes"
    location: "tests/test_wheel_contents.py:39"
  - id: F010
    severity: concern
    category: coverage
    summary: "Task 9.1 moves only the compose assertions; the Dockerfile assertions are dropped silently"
    location: "tests/test_container_files.py:28"
  - id: F011
    severity: concern
    category: operability
    summary: "The fallback cleanup in 7.1 cannot find the compose project outside the hub directory"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:251"
  - id: F012
    severity: concern
    category: coverage
    summary: "Task 8.1 leaves out D6's first section, \"Whether you need one\""
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:258"
  - id: F013
    severity: concern
    category: architecture
    summary: "Defining `INIT` in `hub_commands` creates an import cycle"
    location: "src/amoeba/cli/hub_commands.py:57"
  - id: F014
    severity: concern
    category: proportionality
    summary: "Task 4.1 is too large for one function and one file"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:157"
  - id: F015
    severity: fail
    category: existing-tests
    summary: "Task 4.3's `Path.home()` breaks an existing test that no rule covers"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:173"
  - id: F016
    severity: concern
    category: sequencing
    summary: "`update_joined` cannot reuse `_read_back` as written"
    location: "scripts/update_live.py:444"
  - id: F017
    severity: concern
    category: test-coverage
    summary: "Task 9.3's search can match stale bytecode that exists in this checkout"
    location: "scripts/__pycache__/hub_setup.cpython-313.pyc"
  - id: F018
    severity: concern
    category: test-coverage
    summary: "The 3.3 fixture cannot pass 10.2's `usr/share/amoeba` check"
    location: "docker/compose.example.yaml:10"
  - id: F019
    severity: concern
    category: task-scope
    summary: "`args: AMOEBA_VERSION` can be read as the Compose list form, which passes no value"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:137"
  - id: F020
    severity: concern
    category: test-coverage
    summary: "The `--version` pre-check is tested only with an explicit list, not the console script's `argv=None`"
    location: "src/amoeba/cli/main.py:57"
  - id: F021
    severity: note
    category: docs
    summary: "`args: AMOEBA_VERSION` is not valid Compose syntax as written"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:137"
  - id: F022
    severity: note
    category: architecture
    summary: "The exception type from `backups_source` is unspecified and could create an import cycle"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:143"
  - id: F023
    severity: note
    category: correctness
    summary: "`set_address` writes the `--address` value into YAML unescaped"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:123"
  - id: F024
    severity: note
    category: docs
    summary: "File modes for new `hub.yaml`, `compose.yaml`, `Dockerfile` and `.dockerignore` are not given"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:163"
  - id: F025
    severity: note
    category: docs
    summary: "Design section list for 0.1 omits D4"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:63"
  - id: F026
    severity: note
    category: docs
    summary: "Context misdescribes where `PACKAGE_NAME` comes from"
    location: "src/amoeba/cli/parser.py:29"
  - id: F027
    severity: note
    category: tests
    summary: "Task 9.3 scans `tests/` for the deleted names"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:275"
  - id: F028
    severity: note
    category: proportionality
    summary: "`update_live.py` grows from 668 lines to about 770"
    location: "scripts/update_live.py:668"
  - id: F029
    severity: note
    category: docs
    summary: "Several tasks have no success line"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:164"
  - id: F030
    severity: note
    category: tests
    summary: "`--version` never-answers case is tested at `hub_version` level, not at CLI level"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:102"
  - id: F031
    severity: note
    category: correctness
    summary: "`main` must read `sys.argv` when `argv` is `None`"
    location: "src/amoeba/cli/main.py:57"
  - id: F032
    severity: note
    category: docs
    summary: "`amoeba --version` and the live update now record a call on the hub"
    location: "tests/hub/test_handle_call.py:124"
  - id: F033
    severity: note
    category: docs
    summary: "Step 7.1's failure rule commits after the markers have passed"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:251"
  - id: F034
    severity: pass
    category: coverage
    summary: "Test-case coverage and the `hub_version` exception list hold"
    location: "project-documents/user/slices/265-slice.hub-basics.md:400"
  - id: F035
    severity: pass
    category: sequencing
    summary: "Joined-previous-version is invisible to backup lookups"
    location: "scripts/update_live.py:384"
  - id: F036
    severity: pass
    category: sequencing
    summary: "Commit markers and dependency order are sound"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:105"
  - id: F037
    severity: note
    category: doc-accuracy
    summary: "Task 1.1 omits the `work` key from `hello`'s result"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:78"
  - id: F038
    severity: note
    category: test-coverage
    summary: "Task 1.3 does not name how to make a hub that answers without `hub_version` or a door-version refusal"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:89"
  - id: F039
    severity: note
    category: test-coverage
    summary: "Task 1.5 lacks the design's \"hub that never answers\" row for `--version`"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:102"
  - id: F040
    severity: note
    category: doc-accuracy
    summary: "Task 0.1's list of design sections to update omits D4"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:63"
  - id: F041
    severity: note
    category: sequencing
    summary: "Task 0.1's precondition assumes the task file is already committed"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:61"
  - id: F042
    severity: note
    category: doc-accuracy
    summary: "`cli/parser.py` imports `PACKAGE_NAME`; it does not define its own"
    location: "src/amoeba/cli/parser.py:29"
  - id: F043
    severity: note
    category: task-scope
    summary: "Task 3.2 does not name the error type its readers raise"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:143"
  - id: F044
    severity: note
    category: test-coverage
    summary: "Task 8.4's \"each action constant\" does not say which constants count"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:265"
  - id: F045
    severity: note
    category: test-coverage
    summary: "Task 6.5's `main` tests need patches the task does not name"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:234"
  - id: F046
    severity: note
    category: sequencing
    summary: "A first-run kill followed by a rerun without flags is rejected, not finished"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:167"
  - id: F047
    severity: note
    category: proportionality
    summary: "Proportionality is acceptable; the Context Summary is dense"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:40"
  - id: F048
    severity: note
    category: test-coverage
    summary: "The `config-contract.md` changes in 8.3 have no test"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md:263"
---

# Review: tasks — slice 265

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $0.7150 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.9589 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 26 → 20 findings | $0.0018 |

## Findings

### [FAIL] First `hub init` with no `--address` writes the example's placeholder address

Task 4.1 (line 159) says a first run uses `hub_example_text()` and, if the result has no `address`, rejects with "what `--address` must be". But the shipped example always has `address: replace-with-the-hub-host.example:8443` (hub.yaml.example:11). The "no address" check never fires, and the run writes the placeholder, which passes `split_address`. That breaks D1 ("`address` is never taken from the example"), the test at line 179 (no `hub.yaml`, no `--address`, exit 1), and the no-silent-placeholder rule. Fix: before the check, drop the example's `address` line on a first run, or check the value against the example's placeholder.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The example's placeholder address is never removed, so a first run with no `--address` publishes it" (src/amoeba/hub/hub.yaml.example:11)

Line 11 is `address: replace-with-the-hub-host.example:8443`. Task 2.3 (line 122) makes `hub_example_text()` return the example text. Task 4.1 (line 159) fills it, then says "No `address` in the result: the problem says what `--address` must be." On a first run the result always has an address, so that problem never fires. The run writes the placeholder into `hub.yaml`, `compose.yaml` publishes 8443, and `invite` prints the placeholder in the join command. The design says the opposite (design line 136: "`address` is never taken from the example... With neither, the run is rejected"), and test case 4.4 (line 179, no `hub.yaml` and no `--address`, exit 1) would fail. The same gap affects an existing `hub.yaml` that lacks `address` when no flag is given: `filled_text`'s "lacks ['address'] and there is no example" fires instead of the `--address` message. Fix: drop the example's `address:` line before filling, so that absence is what gets checked, and say so in 2.3 and 4.1.

### [CONCERN] Mechanical update count for `Steps(...)` is wrong: 12 direct constructions, not two

Task 6.2 (line 218) and Context line 42 say `Steps(...)` is built "in the two tests". The file has 13 `update_live.Steps(` occurrences: `FakeSteps.steps` (line 148) and 12 direct ones at lines 253, 463, 494, 578, 596, 616, 639, 676, 708, 751, 831 and 857. `Steps` is a frozen dataclass with no defaults (scripts/update_live.py:144-155), so adding `hub_version` raises `TypeError` in all 12 unless each is updated. The general rule (line 53) covers them, but the stated count is wrong. Correct the count and list the lines.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The task says two direct `Steps(...)` constructions; the file has twelve" (tests/scripts/test_update_live.py:253)

Line 42 and 6.2 (line 218) say two. `grep` finds twelve direct `update_live.Steps(` constructions, at lines 253, 463, 494, 578, 596, 616, 639, 676, 708, 751, 831 and 857, plus `FakeSteps.steps()` at line 148. `Steps` gains a required sixth field, so every one of them raises `TypeError` until updated. The mechanical rule (line 53) covers them, but the stated count will leave an implementer believing most are unaffected. Fix: say "every `Steps(...)` in the file".

### [CONCERN] A kill after install, with no `installed-version` record, makes the rerun record the new version as the previous one

`main` picks the previous version with `args.previous or recorded_version() or installed_version()`. The record is written only at the end of a successful update or restore (update_live.py:501, 402-404). On a machine whose first joined update was killed after install, there is no record. The rerun's `installed_version()` now reads the new version, so `update_joined` (line 222) overwrites `joined-previous-version` with it. A later failed read-back then reinstalls the broken version. Lines 228 and 234 say the rerun "still finds the old version in the record", which holds only when a record exists. Fix: check an existing `joined-previous-version` file before `installed_version()`. That is safe, because any successful update writes the record first. Add a test with no record.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A kill after the joined install, with no `installed-version` record, makes the rerun record the new version as the restore point" (scripts/update_live.py:650)

Task 6.4 (line 228) takes the previous version from `--previous`, then `recorded_version()`, then `installed_version()`. The record is written only at the end of a successful update or restore (`record_installed`, `scripts/update_live.py:400-404`). On a machine with no record, a first update killed after `steps.install` leaves the new version installed. The rerun's `installed_version()` then reports the new version, and `update_joined` overwrites `joined-previous-version` with it. Design line 227 and test case design line 448 promise that the rerun "still finds the old version in the record", which only holds once a record exists. Task 6.5's killed-update test may pass `previous` straight to `update_joined`, which would not exercise the chain. Fix: read `joined-previous-version` before `installed_version()`, and have the killed-update test call `main(["update"])` on a home with no record.

### [CONCERN] Task 6.1's move list leaves out what `FakeSteps` and the joined tests need

`FakeSteps.steps()` uses `fake_status` (line 153), and `FakeSteps._migrate` calls `_write_cf_projects` (line 162). Neither is in 6.1's list (line 210). Moving `FakeSteps` without them fails every update test with a `NameError`. The joined tests in 6.5 also need the `live` fixture (line 87) and `_seed_member` (line 64), which 6.1 neither moves nor re-homes. Fix: add `fake_status`, `_write_cf_projects`, `_seed_member` and `live` (or a conftest) to 6.1.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The 6.1 move list omits helpers that the moved code and the joined tests need" (tests/scripts/test_update_live.py:113)

Task 6.1 (line 210) moves the loader, constants, `_status_document`, `_join_as` and `FakeSteps`. But `FakeSteps.steps()` uses `fake_status` (defined at line 113, passed as `status=` at line 153), and `FakeSteps._migrate` uses `_write_cf_projects` (line 167). The joined test that moves to `test_update_live_joined.py` (line 233) takes the `live` fixture (line 87), which uses `_seed_member` (line 64). Moving `FakeSteps` alone leaves unresolved names. Fix: add `fake_status`, `_write_cf_projects`, `_seed_member` and `live` to 6.1's list.

### [CONCERN] CI gating for the new load test is implicit

Task 1.3 adds `tests/load/test_hub_version_load.py` (line 91) and no CI step. The gate already exists: the `Tests` step is a bare `uv run pytest`, and `addopts` ignores only `tests/live` (`pyproject.toml:70`; `test_ci_gates_load.py:1-9, 58-71`). The rule requires gating not to be left implicit. Fix: state in 1.3 that the file runs under the `Tests` step and that `test_ci_gates_load.py` guards it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The new load test's CI gate is left implicit" (.github/workflows/ci.yml:39)

Task 1.3 (lines 88–92) adds `tests/load/test_hub_version_load.py` and names no CI step. The gate already exists: the `Tests` step (`uv run pytest`, ci.yml:39–40) collects `tests/load` because `addopts` ignores only `tests/live` (`pyproject.toml:70`), and `tests/test_ci_gates_load.py` enforces that. The task should say so, so the gate is explicit and nobody adds a redundant step.

### [CONCERN] `HubInitRejection` raised before `run_hub`'s `try` would escape as a traceback

`run_hub` calls `state_layout()` (line 281) and the guards before its `try` (line 286), and its only `except` is for `AdminRejection` (lines 306-308). Task 4.3 (line 174) says to dispatch `init` before `state_layout()` and the guards, and to catch `HubInitRejection` "beside" the `AdminRejection` catch. An init rejection raised before the `try` is not caught, so the output is a traceback, not `rejected:` with exit 1 as 4.4 requires. Fix: give the init dispatch its own `try`, or catch inside `run_hub_init`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The `HubInitRejection` catch placed beside `AdminRejection` never sees the init branch" (src/amoeba/cli/hub_commands.py:279)

`run_hub` calls `state_layout()` at line 281, runs the guards at 282 and 285, opens `try:` at 286, and catches `AdminRejection` at 306. Task 4.3 (line 174) dispatches `init` before `state_layout()` and both guards, and catches `HubInitRejection` "beside `AdminRejection`." A branch placed before the `try` is outside that `except`. `cli/main.py::_run` (lines 109–127) does not catch `HubInitRejection` either, so a rejection becomes a traceback instead of `rejected:` and exit 1, which design D1 and test 4.4 require. Fix: say that the init branch and its `except` live in `run_hub_init`, or that the dispatch gets its own `try`.

### [CONCERN] `load_hub_config` rewrite moves the read outside the `HubConfigError` wrap

Today the `try` in `load_hub_config` covers `read_yaml_document` and re-raises as `HubConfigError` (hub_config.py:90-98). Task 2.3 (line 121) makes it `hub_config_from_text(path, read_config_text(path, kind="hub config"))`. `read_config_text` raises a plain `ConfigError` for a missing file (config/user_config.py:183-186), outside any wrap. `tests/hub/test_hub_config.py:100-107` expects `pytest.raises(HubConfigError)` for a missing file, so it fails. That contradicts 2.3's "passes unchanged" (line 124) and the docstring's "Raises: HubConfigError: the file is missing". Fix: do the read inside the wrap.

Reviewer: haiku-xhigh, run 1

### [CONCERN] An existing `hub.yaml` lacking `backup_dir` exits 3, not 1

Task 4.1 (line 159) converts only `HubConfigError` into a problem. But `fill_missing_hub_keys` calls `filled_text`, which raises a plain `ConfigError` for "lacks [...] and there is no example" (starter.py:87, kept by 2.1). That escapes as exit 3 with no file and key list. Test 4.4 (line 179) and the design require exit 1 naming the file and key. Fix: catch `ConfigError` for the `hub.yaml` step (`HubConfigError` is a subclass).

Reviewer: haiku-xhigh, run 1

### [CONCERN] No step adds the wheel assertions that 3.1 describes

Task 3.1 (line 139) says `tests/test_wheel_contents.py` "asserts both are in the wheel". The file (lines 39-44) asserts only the existing names. No task adds the two constants or asserts, yet 10.3 (line 289) expects the test to pass with both templates. Fix: add the assertions to 3.1.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 9.1 moves only the compose assertions; the Dockerfile assertions are dropped silently

`tests/test_container_files.py` also pins the Dockerfile: the `ENTRYPOINT` exec form of `hub serve` (lines 28-31), `USER amoeba` (34-36), the `VOLUME` list (39-46) and the example `COPY` lines (49-55). Task 9.1 (line 273) covers only compose assertions. Nothing in 3.3 or 4.5 tests the generated Dockerfile (3.3 at line 150 covers the compose only), so deleting the file removes the entrypoint guard. Fix: have 9.1 name each Dockerfile assertion and say whether the generated file keeps it or D2 drops it (`USER`, `VOLUME`, `COPY`, `uv sync` are intentionally gone). Add a `dockerfile_text()` test to 3.3.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The fallback cleanup in 7.1 cannot find the compose project outside the hub directory

The fallback `docker compose -p amoeba down --rmi all` has no `-f`, so it works only from inside the hub directory. If the shell is gone, nothing points Compose at the file. Fix: `docker compose -f "$RUN_HOME/amoeba-hub/compose.yaml" -p amoeba down --rmi all`, using the printed `$RUN_HOME`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 8.1 leaves out D6's first section, "Whether you need one"

D6 (design) lists "Whether you need one. One machine needs no hub and nothing on the page" as the first section. Task 8.1 (line 258) begins at "start". Fix: add the section.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Defining `INIT` in `hub_commands` creates an import cycle

Task 4.3 (line 172) has `register_hub` call `register_hub_init` in `cli/hub_init_command.py`, and says `INIT` lives in `hub_commands`. The new module needs `INIT` for its `add_command` call, so it imports from `hub_commands`. `hub_commands` imports the new module at the top, above where its constants are defined (lines 46-54). That is a partially initialised module `ImportError` at CLI startup. Fix: define `INIT` in `hub_init_command` and import it into `hub_commands`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 4.1 is too large for one function and one file

Task 4.1 (lines 157-164) puts five files' plans, the `hub.yaml`, `config.yaml`, backups and owner rules, the rejection list and the output plan into `hub/init.py`, which 4.2 also fills. That is well past the ~50-line function and ~300-line file guidance. Fix: move the owner check and the backups-directory rule into `hub/init_files.py` (or a separate `hub/init_checks.py`), and keep their tests in 4.4.

Reviewer: haiku-xhigh, run 1

### [FAIL] Task 4.3's `Path.home()` breaks an existing test that no rule covers

Line 173 says `run_hub_init` takes the hub directory as `Path.home() / "amoeba-hub"`. `tests/test_home_access.py::test_no_other_module_reads_the_variable_or_asks_for_the_users_home` walks every module under `src/amoeba` except `config/home.py` and fails on any `Path.home()` call. No rule in the task file covers that test, and nothing exempts `cli/hub_init_command.py`, so the "checks pass" criteria in 10.3 cannot hold. Fix: add `hub_directory()` to `config/home.py` returning `Path.home() / "amoeba-hub"`, and have `run_hub_init` call it. The hub directory is not an `AMOEBA_HOME`, so the "no home function" rule for `plan_hub_init` (line 164) is unaffected.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `update_joined` cannot reuse `_read_back` as written

Task 6.3 (line 222) says `update_joined` reads back "reusing `_read_back`'s checks rather than copying them." `_read_back(expected_members, steps)` needs a member count, and `update()` gets it from `member_count(store_path())` at line 466, before anything else runs. On a joined machine with no local store, `member_count` cannot open the file, and the task does not say where the count comes from. Fix: say how the store-dependent check is skipped for a joined machine, for example by taking the count only when a store exists.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 9.3's search can match stale bytecode that exists in this checkout

Line 275 says the test searches `src`, `tests`, `scripts`, `docker`, `README.md` and `docs` for `hub_setup` and `compose.example`, and says nothing about tracked files only. This checkout holds `scripts/__pycache__/hub_setup.cpython-313.pyc`, `tests/scripts/__pycache__/test_hub_setup.cpython-313-pytest-9.1.1.pyc` and `tests/__pycache__/test_container_files.cpython-313-pytest-9.1.1.pyc`, whose bytes contain those strings. A filesystem scan fails locally after the deletion, while the `git grep` in 9.2 (line 276) passes. Fix: search `git ls-files` output, or skip `__pycache__`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The 3.3 fixture cannot pass 10.2's `usr/share/amoeba` check

Line 148 makes the fixture the exact text of `docker/compose.example.yaml`. That file's header (lines 10–11) names `/usr/share/amoeba/hub.yaml.example` and `/usr/share/amoeba/config-contract.md`. Line 286 requires `git grep -n "usr/share/amoeba" -- src tests docs` to print nothing, and `tests/hub/fixtures/` is inside that scope. Fix: exclude `tests/hub/fixtures/` in 10.2, or have 3.3 drop the header comment and say so.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `args: AMOEBA_VERSION` can be read as the Compose list form, which passes no value

Line 137 says the build has `args: AMOEBA_VERSION`. In list form Compose takes the value from the shell, so `docker compose up -d --build` (the page's command, design line 247) builds with no version and `pip install amoeba-ai==` fails. Design line 157 needs the version in the compose file. Fix: specify the map form, `args: { AMOEBA_VERSION: <version> }`, with the version as a named placeholder.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The `--version` pre-check is tested only with an explicit list, not the console script's `argv=None`

`pyproject.toml:19` runs `amoeba.cli.main:main` as the console script, which calls it with no arguments, so `argv` is None. Task 1.4 (line 95) says "when the first argument is `--version`" and does not say how to read it when `argv` is None. Task 1.5 (line 102) calls `main([flag])`, so an `argv[0]` check that fails on None would pass the suite. Fix: read `sys.argv[1:]` when `argv` is None, and add one test that calls `main()` with `sys.argv` patched.

Reviewer: haiku-xhigh, run 2

### [NOTE] `args: AMOEBA_VERSION` is not valid Compose syntax as written

Compose requires `build.args` to be a mapping or a list. Write `args: {AMOEBA_VERSION: "<version>"}` explicitly.

Reviewer: haiku-xhigh, run 1

### [NOTE] The exception type from `backups_source` is unspecified and could create an import cycle

Task 3.2 says `backups_source` "raises a rejection naming the file". If that type is `HubInitRejection`, which lives in `hub/init.py` (4.1, line 158), then `init_files` imports `init` while `init` imports `init_files`. Name a `ConfigError` in `init_files` and let `init` convert it.

Reviewer: haiku-xhigh, run 1

### [NOTE] `set_address` writes the `--address` value into YAML unescaped

A value containing a newline would add a key to `hub.yaml`, and validation runs on the parsed result, so the injected key can pass. Validate `--address` against `split_address` before it is spliced.

Reviewer: haiku-xhigh, run 1

### [NOTE] File modes for new `hub.yaml`, `compose.yaml`, `Dockerfile` and `.dockerignore` are not given

Task 4.2 gives `PUBLIC_FILE_MODE` only for a new config file. `write_through_rename` needs a mode for every file, so state one for each.

Reviewer: haiku-xhigh, run 1

### [NOTE] Design section list for 0.1 omits D4

Task 0.1 lists Component Structure, D5, D7, D8 and Implementation Notes. The changed `client.hub_version` signature (Context line 47) belongs in D4, which is not on the list.

Reviewer: haiku-xhigh, run 1

### [NOTE] Context misdescribes where `PACKAGE_NAME` comes from

Context line 42 says `cli/parser.py` has "its own `PACKAGE_NAME`". The parser imports it from `amoeba.config.home`. Nothing depends on the wrong claim, but correct it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 9.3 scans `tests/` for the deleted names

Any new test or fixture comment that writes `hub_setup` or `compose.example` breaks 9.3. Tell the implementer to avoid those strings in `tests/`.

Reviewer: haiku-xhigh, run 1

### [NOTE] `update_live.py` grows from 668 lines to about 770

Task 6.3-6.4 add the joined path to the existing file (line 221). The design accepted this, but the guideline is ~300 lines. Consider splitting the joined path into a sibling module once the tests can import it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Several tasks have no success line

Tasks 4.1, 4.4, 4.5, 6.2, 8.1-8.3, 9.1, 9.2, 10.1 and 10.2 have no `Success:` line. The test tasks that follow mostly serve as the check, which is acceptable if the file says so.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--version` never-answers case is tested at `hub_version` level, not at CLI level

Design Test Cases line 432 lists the never-answers case under `--version`, and Success line 319 says `amoeba --version` finishes inside 13 seconds. Task 1.3's load test covers `hub_version`, and 1.5 does not list the case. Add one `--version` timing case to 1.5.

Reviewer: haiku-xhigh, run 1

### [NOTE] `main` must read `sys.argv` when `argv` is `None`

Task 1.4 checks "the first argument". `main(argv: Sequence[str] | None = None)` can receive `None`, in which case the arguments are `sys.argv[1:]`. Say so in 1.4.

Reviewer: haiku-xhigh, run 1

### [NOTE] `amoeba --version` and the live update now record a call on the hub

The test name says `hello` "still touches the machine" on refusal. A successful `--version` therefore updates the hub's machine record, which D4 does not mention. Mention it in D4, or check that it is harmless.

Reviewer: haiku-xhigh, run 1

### [NOTE] Step 7.1's failure rule commits after the markers have passed

Markers sit at section ends, so a fix found in 7.1 has no marker left to commit at. Say which commit a fix goes into.

Reviewer: haiku-xhigh, run 1

### [PASS] Test-case coverage and the `hub_version` exception list hold

Each design Test Cases line maps to a task (the `--version` never-answers row is covered at `hub_version` level; see the NOTE above). The four error types `hub_version` catches are complete: `call()` raises `HubCertificateError`, `HubRefusedError` and `HubUnreachableError` (client/call.py:241-288), and the saved-cert and client-file loaders raise `ClientFileError` (client/trust.py:40, client/client_file.py:73-102).

Reviewer: haiku-xhigh, run 1

### [PASS] Joined-previous-version is invisible to backup lookups

`backup_sets` filters to directories, so the `joined-previous-version` file is never read as a backup set. The three `hello` exact-result pins (test_app.py:81, test_handle_call.py:72 and :373) and the help pin at test_help_format.py:158 match the task.

Reviewer: haiku-xhigh, run 1

### [PASS] Commit markers and dependency order are sound

Each marker sits after a tested block. Section 5 (the joined `init`) precedes 6.4, which runs `install_hooks`. Section 8 (docs) precedes 9 (deletions). 9.1 precedes 9.2, and 10 follows 9, so `IMAGE_CONTRACT_DOC`'s importer is gone first.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1.1 omits the `work` key from `hello`'s result

Line 78 says `hello`'s result "is" `{machine, hub_version}`. `work` is added after `_operation_reply` by `with_work` through `flagged` (`src/amoeba/hub/call_work.py:109-128`), and the exact-result tests expect it. The mechanical edit in line 79 is still right; the description should say `work` comes from the flagged reply.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 1.3 does not name how to make a hub that answers without `hub_version` or a door-version refusal

"Patch the hub's `hello` reply in the test" has no seam. `hub/calls.py` builds the key inside `_operation_reply`, and the door-version refusal needs a client-side header change. A junior will find a seam, but naming one would avoid guesswork.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 1.5 lacks the design's "hub that never answers" row for `--version`

Design line 432 puts the silent-hub case under `--version`, with the 13-second bound. Task 1.3's load test covers `hub_version`, which `--version` calls, so the function is tested. No test checks `amoeba --version` itself within 13 seconds.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 0.1's list of design sections to update omits D4

Context Summary item 4 changes `client.hub_version`'s signature to take the client file and certificate paths, which is D4's territory. The list "(Component Structure, D5, D7, D8, Implementation Notes)" leaves D4 out.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 0.1's precondition assumes the task file is already committed

The checkout shows `265-tasks.hub-basics.md` as untracked. Line 61 says the design and task file "are committed there," and 10.3 (line 291) requires `git status` to be clean. No step commits the task file, and the 0.1 commit message names only the design. Decide whether the planning commit includes it.

Reviewer: haiku-xhigh, run 2

### [NOTE] `cli/parser.py` imports `PACKAGE_NAME`; it does not define its own

Task line 42 says `cli/parser.py` has "its own `PACKAGE_NAME`." Line 29 imports it from `amoeba.config.home`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 3.2 does not name the error type its readers raise

Line 143 says `backups_source` "raises a rejection naming the file," and 4.1 turns it into a problem. `HubInitRejection` is defined in `hub/init.py` (line 158), which imports `init_files.py`, so raising it from `init_files.py` would be circular. Name `ConfigError` (which `hub init` already converts) or say where the rejection class lives.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 8.4's "each action constant" does not say which constants count

`cli/hub_commands.py` has the constants `HUB_COMMAND`, `ACTION` and `YES_FLAG`, which are not actions. The test needs an explicit list (`SERVE`, `INVITE`, `MACHINES`, `RM_MACHINE`, `BACKUP`, `EMPTY`, `INIT`).

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 6.5's `main` tests need patches the task does not name

`main(["update"])` calls `check_checkout()`, which runs `cf` and `git`, and it uses `PRODUCTION` and `install_hooks`. The tests need to patch these, and the task does not say so. The same applies to `installed_version()` in the chain.

Reviewer: haiku-xhigh, run 2

### [NOTE] A first-run kill followed by a rerun without flags is rejected, not finished

The backups directory and the address live only in `compose.yaml` and `hub.yaml`. A first run killed before those files are written can't be finished by a rerun without the flags, and the rerun is rejected naming the flag it needs. Nothing is lost and the message is clear, so this is an inconvenience, not a dead end. Design line 135 ("finished by running it again") should say the flags come again.

Reviewer: haiku-xhigh, run 2

### [NOTE] Proportionality is acceptable; the Context Summary is dense

About 38 tasks for eight decisions and roughly eight new test files is in proportion. The Context Summary repeats the design and inventories names that the tasks repeat. Task 4 is the heaviest (six subtasks, about 25 test bullets), but its parts map to modules and it can stay one commit. No cut is needed.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `config-contract.md` changes in 8.3 have no test

8.3 says the config contract states where a hub's two files are and that `hub init` writes them. 8.4 tests only the page and the CLI contract. The success criterion is a doc change, so a check is optional.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 26625 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 156
- Tokens — prompt / cached / cache write / completion / reasoning: 10463647 / 9895097 / 568430 / 339918 / not computed
- Duration: 1431.5 s
- Cost: $1.68
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
