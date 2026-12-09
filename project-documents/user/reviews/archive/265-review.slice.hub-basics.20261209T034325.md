---
docType: review
layer: project
reviewType: slice
slice: hub-basics
targetKind: slice
rulesSource: project
conventionsSource: AGENTS.md
projectRules: []
project: amoeba
verdict: CONCERNS  # both fails and all concerns checked 20261129, see Resolution
verdictSource: stated
sourceDocument: project-documents/user/slices/265-slice.hub-basics.md
aiModel: minimax/minimax-m3.1-flash
aiProfile: openrouter
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 4e26ea77afd3584a93930c8d7f1ae0b68fd3a1e4
reviewedBlob: 1f3f622b6a4c36b25b89119a11cd07ec8342186e
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 40
injected:
  - key: input
    path: "project-documents/user/slices/265-slice.hub-basics.md"
    chars: 22658
    sha256: 86f3b7f97e7cce1b23bd69c04a31585eca40b7c39ddedfce556b47b132c43cc8
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 47790
    sha256: 1777c07e62911dba4b2f5cd6cbf2f4193ef0196621e22c8240d265872e7d478b
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/config/starter.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/hub/hub_config.py"
  - "scripts/update_live.py"
  - "docker/Dockerfile"
  - "docker/compose.example.yaml"
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "src/amoeba/client/call.py"
  - "src/amoeba/client/client_file.py"
  - "src/amoeba/client/errors.py"
  - "src/amoeba/wire/address.py"
  - "tests/cli/test_version_cli.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/hub/start.py"
  - "src/amoeba/hub/restore.py"
  - "src/amoeba/program_version.py"
  - "src/amoeba/hub/admin.py"
  - "pyproject.toml"
  - "tests/test_wheel_contents.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/cli/join_command.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/config/user_config.py"
  - "docs/cli-contract.md"
  - "tests/scripts/test_update_live.py"
  - "tests/test_container_files.py"
  - "tests/test_import_boundaries.py"
  - "tests/test_home_access.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/operations/state_move.py"
  - "src/amoeba/hub/backups.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/cli/exit_codes.py"
  - "src/amoeba/cli/registration_arguments.py"
  - ".dockerignore"
  - "src/amoeba/wiring_door.py"
  - "tests/hub/test_handle_call.py"
  - ".gitignore"
  - "src/amoeba/wiring.py"
  - "tests/conftest.py"
  - "project-documents/user/slices/260-slice.hub-and-door.md"
  - "CHANGELOG.md"
searches:
  - "list_files * in ."
  - "list_files *.md in project-documents/user"
  - "list_files * in src"
  - "list_files * in docker"
  - "list_files * in docs"
  - "list_files * in scripts"
  - "list_files * in tests"
  - "grep refuse_local_store_if_joined|def refuse_unless_a_ready_hub in src"
  - "grep def installed_version|def _amoeba_list|def _amoeba_status|def record_installed|def recorded_version|def take_backup|def add_missing_keys|def update\\(|def restore\\(|def main\\(|def check_checkout|def newest_backup in scripts/update_live.py"
  - "grep ^### D\\d+|^## |Status: decided in project-documents/user/slices/260-slice.hub-and-door.md"
  - "grep hello|HELLO in tests"
  - "grep hub-update|hub-restore|hello|hub\\.yaml|Dockerfile in project-documents/user/slices/260-slice.hub-and-door.md"
  - "grep compose\\.example|hub-update|hub-restore in ."
  - "grep ^interfaces:|^dependencies:|^parent: in project-documents/user/slices"
  - "grep --version|installed_version|\\\"-v\\\" in ."
  - "grep hub_version|hub empty|hello|D10|compose|version in project-documents/user/slices/264-slice.adoption.md"
  - "grep hub.yaml|backup_dir|Example|##  in docs/config-contract.md"
sectionsInDocument: 37
sectionsCovered: 33
sectionsNotCovered:
  - "Provides to Other Slices"
  - "Consumes from Other Slices"
  - "Functional Requirements"
  - "Technical Requirements"
