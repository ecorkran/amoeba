---
docType: tasks
slice: hub-basics
project: amoeba
lld: user/slices/265-slice.hub-basics.md
dependencies:
- 260-slice.hub-and-door
- 261-slice.members-by-name
- 262-slice.local-work-through-the-hub
- 263-slice.sessions-across-machines
- 264-slice.adoption
- 270-slice.join-by-code
projectState: Slices 260 to 264 and 268 to 270 are complete and merged on main. Package
  version 0.3.3 (also the newest on PyPI), store schema 16 (migrations 001 to 016),
  DOOR_VERSION 5. Docker 28.1.1 with Compose v2.36 on the laptop. Checked at breakdown,
  20261209.
dateCreated: 20261209
dateUpdated: 20261210
status: complete
turns: 38
promptTokens: 3351409
cachedTokens: 3187194
cacheWriteTokens: 164145
completionTokens: 49215
durationSeconds: 473.9
costUsd: 2.935508
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-5:
    rounds: 2
    costUsd: 2.935508
    completionTokens: 49215
revision_number: 1
---

# Tasks: Hub Basics

## Context Summary

- Working on slice 265 (design: `user/slices/265-slice.hub-basics.md`; decisions D1 to D8 are cited by number, test cases by their opening words). `amoeba hub init` replaces `scripts/hub_setup.py` and takes over a directory the script made; the hub's image installs the release from PyPI; `hello` returns `hub_version` and `amoeba --version` shows the hub's version on a joined machine; the live update on a joined machine touches no local store or config. Next slice: per the slice plan (`user/architecture/260-slices.the-hub.md`).
- Paths: no prefix means under `src/amoeba/`. `tests/`, `docs/`, `scripts/`, `docker/` are from the repo root; `user/` means `project-documents/user/`.
- **Existing names this file uses, checked at breakdown:** `hub/hub_config.py` (`HubConfig` with nine keys, `HubConfigError`, `load_hub_config`), `hub/hub.yaml.example` (header names `/usr/share/amoeba/config-contract.md`), `config/starter.py` (`fill_missing_keys(path, values)`, `_holds_no_keys`, `_write`, `starter_text`, `starter_values`, `write_starter`), `config/user_config.py` (`IMAGE_CONTRACT_DOC`, `_missing_file`, `read_config_text`, `config_document`, `validation_problems`, `user_config_from_text`, `ConfigError`), `config/home.py` (the one module allowed `Path.home()`, pinned by `tests/test_home_access.py`; `client_file_path`, `pinned_cert_path`, `installed_config_home`, `installed_state_home`, `CLIENT_FILE_NAME`, `PINNED_CERT_FILE_NAME`), `program_version.py::program_version`, `wire/atomic_file.py` (`write_through_rename(path, data, mode)`, `TEMPORARY_SUFFIX`, `PUBLIC_FILE_MODE`), `wire/protocol.py` (`HELLO_CALL`, `HELLO_MACHINE_KEY`, `done_reply`, `RefusalCode.DOOR_VERSION`, `UPGRADE_COMMAND`), `wire/times.py` (`TICK_TIMES`, `CONNECT_SECONDS` 3, `READ_SECONDS` 10, `DoorTimes`), `hub/calls.py::_operation_reply` (returns `done_reply({HELLO_MACHINE_KEY: machine_label})` for `hello`), `client/call.py::call(client_file, cert_path, name, document, times, ...)`, `client/client_file.py::load_client_file(path, pinned_cert_path)`, `client/errors.py` (`ClientFileError`, `HubUnreachableError`, `HubCertificateError`, `HubRefusedError` with `.code`), `cli/main.py` (`main`, `_run`), `cli/parser.py` (`--version` action, `PACKAGE_NAME` imported from `config/home.py`), `cli/hub_commands.py` (308 lines; `register_hub`, `run_hub`, `HUB_COMMAND`, `ACTION`, `SERVE`, `INVITE`, `MACHINES`, `RM_MACHINE`, `BACKUP`, `EMPTY`; `run_hub` calls `state_layout()`, `refuse_local_store_if_joined`, `refuse_unless_a_ready_hub`, catches `admin.AdminRejection` as exit 1), `cli/init_command.py` (`_set_up_config`, `_set_up_store`, `run_init`), `scripts/update_live.py` (668 lines; `Steps` with five fields, `joined_machine`, `_read_back`, `update`, `restore`, `record_installed`, `recorded_version`, `install_spec`, `restore_spec`, `installed_version`, `install_hooks`, `main`, `INSTALLED_VERSION_RECORD`, `BACKUPS_DIRNAME`), `tests/scripts/test_update_live.py` (989 lines; `_load`, `FakeSteps`, `_join_as`, `test_a_joined_machines_closed_local_store_is_not_read_back`; builds `Steps(...)` in 13 places: `FakeSteps.steps` and 12 direct ones), `tests/cli/test_version_cli.py` (two tests), `tests/cli/test_help_format.py:158` (pinned `hub` actions), `tests/cli/test_init_command.py::test_init_on_a_machine_joined_to_a_hub_still_sets_up_the_hooks`, `tests/hub/test_app.py:81`, `tests/hub/test_handle_call.py:72` and `:373` (exact `hello` result), `tests/hub/test_admin.py:21/:401` and `tests/hub/test_hub_config.py:10/:110` (`IMAGE_CONTRACT_DOC`), `tests/test_container_files.py` (imports `IMAGE_CONTRACT_DOC`; compose assertions), `tests/test_wheel_contents.py`, `tests/test_contract_docs.py`, `tests/hub/in_process_hub.py::InProcessHub`, `tests/hub_fixture.py`, `tests/hub/tls_server.py`, the autouse `amoeba_home` fixture in `tests/conftest.py`. `pyproject.toml` `[tool.hatch.build.targets.wheel] artifacts`. Repository `.dockerignore`, `docker/Dockerfile`, `docker/compose.example.yaml`. Names of `hub_setup` or `compose.example` today appear in `scripts/hub_setup.py`, `tests/scripts/test_hub_setup.py`, `tests/test_container_files.py`, `docs/hub-setup.md` and `README.md`.
- **Where the design and the code differ, found at breakdown** (small conflicts under the Amoeba Design Rules; 0.1 updates the design text):
  - `cli/hub_commands.py` is already 308 lines. `hub init`'s argument registration, run function, output and the `INIT` constant go in a new `cli/hub_init_command.py`, which imports nothing from `hub_commands`; `hub_commands` imports `INIT` and the registration from it and dispatches.
  - `tests/test_home_access.py` forbids `Path.home()` outside `config/home.py`. The hub directory comes from a new `hub_directory()` there (`Path.home() / HUB_DIRECTORY_NAME`, `"amoeba-hub"`).
  - D1's "no address, no `--address`" cannot fire on a first run, because the example text has a placeholder `address`. A first run (no `hub.yaml`) with no `--address` is rejected before any text is built; a later run takes the address from the file.
  - `IMAGE_CONTRACT_DOC` is imported by `tests/test_container_files.py`, which is deleted only after the run against Docker. D7 is therefore done after the deletion (section 10), not at Development Approach step 4.
  - The live update must ask the hub for its version in tests without a network. `Steps` gains a sixth field, `hub_version`, a callable returning `client.hub_version`'s outcome; production binds it to the installed homes' client file and saved certificate.
  - `client.hub_version` takes the client file path and the saved certificate path (with `times` defaulting to `TICK_TIMES`), so `--version` passes the running build's homes and the live update passes the installed tool's.
  - `tests/scripts/test_update_live.py` is 989 lines. The new joined cases, and the rewritten `test_a_joined_machines_closed_local_store_is_not_read_back`, go in a new `tests/scripts/test_update_live_joined.py` (the existing joined read-back tests of `check_status` and `joined_machine` stay); the loader, constants and fakes both files use move to `tests/update_live_support.py` (imported by bare name, as `tests/user_configs.py` is).
  - `_read_back` takes `expected_members` and runs the store check for a machine that is not joined. Its status and tool checks are extracted into `_status_and_tool_failures(steps, joined_as)`, which `_read_back` and the joined update both call.
  - A joined update killed after its install on a machine with no `installed-version` record would take the new version as previous on the rerun. The joined update writes `previous` to `installed-version` before the install when no record exists.
  - D2's "Going back a version" runs `amoeba hub init` after installing `<old>`, which a release before this one lacks. The page limits that section to this release or later. Going back from a take-over is its own route, already in the design (D3, "Going back from a take-over"): the script's hub is started again from the checkout. The page's take-over section gives it (8.1) and the run against Docker does it once (7.1, step 3b).
  - D6's "owner message" for a hub that does not start is not printed by the hub; the store says `cannot use store at <path>: <error>`. The page quotes that and gives the owner commands from `hub init`'s rejection; no new hub message.
  - D2's `.dockerignore` starts with the generated-file comment; its one other line is `*`.
  - The page and README (D6) are rewritten before the deletion (Development Approach steps 7 and 8 swap), so the deletion's commit can add D6's no-names test and pass.
