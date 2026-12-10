---
docType: review
layer: project
reviewType: code
slice: hub-basics
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/265-slice.hub-basics.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261210
dateUpdated: 20261210
reviewedSha: a6db79841b02702afd3f54ff07e9a3f623f25f2b
reviewedBlob: df83960f36340756917d27efda1a2623754f6f7a
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/hub/init.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/program_version.py"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/client/call.py"
  - "scripts/update_live.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/hub/hub.compose.yaml"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/client/errors.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/operations/errors.py"
  - "src/amoeba/hub/hub.yaml.example"
  - "tests/hub/fixtures/script_made_compose.yaml"
  - ".github/workflows/ci.yml"
  - "src/amoeba/client/client_file.py"
  - "src/amoeba/hub/calls.py"
searches:
  - "list_files {src/amoeba/hub/hub.compose.yaml,docker/*,docs/hub-setup.md,tests/hub/fixtures/script_made_compose.yaml,scripts/*,.dockerignore,src/amoeba/program_version.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep hub_setup|compose\\.example in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^    raise|^    except|^        raise|from error|from exc in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep UPGRADE_COMMAND|DOOR_VERSION\\b.*=|^TICK_TIMES|connect_seconds|read_seconds|retry_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OPERATIONAL_ERRORS|ConfigError|AmoebaHomeError in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep def pinned_context|def load_client_file|raise |except |class .*Error in /Users/manta/source/repos/manta/amoeba/src/amoeba/client"
  - "grep ^def |^[A-Z_]+(: Final)? = |AMOEBA_HOME|HOME_VARIABLE in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep def starter_text|def starter_values|def write_starter|def read_client_address|def split_address|def set_address|def hub_example_text|def amoeba_home|def installed_config_home|def client_file_path|def pinned_cert_path|def hub_version in /Users/manta/source/repos/manta/amoeba/src"
  - "grep docker/|usr/share|IMAGE_CONTRACT|/config-contract|hub_setup|hub-setup\\.md|amoeba hub init|hub init in /Users/manta/source/repos/manta/amoeba"
  - "grep def hub\\(|def amoeba_home|autouse|HOME_VARIABLE|def stop|def start|door_version|self\\.rig|def rig in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep kind=|kind: str = |def hub\\(|def live\\(|def joined\\(|def _join_this_machine|def join_as|client_file\\.write_text|write_client_file\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep the saved hub certificate|set_aside_local|def rm_machine|def join\\(|HUB_USER_CONFIG_KIND|--version in /Users/manta/source/repos/manta/amoeba"
  - "list_files {.github/**/*,.pre-commit-config.yaml,.gitignore,Makefile,.dockerignore} in /Users/manta/source/repos/manta/amoeba"
  - "grep docker|hub_setup|compose\\.example|update_live in /Users/manta/source/repos/manta/amoeba/.github"
  - "grep ConfigError in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep os\\.getuid|os\\.getgid|sys\\.platform|win32|TODO|FIXME|XXX|later slice|in a later|not yet built|deferred in /Users/manta/source/repos/manta/amoeba"
  - "grep Operating System|requires-python|^version|^name in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep pytest|addopts|norecursedirs|testpaths|markers|ignore|load|live in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep last_called|touch_machine|record_call|called_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep amoeba hub (init|serve|invite|machines|rm-machine|backup|empty)|amoeba adopt|amoeba join|amoeba leave|uv tool install --force amoeba-ai|hub_version in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep config_path|def adoption_paths|class AdoptionPaths in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/adoption.py"
  - "grep amoeba hub (init|serve|invite|machines|rm-machine|backup|empty)\\b|amoeba adopt\\b|amoeba join\\b|amoeba leave\\b|uv tool install --force amoeba-ai in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep hub_version|amoeba hub init in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep def print_version|hub_version\\(client_file_path|def hub_version\\(|UNKNOWN_VERSION\\.format|cast\\(\"object\", hub\\)|def hub\\( in /Users/manta/source/repos/manta/amoeba"