turns: 20
promptTokens: 2255424
cachedTokens: 1835155
completionTokens: 174401
reasoningTokens: 163110
durationSeconds: 656.7
costUsd: 0.195208
costBasis: alias_pricing
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: error-handling
    summary: "The design's `hub init` writes a `hub.yaml` the hub cannot load, so the first-run success criterion cannot pass"
    location: "project-documents/user/slices/265-slice.hub-basics.md:128"
  - id: F002
    severity: fail
    category: error-handling
    summary: "`hub init` is specified to write `compose.yaml` and `Dockerfile` into the hub directory, but the design never states how `docker compose` finds them, and the walkthrough cannot run as written"
    location: "project-documents/user/slices/265-slice.hub-basics.md:304"
  - id: F003
    severity: concern
    category: integration
    summary: "The design says `hub init` \"opens no store, reads neither of the machine's own Amoeba homes\", but the mechanism it names writes into the config home by path"
    location: "project-documents/user/slices/265-slice.hub-basics.md:122"
  - id: F004
    severity: concern
    category: integration
    summary: "The claim that `amoeba --version` \"prints the installed version on its first line, exactly as today\" is true, but the design's change to `cli/main.py` breaks an existing test it does not mention"
    location: "project-documents/user/slices/265-slice.hub-basics.md:177"
  - id: F005
    severity: concern
    category: integration
    summary: "The design's `hub_version` addition to `hello` breaks the exact-result assertion in two existing hub tests, and the design does not mention them"
    location: "project-documents/user/slices/265-slice.hub-basics.md:162"
  - id: F006
    severity: concern
    category: integration
    summary: "The design claims `hub init` \"writes the version of the `amoeba` that ran it into `compose.yaml`\", but never says where that version comes from, and the two candidate sources disagree"
    location: "project-documents/user/slices/265-slice.hub-basics.md:102"
  - id: F007
    severity: concern
    category: error-handling
    summary: "D3's `--version` second line reads \"the hub's version\" from a `hello` call, but the design's own refusal rows require distinguishing refusals the client's `call()` raises as exceptions — and one row's exit-code claim contradicts `cli/main.py`"
    location: "project-documents/user/slices/265-slice.hub-basics.md:170"
  - id: F008
    severity: concern
    category: performance
    summary: "D3's timing claim (\"at most 13 seconds\") is derived from constants the design never names, and one of the four rows is unreachable in the time budget"
    location: "project-documents/user/slices/265-slice.hub-basics.md:175"
  - id: F009
    severity: concern
    category: performance
    summary: "The parent's NFR about the client→hub latency is not restated with a target, even though this slice adds a client-side network call to `--version`"
    location: "project-documents/user/slices/265-slice.hub-basics.md:175"
  - id: F010
    severity: concern
    category: error-handling
    summary: "D4's joined-machine update drops the store backup but keeps the *config* backup logic it does not describe, and its \"restore on a joined machine\" contradicts the script's own `restore` implementation"
    location: "project-documents/user/slices/265-slice.hub-basics.md:191"
  - id: F011
    severity: concern
    category: error-handling
    summary: "D4's failure handling for a door-version refusal is stated but the mechanism is not: the script's failure path reinstalls the previous version, which is exactly the \"puts the old client back\" the design wants, but it does not detect a door refusal separately"
    location: "project-documents/user/slices/265-slice.hub-basics.md:191"
  - id: F012
    severity: concern
    category: integration
    summary: "The design's \"one run against Docker\" task cannot run as written: the walkthrough joins a client to a hub whose `hub.yaml` has no `hub_version`, but the run is required to prove the *version* row"
    location: "project-documents/user/slices/265-slice.hub-basics.md:225"
  - id: F013
    severity: concern
    category: integration
    summary: "D5's page test requirement is under-specified against the existing contract-doc test harness"
    location: "project-documents/user/slices/265-slice.hub-basics.md:214"
  - id: F014
    severity: concern
    category: integration
    summary: "The design deletes `docker/compose.example.yaml` but leaves `tests/test_container_files.py` reading it, and names no test change"
    location: "project-documents/user/slices/265-slice.hub-basics.md:242"
  - id: F015
    severity: concern
    category: integration
    summary: "The `docker/Dockerfile` is kept \"for building a hub from a checkout\", but it is not the image the generated `Dockerfile` builds, and the design never says how the two relate"
    location: "project-documents/user/slices/265-slice.hub-basics.md:81"
  - id: F016
    severity: note
    category: integration
    summary: "The design's \"13 seconds\" and \"no retry\" for `amoeba --version` do not match the shape of `client.call`, but the pieces for it all exist"
    location: "project-documents/user/slices/265-slice.hub-basics.md:175"
  - id: F017
    severity: note
    category: scope
    summary: "The design's D1 rejection of `amoeba hub add-config-keys` is sound, and its rejection of shell scripts is sound"
    location: "project-documents/user/slices/265-slice.hub-basics.md:143"
  - id: F018
    severity: note
    category: scope
    summary: "The design correctly keeps the slice inside the plan's scope and does not re-add the release-through-the-hub machinery"
    location: "project-documents/user/slices/265-slice.hub-basics.md:231"
  - id: F019
    severity: note
    category: integration
    summary: "The design's `hub init` output contract names a result shape but not the `-j` flag handling"
    location: "project-documents/user/slices/265-slice.hub-basics.md:251"
  - id: F020
    severity: note
    category: integration
    summary: "The design's claim that a second `hub init` \"keeps both config files byte for byte\" is untestable as stated for `config.yaml`"
    location: "project-documents/user/slices/265-slice.hub-basics.md:219"