- **New modules:** `hub/init.py`, `hub/init_files.py`, `hub/hub.Dockerfile`, `hub/hub.compose.yaml`, `client/hub_version.py`, `cli/hub_init_command.py`. **New tests:** `tests/hub/test_hub_init.py`, `tests/hub/test_init_files.py`, `tests/hub/fixtures/script_made_compose.yaml`, `tests/client/test_hub_version.py`, `tests/load/test_hub_version_load.py`, `tests/update_live_support.py`, `tests/scripts/test_update_live_joined.py`, `tests/test_old_hub_setup_gone.py`. `hub/init_owner.py` holds the owner check, so `hub/init.py` stays near 300 lines.
- Closed values are defined once and imported: `HELLO_VERSION_KEY` in `wire/protocol.py`; `HUB_DIRECTORY_NAME` in `config/home.py`; the generated file names, the `.dockerignore` body `*`, the directory mode `0o700` and the generated-file header in `hub/init.py` or `hub/init_files.py`; `INIT` and the `--address` and `--backup-dir` flag names in `cli/hub_init_command.py`; `JOINED_PREVIOUS_VERSION` and the three hub update commands (built from `UPGRADE_COMMAND`) in `scripts/update_live.py`; the `version unknown` line in `client/hub_version.py`, which both `--version` and the live update print.
- Checks, from the repo root: `uv run ruff format --check .`, `uv run ruff check .`, `uv run pyright`, `uv run pytest -q`. "Checks pass" means all four pass, with no failure beyond the baseline noted in 0.2.
- **Existing tests: a rule, not a list.** The task that makes a change also updates, mechanically, every test that builds a changed type, calls a changed signature, imports a moved or deleted name, or pins a set, count or text the change alters (examples: the three exact `hello` results gain `hub_version`; each of the 13 `Steps(...)` built in `tests/scripts/test_update_live.py` gains `hub_version`; the pinned `hub` actions gain `init`; `IMAGE_CONTRACT_DOC`'s two importers). Note under that task the modules it touched. A test changes what it asserts only where a decision reverses the behavior it pins: D5 (`test_a_joined_machines_closed_local_store_is_not_read_back` is rewritten for the joined path), D7 (the two missing-file assertions check the new message). Note each such test under its task. Every other test of the live update on a machine that is not joined, of `amoeba init` on a machine that is not joined, and of `--version` with no client file passes unchanged.
- Tests: nothing a test makes outside its temporary directory is left behind. `hub init` tests set `HOME` to a temporary directory. No test reads the live store or the real home.
- Production state: no task touches the PM's store, config or hub. The run against Docker (7.1) uses a temporary `HOME` and client home, and removes its container, image and directories.
- Work on branch `265-slice.hub-basics` (0.2). Commit only at `**Commit**:` markers. Update this file through the `task-checker` agent. Do not merge or push.

## 0. Setup (effort 1)

- [x] **0.1 Target, prerequisites and design text**
  - [x] Read `cf config get git.integration_branch`; the target is its value, or `main` if empty. `git checkout {target}`. The design and this task file are committed there, with no other uncommitted change
  - [x] Confirm: `grep -rn` finds each name in the Context Summary's list; `docker info` succeeds; `curl -s https://pypi.org/pypi/amoeba-ai/json` reports a version
  - [x] Update the design text for each difference in the Context Summary, in the section it touches (Component Structure, D1, D2, D4, D5, D6, D7, D8, Implementation Notes). Note each section touched under this task
  - [x] Success: the target is checked out and clean apart from the design edits; the design names what this file builds
  - If a prerequisite is missing, write `BLOCKED: <what is missing>` under this task and stop.
  - Note: design sections touched: Component Structure, D1, D2, D4, D5, D6, D7, D8, Implementation Notes (Development Approach)
  - Note: pyproject is at 0.3.4 and PyPI's newest is 0.3.3 (the task file says both 0.3.3); the run against Docker takes RELEASED from PyPI, so nothing changes

**Commit**: `docs: update slice 265 design to match the task breakdown` (a planning commit on the target, before 0.2 branches from it)

- [x] **0.2 Branch and baseline**
  - [x] `git checkout -b 265-slice.hub-basics {target}`; if it exists, `git checkout 265-slice.hub-basics`
  - [x] Run the checks once and list, by test name, any failure already there. Do not fix them
  - [x] Success: `git branch --show-current` prints the slice branch; the baseline is noted
  - Note: baseline: 6411 passed, no failures. The slice branch already existed with no commits of its own; fast-forwarded to the target after 0.1's commit

## 1. The hub's version (D4; effort 3)

- [x] **1.1 `hello` returns `hub_version`**
  - [x] Add `HELLO_VERSION_KEY: Final = "hub_version"` beside `HELLO_MACHINE_KEY` in `wire/protocol.py`
  - [x] In `hub/calls.py::_operation_reply`, `hello`'s result document is `{HELLO_MACHINE_KEY: machine_label, HELLO_VERSION_KEY: program_version()}` (`work` is added to the reply as today). `DOOR_VERSION` does not change
  - [x] Mechanical: the three exact `hello` results (`tests/hub/test_app.py:81`, `tests/hub/test_handle_call.py:72` and `:373`) gain `"hub_version": program_version()`
  - [x] Success: `client/join.py` still reads the machine name from `hello`; checks pass
  - Note: touched tests/hub/test_app.py and tests/hub/test_handle_call.py

- [x] **1.2 `client/hub_version.py`**
  - [x] An outcome type with four cases, frozen: the hub's version (address, version); no version (address; a hub older than this release); failed (the error's message, and its `RefusalCode` when it is a `HubRefusedError`); and not joined (no client file)
  - [x] `hub_version(client_path, cert_path, times=TICK_TIMES)`: no file at `client_path` is "not joined". Otherwise `load_client_file`, then one `call(..., HELLO_CALL, {}, times)`; a result with a string `hub_version` is the version, one without is "no version". Catches exactly `ClientFileError`, `HubRefusedError`, `HubUnreachableError`, `HubCertificateError`, each with a comment saying the outcome reports it
  - [x] `hub_version_line(outcome, this_version)`: the second line of D4's table (`hub <address>: <version>`; `hub <address>: version unknown (older than <this_version>)`; `hub: <message>`), or `None` when not joined
  - [x] Success: no import of `amoeba.store`, `amoeba.hub` or `amoeba.upstream` (`tests/test_import_boundaries.py` passes)

