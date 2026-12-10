---
docType: review
layer: project
reviewType: code
slice: hub-basics
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/265-slice.hub-basics.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261210
dateUpdated: 20261210
reviewedSha: 01f563ce9063ba0f54c691a35e1cf158bb6c8457
reviewedBlob: 5b04062824769186075f7b48323b2c06dd5a8d56
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/hub/init.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/hub/hub.compose.yaml"
  - "src/amoeba/program_version.py"
  - "src/amoeba/client/client_file.py"
  - "src/amoeba/client/trust.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/wire/atomic_file.py"
  - "scripts/update_live.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/hub/hub.yaml.example"
  - "docs/hub-setup.md"
searches:
  - "grep def parse_reply|def parse_door_version|UPGRADE_COMMAND\\s*[:=]|HELLO_VERSION_KEY|class HubRefusedError|self\\.code|def __init__ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba"
  - "grep ^(TICK_TIMES|DOOR_VERSION|class DoorTimes|def installed_config_home|def installed_state_home|def client_file_path|def pinned_cert_path|def hub_directory|PINNED_CERT_FILE_NAME|HUB_FILE_NAME|CLIENT_FILE_NAME|HUB_DIRECTORY_NAME|def state_layout|def config_path|def store_path)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep autouse|HOME_VARIABLE|setenv\\(\"HOME\"|AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep docker/Dockerfile|docker/compose\\.example|hub_setup|\\.dockerignore|compose\\.example|IMAGE_CONTRACT_DOC|usr/share/amoeba|container_files in /Users/manta/source/repos/manta/amoeba"
  - "grep amoeba --version|amoeba -v\\b|\\\"--version\\\"|'--version' in /Users/manta/source/repos/manta/amoeba"
  - "grep def joined_machine|def install_spec|def restore_spec|def tool_command|def _uv_install|HUB_DIRECTORY_NAME|PINNED_CERT_FILE_NAME|class UpdateError in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep docker exec|uv tool|hub init|--backup-dir|amoeba-hub-1|docker compose|--address|hub_version|second line|Update the hub|hub update in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep kind=|kind: str|USER_CONFIG_KIND|HUB_CONFIG_KIND|def hub_config_loader in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def (join|make_certificate|adoption_paths|rm_machine|code_reader|client_layout|example_config_text|hub_directory|install_spec|write_through_rename|ensure_example)\\b|^NOW\\b|^class InProcessHub|^from amoeba\\.wire\\.protocol import|done_reply in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/hub/fixtures/script_made_compose.yaml in /Users/manta/source/repos/manta/amoeba"
  - "grep def split_address|raise|HOST|re\\.compile|isdigit|PORT_M in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/address.py"
turns: 33
promptTokens: 2442604
cachedTokens: 2121806
cacheWriteTokens: 320766
completionTokens: 134028
durationSeconds: 561.4
costUsd: 0.618815
runId: run-20261210-p6-21880b38
squadronVersion: 0.25.5
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "`hub init` run as root is accepted, and the hub then runs as root"
    location: "src/amoeba/hub/init.py:267-297"
  - id: F002
    severity: concern
    category: correctness
    summary: "A leftover example address is accepted and published"
    location: "src/amoeba/hub/init.py:151-171"
  - id: F003
    severity: concern
    category: correctness
    summary: "A joined update that succeeded still tells the operator to update the hub when hello failed"
    location: "scripts/update_live.py:747-754"
  - id: F004
    severity: fail
    category: correctness
    summary: "`hub.compose.yaml` template is referenced but not added by the diff"
    location: "src/amoeba/hub/init_files.py#render_compose"
  - id: F005
    severity: note
    category: correctness
    summary: "An address value on the line after its key cannot be replaced"
    location: "src/amoeba/hub/hub_config.py:49-54"
  - id: F006
    severity: note
    category: consistency-rot
    summary: "The `amoeba hub init` command text is defined in several places, and the missing-file hint is keyed on a label"
    location: "src/amoeba/config/user_config.py:38"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "Two dead ends in the runbook"
    location: "docs/hub-setup.md:245-252"
  - id: F008
    severity: note
    category: security-hygiene
    summary: "The hub image is world-writable"
    location: "src/amoeba/hub/hub.Dockerfile:10-11"
  - id: F009
    severity: note
    category: test-debt
    summary: "Three new failure paths have no test"
    location: "tests/hub/test_hub_init.py"
  - id: F010
    severity: pass
    category: error-handling-observability
    summary: "`amoeba --version` has no path on the hub side that exits non-zero"
    location: "src/amoeba/cli/version_command.py#print_version"
  - id: F011
    severity: pass
    category: security-hygiene
    summary: "The `.dockerignore` keeps the hub's private key out of the build context"
    location: "src/amoeba/hub/init_files.py#dockerignore_text"
  - id: F012
    severity: pass
    category: consistency-rot
    summary: "Nothing in the repo still names the deleted `docker/` files or `hub_setup`"
    location: "tests/test_old_hub_setup_gone.py"
