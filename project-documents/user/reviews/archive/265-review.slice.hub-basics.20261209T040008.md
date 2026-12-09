---
docType: review
layer: project
reviewType: slice
slice: hub-basics
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/265-slice.hub-basics.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261208
dateUpdated: 20261208
reviewedSha: 0fb84584c25ded375f1afbea4464cab4de9bf351
reviewedBlob: 73386c6a07da638d9092421b3d792c455e26f6b4
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/265-slice.hub-basics.md"
    chars: 41257
    sha256: 8223000e9760cad5220b65420c63929986c704fece3b3a0ebf1282e08c373fb1
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 49440
    sha256: 35d3cd8ea0bde7585794a18c5cbee84fd8db63cae2fa1760e9628aa87bda4b2d
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27224
    sha256: 62aa6301e7ed7db2443921b4ac1e450d9146d58fcce0f0d9ab08f8bd0efd2368
    whole: true
filesRead:
  - "scripts/hub_setup.py"
  - "docker/compose.example.yaml"
  - "docker/Dockerfile"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/config/starter.py"
  - "src/amoeba/hub/hub_config.py"
  - "tests/test_wheel_contents.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/program_version.py"
  - "src/amoeba/client/call.py"
  - "tests/cli/test_version_cli.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/client/errors.py"
  - "tests/test_container_files.py"
  - "src/amoeba/cli/help_format.py"
  - "src/amoeba/config/user_config.py"
  - "scripts/update_live.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/cli/join_command.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/wiring_door.py"
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "tests/cli/test_help_format.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/client/client_file.py"
  - "src/amoeba/client/trust.py"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/mcp/in_process.py"
  - "tests/hub/test_handle_call.py"
  - "tests/hub/test_app.py"
  - "tests/test_contract_docs.py"
  - ".dockerignore"
  - "src/amoeba/cli/exit_codes.py"
  - "pyproject.toml"
  - "docs/hub-setup.md"
  - "src/amoeba/cli/registration_messages.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "tests/scripts/test_update_live.py"
  - "CHANGELOG.md"
  - "src/amoeba/wiring_steps.py"