---

# Review: slice — slice 265

**Verdict:** CONCERNS
**Model:** minimax/minimax-m3.1-flash

## Findings

### [FAIL] The design's `hub init` writes a `hub.yaml` the hub cannot load, so the first-run success criterion cannot pass

D1's file table says the first run writes `config/hub.yaml` with "`address` from `--address`; `bind`, `port`, `backup_dir` and the limits from the shipped example". The shipped example is `src/amoeba/hub/hub.yaml.example`, whose `address` is the literal placeholder `replace-with-the-hub-host.example:8443` (hub.yaml.example:7). Replacing it with the `--address` value is correct for `address`, but the example's `address` is *also* the only place the host appears — and `hub.yaml`'s `port` is fixed at `8443` by the example, which the design says is right ("Inside the container the hub always listens on 8443").

The real problem is the mismatch between the hub directory layout the design invents and the code that reads the hub's config. `hub_config.load_hub_config(path)` is called by `hub/start.py` as `load_hub_config(layout.hub_file)`, where `layout.hub_file` is `config_home() / "hub.yaml"` — i.e. the hub's *config home* inside the container, which the compose file mounts at `/home/amoeba/.config/amoeba`. The design's hub directory puts `hub.yaml` at `<hub dir>/config/hub.yaml` (line 128), which is consistent with that mount. But `hub_config.py`'s `HubConfig` has `extra="forbid"` and requires exactly eight keys (`bind`, `port`, `address`, `backup_dir`, `backup_hours`, `backups_kept`, `hub_log_max_bytes`, `hub_logs_kept`). The design says the limits come "from the shipped example", which is fine, but it never states which keys it writes or that the written file must satisfy `HubConfig` exactly. D6's test says "`hub.yaml` with the hub's own loader" — good — but the design never says the file must carry exactly those eight keys and no others, nor how a `--address` whose port differs from 8443 is reconciled with `hub.yaml`'s `port: 8443` while `compose.yaml` publishes "the address's port" to 8443. As written, the address's port and `hub.yaml`'s `port` are two different ports with no stated relationship beyond "the address's port is free to be anything"; the join line printed by `amoeba hub invite` carries `config.address` (`hub/admin.py:80`, `format_join_line(config.address, ...)`), so a client that dials the address's port reaches a container publishing that port to 8443 — correct — but only if the published-port mapping is written to `compose.yaml` exactly as `--address` says, which the design never pins.

### [FAIL] `hub init` is specified to write `compose.yaml` and `Dockerfile` into the hub directory, but the design never states how `docker compose` finds them, and the walkthrough cannot run as written

The Verification Walkthrough runs:

```
amoeba hub init --dir /tmp/hub-try --address <lan>:18443
cd /tmp/hub-try && docker compose up -d --build
```

`docker compose` reads `compose.yaml` from the current directory by default, so this works only if `compose.yaml` sits at the *top* of the hub directory. But D1's file table (line 126-132) puts `compose.yaml` and `Dockerfile` at the top of the hub directory (no `config/` prefix) while `config/hub.yaml` and `config/config.yaml` sit under `config/`. The design never states the directory layout explicitly, and the mounts it describes ("the three mounted directories") are not given host paths. `docker/compose.example.yaml` (the file being deleted) mounts `~/amoeba-hub/config`, `~/amoeba-hub/state` and `~/amoeba-hub/backups` — three *separate* directories, not a `config/` subdirectory inside one hub directory. The design's State Management table (line 106-111) instead lists "`config/hub.yaml`, `config/config.yaml` | The hub directory" and "`state/`, `backups/` | Made, mode 0700" — i.e. one hub directory with three subdirectories. The generated `compose.yaml` must therefore mount `<hub dir>/config`, `<hub dir>/state` and `<hub dir>/backups` into the three container paths `/home/amoeba/.config/amoeba`, `/home/amoeba/.local/state/amoeba` and `/backups` — but the design's D1 table never mentions the `state/` directory being the container's state mount, and the "three mounted directories" of D2 are never enumerated. A reader cannot write the template from this design.