turns: 47
promptTokens: 5925485
cachedTokens: 5586411
cacheWriteTokens: 339016
completionTokens: 123703
durationSeconds: 551.2
costUsd: 0.873301
runId: run-20261210-p6-21880b38
squadronVersion: 0.25.5
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "`update_joined` records the new version as installed after the hub-version call, but `_put_joined_back` calls `steps.hub_version()` after a failure, which may raise"
    location: "src/amoeba/hub/... unverified"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "Duplicate definition of `hub_update_advice` path: `owner_commands` and `HUB_UPDATE_COMMANDS` both spell out hub-update steps"
    location: "scripts/update_live.py#HUB_UPDATE_COMMANDS"
  - id: F003
    severity: concern
    category: correctness
    summary: "The `--version` fast path reads `sys.argv` only when `argv is None`, but the parser still registers `-v`/`--version` and the test `test_the_console_scripts_path_reads_sys_argv` depends on this"
    location: "src/amoeba/cli/main.py#main"
  - id: F004
    severity: note
    category: correctness
    summary: "`hub init` writes the installed version into the image, so an unreleased checkout fails at `docker build`"
    location: "src/amoeba/cli/hub_init_command.py#run_hub_init"
  - id: F005
    severity: note
    category: correctness
    summary: "`set_address` keeps only the first line of the YAML scalar"
    location: "src/amoeba/hub/hub_config.py:157-158"
  - id: F006
    severity: note
    category: architectural-decay
    summary: "The `hub` fixture is copied into more than twenty test modules"
    location: "tests/client/test_hub_version.py:28"
  - id: F007
    severity: note
    category: consistency-rot
    summary: "Three ways to fake a joined home"
    location: "tests/cli/test_init_command.py:211"
  - id: F008
    severity: note
    category: consistency-rot
    summary: "Small style slips in the new client and init code"
    location: "src/amoeba/client/hub_version.py:86"
  - id: F009
    severity: note
    category: documentation-drift
    summary: "Two comments in `update_live.py` describe the code inaccurately"
    location: "scripts/update_live.py:502-503"
  - id: F010
    severity: note
    category: architectural-decay
    summary: "`hub_init_command` imports `INIT` from `hub_init_command` in `hub_commands`, and `update_live.py` imports `INIT` from the CLI module"
    location: "scripts/update_live.py"
  - id: F011
    severity: note
    category: test-debt
    summary: "Test `test_a_hub_that_refuses_the_new_door_version_is_updated_first` asserts `UPGRADE_COMMAND` appears in stderr"
    location: "tests/scripts/test_update_live_joined.py#test_a_hub_that_refuses_the_new_door_version_is_updated_first"
---

# Review: code — slice 265

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.8468 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0265 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/amoeba/cli/version_command.py\#print_version | `amoeba --version` on a joined machine makes a live hub call and can block for about 13 s |
| haiku-xhigh | architectural-decay | CONCERN | scripts/update_live.py | `scripts/update_live.py` is 810 lines and this slice grows it |
| haiku-xhigh | architectural-decay | CONCERN | src/amoeba/hub/init.py | `src/amoeba/hub/init.py` is 364 lines and holds five concerns |
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/hub/hub.yaml.example:2 | The `hub.yaml` that `hub init` writes points at a document the hub machine does not have |

## Findings

### [CONCERN] `update_joined` records the new version as installed after the hub-version call, but `_put_joined_back` calls `steps.hub_version()` after a failure, which may raise

In `scripts/update_live.py`, `_put_joined_back` calls `steps.hub_version()` after reinstalling the previous version. `_installed_hub_version` calls `hub_version`, which the new `hub_version` module documents as never failing its caller, so this is probably safe. However, `_put_joined_back` runs inside the `except` block of `update_joined`, and `steps.hub_version()` is not wrapped. If the production `hub_version` ever raises (for example on an unexpected `OSError` from `installed_config_home()`), the error from the original failure is replaced and the previous version is reported as not restored. I could not open the code to confirm whether `installed_config_home()` can raise here.

Reviewer: haiku

### [CONCERN] Duplicate definition of `hub_update_advice` path: `owner_commands` and `HUB_UPDATE_COMMANDS` both spell out hub-update steps

`HUB_UPDATE_COMMANDS` in `update_live.py` (`UPGRADE_COMMAND`, `amoeba hub init`, `docker compose up -d --build`) and the `owner_commands` list in `src/amoeba/hub/init_owner.py` (`docker compose down`, `sudo chown`, `amoeba hub init`) both describe how to operate the hub's Docker set-up as literal strings. Changing the compose command or the init command requires editing several places. This is a DRY concern, not a functional defect.

Reviewer: haiku