- [x] **1.3 Tests: `tests/client/test_hub_version.py` and `tests/load/test_hub_version_load.py`**
  - [x] Against `InProcessHub` with a joined client home (`tests/hub_fixture.py` or the helpers `tests/hub/` already use): a version; a hub that answers without `hub_version` (patch the hub's `hello` reply in the test, no production switch); refused for `door_version` (code kept) and for a removed machine; a hub that is down; another certificate; a missing saved certificate; an unreadable client file; no client file
  - [x] Each case's `hub_version_line` text
  - [x] Load: in `tests/load/`, so the bare `pytest` CI step and `tests/test_ci_gates_load.py` already gate it, with no marker. Many `hub_version` calls on threads at once against a listener that accepts TCP and never sends a byte, with `DoorTimes` of short connect and read times and `retry_seconds=0.0` (one attempt, as `TICK_TIMES`); each returns "failed" inside its connect plus read time plus a small margin
  - [x] Success: both files pass
  - Note: the failure cases are shared with 1.5 in tests/hub_version_support.py

- [x] **1.4 `amoeba --version` with the hub's line**
  - [x] In `cli/main.py::main`, before `build_parser`: the arguments are `argv`, or `sys.argv[1:]` when `argv` is `None`; when the first of them is `--version` or `-v`, print `program_version()`, flush, then the second line from `hub_version(client_file_path(), pinned_cert_path())` when there is one, and raise `SystemExit(0)`. The first line is printed before any network call
  - [x] An `AmoebaHomeError` from resolving the home paths is printed as `hub: <message>`; the exit stays 0 (`--version` reports, it does not check)
  - [x] `cli/parser.py` keeps its `--version` entry, so the help line stays
  - [x] Success: `amoeba --version` with no client file prints exactly what it printed before
  - Note: the printing is in a small new cli/version_command.py, which owns the two flag names for main and parser

- [x] **1.5 Tests: `tests/cli/test_version_cli.py`**
  - [x] The two existing tests pass as written
  - [x] `main()` with no argument and `sys.argv` patched to `["amoeba", "--version"]` prints the version and exits 0 (the console script's path)
  - [x] D4's `--version` test cases: one line with no client file (`-v` the same); the first two rows against the in-process hub; each failure of 1.3 gives the third row with that error's message, the first line still printed, exit 0; a hub home (a home with `hub.yaml` and no client file) prints one line
  - [x] Success: checks pass

**Commit**: `feat: report the hub's version in hello and amoeba --version`

## 2. Config keys from text (D1; effort 2)

- [x] **2.1 The text key-adder in `config/starter.py`**
  - [x] Extract the middle of `fill_missing_keys` into `filled_text(path, text, required, values, validate) -> tuple[str, list[str]]`: `required` is the key names, `values` the example values, `validate(path, text)` the validator. It keeps `_holds_no_keys`, the "lacks [...] and there is no example" error, appending after the existing text, and validating the result. It writes nothing; `path` only names the file in messages
  - [x] `fill_missing_keys(path, values)` becomes read, `filled_text(..., UserConfig.model_fields, values, user_config_from_text)`, and `_write` only when keys were added. Its behavior and docstring contract do not change
  - [x] Success: `tests/cli/test_init_command.py` and `tests/scripts/test_update_live.py` pass unchanged

- [x] **2.2 Tests for `filled_text`** (in the existing starter tests, or `tests/config/test_starter_text.py` if none exist)
  - [x] Returns the text unchanged and no keys for a complete text; appends missing keys and keeps comments and order; raises for a key with no example and for a result that does not validate; writes no file
  - [x] Success: checks pass
  - Note: in tests/config/test_starter_text.py

**Commit**: `refactor: extract a text key-adder from fill_missing_keys`

- [x] **2.3 `hub/hub_config.py`: text functions**
  - [x] `hub_config_from_text(path, text) -> HubConfig`, raising `HubConfigError` as `load_hub_config` does. `load_hub_config` reads with `read_config_text(path, kind="hub config")` inside its existing `try`, so a read failure is still `HubConfigError`, then calls `hub_config_from_text`
  - [x] `hub_example_text()` reads `hub.yaml.example` with `importlib.resources`; `fill_missing_hub_keys(path, text)` calls `filled_text` with `HubConfig.model_fields`, the example's values without `address` and `backup_dir`, and `hub_config_from_text`
  - [x] `set_address(text, address) -> str`: the value is written as a YAML scalar (`yaml.safe_dump`'d, so a value needing quotes is quoted); replaces the value on the top-level `address:` line whatever its spacing (`address : x`), keeping a trailing comment; appends `address: <value>` when there is no such line. Indented `address:` lines are not top-level
  - [x] Success: `tests/hub/test_hub_config.py` passes unchanged

- [x] **2.4 Tests for 2.3** (in `tests/hub/test_hub_config.py`)
  - [x] D1 test cases on `set_address`: odd spacing, a trailing comment, no line (appended); only the value changes, comments elsewhere kept
  - [x] `fill_missing_hub_keys`: lacking `invite_minutes` appends the example's value and the result loads; lacking `address` or `backup_dir` is not filled (the "no example" error names it); an unknown key raises naming the file and the key
  - [x] Success: checks pass

**Commit**: `feat: add hub.yaml text functions for hub init`

## 3. The two templates and the compose reader (D1, D2; effort 3)

- [x] **3.1 Templates as package files**
  - [x] `hub/hub.Dockerfile`: `python:3.13-slim`; `ARG AMOEBA_VERSION`; `pip install amoeba-ai==${AMOEBA_VERSION}`; makes `/home/amoeba`, `/home/amoeba/.config/amoeba`, `/home/amoeba/.local/state/amoeba` and `/backups` writable by any user; `ENV PYTHONUNBUFFERED=1`; `ENTRYPOINT ["amoeba", "hub", "serve"]`. It copies nothing. Static: the version comes from the build argument
  - [x] `hub/hub.compose.yaml`: project `name: amoeba`; one service `hub` with `build` (context `.`, `dockerfile: Dockerfile`, and `args` in the mapping form, `AMOEBA_VERSION: "<version>"`), `image: amoeba-hub`, one `ports` entry, mounts `./config:/home/amoeba/.config/amoeba`, `./state:/home/amoeba/.local/state/amoeba` and `<backups source>:<backup_dir>`, `user: "<uid>:<gid>"`, `environment: HOME=/home/amoeba`, `restart: always`. Named placeholders for the version, published port, container port, backups source, container backups path, uid and gid
  - [x] Both start with the generated-file comment (written by `amoeba hub init`; an edit is lost at the next run). The compose comment also gives the two restore commands from `docker/compose.example.yaml` and that `--from-backup` is never added to the file
  - [x] Add both to `artifacts` in `pyproject.toml`
  - [x] Success: `uv build --wheel` holds both
  - Note: the generated-file comment is one constant, init_files.GENERATED_HEADER, put in front of each template when it is rendered, so .dockerignore shares it

- [x] **3.2 `hub/init_files.py`**
  - [x] `backups_source(path, text, backup_dir) -> str | None`: parses `compose.yaml`; returns the source of the short-form volume (`source:target[:mode]`) under `services.hub.volumes` whose target is `backup_dir`, as written (a leading `~` kept), or `None` when no mount targets it. Raises `ComposeFileError` (defined in `init_files.py`, which imports nothing from `hub/init.py`) naming the file for text that is not YAML, no `services.hub`, or a volume in the mapping form; `hub/init.py` turns it into a problem
  - [x] `render_compose(version, published_port, container_port, backups_source, backup_dir, uid, gid) -> str` and `dockerfile_text() -> str`, reading the templates with `importlib.resources`
  - [x] Success: the rendered compose parses as YAML with the values given
  - Note: a named volume or a variable as a source counts as another volume form (a generated file could not declare it); a literal $ is written $$ and read back as $

- [x] **3.3 Tests: `tests/hub/test_init_files.py` and `tests/hub/fixtures/script_made_compose.yaml`**
  - [x] The fixture is the current text of `docker/compose.example.yaml`, as the script copies it
  - [x] The fixture's source `~/amoeba-hub/backups` is kept as written; the fixture with the backups line changed to another path keeps that path; not YAML, no `services.hub`, a mapping-form volume each raise naming the file; no mount at `backup_dir` returns `None`
  - [x] The rendered compose: one service `hub`, the three mounts, the ports entry `"<P>:<port>"` for 8443 and for 18443 with `port: 8443`, `user`, `HOME`, `restart: always`, the version argument, both restore commands in the comment, no `--from-backup` outside the comment, and `build.args` a mapping whose `AMOEBA_VERSION` is the version given
  - [x] The Dockerfile text: the exec-form entry point `["amoeba", "hub", "serve"]`, `pip install amoeba-ai==${AMOEBA_VERSION}`, no `COPY`, no `VOLUME` (compose names all three mounts), the four directories made writable, `PYTHONUNBUFFERED=1`; neither the Dockerfile nor the compose text sets `AMOEBA_HOME`
  - [x] `tests/test_wheel_contents.py` gains both template names in its asserted list
  - [x] Success: checks pass

**Commit**: `feat: add the hub image and compose templates and the compose reader`

## 4. `amoeba hub init` (D1, D3; effort 5)

- [x] **4.1 `hub/init.py`: check everything, in memory**
  - [x] `HubInitRejection(problems: list[str])`. `plan_hub_init(hub_dir, address, backup_dir, uid, gid, version) -> HubInitPlan` raises it with every problem found, having written nothing. It composes one function per part (each about 50 lines or less): `hub.yaml`, `config.yaml`, the backups directory, and the owner check in `hub/init_owner.py`
  - [x] `hub.yaml`: no file and no `--address` is a problem saying what `--address` must be (the name or address other machines reach this machine at, and the port), and no text is built from the example. Otherwise the existing text, or `hub_example_text()`; `set_address` first when `--address` is given. Before `fill_missing_hub_keys`, the parsed text is checked for `address` and `backup_dir`: an existing file lacking `address` with no `--address` gives the same `--address` problem; lacking `backup_dir`, a problem naming the file and the key. Then `fill_missing_hub_keys`; any `ConfigError` from it or the validator (`HubConfigError` is one) becomes a problem, so every rejection is exit 1
  - [x] `config.yaml`: existing text through `filled_text` with the starter's values and `user_config_from_text`, or `starter_text()` when there is none. A `ConfigError` becomes a problem
  - [x] The backups directory: `--backup-dir` made absolute; else `backups_source` of the existing `compose.yaml` at `hub.yaml`'s `backup_dir`; neither is a problem saying `--backup-dir` is needed, that any directory will do, and that it belongs on another disk. A `--backup-dir` whose parent does not exist is a problem naming the parent. An unreadable `compose.yaml` is a problem whatever the flags
  - [x] The owner check (D3): for each of `config/`, `state/` and the backups directory (a leading `~` expanded) that exists, its `st_uid` against `uid`. Any difference is one problem naming the directories, both uids and the three commands: `docker compose down` in the hub directory, `sudo chown -R <uid>:<gid> <dirs>`, `amoeba hub init`
  - [x] The plan holds, per file, the new bytes, the mode (a config's existing mode, `PUBLIC_FILE_MODE` for every new or generated file) and what happened (written, kept, or the keys added), the compose text from `render_compose` (published port from `hub.yaml`'s `address`, container port from its `port`, `version` from `program_version()`), the Dockerfile text and `.dockerignore` holding the generated-file comment and `*` (D2)
  - [x] Opens no store and calls neither `state_layout()` nor any home function
  - Note: the backups parent check also covers a source read from compose.yaml (same unmounted-disk risk), allows the hub directory itself as the parent (a first run makes it), and rejects a colon or a non-directory
  - Note: hub/init.py is 348 lines

- [x] **4.2 `hub/init.py`: write the plan**
  - [x] `write_hub_init(plan)`: makes `state/` and the backups directory (only the last component) with mode `0o700` when missing; writes the five files with `write_through_rename`. A config file is written to `path.resolve()`; every file with the plan's mode; a file whose plan says "kept" with unchanged bytes is not rewritten
  - [x] An `OSError` from making a directory or writing a file is raised as `ConfigError` with the path
  - [x] Success: a run killed during a write leaves each file whole; a leftover `<name>.tmp` is replaced by the next run

- [x] **4.3 The command: `cli/hub_init_command.py` and `cli/hub_commands.py`**
  - [x] `register_hub_init(actions)`: `init` with `--address HOST:PORT` and `--backup-dir DIR`, registered first among the `hub` actions. `register_hub` calls it; `INIT` is defined in `cli/hub_init_command.py` and imported by `hub_commands`
  - [x] `run_hub_init(arguments)`: the hub directory is `config.home.hub_directory()` (added here; `tests/test_home_access.py` passes unchanged); uid and gid from `os.getuid()` and `os.getgid()`; plan, write, then print per file written, kept or the keys added, where the backups directory came from, the next commands (`docker compose up -d --build` in the directory, then `docker exec amoeba-hub-1 amoeba hub invite <machine>`), and, when `config.yaml` was written from the starter, that `answer_model` and `check_model` are placeholders and that `amoeba adopt` replaces this config
  - [x] `run_hub` is restructured so its `try` starts first: inside it, `init` is dispatched before `state_layout()` and both guards, and the `except` catches `HubInitRejection` beside `AdminRejection`: `rejected: ` and each problem on stderr, exit 1. `ConfigError` reaches `cli/main.py` and is exit 3 with one line
  - [x] Mechanical: `tests/cli/test_help_format.py:158` pins `["init", "serve", "invite", "machines", "rm-machine", "backup", "empty"]`
  - [x] Success: `cli/hub_commands.py` stays near its current length; `uv run amoeba hub init --help` shows both flags
  - Note: PLACEHOLDER_MODELS_NOTE moved to a constant in cli/init_command.py so both commands say the same thing; touched tests/cli/test_help_format.py

- [x] **4.4 Tests: rejections, in `tests/hub/test_hub_init.py`** (`HOME` set to a temporary directory; a faked uid for the owner check)
  - [x] D1 test cases that reject: no `hub.yaml` and no `--address`; an address that is not `host:port`; no `compose.yaml` and no `--backup-dir`; a `--backup-dir` with no parent; `hub.yaml` lacking `backup_dir` (exit 1, not 3); an existing `hub.yaml` lacking `address` with no `--address`; `hub.yaml` with an unknown key (no file written, generated ones included); `config.yaml` with an unknown key; each unreadable `compose.yaml` form, and no mount at `backup_dir` (the last one succeeds with `--backup-dir`); each owner case, including a backups directory outside the hub directory
  - [x] A first run with no `--address` writes nothing and its message does not contain the example's placeholder host
  - [x] Each is exit 1 with the message parts the test case names, and the hub directory's files are byte for byte as before
  - [x] Two problems at once are both reported

- [x] **4.5 Tests: what a run writes, in `tests/hub/test_hub_init.py`**
  - [x] D1 test cases: a first run writes all five files and both directories `0o700`, and both configs load, and all four new or generated files have mode `0o644`; `.dockerignore` is the generated-file comment and `*`, its only non-comment line, after a first and a second run; a second run with no flags leaves both configs byte for byte and writes `compose.yaml` and `Dockerfile` again; `--address` later changes only the `address` value and the published port follows; lacking `invite_minutes` appended; lacking `address` with `--address` appended; an `--address` whose host needs YAML quoting (e.g. an IPv6 `[::1]:8443`) loads back as given; `config.yaml` lacking a key appended; a linked `config.yaml` stays a link and its target has the new text; a leftover `config.yaml.tmp` and the run succeeds; ports for 8443 and for 18443 with `port: 8443`; `--backup-dir /mnt/...` (a temporary path) in `compose.yaml`, kept by a later run without the flag; the version in `compose.yaml` is `program_version()`
  - [x] A script-made directory (the 3.3 fixture as `compose.yaml`, the example `hub.yaml` without `invite_minutes`, a config, `state/` holding a file, `backups/`): `hub.yaml` gains `invite_minutes` only, `config.yaml` kept, `state/` and `backups/` untouched, the backups source `~/amoeba-hub/backups` kept, `Dockerfile` written

- [x] **4.6 Tests: homes and the command, in `tests/hub/test_hub_init.py`**
  - [x] Run through `main(["hub", "init", ...])` in a joined home, a hub home, an empty home, and with `AMOEBA_HOME` set to a relative path: the run succeeds and neither home changes (compare file trees before and after)
  - [x] A hub directory that cannot be written (mode `0o500`): exit 3 with the path, no `Traceback` on stderr
  - [x] The output names each file's outcome and the two next commands; the starter note appears only when `config.yaml` was written
  - [x] Success: checks pass

**Commit**: `feat: add amoeba hub init`

## 5. `amoeba init` on a joined machine (D5; effort 1)

- [x] **5.1 Leave a joined machine's config alone**
  - [x] In `cli/init_command.py`, `_set_up_config` on a machine with a client file writes no starter, fills no key and validates nothing; its line says the config is the hub's at the client file's address (`read_client_address`). Store and hooks lines are as today
  - [x] Success: `tests/cli/test_init_command.py` passes unchanged

- [x] **5.2 Tests** (in `tests/cli/test_init_command.py`)
  - [x] D5 `amoeba init`, joined test cases: no local `config.yaml` (none made, hooks set, exit 0); one lacking a key and one not valid (byte for byte as before, exit 0); the config line names the hub
  - [x] Success: checks pass

**Commit**: `fix: leave the local config alone in amoeba init on a joined machine`

## 6. The live update on a joined machine (D5; effort 4)

- [x] **6.1 `tests/update_live_support.py`** (test infrastructure)
  - [x] Move from `tests/scripts/test_update_live.py`: the script loader (loaded once, exposed as `update_live`), `VERSION`, `PREVIOUS`, `NOW`, `ALL_TOOLS`, `_status_document`, `fake_status`, `_join_as`, `_write_cf_projects`, `_seed_member`, the `live` fixture and `FakeSteps`, with the imports they use, renamed without the leading underscore. Both test files import them, the `live` fixture by name
  - [x] Success: `tests/scripts/test_update_live.py` passes with no assertion changed
  - Note: the `live` fixture reaches both test files through `tests/scripts/conftest.py` (importing it by name into a test module trips ruff F811 on every parameter).

**Commit**: `test: extract the live update's test support`

- [x] **6.2 `Steps.hub_version` and the installed version**
  - [x] `Steps` gains `hub_version: Callable[[], HubVersionOutcome]`; `PRODUCTION` binds a function that calls `client.hub_version.hub_version(installed_config_home() / CLIENT_FILE_NAME, installed_state_home() / PINNED_CERT_FILE_NAME)` when run, so the homes resolve at call time, never at import
  - [x] `installed_version()` returns the first line of `amoeba --version`
  - [x] Mechanical: every `Steps(...)` built in the tests (13 today: `FakeSteps.steps()` and 12 direct ones) passes a fake `hub_version`
  - [x] Extract `_status_and_tool_failures(steps, joined_as)` (status check and tool list) from `_read_back`, which calls it; behavior unchanged

- [x] **6.3 The joined update**
  - [x] `JOINED_PREVIOUS_VERSION: Final = "joined-previous-version"`. Small functions beside `update` and `restore`, not branches inside them (D8 file-size note)
  - [x] `update_joined(version, previous, steps)`: makes `backups_root()` when missing; writes `previous` to `joined-previous-version`, and to `installed-version` when no record exists; installs `install_spec(version)`; reads back with `steps.migrate` then `_status_and_tool_failures(steps, joined_as)`. No local store opened, no `config.yaml` read, no backup set read, written or deleted
  - [x] A failed install or read-back: install `restore_spec(previous)`, `record_installed(previous)`, then `steps.hub_version()`; raise `UpdateError` saying what failed, and when the outcome is refused with `RefusalCode.DOOR_VERSION`, that the hub must be updated first, with the three hub commands
  - [x] Success: `record_installed(version)` last; returns the hub outcome for `main`

- [x] **6.4 The joined restore and `main`**
  - [x] `restore_joined(steps)`: reads `joined-previous-version`; none is `UpdateError` saying there is no update to undo, nothing installed; else installs `restore_spec` of it and records it. Nothing else
  - [x] `main`: `joined_machine()` decides. Joined `update`: previous from the same chain (`--previous`, `recorded_version()`, `installed_version()`), `update_joined`, then print the client's version and `hub_version_line`; when the hub's version differs or is unknown, add the three hub commands. Then `install_hooks()` as today. Joined `restore`: `restore_joined`. Not joined: both commands as today
  - [x] Update the module docstring for the joined path
  - [x] Success: `tests/scripts/test_update_live.py` passes, its one joined `update()` test aside (6.5)
  - Note: code review changed this: a hub version that could not be had prints its error line and no commands (D5).

- [x] **6.5 Tests: `tests/scripts/test_update_live_joined.py`**
  - [x] Rewrite `test_a_joined_machines_closed_local_store_is_not_read_back` for `update_joined` and move it here; note it under this task
  - [x] D5 live update, joined test cases: no store and no config (neither opened or made); `main(["update"])` with `install_hooks` running `amoeba.cli.main.main(["init"])` in-process and no `config.yaml` made; a config lacking a key unchanged; no backups directory (made); `joined-previous-version` written and no backup set, a pre-join set untouched; two updates in a row; an update killed after its install (the fake `migrate` raises `KeyboardInterrupt`) and run again, both with and without an `installed-version` record before the first run; a failed read-back (previous reinstalled, exit 1); a failed read-back with a `door_version` refusal (hub first, three commands); success with the hub on another version, the same version, and no `hub_version`; `restore` (reinstalled, store, config and set untouched); `restore` with no file (exit 1, nothing installed); not joined with a leftover `joined-previous-version` (today's behavior); `installed_version()` on two lines of output (patched `subprocess.run`)
  - [x] Success: checks pass
  - Note: `test_a_joined_machines_closed_local_store_is_not_read_back` rewritten for `update_joined` and moved to `test_update_live_joined.py`.

**Commit**: `feat: update a joined machine without its local store or config`

## 7. The run against Docker (D8; effort 3)

- [x] **7.1 The Verification Walkthrough's run, on the laptop, while `scripts/hub_setup.py` exists**
  - [x] Run the design's block under Verification Walkthrough in one shell, from the checkout, with `LAN` set from `ipconfig getifaddr en0` and `RELEASED` from PyPI's JSON. Print `$RUN_HOME` and `$CLIENT` when they are made, so a cut-off run can be cleaned up. Begin each of steps 1 to 5 with `[ "$HOME" = "$RUN_HOME" ] || { echo 'HOME is not the run home'; exit 1; }`, so a step run in another shell stops before it writes `~/amoeba-hub` in the real home
  - [x] The pre-checks print nothing (no `amoeba-hub-1`; no schema change since `v$RELEASED`)
  - [x] Step 1: the script prints the serving line, a join command and a code
  - [x] Step 2: the client joins; `--version`'s second line names the checkout's version; `standing --text "try"` succeeds
  - [x] Step 3: `hub init` reports `invite_minutes` added, `config.yaml` kept and the backups directory read from `compose.yaml`; after `up -d`, `list standing` shows `try` with no new code; `--version`'s second line is `version unknown`
  - [x] Step 3b (begins with the same `$HOME` check): after `down --rmi all`, `rm compose.yaml` and the script run again, the serving line prints, `--version`'s second line names the checkout's version and `list standing` shows `try`; after the second take-over `list standing` still shows `try`
  - [x] Step 4: both configs kept; after `restart`, `list standing` still works
  - [x] Step 5: the serving line, `0.0.0.0:18443`, and an invite whose join command names `<LAN>:18443`
  - [x] Step 6: `docker ps -a --filter name=amoeba-hub-1` prints nothing; `$RUN_HOME` and `$CLIENT` are gone; `docker images amoeba-hub` lists none
  - [x] Success: each step passed; note the outputs that prove each step under this task
  - When a step fails, diagnose and fix the code in the module the owning task built, as its own `fix:` commit on the slice branch, still run the steps that do not depend on it, and always run step 6. With the shell gone: if the printed `$RUN_HOME/amoeba-hub` still holds a `compose.yaml`, run `docker compose down --rmi all` there; then `docker rm -f amoeba-hub-1` and `docker rmi amoeba-hub` (each may report nothing to remove), and remove the two printed directories.
  - Note: run 20261210, LAN 192.168.1.101, RELEASED 0.3.4. Step 1: `serving on 0.0.0.0:8443`, join command and code. Step 2: joined; `hub ...: 0.3.4`; standing #1 given. Step 3: `hub.yaml: added invite_minutes`, `config.yaml: kept`, backups `(read from compose.yaml)`; `try` listed; `version unknown (older than 0.3.4)`. Step 3b: script served again, `0.3.4`, `try` listed before and after the second take-over. Step 4: both configs kept, `try` after restart. Step 5: serving line, `0.0.0.0:18443`, `amoeba join 192.168.1.101:18443` and a code. Step 6: no container, both directories gone, no `amoeba-hub` image.
  - Note: an unused `amoeba-hub` image from 20261123 was on the laptop before the run; it was tagged aside and tagged back afterwards, unchanged.

No commit here: 7.1's notes go in the next commit.

## 8. The page, the README and the contracts (D6; effort 3)

- [x] **8.1 `docs/hub-setup.md`**
  - [x] Rewrite around `hub init` with D6's sections in order, each carrying what D6 says it must get right (whether you need one, start, join, adopt, see, update with the hub first and the config-key note and image pruning, go back a version with both endings from D2, stating that `<old>` must be this release or later, since an older release has no `hub init`, backups and restore, move or change the address, take over a hub the old set-up script made with its four commands, the warning that a hand-edited `compose.yaml` is replaced, keeping the checkout until the new hub serves, and D3's way back to the script's hub (`docker compose down --rmi all`, delete `compose.yaml`, run the set-up script from the checkout again, with the `chown` back to uid 1000 when the take-over changed the owner; the script is described, not named), undo, when the hub does not start with a taken port, and, for a hub whose log says it cannot use a file (for the store, `cannot use store at <path>: ...`), the owner commands `hub init` prints: `docker compose down`, `sudo chown -R <uid>:<gid> <dirs>`, `amoeba hub init`)
  - [x] The tool upgrade is `UPGRADE_COMMAND` everywhere. The page names neither `hub_setup` nor `compose.example`. Update the frontmatter `description`
  - Note: the page's restore steps (and the generated `compose.yaml` comment) also move the store out of `state/` first, which a restore requires.
- [x] **8.2 `README.md`**: "Hosting the hub" gives the three commands (`uv tool install amoeba-ai`, `amoeba hub init --address <host:port> --backup-dir <dir>`, `docker compose up -d --build` in `~/amoeba-hub`) and links to the page
- [x] **8.3 `docs/cli-contract.md` and `docs/config-contract.md`**
  - [x] cli-contract: `amoeba hub init` with its flags and exit codes (0, 1 and its rejections, 3), `--version`'s second line and its three forms, `hello`'s `hub_version`, and what `amoeba init` does on a joined machine
  - [x] config-contract: a hub's two config files are in the hub directory's `config/`, `hub init` writes them and adds the keys a release adds
- [x] **8.4 Tests** (in `tests/test_contract_docs.py`)
  - [x] `docs/hub-setup.md` names `amoeba hub <action>` for each of `INIT`, `SERVE`, `INVITE`, `MACHINES`, `RM_MACHINE`, `BACKUP` and `EMPTY`, `amoeba adopt`, `amoeba join`, `amoeba leave`, and `UPGRADE_COMMAND`
  - [x] cli-contract names `amoeba hub init` and `hub_version`
  - [x] Success: checks pass

**Commit**: `docs: rewrite the hub set-up page around amoeba hub init`

## 9. Delete the old set-up (D2, D6; effort 2)

- [x] **9.1 Compose assertions moved**: confirm every compose assertion of `tests/test_container_files.py` (one service `hub`, the three mounts, both restore commands in the comment, no `--from-backup`) has its counterpart against the generated `compose.yaml` in 3.3 or 4.5; add any that is missing to `tests/hub/test_hub_init.py`. Its Dockerfile assertions: the exec-form entry point and the writable mount points have counterparts in 3.3; the `AMOEBA_HOME` check has its counterpart in 3.3; `USER amoeba`, the `VOLUME` list, the `COPY` to `/usr/share/amoeba`, the build-stage copies, `uv sync --locked` and the compose example's `"build" not in hub` pin what D2 reverses (the user and the mounts come from `compose.yaml`, which builds the image) and are not moved (note them under this task). Run it before 9.2
  - Note: all counterparts are there (`tests/hub/test_init_files.py`), none added. Not moved, as D2 reverses them: `USER amoeba`, the `VOLUME` list, the `COPY` to `/usr/share/amoeba`, the build-stage copies, `uv sync --locked`, the example's `"build" not in hub`.
- [x] **9.2 Delete**: `scripts/hub_setup.py`, `tests/scripts/test_hub_setup.py`, `docker/compose.example.yaml`, `docker/Dockerfile` (the `docker/` directory goes with them), the repository's `.dockerignore`, `tests/test_container_files.py`
- [x] **9.3 `tests/test_old_hub_setup_gone.py`**: searches `src`, `tests`, `scripts`, `docker` (when present), `README.md` and `docs` for `hub_setup` and `compose.example`, skipping its own file, `__pycache__` directories and files that are not UTF-8 text; both deleted paths do not exist
- [x] Success: checks pass; `git grep -n "hub_setup\|compose.example" -- src tests scripts docs README.md` prints only the 9.3 test
  - Note: a comment in `tests/hub/test_init_files.py` named the deleted example and was reworded.

**Commit**: `chore: remove the hub set-up script and the checkout image`

## 10. The hub's missing-file message, and final validation (D7; effort 2)

- [x] **10.1 The message**
  - [x] `config/user_config.py::_missing_file` for a hub's file: `no <kind> at <path>; run \`amoeba hub init\` on the hub machine to write it`. Delete `IMAGE_CONTRACT_DOC` and its comment
  - [x] Delete the clause `or /usr/share/amoeba/config-contract.md in the hub image` from `hub/hub.yaml.example`'s header, keeping its `docs/config-contract.md` pointer, and the container-image clause from `docs/config-contract.md` ("and in the container image at ...")
  - [x] `tests/hub/test_admin.py` and `tests/hub/test_hub_config.py`: drop the import; the two assertions check for `amoeba hub init` (D7 reverses what they pinned; note both under this task)
  - Note: `CONTRACT_DOC` had no other user once the message changed and went with `IMAGE_CONTRACT_DOC`. D7 reverses what the two assertions in `tests/hub/test_admin.py` and `tests/hub/test_hub_config.py` pinned; both now check for `amoeba hub init`.
- [x] **10.2 Tests**: a missing `hub.yaml` and a missing hub `config.yaml` each name the path and `amoeba hub init`; the user config's message still says `amoeba init`; `git grep -n "usr/share/amoeba" -- src tests docs ':!tests/hub/fixtures'` prints nothing (the 3.3 fixture is the old file's text)
- [x] **10.3 Final validation**
  - [x] The design's two test commands pass (`uv run pytest tests/hub/test_hub_init.py tests/cli/test_version_cli.py tests/cli/test_init_command.py tests/scripts tests/test_contract_docs.py`, then `uv run pytest`)
  - [x] Checks pass; `tests/test_wheel_contents.py` passes (both templates in the wheel)
  - [x] Confirm the checks that 1.5, 4.4 to 4.6, 5.2, 6.5, 7.1, 8.4 and 9.3 record all passed; no `~/amoeba-hub` in the real home and no `amoeba-hub` image or container was left by this slice
- [x] Success: checks pass; `git status` is clean after the commit below
  - Note: full suite 6535 passed; no `~/amoeba-hub`, no container; the one `amoeba-hub` image on the laptop is the 20261123 one that was there before.

**Commit**: `fix: point a hub's missing config at amoeba hub init`