### [CONCERN] The design says `hub init` "opens no store, reads neither of the machine's own Amoeba homes", but the mechanism it names writes into the config home by path

D1 states the command "writes files in the hub directory and nothing else. It opens no store, reads neither of the machine's own Amoeba homes". But `config/starter.py`'s `write_starter(path)` and `fill_missing_keys(path, values)` — the two functions the design names in "Interfaces Required" (line 64) — are written against a *config* path and their docstring in `starter.py` says "``amoeba init`` writes it on a new machine and fills an older config's missing keys from it"; `fill_missing_keys` calls `read_config_text(path)`, which raises `ConfigError` when the file is missing. The design's D1 table says `config/config.yaml` gets "The starter config" on the first run and "Keys the starter has and the file lacks are added, as `amoeba init` does" on later runs — i.e. `write_starter` then `fill_missing_keys`. That is consistent, but the design never says the *hub's* `config.yaml` is a `UserConfig` file validated by `load_user_config`, and the hub's own loader path (`hub_config_loader` in `cli/hub_commands.py:90`) uses `kind=HUB_USER_CONFIG_KIND` precisely so a missing file does not tell the reader to run `amoeba init`. D6's test only says "`config.yaml` with the config loader", which will pass either way. The gap is that "as `amoeba init` does" is used to cover two different files with two different meanings: the *starter* file (comments and all) versus a config whose missing keys are filled. The hub's `config.yaml` will be the starter file, whose `answer_model`/`check_model` are placeholders — which D1 does say.

### [CONCERN] The claim that `amoeba --version` "prints the installed version on its first line, exactly as today" is true, but the design's change to `cli/main.py` breaks an existing test it does not mention

D3 says "`--version` stops being `argparse`'s version action and becomes a flag `cli/main.py` handles before any command, since it now reads the client file." The existing test `tests/cli/test_version_cli.py:14` asserts that `main(["--version"])` raises `SystemExit` with code 0 and prints exactly `f"{version(PACKAGE_NAME)}\n"`. A hand-rolled flag handled in `main` will not raise `SystemExit`; it will return an exit code. The design's D6 test list mentions `tests/cli/test_version.py` (a new file) but never mentions that `tests/cli/test_version_cli.py` exists and asserts `SystemExit`. The design's Technical Requirements say "the full `pytest` run pass", so this existing test will fail unless the design says the flag still exits through `SystemExit` or that the old test is updated. The design names no file to change in `tests/cli/`. This is a concrete "existing test a changed signature/behavior fails" gap.

### [CONCERN] The design's `hub_version` addition to `hello` breaks the exact-result assertion in two existing hub tests, and the design does not mention them

D3 says "`hello`'s reply gains `hub_version`, the hub's package version." But `tests/hub/test_handle_call.py:71` and `:371` assert equality against the whole result document:

```python
assert _done(result_of(reply)).result == {"machine": "alpha", "work": False}
```

Adding `hub_version` makes that dict have a third key and both assertions fail. The design's D6 test plan (`tests/cli/test_version.py`: "the four rows of D3 against the in-process hub") does not mention updating `tests/hub/test_handle_call.py`, and the Component Structure table lists `amoeba.hub | calls | hello returns hub_version (D3)` but no test file. Since the design claims "the full `pytest` run pass", the two existing assertions must be updated and the design should say so.

### [CONCERN] The design claims `hub init` "writes the version of the `amoeba` that ran it into `compose.yaml`", but never says where that version comes from, and the two candidate sources disagree