searches:
  - "list_files {scripts/hub_setup.py,tests/scripts/*,docker/*,scripts/update_live.py,tests/cli/test_version_cli.py,tests/test_container_files.py,tests/test_contract_docs.py,tests/test_wheel_contents.py,docs/hub-setup.md,docs/cli-contract.md,docs/config-contract.md,README.md,pyproject.toml} in ."
  - "grep hub_setup|compose\\.example|IMAGE_CONTRACT_DOC|usr/share/amoeba in /Users/manta/source/repos/manta/amoeba"
  - "grep def fill_missing_keys|def write_starter|def starter_values|def _write|def hello|def hub_version|def installed_version|def program_version|CONNECT_SECONDS|READ_SECONDS|RETRY_SECONDS|DOOR_VERSION|class HubConfig|def load_hub_config|def write_through_rename|def refuse_local_store_if_joined|def refuse_u\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep hub_setup|compose\\.example|IMAGE_CONTRACT_DOC|usr/share/amoeba|config-contract\\.md in /Users/manta/source/repos/manta/amoeba"
  - "grep def fill_missing_keys|def write_starter|def starter_values|def _write|def hello|def hub_version|def installed_version|def program_version|CONNECT_SECONDS|READ_SECONDS|RETRY_SECONDS|DOOR_VERSION =|class HubConfig|def load_hub_config|def write_through_rename in /Users/manta/source/repos/manta/amoeba"
  - "grep artifacts|hub\\.yaml|starter_config|Dockerfile|requires-python|^version|\\[tool\\.hatch|\\[build-system\\]|wheel|force-include in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep IMAGE_CONTRACT_DOC|def read_config_text|def config_document|def user_config_from_text|class UserConfig|hub init|amoeba init|def load_user_config|answer_model|check_model in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep version|hello|hub_version|def main|def run_hub|refuse_|dispatch|\\bdef \\w+\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/main.py"
  - "grep version|\"hub\"|hub_|join|adopt in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep hello|HELLO|machine|door_version|hub_version|def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep def add_commands|required=|def call\\(|class \\w*(Refused|Unreachable|NoReply|Hub\\w*)\\w*\\(|def refuse_local_store_if_joined|def refuse_unless_a_ready_hub|def run_hub|def needs_config|def _attempt|for attempt|retry_seconds in /Users/manta/source/repos/manta/amoeba/src"
  - "grep hello|HELLO_CALL|hub_version|HUB_VERSION|HELLO_VERSION in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |^[A-Z_]+ *[:=] in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep write_starter|fill_missing_keys|def run_init|joined|refuse_local_store_if_joined|config_path\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep config|starter|write_starter in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/join.py"
  - "grep def test_.*(config|init)|config\\.yaml|write_starter|no local config|amoeba init in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep installed_version|--version|CLIENT|client|joined|join|def live|def _live|Steps\\(|PRODUCTION|hub in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep ^def |^class |^@pytest in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep standing|\"list\"|add_argument\\(\\s*\"--(code|id|address|set-aside-local)\"|\"--id\"|\"--code\"|\"--address\"|--set-aside-local|\"-j\"|\"--json\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep ^[A-Z_]+ *(: *\\w+)? *= |add_parser\\(|add_argument\\(|\"--(dir|backup-dir|address|yes)\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_commands.py"
  - "grep already|client_path\\.exists|client_file\\.exists|def join\\(|def _refuse|refus in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/join.py"
  - "grep already joined|already|joined_before|client_file\\.exists\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def done_reply|\"work\"|HELLO_MACHINE_KEY|== \\{\"machine\"|\\{\"machine\":  in /Users/manta/source/repos/manta/amoeba"
  - "grep ^#{1,4} |hub-setup|Hosting|amoeba hub|--version|hub_setup in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep hub|HUB|Hosting|leave|join|adopt|restore|from-backup in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep Hosting|hub|hub_setup|--version in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep EXIT_\\w+ *(: *\\w+)? *(Final)? *= |EXIT_\\w+: Final =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/exit_codes.py"
  - "grep def pinned_context|raise |def read_client_file|def read_client|ClientFileError\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/client"
  - "grep hub\\.yaml\\.example|hub-setup\\.md|README\\.md|cli-contract\\.md|config-contract\\.md|starter_config|HubConfig\\.model_fields|model_fields in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep hub_setup|compose\\.example|hub init|265 in /Users/manta/source/repos/manta/amoeba"
  - "grep ^#+ .*265|slice 265|265\\b.*hub-basics|Hub basics in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep 265|hub-basics|hub basics|Hub basics|set-up page|take-over in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep --version|\"-v\"|installed_version\\(|program_version\\(\\) in /Users/manta/source/repos/manta/amoeba"
  - "grep load_hub_config\\(|hub_config_loader\\(|def load\\(\\)|config_loader|load_config\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep extra=|class UserConfig|model_config in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "list_files {scripts/hub_setup.py,tests/scripts/*.py,docker/*,src/amoeba/hub/**/*,tests/hub/**/*,tests/cli/test_version_cli.py,tests/test_container_files.py,tests/test_contract_docs.py,tests/test_wheel_contents.py,src/amoeba/program_version.py,src/amoeba/wire/times.py,src/amoeba/config/starter.py,src/amoeba/con\u2026 in ."
  - "grep hub_setup|compose\\.example|IMAGE_CONTRACT_DOC|usr/share/amoeba in /Users/manta/source/repos/manta/amoeba"
  - "grep HELLO_VERSION_KEY|hub_version|door_version|DOOR_VERSION|def hello|class .*Refus|class .*Unreach|class .*Error\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep HELLO_VERSION_KEY|hub_version|def hello|\"machine\":|def write_through_rename|class (DoorRefused|Refused|HubRefused|HubUnreachable|DoorUnreachable|Unreachable|CallRefused|CallUnknown)\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep hello|--version|\"-v\"|version= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep HELLO_CALL|HELLO_MACHINE_KEY|def run_hub|def refuse_|refuse_local_store_if_joined|refuse_unless_a_ready_hub|def _hub_init|\"init\"|\"invite\"|\"empty\"|\"machines\"|\"rm-machine\"|\"backup\"|--set-aside-local|--address in /Users/manta/source/repos/manta/amoeba/src"
  - "grep HELLO_CALL|HELLO_MACHINE_KEY|\"hello\"|hello in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep load_user_config\\(|read_user_config|user_config_path|installed_config_home\\(\\)|config_path\\(\\) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep load_config|config_loader|_load_config|\\.load_config\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep already joined|already has a client file|client file already|refuse.*join|def _refuse_if_joined|joined is not None|client_file.exists\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"work\": False|\\\"work\\\": False|work\": False in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {tests/test_wheel_contents.py,tests/scripts/test_update_live.py,tests/test_contract_docs.py,pyproject.toml,src/amoeba/config/starter_config.yaml,tests/hub/fixtures/**,src/amoeba/cli/exit_codes.py,.dockerignore} in /Users/manta/source/repos/manta/amoeba"
  - "grep answer_model|check_model|^[a-z_]+: in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/starter_config.yaml"
  - "grep hub|Hosting|version in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep --version|hello|hub init|hub invite|hub_setup|config-contract\\.md|/usr/share in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep \"standing\"|STANDING|\"--text\"|def register_list|\"members\"|add_argument\\(\\s*$|list_arg|\"view\"|\"what\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep class ListSubject|STANDING = |def add_commands|required=|SUBJECT_ALIASES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 265|hub-basics|hub init|Hub basics in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep ^## |^### [0-9]|0\\.3\\.[0-9]|0\\.2\\.1[0-9]|270 in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep class ListSubject|STANDING|SUBJECT_ALIASES\\s*=|\"standing\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep installed_version|check_backup|restore\\(|reusable_backup|Steps\\(|def test_.*(restore|joined|version) in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep hub_setup|compose\\.example|hub-setup|docker/Dockerfile|IMAGE_CONTRACT|usr/share/amoeba in /Users/manta/source/repos/manta/amoeba/.github"
  - "grep hub_setup|compose\\.example|hub-setup|update_live|usr/share/amoeba|hub init in /Users/manta/source/repos/manta/amoeba/.claude"
  - "grep LABEL|amoeba\\.role in /Users/manta/source/repos/manta/amoeba/docker"
turns: 136
promptTokens: 10220603
cachedTokens: 9677871
cacheWriteTokens: 542608
completionTokens: 333550
durationSeconds: 1455.6
costUsd: 1.572466
runId: run-20261209-p4-8c0700d3
squadronVersion: 0.25.4
findings:
  - id: F001
    severity: fail
    category: architecture-conflict
    summary: "The joined live update keeps and requires a local config.yaml"
    location: "project-documents/user/slices/265-slice.hub-basics.md:252"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F002
    severity: concern
    category: architecture-conflict
    summary: "An address change requires a new invite on every machine, contrary to the parent"
    location: "project-documents/user/slices/265-slice.hub-basics.md:276"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F003
    severity: concern
    category: error-handling
    summary: "`amoeba --version` cannot exit 0 in every case"
    location: "project-documents/user/slices/265-slice.hub-basics.md:239"
  - id: F004
    severity: concern
    category: tests
    summary: "The `--version` flag change breaks the two existing tests as written"
    location: "tests/cli/test_version_cli.py:17"
  - id: F005
    severity: concern
    category: existing-code
    summary: "The labelled prune does not remove the script's image"
    location: "scripts/hub_setup.py:173"
  - id: F006
    severity: concern
    category: error-handling
    summary: "The compose reader has no outcome for an unexpected compose.yaml"
    location: "project-documents/user/slices/265-slice.hub-basics.md:174"
  - id: F007
    severity: concern
    category: sequence
    summary: "The upgrade order rewrites the running hub's config before its replacement is built"
    location: "project-documents/user/slices/265-slice.hub-basics.md:509"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F008
    severity: concern
    category: architecture-conflict
    summary: "The default backups location sits on the state disk"
    location: "project-documents/user/slices/265-slice.hub-basics.md:174"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F009
    severity: concern
    category: under-specification
    summary: "The check-then-write rule cannot run on the existing key-adder and loader"
    location: "project-documents/user/slices/265-slice.hub-basics.md:170"
  - id: F010
    severity: concern
    category: tests
    summary: "Three hub tests assert hello's exact result, not two"
    location: "tests/hub/test_handle_call.py:373"
  - id: F011
    severity: concern
    category: verification
    summary: "The walkthrough's expected count is wrong, and step 4's comment is wrong"
    location: "project-documents/user/slices/265-slice.hub-basics.md:402"
  - id: F012
    severity: concern
    category: tests
    summary: "Removing `IMAGE_CONTRACT_DOC` breaks `test_container_files.py` as a whole"
    location: "tests/test_container_files.py:12"
  - id: F013
    severity: concern
    category: tests
    summary: "The self-check grep test matches its own source"
    location: "project-documents/user/slices/265-slice.hub-basics.md:283"
  - id: F014
    severity: concern
    category: sequence
    summary: "The joined rollback cannot run on a set with no store"
    location: "project-documents/user/slices/265-slice.hub-basics.md:253"
  - id: F015
    severity: concern
    category: under-specification
    summary: "The owner check misses a backups directory that was moved"
    location: "project-documents/user/slices/265-slice.hub-basics.md:214"
  - id: F016
    severity: concern
    category: scope
    summary: "The take-over criterion is narrowed without a departure entry"
    location: "project-documents/user/slices/265-slice.hub-basics.md:349"
    conflictsWith: "project-documents/user/architecture/260-slices.the-hub.md"
  - id: F017
    severity: concern
    category: proportionality
    summary: "Scope is heavier than the plan entry needs"
    location: "project-documents/user/slices/265-slice.hub-basics.md:498"
  - id: F018
    severity: concern
    category: proportionality
    summary: "The design is heavier than its plan entry allows. Cut these first"
    location: "project-documents/user/slices/265-slice.hub-basics.md"
  - id: F019
    severity: note
    category: docs
    summary: "Frontmatter omits slice 270"
    location: "project-documents/user/slices/265-slice.hub-basics.md:6"
  - id: F020
    severity: note
    category: layering
    summary: "The shared key-adder would live in the user-starter module"
    location: "project-documents/user/slices/265-slice.hub-basics.md:96"
  - id: F021
    severity: note
    category: integration
    summary: "`--version` and the read-back ignore the work flag"
    location: "project-documents/user/slices/265-slice.hub-basics.md:241"
  - id: F022
    severity: note
    category: docs
    summary: "`hub init` runs on the host, which the parent's admin table does not show"
    location: "project-documents/user/slices/265-slice.hub-basics.md:107"
  - id: F023
    severity: note
    category: existing-code
    summary: "`hello`'s exact result is pinned by three tests, not two"
    location: "tests/hub/test_app.py:81"
  - id: F024
    severity: note
    category: existing-code
    summary: "D7 says three tests assert the old path and should assert the new message. One of them tests the COPY lines"
    location: "project-documents/user/slices/265-slice.hub-basics.md:288"
  - id: F025
    severity: note
    category: consistency
    summary: "D4 says nothing parses the printed line. D5 does"
    location: "project-documents/user/slices/265-slice.hub-basics.md:241"
  - id: F026
    severity: note
    category: consistency
    summary: "Frontmatter dependencies and interfaces disagree with the body and the plan entry"
    location: "project-documents/user/slices/265-slice.hub-basics.md:6-14"
    conflictsWith: "project-documents/user/architecture/260-slices.the-hub.md"
  - id: F027
    severity: note
    category: design-detail
    summary: "`hub init`'s \"check everything, then write\" cannot use the existing key-adder as is, and it calls a private writer"
    location: "project-documents/user/slices/265-slice.hub-basics.md:172"
  - id: F028
    severity: note
    category: error-handling
    summary: "Config files are rewritten in place while the hub reads them on each call"
    location: "project-documents/user/slices/265-slice.hub-basics.md:177"
  - id: F029
    severity: note
    category: parent-alignment
    summary: "One-attempt `client.hub_version` departs from the architecture's retry rule and is not in the Departures table"
    location: "project-documents/user/slices/265-slice.hub-basics.md:241"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F030
    severity: note
    category: data-safety
    summary: "The default backups directory is on the state's disk"
    location: "project-documents/user/slices/265-slice.hub-basics.md:174"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F031
    severity: note
    category: sequence
    summary: "After a `leave`, `update` can fail on a backup set the joined path made"
    location: "project-documents/user/slices/265-slice.hub-basics.md:258"
  - id: F032
    severity: note
    category: consistency
    summary: "D2 says the generated Dockerfile makes \"the two mount points\" writable. There are three"
    location: "project-documents/user/slices/265-slice.hub-basics.md:188"
  - id: F033
    severity: note
    category: completeness
    summary: "The Migration Plan's \"consumers updated\" list is incomplete"
    location: "project-documents/user/slices/265-slice.hub-basics.md:319"
  - id: F034
    severity: note
    category: reproducibility
    summary: "A released hub installs dependencies outside the tested lock"
    location: "project-documents/user/slices/265-slice.hub-basics.md:188"
---

# Review: slice — slice 265

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $0.7872 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.7817 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 24 → 18 findings | $0.0036 |

## Findings

### [FAIL] The joined live update keeps and requires a local config.yaml

Line 252 backs up and fills the local `config.yaml` "because a joined machine's own steps read it". Line 462 expects exit 1 and "run `amoeba init`" when it is missing. The parent says the reverse: a joined machine's config is on the hub (260 line 54), the settings a client-run command needs come from the hub (line 179), and after adoption "the laptop reads no local store and no local `config.yaml`" (line 250). The code agrees. `src/amoeba/cli/commands.py:221-223` says a joined machine's config "is not the one that applies ... and it may have none". Only `amoeba init` and the update script write or fill that file (`cli/init_command.py:56,62`, `scripts/update_live.py:475`), and `client/join.py` writes none. A machine that joins without first running `amoeba init` therefore has no local config, and the update stops before the install. The Operator Walkthrough's "Dead ends found: One" (line 519) misses this. Fix: remove the local config from the joined path (no backup, no key fill, no config restore). A restore on a joined machine puts back the version only.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Joined update keeps a local config that a joined machine never reads" (project-documents/user/slices/265-slice.hub-basics.md:252)

D5 says the local `config.yaml` "is still backed up and filled because a joined machine's own steps read it" (line 252). Test Cases line 462 makes a missing local config an exit 1. The architecture says the opposite. A joined machine has "one config, on the hub" (arch line 54), "the hub's config is the only one" (arch line 179), and "the laptop reads no local store and no local `config.yaml`" (arch line 250).

The code agrees with the architecture. With a client file, `steps_for` yields `DoorSteps`, and only a `LocalSteps` calls `load_config` (`src/amoeba/wiring_steps.py:173-177`). `mcp/server.py:277-282` says "nothing local is moved or read". `cli/commands.py:224` reads config only when `joined() is None`. The design's stated reason is false.

The consequence is a failure in normal use. A machine that joined straight from an invite and never ran `amoeba init` cannot take a live update. `take_backup` copies the config (`scripts/update_live.py:247`) and `add_missing_keys` requires it (`:475`). Today that is a traceback. The design wants an exit 1 that tells the person to run `amoeba init`, which writes a starter config with placeholder models that nothing reads. Fix: drop the local config from the joined path. It stays out of the backup set, the key-adder and the restore. Restore reinstalls the previous version only.

### [CONCERN] An address change requires a new invite on every machine, contrary to the parent

Page step 10 and line 515 say each machine needs `amoeba join <new> --id <machine>` with a new code. The parent says `amoeba join --address` changes only the address and that "moving the hub or restoring it on a new box needs no new invites" (260 line 143). The code exists: `src/amoeba/cli/join_command.py:55-60` (`--address`) and `src/amoeba/client/join.py:118` (`change_address`). The move in step 10 also copies `state/`, which holds the tokens, so no invite is needed. Fix: name `amoeba join --address` for both cases and drop the new-code step.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Moving the hub or changing its address requires a new invite per machine, against the architecture" (project-documents/user/slices/265-slice.hub-basics.md:276)

D6 item 10 (line 276) and the walkthrough (line 515) say each machine runs `amoeba join <new> --id <machine>` with a new code after a move or an address change. The architecture says otherwise. `amoeba join --address` changes only the address, and "moving the hub or restoring it on a new box needs no new invites" (arch line 143). Backups carry the certificate and tokens, so "nothing is re-invited" (arch line 254 and walkthrough item 14). The command exists (`src/amoeba/cli/join_command.py:91-105`, `src/amoeba/wiring_door.py:235-239`). The design's version also ends each machine's token, since `hub invite` ends the old one (arch line 144), so every machine must be re-invited for no reason. Fix: use `amoeba join --address <new>` on each machine and remove the new-code step at lines 276 and 515.

### [CONCERN] `amoeba --version` cannot exit 0 in every case

Line 239 promises exit 0 in every case. Line 241 says `client.hub_version` catches the refusal and no-reply errors. `client.call` also raises `HubCertificateError` when the hub presents another certificate (`src/amoeba/client/call.py:280-283`), a state the parent names (260 line 119), and `ClientFileError` when the saved certificate is missing (`src/amoeba/client/trust.py:41`). None of the four rows at lines 232-237 covers these. "One attempt" also needs `DoorTimes(retry_seconds=0.0)`, because `send` retries (`call.py:223`). The pattern is `src/amoeba/wire/times.py:48`. The read-back's version query (line 253) has the same unlisted outcomes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`--version` promises exit 0 in every case, but two client errors escape its four rows" (project-documents/user/slices/265-slice.hub-basics.md:239)

D4 names four outcomes and says exit 0 "in every case" (line 239). It says `client.hub_version` "catches the two error types `client.call` raises" (line 241). `call` raises more. It raises `HubCertificateError` when the hub presents another certificate (`src/amoeba/client/call.py:280-283`). It raises `ClientFileError` through `pinned_context` when the saved certificate is missing or unusable (`call.py:264`, `src/amoeba/client/trust.py:38-44`). The client file loader raises `ClientFileError` for a file readable by others or a missing key (`src/amoeba/client/client_file.py:81-103`). Both are operational errors and exit 3 (`src/amoeba/wiring.py:105-114`, `src/amoeba/cli/main.py:112-127`).

Two things follow. A hub whose certificate changed, for example after its state directory was replaced, makes `--version` exit 3 with no row for it. And `update_live.installed_version()` runs `amoeba --version` with `check=True` (`scripts/update_live.py:549-557`), so that exit 3 crashes the update. Fix: add rows for certificate mismatch and for client-file errors. Both must exit 0 with one line. The design should also say the first line prints before any network call.

### [CONCERN] The `--version` flag change breaks the two existing tests as written

Line 243 says the two existing `--version` tests are kept. They use `pytest.raises(SystemExit)` with code 0 (`tests/cli/test_version_cli.py:17-21`). A `main` that returns 0 instead of raising fails them. Also, the subcommand is required (`src/amoeba/cli/help_format.py:110`), so `parse_args(["--version"])` exits 2 before any flag check. The flag must be read before `parse_args`. The help line pinned at `tests/cli/test_help_format.py:32` must stay. Fix: say so, and either keep `SystemExit` or change the tests.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`--version` as a handled flag cannot reach `main` as written, and the existing test pins `SystemExit`" (project-documents/user/slices/265-slice.hub-basics.md:243)

Line 243 says `--version` becomes "a flag cli/main.py handles before any command" and that `tests/cli/test_version_cli.py` "keeps its two existing tests". Neither holds. `add_commands` makes the subcommand required (`src/amoeba/cli/help_format.py:102-113`, `required=True` at 110). So `parse_args(["--version"])` fails with "the following arguments are required" and exit 2 before `main` looks at the flag, unless argv is checked before parsing. The test at `tests/cli/test_version_cli.py:17-21` asserts `SystemExit` with code 0 and the one-line stdout. A handler that returns 0 instead of raising fails it. Fix: specify the argv check in `main`, and either keep raising `SystemExit(0)` or update that test. Say which.

### [CONCERN] The labelled prune does not remove the script's image

Line 212 says the script's image "becomes untagged and is pruned", and line 133 relies on `docker image prune --filter label=amoeba.role=hub`. The script builds `amoeba-hub` from the current `docker/Dockerfile` (`hub_setup.py:173`), which has no LABEL. The page's prune will not match it, and the untagged image stays until removed by hand. Fix: name the one-time removal by image ID in the take-over section.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The take-over and removal paths leave an image that nothing removes" (project-documents/user/slices/265-slice.hub-basics.md:212)

D3's table says the script's image "becomes untagged and is pruned". The state table (line 133) and the walkthrough (line 516) say the labelled prune removes old images. The script's image is built from `docker/Dockerfile`, which has no `LABEL` (`docker/Dockerfile:1-41`). So `docker image prune -f --filter label=amoeba.role=hub` never matches it, and the first take-over leaves it behind.

Removing a hub (lines 130, 278, 517) is `docker compose down` plus deleting the directory. That leaves the tagged `amoeba-hub` image. A dangling-only prune does not touch a tagged image, and no step names its removal. The design's own rule is that anything written has a named cleanup. Fix: `docker compose down --rmi all` in the take-over and in removal, and the page says so.

### [CONCERN] The compose reader has no outcome for an unexpected compose.yaml

Line 174 and the test at lines 444-445 cover a correct file, a moved path, the mapping form, and no backups mount. Not covered: YAML that does not parse, no `services.hub`, a volume in neither form, or a relative backups source. The only fallback named is `./backups`, which silently picks the same-disk location. Fix: exit 1 with nothing written for each case, and add the cases to Test Cases.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A hand-edited or malformed `compose.yaml` has no specified outcome" (project-documents/user/slices/265-slice.hub-basics.md:174)

The backups path is read from the existing `compose.yaml`, with `./backups` as the fallback (line 174). The page tells the PM to hand-edit that file to move backups to another disk (`docs/hub-setup.md:145-146`). D3 also says a person may have moved the backups mount. Line 170 lists failures for a bad `hub.yaml` or `config.yaml`, and the Test Cases do not cover a `compose.yaml` that is not YAML, has no `hub` service, or has a volume the reader cannot take. Left open, the reader either crashes or takes the fallback. The fallback silently moves future backups onto the state's disk, which the architecture says they should not share (arch line 88). Fix: add Test Cases lines. A `compose.yaml` that is not YAML or has no `hub` service exits 1 naming the file and writes nothing. A volume in a form the reader does not take exits 1 the same way. No silent fallback.

### [CONCERN] The upgrade order rewrites the running hub's config before its replacement is built

The upgrade is `uv tool install --upgrade`, then `amoeba hub init`, then `docker compose up -d --build` (line 121). `hub init` adds the keys a release adds to `config.yaml` while the old container still runs. That hub loads `config.yaml` on every call (`src/amoeba/hub/calls.py:190`), and `UserConfig` forbids unknown keys (`src/amoeba/config/user_config.py:79`). So every config-needing call fails until the build finishes. Line 509 says the old container keeps serving. The parent's upgrade order is the hub first, then the client (260 line 272). The design's live update installs the client first and tells the person to update the hub afterwards (line 513). Fix: build before `hub init` writes config, or state the failure window. Also state the release order.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The default backups location sits on the state disk

With no existing backups mount, `compose.yaml` gets `./backups`, on the same disk as `./state`. The parent says backups "have no default, and ... should be on a different disk from the state directory, because a backup on the disk it protects is lost with it" (260 line 88). The output says the fallback was used (line 445), which does not restore the protection. Fix: require `--backup-dir` or an existing mount, and fail otherwise. Line 157 also says `backups/` maps to "hub.yaml's backup_dir". That value is the container path `/backups` (`src/amoeba/hub/hub.yaml.example:14`), not a host path.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The check-then-write rule cannot run on the existing key-adder and loader

Line 170 says `hub init` works out all four files in memory, validates both configs, and only then writes. But `fill_missing_keys` writes the file it reads (`src/amoeba/config/starter.py:94`), `write_starter` writes at once (`starter.py:58-60`), and `load_hub_config` takes only a path (`src/amoeba/hub/hub_config.py:82`). Line 172 says the key-adder "becomes a function both files use" but does not say it returns text. Fix: a text-returning core that the file wrappers call, plus a text form of `load_hub_config`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Three hub tests assert hello's exact result, not two

Line 243 says "the two hub tests that assert `hello`'s exact result are updated". Three assert the exact result, each `{"machine": ..., "work": False}`: `tests/hub/test_app.py:81`, `tests/hub/test_handle_call.py:72`, and `:373`. The API contract at line 331 says the result is `machine` and `hub_version`, which omits `work`. Fix: name all three and the `work` key.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The walkthrough's expected count is wrong, and step 4's comment is wrong

Line 402 expects `grep -c "$HUB" compose.yaml` to print 3. The fixture is the whole of `docker/compose.example.yaml` as the script copies it (`scripts/hub_setup.py:120`). `~/amoeba-hub` appears on lines 8, 14, 36, 37 and 38, so the count is 5. Line 410 says "everything kept" after a second `hub init` from the checkout. But compose's `AMOEBA_VERSION` changes to the checkout's 0.3.3, which PyPI does not have (line 300), so the next build fails. Fix: expect 5, or grep only the mount lines, and say that the version changes.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Removing `IMAGE_CONTRACT_DOC` breaks `test_container_files.py` as a whole

Line 288 removes `IMAGE_CONTRACT_DOC` and says the three tests that assert the old path assert the new message. But `tests/test_container_files.py:12` imports it, and line 16 reads `docker/compose.example.yaml` at module level. So the whole module fails at import, including the Dockerfile tests the design keeps (line 319). Its COPY test (lines 49-55) asserts the old path and must be deleted, not rewritten. The consumer list (line 319) also omits `tests/hub/test_admin.py:21,401`, `tests/hub/test_hub_config.py:10,110`, `src/amoeba/config/user_config.py:37`, and the COPY lines at `docker/Dockerfile:25-26`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The self-check grep test matches its own source

Line 283 has a test that greps `tests` for `hub_setup` and `compose.example`. The test file lives in `tests/`, so its own literals match. The exemption for the take-over section of `docs/hub-setup.md` has no locator. Fix: exclude the test file, and find the take-over section by its heading.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The joined rollback cannot run on a set with no store

Line 253 says a failed read-back "puts the config back and reinstalls the previous version". The update does that through `restore()` (`scripts/update_live.py:491`, `:496`). `restore()` calls `check_backup`, which refuses any set without `amoeba.sqlite3` (`update_live.py:348-350`), before `copy_database` at line 377. Line 255 says restore leaves the store alone "whether or not the set holds one". Line 258 says a store-less set is refused on a machine that has left. Nothing says what distinguishes a joined machine from one that left. The refused case also has no tool route back: the person must reinstall the old version by hand. Fix: name the distinction (the client file) and the route back.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The owner check misses a backups directory that was moved

Line 214 checks "each of the three directories that exist" inside the hub directory. Line 209 says the backups mount may be on another disk. If it is, the check misses it, and the hub cannot write its backups. Fix: check the mount's source from `compose.yaml` too.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The take-over criterion is narrowed without a departure entry

Plan line 185 requires `hub init` "in a hub directory the script made" to keep the config, state and backups, with the hub starting and the machines still joined. Line 349 and line 223 prove it only on "a directory of the script's shape", built by hand in walkthrough step 3 (lines 397-404). The departures table (line 308) does not record this. The script can still run on the laptop before it is deleted. It needs Docker and a home directory that can be pointed at a temporary path, and its owner check is Linux-only. Fix: do that, or add a departures row.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Scope is heavier than the plan entry needs

Cuts, each named:
- The mapping form of a volume and the leading `~` (lines 174, 444). No file this project writes uses them. Reject with a message.
- The development-image path: the second paragraph of D2 (line 194), the label and writable-home edits to `docker/Dockerfile`, and walkthrough step 5 (lines 415-417). The plan asks for a run with a client joined (plan line 180), and the four `--version` rows are already tested in-process (line 295). Cut, or keep only the test.
- The Operator Walkthrough (lines 498-519) restates D1-D6 and the parent's walkthrough. Keep the dead-end list and the new items. The project's design rules require the walkthrough, so cut the restatement, not the walkthrough.
- The Migration Plan (lines 315-320) restates Technical Scope (lines 55-59), D6 (line 283) and Departures (line 308). Keep one.
- D6's 13-item outline (lines 265-279) restates plan line 179. Keep only the page's specifics.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design is heavier than its plan entry allows. Cut these first

The plan entry for 265 has Risk Low and Relative Effort 2 (`project-documents/user/architecture/260-slices.the-hub.md:195-196`). It asks for `hub init --address HOST:PORT`, the image, the version in `hello` and `--version`, the live update and the page. The design adds several mechanisms the plan does not ask for. Candidates to cut, with evidence:
1. The compose reader's mapping form of a volume (line 174, test 444). Nothing the script or the tool writes uses it. The example is the short form (`docker/compose.example.yaml:36-38`). Read the short form and exit 1 naming the line on any other.
2. `--backup-dir` (lines 142, 174, test 443). The plan names only `--address`. The page can keep "edit the backups line", as `docs/hub-setup.md:145-146` does now, and the reader keeps that path anyway. The flag also makes `hub init` create a directory outside the hub directory, which line 146 says it never does.
3. Accepting `localhost` and `127.0.0.1` (line 171, test 434). The architecture says one laptop needs no hub (arch line 38).
4. `client.hub_version` as a new module with its own single-attempt policy (line 241). `TICK_TIMES` (`src/amoeba/wire/times.py:48`) is already one attempt with the same connect and read times. Call `call` with it.
5. Data Flow (lines 105-124) and API Contracts (lines 322-331) restate D1, D4 and the walkthrough. Keep one.
6. The dev-image step 5 and the dev `docker/Dockerfile` label and home changes (lines 194, 300-302). Those changes exist only for that step, and the in-process tests already cover the second line. This is the first thing to drop if the Docker run is cut.

Reviewer: haiku-xhigh, run 2

### [NOTE] Frontmatter omits slice 270

`dependencies` lists 260 to 264. The body needs 270 (`invite`, the join code, `invite_minutes`; lines 73 and 79). Add 270.

Reviewer: haiku-xhigh, run 1

### [NOTE] The shared key-adder would live in the user-starter module

Line 96 places the shared core in `amoeba.config.starter`, whose docstring makes it the user's starter config (`src/amoeba/config/starter.py:1-11`). The dependency direction (hub to config) is correct. The placement is not: a neutral module in `amoeba.config` would serve both files.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--version` and the read-back ignore the work flag

The parent says work for a machine starts at the next `amoeba` call that talks to the hub (260 line 201). `hello` carries the flag (`tests/hub/test_handle_call.py:373`), and `--version` does not act on it. Nothing is lost, since the next claiming call starts the work. The design should say that `--version` claims nothing on purpose.

Reviewer: haiku-xhigh, run 1

### [NOTE] `hub init` runs on the host, which the parent's admin table does not show

The parent says admin commands "run on the hub machine, inside the container" (260 line 105), and its table omits `hub init`. The parent's walkthrough (line 262) runs it on the host. The design should say that `hub init` is host-side and outside that table.

Reviewer: haiku-xhigh, run 1

### [NOTE] `hello`'s exact result is pinned by three tests, not two

Line 243 says "the two hub tests that assert `hello`'s exact result are updated". Three assert `{"machine": "alpha", "work": False}` exactly: `tests/hub/test_app.py:81`, `tests/hub/test_handle_call.py:72` and `:373`. Fix the count and name all three.

Reviewer: haiku-xhigh, run 2

### [NOTE] D7 says three tests assert the old path and should assert the new message. One of them tests the COPY lines

`tests/test_container_files.py:49-55` asserts the two `COPY` lines and `IMAGE_CONTRACT_DOC`. Those lines are deleted, so that test is deleted, not rewritten to assert a message. The other two, `tests/hub/test_admin.py:401` and `tests/hub/test_hub_config.py:110`, do assert the message and need the new text. Say which is which.

Reviewer: haiku-xhigh, run 2

### [NOTE] D4 says nothing parses the printed line. D5 does

Line 241 says "Nothing parses the printed line." Line 256 has `installed_version()` take the first line of `amoeba --version`, and `scripts/update_live.py:549-557` already reads its stdout. The first statement is false once D5 is built. Name `installed_version()` as the one reader.

Reviewer: haiku-xhigh, run 2

### [NOTE] Frontmatter dependencies and interfaces disagree with the body and the plan entry

Frontmatter `dependencies` lists 260 to 264 (lines 6-11). The body says 260 to 264 and 270 (line 73). The plan's dependency line (`260-slices.the-hub.md:193`) lists 260 to 264. The frontmatter `interfaces` of 267 and 300 (lines 12-14) do not appear in the plan's 265 entry, which provides only `hub init` and `hub_version` (line 194). Add 270 to the frontmatter and amend the plan entry to match. Drop 267 and 300 unless the plan says otherwise.

Reviewer: haiku-xhigh, run 2

### [NOTE] `hub init`'s "check everything, then write" cannot use the existing key-adder as is, and it calls a private writer

`fill_missing_keys` writes the file itself (`src/amoeba/config/starter.py:94`). The design needs all four results computed before any write (line 170, and the test "no file written" at line 440). So the shared core must return text, and the caller writes. Line 177 also says to write "as `starter._write` does". `_write` is private (`src/amoeba/config/starter.py:42`). Name the pure function and a public writer.

Reviewer: haiku-xhigh, run 2

### [NOTE] Config files are rewritten in place while the hub reads them on each call

An update runs `hub init` while the old hub still serves (lines 119-121). The hub loads `config.yaml` on every call (`src/amoeba/hub/calls.py:189-190`). `_write` truncates then writes (`starter.py:53`), so a call during the write can see a partial file. A run killed between the two leaves an empty file. An empty file counts as "holds no keys" (`starter.py:63-66`, `:83`), so the next run fills it with the starter's placeholder models over the person's values. Write through a temporary file after resolving symlinks, which keeps a linked config linked. Or state the window.

Reviewer: haiku-xhigh, run 2

### [NOTE] One-attempt `client.hub_version` departs from the architecture's retry rule and is not in the Departures table

Arch line 128 says a client with no reply "repeats the same call ... for a fixed retry time". Line 134 exempts only the tick. A single attempt is reasonable for a read-only report (13 s, not 30 s), but it is a departure, and the Departures table (lines 304-311) does not list it. Add the row.

Reviewer: haiku-xhigh, run 2

### [NOTE] The default backups directory is on the state's disk

Without `--backup-dir` and without an existing mount, `hub init` uses `./backups` inside the hub directory. That is the same disk as `state/`. The architecture says backups "should be on a different disk from the state directory, because a backup on the disk it protects is lost with it" (arch line 88). The output does name the choice (line 445), so it is not silent. Make the output say that backups share the state's disk, or make the disk advice the first step on the page.

Reviewer: haiku-xhigh, run 2

### [NOTE] After a `leave`, `update` can fail on a backup set the joined path made

Line 258 says a set with no store is refused on restore and that "the next update takes a full set". But `update()` calls `reusable_backup` before it takes a set (`scripts/update_live.py:467`). When the newest set records the same previous version, which a failed or killed joined update leaves, `reusable_backup` opens `<newest>/amoeba.sqlite3` read-only (`:439`). A joined-era set has no store, so that raises `sqlite3.OperationalError`. A machine that leaves the hub and then runs `update` gets this every time, so no new set is taken. The joined path skips the check, but the non-joined path after `leave` still runs it. Fix: `reusable_backup` returns None when the newest set has no store.

Reviewer: haiku-xhigh, run 2

### [NOTE] D2 says the generated Dockerfile makes "the two mount points" writable. There are three

Line 190 lists three mounts (`./config`, `./state`, the backups directory). The dev `docker/Dockerfile` declares three `VOLUME`s (line 35). Say which directories the generated image makes writable.

Reviewer: haiku-xhigh, run 2

### [NOTE] The Migration Plan's "consumers updated" list is incomplete

The list names `README.md`, `docs/hub-setup.md` and `tests/test_container_files.py`. The design also changes `docker/Dockerfile` (D2, D7), `src/amoeba/hub/hub.yaml.example` (D7 header), `docs/config-contract.md:153` (D7), `tests/hub/test_admin.py:401`, `tests/hub/test_hub_config.py:110` (D7), `tests/test_wheel_contents.py` (D2 wheel check), and `tests/hub/test_app.py` and `tests/hub/test_handle_call.py` (D4 `hello` pins). Add them.

Reviewer: haiku-xhigh, run 2

### [NOTE] A released hub installs dependencies outside the tested lock

The dev image installs from `uv.lock` "so the image runs the dependency versions the tests ran against" (`docker/Dockerfile:11-18`). The generated image runs `pip install amoeba-ai==<version>`. That resolves dependencies within the wheel's ranges (`pyproject.toml:8-16`) to the newest versions on the build day. State in D2 that a released hub is not the tested dependency set, or have the release ship a constraints file.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 28075 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 136
- Tokens — prompt / cached / cache write / completion / reasoning: 10220603 / 9677871 / 542608 / 333550 / not computed
- Duration: 1455.6 s
- Cost: $1.57
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