---

# Review: code — slice 265

**Verdict:** FAIL
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.5705 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0479 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | dependency-config-debt | CONCERN | src/amoeba/hub/hub.Dockerfile:5-6 | The image no longer installs the locked dependency set |
| haiku-xhigh | architectural-decay | CONCERN | scripts/update_live.py | `scripts/update_live.py` is 794 lines and repeats the install-and-restore step |
| haiku | architectural-decay | CONCERN | tests/scripts/test_update_live.py | `OperationName` import is left unused in `test_update_live.py` |
| haiku | test-debt | CONCERN | tests/scripts/test_update_live_joined.py\#test_the_production_hub_version_resolves_the_homes_when_it_is_called | `test_the_production_hub_version_resolves_the_homes_when_it_is_called` depends on the machine's real home |

## Findings

### [CONCERN] `hub init` run as root is accepted, and the hub then runs as root

`plan_hub_init` takes the caller's uid and gid and only checks that existing directories belong to that uid (`init_owner.py`). Nothing refuses uid 0. Under `sudo` the directories are root-owned, the check passes, and `render_compose` writes `user: "0:0"` (`src/amoeba/hub/hub.compose.yaml:33`). The container then runs as root with the host directories mounted. The deleted `docker/Dockerfile` ran as `USER amoeba`, so this removes a guarantee the previous image gave. `docs/hub-setup.md:44-45` says to run `hub init` without `sudo`, but the code does not enforce it. Refuse uid 0 in `plan_hub_init` with an explicit message, and add a test beside `test_a_directory_of_another_user_gets_the_commands_that_hand_it_over`.

Reviewer: haiku-xhigh

### [CONCERN] A leftover example address is accepted and published

When `hub.yaml` exists and no `--address` is given, `_plan_hub_yaml` keeps the text as it is. The shipped example has `address: replace-with-the-hub-host.example:8443` (`src/amoeba/hub/hub.yaml.example:10`). `split_address` accepts any non-empty host with a numeric port (`src/amoeba/wire/address.py:23-50`), so validation passes. The run reports `kept`, the hub starts, and `amoeba hub invite` prints join lines with the placeholder host. The operator gets no signal that the address is wrong. Refuse an address equal to the example's placeholder with the `ADDRESS_NEEDED` message, and add a test. No test covers this path.

Reviewer: haiku-xhigh

### [CONCERN] A joined update that succeeded still tells the operator to update the hub when hello failed

`_report_joined` prints the "Update the hub, on the hub machine" block unless the outcome is `HubAtVersion` for this version. That includes `HubVersionFailed`: a refused connection, a certificate mismatch, or a missing client file. The hub has just answered `status`, but `hello` makes one attempt (`TICK_TIMES`, `retry_seconds=0`), so a transient blip is enough to trigger the advice. The operator is then sent to rebuild a hub that may be fine. `test_a_finished_update_prints_the_hubs_version` in `tests/scripts/test_update_live_joined.py` covers only the other-version and no-version outcomes. Print the advice only for `HubAtVersion` with another version and for `HubWithoutVersion`. For `HubVersionFailed`, print its line and nothing else, and add that case to the parametrization.

Reviewer: haiku-xhigh

### [FAIL] `hub.compose.yaml` template is referenced but not added by the diff

`init_files.py` sets `COMPOSE_TEMPLATE: Final = "hub.compose.yaml"` and `render_compose` reads it through `_template_text`, which calls `resources.files("amoeba.hub")...read_text`. `tests/test_wheel_contents.py` also requires `amoeba/hub/hub.compose.yaml` in the wheel. The diff adds `src/amoeba/hub/hub.Dockerfile` but no `src/amoeba/hub/hub.compose.yaml`. If that file is not on the branch, every `amoeba hub init` run fails with a `FileNotFoundError` when it renders `compose.yaml`, and the init, compose and wheel tests fail. Confirm the file exists in the branch. If it does not, add it.

Reviewer: haiku

### [NOTE] An address value on the line after its key cannot be replaced