"The hub's image installs `amoeba-ai` from PyPI" and "`hub init` writes the version of the `amoeba` that ran it into `compose.yaml`. The build installs exactly that version from PyPI." There are two version sources in the codebase and they are not the same object: `cli/parser.py` uses `importlib.metadata.version(PACKAGE_NAME)` (the *installed distribution's* version), while `amoeba/program_version.py`'s `program_version()` does the same via `metadata.version("amoeba-ai")`. Both read the installed metadata, so the design's "the version of the `amoeba` that ran it" is the installed metadata version. That is consistent — but the design does not say so, and it matters for D2's own caveat: "**A version PyPI does not have** (a development build that ran `hub init`)". A development build is an *editable* install (`config/home.py`'s `is_dev_build()` reads `direct_url.json`), whose installed metadata version is the checkout's `pyproject.toml` version, not necessarily published. D6 says "Between releases the checkout's version is the one on PyPI (0.2.11 on 20261129)". The `pyproject.toml` currently reads `version = "0.2.11"` and the CHANGELOG shows 0.2.11 released 2026-11-29 — so the claim holds *today* — but the design states it as a standing fact ("the version is bumped as a release's first step"), which is a rule about the release process, not something this slice can rely on. A design that must be implementable cannot assert "the checkout's version is on PyPI" without a check; the build failing with "version not found" (which D2 does describe) is the actual behavior.

### [CONCERN] D3's `--version` second line reads "the hub's version" from a `hello` call, but the design's own refusal rows require distinguishing refusals the client's `call()` raises as exceptions — and one row's exit-code claim contradicts `cli/main.py`

D3's table has a row "Refuses (a removed machine's token, another door version) | `hub <address>: refused (<code>)`, and for `door_version` the upgrade command the refusal carries". `client/call.py`'s `_refusal()` raises `HubRefusedError` with the code and (for `door_version`) appends `Upgrade this client: \`uv tool install --force amoeba-ai\``, and for `bad_token` appends the invite/join advice. So the client already carries the code and the upgrade command in the exception's text; the new `amoeba.client.hub_version` module (Component Structure, line 77) would have to parse them back out of the message, or the design must say the client module catches `HubRefusedError` and reads `.code` (it does — `HubRefusedError` has a `code` attribute, `client/errors.py:22`) but then the *upgrade command* is only in the message text, not a structured field. The design does not say which. This is under-specification on the exact text a user sees, and the design's own success criterion requires "`refused`" to appear on the second line.

Separately: D3 says "The exit code is 0 in every case". `cli/main.py` currently catches `OPERATIONAL_ERRORS` (which includes `HubRefusedError`, `HubUnreachableError`, `HubCertificateError`) and returns `EXIT_ERROR` (3). If `amoeba --version` is handled "before any command" in `cli/main.py` as D3 says, it must catch these errors itself and return 0 — the design never says that, and the "not reachable" row in particular requires catching `HubUnreachableError` (and `HubCertificateError`, which is *not* in D3's table at all: a hub that presents the wrong certificate is neither "refused" nor "not reachable" nor "no hub_version").

### [CONCERN] D3's timing claim ("at most 13 seconds") is derived from constants the design never names, and one of the four rows is unreachable in the time budget

"It makes one `hello` with the connect and read times and no retry, so a hub that is down costs at most 13 seconds and not 260's retry time of 30." The 13 is `CONNECT_SECONDS` (3.0) + `READ_SECONDS` (10.0) from `wire/times.py` — correct arithmetic. But `client/call.py`'s `call()` loop uses `times.retry_seconds` and `times.retry_pause_seconds` to decide whether to retry; there is no "no retry" mode. The design therefore requires a new `DoorTimes` variant (e.g. `retry_seconds=0.0`) or a new call path, and does not say which, nor whether `TICK_TIMES` (which already has `retry_seconds=0.0`) is reused. With `retry_seconds=0.0`, the existing loop's condition `elapsed + retry_pause_seconds >= retry_seconds` is `0.0 + 0.5 >= 0.0` → true, so it raises after the first attempt — so `TICK_TIMES` is a viable reuse, but the design does not say so. The design also does not restate the *parent's* NFR here: `wire/times.py`'s own docstring says "A change to one of these constants changes the door version", and 260 D7's pinned tuple ties `DOOR_VERSION` to the times. The design adds a client call shape with a different retry policy and does not say whether that changes the door version. The architecture (line 123) says "an added call or field does not change it", and the design's `hub_version` field is genuinely an added field — but a *client-side* change to how long it waits is not covered by that sentence.

### [CONCERN] The parent's NFR about the client→hub latency is not restated with a target, even though this slice adds a client-side network call to `--version`

The architecture's "Technical Considerations" (line 290) states the latency requirement: "**Latency.** A whole-on-hub CLI call is a `cf` call plus one round trip". This slice adds a command (`amoeba --version`) that makes a network round trip on a joined machine. The design does state a concrete bound ("inside 13 seconds", line 277), which satisfies the "restated with the specific target" rule for this path — so this is a borderline NOTE rather than a gap. But the design does not restate the parent's other NFR that bears on what it builds: the architecture's line 128 requires the network times to be "defined once in code that the client and the hub share" and that "a change to one of these constants changes the door version". A design that adds a client call with a bespoke retry policy sits against that rule without acknowledging it.

### [CONCERN] D4's joined-machine update drops the store backup but keeps the *config* backup logic it does not describe, and its "restore on a joined machine" contradicts the script's own `restore` implementation

D4 says "On a machine with a client file, `update`: 1. Records the installed version as the previous one, as today. 2. Installs the new version from PyPI. 3. Runs `amoeba --version` and `amoeba list`. 4. Reads the MCP tool list, as today. It takes no store or config backup and reads back no store". Then: "If step 3 or 4 fails it reinstalls the previous version and exits 1 saying what failed."

The existing script's `update()` (scripts/update_live.py:424) does not merely "reinstall the previous version" on failure — it calls `restore(backup, steps)`, which copies the backup's *store* and *config* back over the live ones and *then* reinstalls. On a joined machine there is no store backup, so `restore()` cannot be reused as-is: `check_backup(backup)` requires `STORE_BACKUP`, `CONFIG_BACKUP` and `PREVIOUS_VERSION` to all be present in the backup directory, and raises `UpdateError("backup ... has no ...")` otherwise. The design says "It takes no store or config backup", so `newest_backup()` / `restore()` / `check_backup()` all have nothing to work with, and `main()`'s `restore` subcommand calls `newest_backup()` unconditionally — which raises "no backup in ..." on a joined machine that never took one. The design says "`restore` on a joined machine reinstalls the previous version and touches nothing else", which requires the *previous version* to be recorded somewhere that survives — but the script records it in `<state home>/backups/previous-version`, i.e. inside the backup directory that the joined path does not create. The design does not say where the previous version is recorded on a joined machine. This is a concrete under-specified state: "the installed version as the previous one, as today" is recorded in the backup that the joined path does not take.

Also: D4 says the joined path "Runs `amoeba --version` and `amoeba list`" — but `amoeba list` on a joined machine goes to the hub, and the hub's `list` requires the client's `here`/`runs` body keys; `wiring_door.route` handles that. However `scripts/update_live.py`'s `_amoeba_list()` runs the *installed* `amoeba list` binary with the inherited environment, and the script sets `installed_config_home()`/`installed_state_home()` — it does not set `AMOEBA_HOME`, so the joined machine's `client.yaml` is found under the installed config home. That part works. But the script also runs `amoeba status -j` today (`_amoeba_status`), and D4's list of steps drops `status` without saying so. `check_status` asserts the store holds a `local` machine — on a joined machine there is no local store at all, so the joined path must not call it, and D4 does not mention it. The design's step list is therefore incomplete relative to the script it modifies.

### [CONCERN] D4's failure handling for a door-version refusal is stated but the mechanism is not: the script's failure path reinstalls the previous version, which is exactly the "puts the old client back" the design wants, but it does not detect a door refusal separately

"When the failure is the hub refusing the new client's door version, it says to update the hub first and gives the three commands." To detect that, the script must read the exit code and stderr of `amoeba --version` / `amoeba list` and recognise a `door_version` refusal. `amoeba --version` per D3 *exits 0* and puts `refused (door_version)` on a second line — so the script must parse that line, not the exit code. `amoeba list` on a door mismatch exits 3 with `error: HubRefusedError: ...`. The design does not say how the script distinguishes a door refusal from any other failure, nor which of the two commands it inspects. Two different detection mechanisms are needed and neither is specified.

### [CONCERN] The design's "one run against Docker" task cannot run as written: the walkthrough joins a client to a hub whose `hub.yaml` has no `hub_version`, but the run is required to prove the *version* row

D6 says "That hub has no `hub_version` yet, so the run's `amoeba --version` shows the `version unknown` row; the row with a version is covered by the in-process hub in `tests/cli/test_version.py`." This is a reasonable scoping of the manual run, but it has a consequence the design does not follow through on: the run in D6 uses `hub init` from the *checkout* (a development build) and the image installs `amoeba-ai` from PyPI at the checkout's version (0.2.11), which does not contain this slice's `hub_version` field. So the manual run cannot exercise the slice's own new field at all, and the walkthrough comment at line 309 ("the hub's is \"version unknown\" until a release carries this slice") confirms it. The design's success criterion at line 279 — "The run against Docker in D6 passes each step, with the client joined through the LAN address and still joined after the hub was rebuilt and restarted" — is satisfiable, but the criterion at line 277 ("`amoeba --version` prints … the hub's version …") is satisfied only by the unit test. The design states this honestly; the issue is that the *page* it writes (D5) will document a second line the reader cannot see until a release, and the page has no statement of that. Minor, but the page is the slice's user-facing artifact.

### [CONCERN] D5's page test requirement is under-specified against the existing contract-doc test harness

"`tests/test_contract_docs.py` asserts the page names every `amoeba hub` action and `adopt`, `join` and `leave`." The existing `tests/test_contract_docs.py` pins docs against *code* (it derives command names from `OperationName`, config keys from `UserConfig`/`HubConfig`/`ClientFile` model fields, and flags from the parser). "Every `amoeba hub` action" is not derivable from any of those sources: `hub` actions are argparse subparsers of `hub_commands.register_hub` (`serve`, `invite`, `machines`, `rm-machine`, `backup`), and `hub init` and `hub empty` are being added by 265 and 264 respectively. The design does not say how the test enumerates them — by parsing the parser, by a hard-coded list, or by reading a registry. Given the project's rule against scattering comparison values, a hard-coded list in the test is the likely implementation and the design should say so, or specify the parser-derived source. The same test file also pins `docs/cli-contract.md` for every `OperationName` command and every exit code in a table; the design's Technical Requirements says `docs/cli-contract.md` gains `hub init`, `--version`'s second line and `hello`'s `hub_version`, and that `docs/config-contract.md` says where a hub's two config files are — but `test_the_config_contract_names_every_hub_and_client_key` already asserts every `HubConfig` field is named in `docs/config-contract.md`, and the design's D1 change to `hub.yaml` (address/port/backup_dir) does not add or remove any `HubConfig` key, so that existing test stays green. That part is fine.

### [CONCERN] The design deletes `docker/compose.example.yaml` but leaves `tests/test_container_files.py` reading it, and names no test change

Migration Plan: "`docker/compose.example.yaml` is deleted, and its comments' content moves to the page." `tests/test_container_files.py:16` does `COMPOSE_TEXT = (ROOT / "docker" / "compose.example.yaml").read_text(encoding="utf-8")` at *module import time*, and five tests assert on its contents (`test_the_compose_example_has_one_service_named_hub`, `test_the_three_mounts_are_under_amoeba_hub_in_the_home`, `test_the_comment_gives_both_restore_commands_and_the_flag_is_never_configured`, and the build-command assertion inside the first). Deleting the file makes the whole module raise `FileNotFoundError` at collection, failing every test in it. The design's Component Structure table (line 81) says "`docker` | `Dockerfile`, `compose.example.yaml` | The example is deleted" and its D6 test list mentions only `tests/hub/test_hub_init.py`, `tests/cli/test_version.py` and `tests/scripts/`. No test file is named for deletion or rewrite. This is a concrete "the design as written breaks an existing test" gap.

### [CONCERN] The `docker/Dockerfile` is kept "for building a hub from a checkout", but it is not the image the generated `Dockerfile` builds, and the design never says how the two relate

"The `Dockerfile` stays for building a hub from a checkout, and its header says so." But `docker/Dockerfile` builds with `uv sync --locked` from `pyproject.toml`/`uv.lock`/`src` — it installs the *checkout's* code, not `amoeba-ai` from PyPI at a version argument. The generated `Dockerfile` (D2) "installs `amoeba-ai` at the version `compose.yaml` passes as a build argument, from PyPI, into a `python:3.13-slim` image". Two different `Dockerfile`s with the same name, in different places, doing different things. The design says the generated one is a "package file" (`hub.Dockerfile`) read with `importlib.resources` — and the wheel currently ships `src/amoeba/hub/hub.yaml.example` via `pyproject.toml`'s `artifacts` list, so a new `hub.Dockerfile`/`hub.compose.yaml` would need to be added there (the design mentions only "A test builds the wheel's file list and asserts both are in it"). The two-file coexistence is under-specified: nothing says the generated one may not be confused with `docker/Dockerfile`, or that `docker/Dockerfile`'s `USER amoeba` (uid 1000) is *not* the user the generated one runs as (D1: "runs the container as the user who ran `hub init` (the numeric user and group ids)"). Those two are different users, and the design's Risk/Mitigation section ("The container runs as the invoking user, which is the usual cause removed") acknowledges the difference without reconciling the two Dockerfiles.

### [NOTE] The design's "13 seconds" and "no retry" for `amoeba --version` do not match the shape of `client.call`, but the pieces for it all exist

`wire/times.py` already defines `TICK_TIMES = DoorTimes(retry_seconds=0.0)` for exactly this "one attempt, no retry" purpose, with the comment "A retry time of 0 gives it no retry of its own". `client/call.call()` takes `times: DoorTimes = DoorTimes()`. So the mechanism D3 needs is a parameter the caller already passes. The design names a new `amoeba.client.hub_version` module (line 77) with "One `hello`, with no retry (D3)" — it should say it passes `TICK_TIMES` (or an equivalent), because that is the codebase's existing answer and reusing it avoids a second definition of "no retry".

### [NOTE] The design's D1 rejection of `amoeba hub add-config-keys` is sound, and its rejection of shell scripts is sound

Both rejections are proportionate and match the architecture's "Set-up is one command per machine, once" goal. The `add-config-keys` rejection is correct because `hub init` runs before the hub starts and `config/starter.py` already holds the values — this is the lighter option the requirement meets, and the design correctly avoids a command that would have to run *inside* the image.

### [NOTE] The design correctly keeps the slice inside the plan's scope and does not re-add the release-through-the-hub machinery

The "Departures from the parent documents" table names four departures and justifies each. The first two (dropping `docker/hub-update.sh`, dropping `docker/hub-restore.sh --empty` in favour of 264's `amoeba hub empty`) are correct: neither script exists in the repository today (grep for `hub-update`/`hub-restore` finds only these two documents), so the design is not deleting live code, and it correctly attributes `hub empty` to 264 rather than re-implementing it. The scope is proportionate for a slice the plan rates "Low" effort / "Relative Effort: 2".

### [NOTE] The design's `hub init` output contract names a result shape but not the `-j` flag handling

"`hub init`'s result: `dir`, `address`, `version`, and `files`, each with `written`, `kept` or `added_keys`." The CLI convention in this codebase is that every command takes `-j`/`--json` through a shared parent parser and prints text by default (`cli/parser.py:_json_parent`, `cli/output.print_text_or_json`). D1's usage line is `amoeba hub init [--address HOST:PORT] [--dir DIR] [--backup-dir DIR] [-j]`, so `-j` is there — but D1's "Output" paragraph (line 139) describes only prose output ("What it wrote, kept and added, and the next commands"). The `hub_commands.register_hub` adds `parents=[json_parent]` to `invite`/`machines`/`rm-machine`/`backup` but *not* to `serve`. The design does not say whether `hub init` follows that pattern (it should, and it lists `[-j]`), nor what the JSON document looks like beyond the four keys. Given `cli/output.print_text_or_json` takes a text and a JSON document, the two must be built together; the design specifies only one.

### [NOTE] The design's claim that a second `hub init` "keeps both config files byte for byte" is untestable as stated for `config.yaml`

D6's test says "a second run keeps both config files byte for byte; … a `config.yaml` lacking a key gains it". These two are compatible only if the second run's config file is *not* byte-identical — i.e. "byte for byte" holds for `hub.yaml` (kept) and for `config.yaml` only when it is already complete. `config/starter.py`'s `fill_missing_keys` appends the missing keys' YAML to the end of the file and rewrites the whole file (`_write(path, filled)`), so a config that gains a key is not byte-identical to its earlier self. The design's Success Criteria at line 275 says the same thing in a different form ("A second `hub init` keeps `hub.yaml` and `config.yaml` as they were, writes the new version into `compose.yaml`, and adds a config key the file lacks") — which is the accurate statement. The D6 test wording is the looser one and should be tightened to match.

### Run Digest

- Response length: 37115 chars
- Response is newline-free: no
- Tool calls made: 40
- Tool calls failed: 0
- Stop reason: stop
- Output budget: 524288 tokens
- System prompt: custom
- Settings sources: n/a (non-SDK)
- Reasoning characters: 655659
- Effort: backend default
- Turns: 20
- Tokens — prompt / cached / cache write / completion / reasoning: 2255424 / 1835155 / not computed / 174401 / 163110
- Duration: 656.7 s
- Cost: $0.20 (alias_pricing)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20

## Resolution

Both fails and all thirteen concerns were checked against the source on 20261129. The reviewer's frontmatter verdict is CONCERNS; its two fails were gaps in what the design stated, and both are closed.

Changed in the design:

- **The hub directory's layout** (both fails): D1 now draws the directory, names the three mounts and their container paths, lists the eight keys `hub.yaml` is written with, and pins the published port to the port in `hub.yaml`'s `address`, with a test.
- **The hub's `config.yaml`** is stated to be the same `UserConfig` file a client has, written by `write_starter`.
- **Where the version comes from:** the installed distribution's metadata.
- **`--version`:** the constants are named, the two error types it catches are stated, and exit 0 holds for every row.
- **Existing tests that change** are named: the two exact-result `hello` tests and `tests/test_container_files.py`.
- **The two Dockerfiles** are told apart, and the templates are added to the wheel's `artifacts` list.
- **The live update on a joined machine:** where the previous version is recorded, that `status`, the config keys and the store checks are skipped, how a door refusal is known, and what `restore` does with no record.

No change:

- The Docker run and the version row: the design already says the run shows `version unknown` and which test covers the row with a version.
- The latency NFR: `--version` is not on the door's steady-state path, and its own bound is stated.
- The page test's shape and `-j` handling are for the task breakdown.
- "Byte for byte" for `config.yaml` holds when no key is added, which is what the test does.