### [CONCERN] The `--version` fast path reads `sys.argv` only when `argv is None`, but the parser still registers `-v`/`--version` and the test `test_the_console_scripts_path_reads_sys_argv` depends on this

In `main`, `words = sys.argv[1:] if argv is None else argv`, then `words[0] in VERSION_FLAGS` triggers the early exit. This only checks the first word. `amoeba -j --version` or `amoeba --json -v` will not print the version early and will instead go through the parser, which is the intended behaviour for the argparse action. This is consistent with the comment but should be stated, since the help text says the flag is global.

Reviewer: haiku

### [NOTE] `hub init` writes the installed version into the image, so an unreleased checkout fails at `docker build`

`run_hub_init` passes `program_version()` into the compose file as `AMOEBA_VERSION` (`src/amoeba/hub/hub.compose.yaml:25`). The image runs `pip install amoeba-ai==${AMOEBA_VERSION}`. `pyproject.toml` has a static version (`0.3.4`), so a checkout whose version is not yet on PyPI produces a compose file whose build fails inside `pip`. The failure is explicit, but it only shows up in `docker build` output. Check the version against PyPI and say so, or name the requirement in `docs/hub-setup.md`.

Reviewer: haiku-xhigh

### [NOTE] `set_address` keeps only the first line of the YAML scalar

`yaml.safe_dump(address, ...).splitlines()[0]` keeps one line of the dump. By my reading, an `--address` containing a line break dumps as a multi-line quoted scalar. The written line then has an unterminated quote, and the run reports "hub.yaml: not YAML" rather than the host-and-port error. The host-and-port check runs only after the line is written. Validate the value with `split_address` before writing it. I did not run this case.

Reviewer: haiku-xhigh

### [NOTE] The `hub` fixture is copied into more than twenty test modules

Each copy is `with InProcessHub(tmp_path / "hub") as running: yield running`. This slice adds two: here and at `tests/cli/test_version_cli.py:39`. Move the fixture into a shared conftest and delete the copies.

Reviewer: haiku-xhigh

### [NOTE] Three ways to fake a joined home

`_join_this_machine` writes the client file by hand. `join_as` in `tests/update_live_support.py:112` writes the same three keys for update tests. `tests/hub_version_support.py` joins through the real `join`. One shared helper would cover all three.

Reviewer: haiku-xhigh

### [NOTE] Small style slips in the new client and init code

`UNKNOWN_VERSION.format(this_version=...)` departs from the project's f-string rule. Either make it an f-string or state why the template is kept. In `src/amoeba/hub/init_files.py:87`, `_mapping(cast("object", hub))` does nothing: `hub` is already narrowed to `dict` by the `isinstance` check two lines above, so `_mapping(hub)` is enough.

Reviewer: haiku-xhigh

### [NOTE] Two comments in `update_live.py` describe the code inaccurately

The `noqa` comment calls the `except Exception` "the update's process boundary". `_put_back` is a helper that logs and re-raises as `UpdateError`, which is the rule's option (a). The behaviour is right, but the stated reason is wrong. Separately, the module docstring at lines 30-32 says the hub's update commands print "when it is not the one just installed". `_report_joined` (line 769) also prints them when the hub names no version (`HubWithoutVersion`), where the version is unknown rather than different. Make both comments match the code.

Reviewer: haiku-xhigh

### [NOTE] `hub_init_command` imports `INIT` from `hub_init_command` in `hub_commands`, and `update_live.py` imports `INIT` from the CLI module

`scripts/update_live.py` now imports `amoeba.cli.hub_init_command.INIT`, making a standalone maintenance script depend on a CLI module. This is acceptable but couples the script to the CLI package layout.

Reviewer: haiku

### [NOTE] Test `test_a_hub_that_refuses_the_new_door_version_is_updated_first` asserts `UPGRADE_COMMAND` appears in stderr

The test loops over `HUB_UPDATE_COMMANDS` and asserts each appears in `err`. That covers the advice path well. There is no test for a `HubVersionFailed` with a non-door-version code on the joined path, which should not print advice. The parametrised report test covers that case for successful updates only.

Reviewer: haiku

### Run Digest

- Response length: 6983 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 47
- Tokens — prompt / cached / cache write / completion / reasoning: 5925485 / 5586411 / 339016 / 123703 / not computed
- Duration: 551.2 s
- Cost: $0.87
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