`_ADDRESS_LINE` matches a value only on the key's own line. For `address:\n  old:1`, the match is `address:` alone and is rewritten to `address: new:2`, leaving `  old:1` underneath. The result is invalid YAML. Hub init then fails with a YAML message that does not mention the address, and `--address` cannot repair the file. The failure is explicit, not silent. Still, `AGENTS.md`'s parsing rules ask for lenient handling of common layouts, and this is one. `tests/hub/test_hub_config.py` covers an empty `address:` value but not a value on the next line. Handle the indented continuation, or reject it with a message that names the `address` line.

Reviewer: haiku-xhigh

### [NOTE] The `amoeba hub init` command text is defined in several places, and the missing-file hint is keyed on a label

`HUB_INIT_HINT` hard-codes `amoeba hub init`. The same command is built from `INIT` in `cli/hub_init_command.py` and in `scripts/update_live.py` (`HUB_UPDATE_COMMANDS`). `docker compose up -d --build` appears in `hub_init_command.py`'s `_report`, in `HUB_UPDATE_COMMANDS` and in the docs. `_missing_file` (lines 168-170) treats every kind other than `"config"` as the hub's and always prints the hub hint, so a future non-hub kind gets the wrong hint. Pass the hint in with the kind, and keep one definition per command string.

Reviewer: haiku-xhigh

### [NOTE] Two dead ends in the runbook

The rollback to "the script's hub" says to "run the set-up script from the checkout again." This slice deletes `scripts/hub_setup.py`, and `tests/test_old_hub_setup_gone.py` asserts it stays deleted. The instruction works only from a checkout older than this slice, and the page does not say which commit. Name it.

Separately, the port-taken recovery at lines 274-275 changes the published address. Every joined machine must then run `amoeba join --address`. The client's error text says so, but the runbook does not.

Reviewer: haiku-xhigh

### [NOTE] The hub image is world-writable

`chmod -R 0777 /home/amoeba /backups` makes the image's home and backup mount point writable by any uid. Compose sets the uid at run time, so the image cannot give ownership to it. The bind mounts hide `/backups` and the state and config homes, so the practical exposure is the rest of the home directory, and the process runs as one uid. The usual fix for this pattern is to set the image's group to 0, give that group write access, and have compose run with gid 0. `tests/hub/test_init_files.py::test_the_dockerfile_installs_the_release_and_copies_nothing` asserts the `0777` string, so it changes with the fix.

Reviewer: haiku-xhigh

### [NOTE] Three new failure paths have no test

Missing: (a) an existing `hub.yaml` with the example placeholder and no `--address` (finding 2); (b) `hub init` run as uid 0 (finding 1); (c) a finished joined update whose `hello` fails (finding 3). The `init.py` docstring also promises that a run cut off between writes is finished by running again. The only related test covers a leftover `.tmp` file, not a failure between writes.

Reviewer: haiku-xhigh

### [PASS] `amoeba --version` has no path on the hub side that exits non-zero

I traced the exceptions `call()` can raise through `hub_version()`. `load_client_file` raises `ClientFileError` for unreadable, invalid or certificate-missing states. `pinned_context` wraps `ssl.SSLError` and `OSError`. `send()` maps certificate failures to `HubCertificateError` and no reply to `HubUnreachableError`. `parse_reply` returns `None` on invalid JSON, since pydantic raises `ValidationError`. `result_of_reply` raises `HubRefusedError`. `hub_version()` catches all four types, and `print_version()` catches `AmoebaHomeError`. I found no uncaught path, though I did not execute it.

Reviewer: haiku-xhigh

### [PASS] The `.dockerignore` keeps the hub's private key out of the build context

The compose build context is the whole hub directory, which holds `state/` with the hub's key (`HUB_KEY_FILE_NAME`, `src/amoeba/config/home.py`). `.dockerignore` is a single `*`, and `write_hub_init` rewrites it on every run. Docker still sends the Dockerfile and `.dockerignore` when they are excluded, so the build works.

Reviewer: haiku-xhigh

### [PASS] Nothing in the repo still names the deleted `docker/` files or `hub_setup`

I searched the repo outside `.git` and `project-documents/`. The matches are a changelog history line, a fixture that imitates the old script's output (`tests/hub/fixtures/script_made_compose.yaml`), and the test itself. No workflow or `pyproject.toml` still refers to the deleted files.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 9058 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 33
- Tokens — prompt / cached / cache write / completion / reasoning: 2442604 / 2121806 / 320766 / 134028 / not computed
- Duration: 561.4 s
- Cost: $0.62
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
