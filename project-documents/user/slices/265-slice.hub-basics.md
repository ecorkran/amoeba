---
docType: slice-design
slice: hub-basics
project: amoeba
parent: user/architecture/260-slices.the-hub.md
dependencies:
- 260
- 261
- 262
- 263
- 264
- 270
interfaces: []
dateCreated: 20261127
dateUpdated: 20261210
status: complete
turns: 53
promptTokens: 3973075
cachedTokens: 3643605
cacheWriteTokens: 329398
completionTokens: 100855
durationSeconds: 909.5
costUsd: 10.034596
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-fable-5-2:
    rounds: 3
    costUsd: 10.034595799999998
    completionTokens: 100855
revision_number: 2
---

# Slice Design: hub-basics

## Overview

`amoeba hub init` replaces `scripts/hub_setup.py` and takes over a hub directory the script made. The hub's image installs the release from PyPI, every joined machine can see the hub's version, and the live update on a joined machine touches nothing local. The decisions are D1 to D8. Earlier versions of this design and their reviews are in git history.

## Value

User value, as the plan entry states it.

## Technical Scope

What the plan entry lists, and one run of the whole set-up against Docker on the laptop. Excluded:

- Updating every client from the hub, or telling a client that the hub has a new version. `amoeba hub machines` and `list` already show who is behind.
- A hub run without Docker as a supported set-up. `amoeba hub serve` in its own `AMOEBA_HOME` works and is what the tests use; the page does not describe it.
- A published image.
- Running `hub init` on the PM's hub machine. That is the PM's update after the release, and the page's take-over section is its instructions. The take-over is proved here on a directory the script itself makes on the laptop (D8).

## Dependencies

### Prerequisites

- Slices 260 to 264 and 270, all complete (270 was released in 0.3.0).
- Docker with Compose on the hub machine, and `uv` to install the tool. Nothing new in the package.

### Interfaces Required

- 260: `HubConfig` and `load_hub_config` (nine keys since 270), `hello`, the door version check and its upgrade message, the backup before a migration and `serve --from-backup`, `docker/Dockerfile`.
- 270: `amoeba hub invite <machine>` printing the join command and a code; `amoeba join <address> --id <machine> [--code C]`. 260: `amoeba join --address <address>`.
- 264: `amoeba adopt` and `amoeba hub empty`, which the page names.
- `config/starter.py`: `fill_missing_keys`, `starter_text` and `starter_values`.
- `program_version()` in `amoeba.program_version`, the installed distribution's version.
- `wire.atomic_file.write_through_rename`; `wire.protocol.UPGRADE_COMMAND`; `client.call` with `TICK_TIMES` from `wire.times`, which is one attempt of `CONNECT_SECONDS` (3) and `READ_SECONDS` (10).

## Architecture

### Component Structure

| Package | Modules | Change |
|---|---|---|
| `amoeba.hub` | `init` (new) | Plans and writes the hub directory (D1, D3). |
| | `init_owner` (new) | The owner check (D3), apart so `init` stays near 300 lines. |
| | `init_files` (new) | Reads an existing `compose.yaml`, renders the two generated files (D2). |
| | `hub.Dockerfile`, `hub.compose.yaml` (new package files) | The two templates (D2). |
| | `hub_config` | `hub_config_from_text`, `fill_missing_hub_keys` and `set_address` (D1). |
| | `calls` | `hello` returns `hub_version` (D4). |
| `amoeba.config` | `home` | `hub_directory()` and `HUB_DIRECTORY_NAME`: `home` is the one module that may call `Path.home()`. |
| | `starter` | The key-adding core of `fill_missing_keys` becomes a function that returns text and is shared with `hub.yaml` (D1). |
| | `user_config` | The missing-file message for a hub's files names `amoeba hub init` (D7). |
| `amoeba.wire` | `protocol` | `HELLO_VERSION_KEY`. |
| `amoeba.client` | `hub_version` (new) | One `hello` with `TICK_TIMES`, returned as a value (D4). |
| `amoeba.cli` | `hub_init_command` (new) | `hub init`'s arguments, run function and output. It imports nothing from `hub_commands`, which is already past 300 lines. |
| | `hub_commands`, `parser`, `main` | `hub_commands` registers and dispatches `init`. `--version` is handled before the arguments are parsed (D4). |
| | `init_command` | `amoeba init` on a joined machine leaves the local config alone (D5). |
| `scripts` | `update_live.py` | The joined path (D5). `hub_setup.py` is deleted. |
| `docker` | `Dockerfile`, `compose.example.yaml` | Both deleted (D2), with the repository's `.dockerignore`. |
| `docs` | `hub-setup.md`, `cli-contract.md`, `config-contract.md`; `README.md` | D6. |

### State Management

| State | Where | Ends by |
|---|---|---|
| The hub directory | `~/amoeba-hub` | Removed by the person with the container and the image: `docker compose down --rmi all`, then delete it and the backups directory. The page says how |
| `Dockerfile` and `compose.yaml` | The hub directory | Written again by every `hub init` |
| `config/hub.yaml`, `config/config.yaml` | The hub directory | Kept by `hub init`; each gains the keys a release adds |
| The image `amoeba-hub` | Docker | One tag. A rebuild leaves the old image untagged; `docker image prune -f` removes it, with every other untagged image on the machine. The page gives the command and says so |
| The previous version, on a joined machine | One file, `<state home>/backups/joined-previous-version` | Written over by each update. One file, so bounded |

## Technical Decisions

### D1 — `amoeba hub init`
Status: decided

```
amoeba hub init [--address HOST:PORT] [--backup-dir DIR]
```

It writes files in the hub directory, makes the backups directory when it is not there, and does nothing else. It opens no store, reads neither of the machine's own Amoeba homes and starts nothing, so it runs on any machine: joined, not joined, or with no store. It is the one `hub` action `run_hub` dispatches first, before `state_layout()` and both guards (`refuse_local_store_if_joined`, `refuse_unless_a_ready_hub`), because it works on neither home.

The hub directory is `~/amoeba-hub`, the one the script made, so a script-made directory is already in shape. It comes from `config.home.hub_directory()`:

```
~/amoeba-hub/
  compose.yaml          read by `docker compose` run in this directory
  Dockerfile            the build named in compose.yaml
  config/               -> /home/amoeba/.config/amoeba
    hub.yaml
    config.yaml
  state/                -> /home/amoeba/.local/state/amoeba
<the backups directory> -> the container path in hub.yaml's backup_dir (/backups in the example)
```

What each run does:

| File | Not there | There |
|---|---|---|
| `config/hub.yaml` | The shipped `hub.yaml.example` text with `address` set from `--address` | Kept. Each `HubConfig` key it lacks, other than `address` and `backup_dir`, is appended with the example's value. `--address` given: only the `address` value changes |
| `config/config.yaml` | The starter config | Keys the starter has and the file lacks are appended. Nothing else is touched |
| `compose.yaml` | Written | Its backups directory is read from it (below), then it is written again |
| `Dockerfile` | Written | Written again |
| `.dockerignore` | Written | Written again |
| `state/`, the backups directory | Made, mode `0700` | Left alone |

- **Check everything, then write.** `hub init` first works out the result for all five files in memory and validates both config texts. If anything is wrong (an unknown key, a bad value, no address, no backups directory, a `compose.yaml` it cannot read, an owner problem from D3), it exits 1 naming every problem and has written nothing. Only then does it write. A run cut off between writes is finished by running it again.
- **`address` is never taken from the example, and `backup_dir` is never added to an existing file.** The example's address is a placeholder, so `address` comes only from `--address` or the existing file. With neither, the run is rejected saying what `--address` must be: the name or address other machines reach this one at, and the port. A first run (no `hub.yaml`) with no `--address` is rejected before any text is built, because the example text has a placeholder `address`; a later run takes the address from the file. A first run writes the example's `backup_dir: /backups` with the rest of the example text; it is the container path, and `compose.yaml` mounts the backups directory there. An existing `hub.yaml` that lacks `backup_dir` is not given it: the run is rejected naming the key, because a value added to a file a person wrote could name a path nothing is mounted at.
- **One key-adder for both files, working on text.** Today `fill_missing_keys` reads the file, appends the missing keys as YAML text after the existing text (so comments and order are kept), validates and writes. Its middle becomes a function that takes the text, the required keys, the example values and a validator, and returns the new text and the keys added. It writes nothing. `fill_missing_keys` is that function between a read and a write, and behaves as today. `hub init` calls it for `config.yaml` with `user_config_from_text`, and `fill_missing_hub_keys` calls it with `HubConfig.model_fields`, the example's values without `address` and `backup_dir`, and `hub_config_from_text`, the text form of `load_hub_config` that `load_hub_config` itself now calls. `set_address` takes text and returns text: it replaces the value on the top-level `address:` line whatever its spacing, or appends the line when there is none. `set_address` runs first and the key-adder second, on the example text in a first run and on the existing text after it.
- **The port.** `compose.yaml`'s one `ports` entry is `"<P>:<port>"`: `<P>` is the port in `hub.yaml`'s `address` and `<port>` is `hub.yaml`'s `port`, both read from the file on every run. `invite` prints the address in the join command, so a client dials `<host>:<P>` and reaches the hub. A test asserts this for 8443 and for another port.
- **The backups directory has no default.** It is `--backup-dir` when given (made absolute), else the source of the mount in the existing `compose.yaml` whose container path is `hub.yaml`'s `backup_dir`. With neither, the run is rejected: the message says `--backup-dir` is needed, that any directory will do, and that it belongs on another disk than the hub directory because a backup on the disk it protects is lost with it. So the value lives in one place, `compose.yaml`, and a later run keeps it. The reader takes Compose's short volume form, `source:target[:mode]`, and keeps the source as written, a leading `~` included (the script's file has one). A `compose.yaml` that is not YAML, has no `services.hub`, has a volume in another form, or has no mount at `backup_dir` when no flag is given, is rejected with the file named. There is no fallback. Only the last component of the backups path is made: a `--backup-dir` whose parent directory does not exist is rejected naming it, so a disk that is not mounted never gets a directory made on the system disk in its place.
- **The version** written into `compose.yaml` is `program_version()`, the value `amoeba --version` prints on its first line.
- **The user.** `compose.yaml` runs the container as the user who ran `hub init` (numeric user and group ids) with `HOME=/home/amoeba`, so the mounted directories are writable with no `chown` and the person can edit `config.yaml` without `sudo`.
- **Writing.** All five files are written with `write_through_rename`, so a run killed during a write leaves each file whole, as it was or as it will be, and the next run finishes. A config file is written to its resolved path (`path.resolve()`), so one that is a link stays a link, and keeps the mode it had.
- **Errors.** Everything the check finds is raised as one `HubInitRejection` carrying every problem; `hub init` turns a `ConfigError` or `HubConfigError` from the two validators into one of those problems. `run_hub` catches it beside `AdminRejection` and exits 1. An `OSError` from making a directory or writing a file is raised as `ConfigError` with the path, as `starter`'s writer does today; `ConfigError` is one of the operational errors `cli/main.py` reports with exit 3.
- **Output.** For each file: written, kept, or the keys added. Then the next commands: `docker compose up -d --build` in the directory, then `docker exec amoeba-hub-1 amoeba hub invite <machine>`. When `config.yaml` was written from the starter it says, as `amoeba init` does, that `answer_model` and `check_model` are placeholders, and that `amoeba adopt` brings a laptop's config and replaces this one.

`compose.yaml` and `Dockerfile` are generated, and each starts with a comment saying it is written by `amoeba hub init` and that an edit is lost at the next run. `compose.yaml`'s comment also gives the two restore commands that `docker/compose.example.yaml` carried.

- Rejected: `amoeba hub add-config-keys` run inside the image. `hub init` already has the example values and runs before the hub starts, where no guard refuses it.
- Rejected: `hub init` starting the container and waiting for the serving line, as the script did. `docker compose up` and `docker compose logs` are the person's commands, and the page gives them.
- Rejected: `./backups` in the hub directory as the default. The parent says `backup_dir` has no default and belongs on another disk; a person who wants it there says so with `--backup-dir`.

### D2 — The image
Status: decided

The generated `Dockerfile` is a `python:3.13-slim` image that runs `pip install amoeba-ai==<version>`, the version being the build argument `AMOEBA_VERSION` from `compose.yaml`. It copies nothing from the hub machine, so the build needs no checkout. It makes `/home/amoeba` and the three mount points (the config directory, the state directory and `/backups`), owned by uid 1000, and sets `USER 1000:1000`, so the image never runs as root. `compose.yaml` replaces that user with the person's, and the three places the hub writes are then their mounted directories, so nothing in the image is world-writable. Its entry point is `amoeba hub serve` in exec form, as 260's is, with `PYTHONUNBUFFERED=1`.

`compose.yaml` holds the project name `amoeba` and one service, `hub`: the build with its version argument, `image: amoeba-hub`, the published port, the three mounts (`./config`, `./state` and the backups directory), the user, `HOME` and `restart: always`. The project name keeps the container `amoeba-hub-1`, the name every command on the page and every `docker exec` the PM already uses.

- **The build sends nothing.** The build context is the hub directory, which holds `state/` (the hub's private key) and can hold the backups. `hub init` writes a `.dockerignore` beside the `Dockerfile`, holding the generated-file comment and one other line, `*`, so `docker compose build` sends the builder no file from the directory (the `Dockerfile` itself is always sent) and a build does not slow as backups grow. It is generated like the other two and starts with the same comment.
- **Dependencies are not locked.** `pip install amoeba-ai==<version>` resolves the release's dependencies on the build day, inside the ranges `pyproject.toml` declares, where the checkout image installed from `uv.lock`. This is the same resolution every client's `uv tool install` makes, and it is accepted for the hub.
- **One image tag.** The image is `amoeba-hub` with no version in the tag. A rebuild moves the tag and leaves the old image untagged, which `docker image prune -f` removes. A tag per version would leave one tagged image per release, which that command does not remove. The version a hub runs is read from `amoeba --version` (D4), not from a tag.
- **A version PyPI does not have** (a development build ran `hub init`): the build fails, and `pip` names the version. The page says a hub is built from a released install.
- **`docker/Dockerfile` is deleted.** Its only users were the script and the compose example, both deleted here, and it would be a second definition of the image `amoeba-hub`. The repository's `.dockerignore`, which only that build read, and `tests/test_container_files.py` go with it. The image definition Amoeba ships is the generated `Dockerfile`. They are deleted after the run against Docker, whose first step builds from it (D8).
- **Going back a version.** Only to this release or a later one, since an earlier release has no `hub init`; going back from a take-over is D3's own route. `uv tool install --force amoeba-ai==<old>`, `amoeba hub init`, then one of two endings, and the page gives both in full:
  - The newer release had no migration: `docker compose up -d --build`.
  - It had one. An older hub refuses a store a newer one migrated, and under `restart: always` would restart in a loop, so it is never started on that store: `docker compose build`, `docker compose stop`, move `amoeba.sqlite3` out of `state/`, then `docker compose run --rm --service-ports hub --from-backup /backups/pre-migration/<stamp>`, the backup the newer hub took before it migrated (260 D15). When that prints its serving line, stop it and `docker compose up -d`.

  When the newer release added a config key, the older hub refuses to start and names the key; delete that line.

The two templates are package files beside `hub.yaml.example`, read with `importlib.resources`, and are added to the wheel's `artifacts` list in `pyproject.toml`. `tests/test_wheel_contents.py` asserts both are in the wheel.

### D3 — Taking over a hub the script made
Status: decided

A script-made directory holds `config/hub.yaml`, `config/config.yaml`, `state/`, `backups/` and a `compose.yaml` copied from the old example (`image: amoeba-hub`, no build, mounts written as `~/amoeba-hub/...`). It has no `Dockerfile`. `hub init` needs no flag and no mode to take it over; D1's table already does it:

| Part | What happens |
|---|---|
| `hub.yaml` | Kept. `invite_minutes` is added if it is still missing. The address is the one already in it |
| `config.yaml` | Kept, with missing keys added. On the PM's hub this is the adopted laptop config |
| `state/`, `backups/` | Not touched. The certificate, machines and tokens are in `state/`, so every machine stays joined |
| The backups mount | Read from the old `compose.yaml` and kept, including one a person moved to another disk as the old runbook said to |
| `compose.yaml` | Replaced. Anything else a person changed in it is lost; the page says so before the command |
| `Dockerfile` | Written |
| The image | The script's `amoeba-hub` image is removed by the take-over's first command (below) |

**The owner of the directories.** The script's image ran as uid 1000 and the script stopped until `config`, `state` and `backups` were owned by uid 1000. The new container runs as the person who ran `hub init`. Before writing anything, `hub init` compares its own uid with the owner of each of `config`, `state` and the backups directory that exists. The backups directory is the one D1 resolved, wherever it is, with a leading `~` expanded for the check:

- **The same** (a Mac, or a Linux machine whose user is uid 1000, the usual first user): nothing to do.
- **Different:** exit 1, nothing written. The message names the directories and both uids and gives the commands: `docker compose down` in the hub directory, `sudo chown -R <uid>:<gid> <the directories>`, then `amoeba hub init` again. The hub is stopped first because changing the owner under a running hub would stop it writing its store.

The check is not specific to the script: any hub directory owned by someone else gets the same message. A run as uid 0 (as root, or under `sudo`) is rejected instead, so the container never runs as root.

**The page's take-over section** is four commands in this order: `docker compose down --rmi all` in `~/amoeba-hub` (with the old `compose.yaml`, so the old container and the script's image are gone whatever the container was named), `uv tool install --force amoeba-ai`, `amoeba hub init`, `docker compose up -d --build`. The checkout on the hub machine is deleted only once the new hub prints its serving line, because it is the way back. The hub is down for the length of one build; a client call in that time fails as not reachable and changes nothing.

**Going back from a take-over.** D2's "Going back a version" needs `hub init` in the older release, which no release before this one has, so the take-over section carries its own way back, to the script's hub: `docker compose down --rmi all` in `~/amoeba-hub`, delete `compose.yaml` there, and run the set-up script from the checkout again with the same host. The script keeps every file that exists, writes its own `compose.yaml` again, builds its image and starts the hub on the untouched `state/`. If the take-over changed the owner of the directories, `sudo chown -R 1000:1000` on them first, the uid the script's image runs as. A `hub.yaml` key the checkout's hub does not know is named when it starts; delete that line. The run against Docker goes back once and takes over again (D8).

The PM's own hub is taken over by the PM running those four commands after the release. No task runs them there. The take-over is proved in D8 on a directory the script makes on the laptop.

### D4 — The hub's version
Status: decided

`hello`'s reply gains `hub_version`, the hub's `program_version()`. An added field does not change the door version.

`amoeba --version` prints the installed version on its first line, exactly as today and before any network call, so anything that reads it keeps working. On a machine with a client file it prints a second line:

| The hub | Second line |
|---|---|
| Answers `hello` with a version | `hub <address>: <version>` |
| Answers with no `hub_version` (a hub older than this release) | `hub <address>: version unknown (older than <this release>)` |
| Gives no version: it refuses, does not answer, shows another certificate, or the client file or the saved certificate cannot be read | `hub: ` and the error's own message, which names the address and, for a door version refusal, the upgrade command |

With no client file there is no second line. In a hub's own home, the container included, there is none either: the first line is the hub's version. The exit code is 0 in every case; `--version` reports, it does not check.

`client.hub_version` takes the client file path and the saved certificate path, so `--version` passes the running build's homes and the live update passes the installed tool's. It calls `client.call` for `hello` with `TICK_TIMES`, so a hub that is down costs at most 13 seconds and not the 30 of the retry time. It catches every error type `client.call` and the client file loader raise (`HubRefusedError`, `HubUnreachableError`, `HubCertificateError`, `ClientFileError`) and returns a value: a version, no version, or the error with its refusal code when it has one. `--version` prints it; the live update reads it (D5). The live update's `installed_version()` reads the first printed line; nothing parses the second.

`cli/main.py` looks at the arguments before it parses them, because `argparse`'s version action prints one string fixed when the parser is built and the second line needs a hub call. When the first argument is `--version` or `-v` it prints and raises `SystemExit(0)`, as the action did, so the two existing tests in `tests/cli/test_version_cli.py` pass as written; the file gains the rows above. The parser keeps its `--version` entry, so the help line pinned in `tests/cli/test_help_format.py` stays. That file's pinned list of `hub` actions (line 158) gains `init`. Three hub tests assert `hello`'s exact result, `{"machine": ..., "work": False}`, and gain the version: `tests/hub/test_app.py:81`, `tests/hub/test_handle_call.py:72` and `:373`.

### D5 — The live update on a joined machine
Status: decided

Since 0.3.2 the script reads a joined machine back under the name it joined as and skips the store checks. It still counts members in the local store, copies that store and the local `config.yaml` into a backup set, and fills the local config's keys before it installs. A machine that joined with `--set-aside-local` or never had a store has none, and a machine that joined from an invite without ever running `amoeba init` has no `config.yaml`; on either the script stops with an error before the install.

**Decision (PM ruling, 20261209). Conflicting file: `project-documents/user/architecture/260-arch.the-hub.md`.** The 20261208 text kept the local `config.yaml` in the joined update and required it to exist. The parent says a joined machine's config is the hub's and that it reads no local `config.yaml`, and the code agrees (`cli/commands.py` says a joined machine "may have none"). The design changes to agree with both: the joined live update drops the local `config.yaml` entirely. It takes no backup of it, fills no key, restores nothing to it, and a missing one is not an error. On a joined machine restore reinstalls the previous version only.

Whether a machine is joined is one test, the client file (`joined_machine()`, as today). On a machine with a client file:

- **`update`** opens no local store and reads no local `config.yaml`. It takes no backup set. It makes `<state home>/backups/` when it is not there and writes the previous version to one file in it, `joined-previous-version` (and to `installed-version` when there is no record yet, so an update killed after its install and run again does not take the new version as previous), installs, and reads back as it does since 0.3.2: `amoeba list`, `status` naming this machine, the MCP tool list.
- **The previous version** comes from the chain `main` uses today: `--previous`, else the `installed-version` record, else the version the installed tool reports before the install. A successful joined update and a joined restore write `installed-version` last, as the other path does. So a second update goes back to the first one's version, and an update killed after its install and run again still finds the old version in the record and writes the same `joined-previous-version`.
- **A failed install or read-back** reinstalls the previous version and exits 1 saying what failed. It does not go through `restore()`'s whole-backup check, which is for a set with a store. It then asks the hub for its version (D4, run from the checkout, which is the release's code). When the hub refuses with `door_version`, the message adds that the hub must be updated first, with the three commands.
- **On success** it prints the client's version and D4's outcome for the hub. When the hub's version is the client's that is all. When it is another version, or unknown because the hub is older than this release, it adds the three hub commands.
- **The hooks.** `main` still runs `amoeba init` after a successful update, for the hooks a release adds. `amoeba init` on a machine with a client file leaves the local config alone: it writes no starter, fills no key and does not validate one that is there, and its config line says the config is the hub's. Its store line already does the same.
- **`restore`** reinstalls the version in `joined-previous-version` and does nothing else. With no such file it exits 1 saying there is no update to undo.
- **Backup sets** are not read, written or deleted. One taken before the machine joined stays as it is; the first update after an `amoeba leave` treats it as it does today.
- **Asking the hub in tests.** The script's `Steps` gains a sixth field, `hub_version`, a callable returning `client.hub_version`'s outcome. Production binds it to the installed homes' client file and saved certificate.
- **The read-back.** `_read_back`'s status and tool checks are extracted into `_status_and_tool_failures`, which it and the joined update both call.
- **Reading the installed version.** `installed_version()` takes the first line of `amoeba --version`, since a joined machine's output now has two.

On a machine with no client file both commands do exactly what they do today, and their tests pass unchanged. `joined-previous-version` is a file, not a set, so no set lookup sees it and a machine that has left the hub is not affected by it.

**The order of a release is the parent's: the hub first, then the client.** The page and the live update's messages say it that way. A live update run before the hub's works unless the door version changed; then the read-back fails, the previous version goes back and the message says to update the hub first.

- Rejected: the script updating the hub over `ssh`. It needs the hub machine's address, user and directory written down somewhere, and a put-back for each side. The hub is updated by the person, with three commands.

### D6 — The set-up page
Status: decided

`docs/hub-setup.md` is rewritten around `hub init`, and the README's "Hosting the hub" section gives the three commands and links to it. The command that upgrades the tool is everywhere the one the product prints, `UPGRADE_COMMAND` (`uv tool install --force amoeba-ai`). The page's sections, and what each must get right:

- **Whether you need one.** One machine needs no hub and nothing on the page.
- **Start a hub.** `uv tool install amoeba-ai`, `amoeba hub init --address <host:port> --backup-dir <dir>`, `docker compose up -d --build` in `~/amoeba-hub`, `docker exec amoeba-hub-1 amoeba hub invite <machine>`. What `--address` must be, that `--backup-dir` belongs on another disk, the firewall, and the placeholder models in `config.yaml`.
- **Join a machine.** `amoeba hub invite <machine>` prints the join command and a one-time code; run the command on that machine and type the code, then `amoeba add` in each repo. The text on refused codes and `--set-aside-local` is kept from the present page.
- **Bring an existing store.** `amoeba adopt`, and that it replaces the hub's `config.yaml`.
- **See what runs where.** `amoeba --version`, `amoeba hub machines`, `amoeba status`.
- **Update.** The hub first: `uv tool install --force amoeba-ai`, `amoeba hub init`, `docker compose up -d --build`. Then each client's one command. When a release adds a config key, `hub init` adds it while the old hub is still running, and the old hub refuses every call that needs the config, naming the key, until `up` has replaced it; the page says to run the two commands one after the other. A client refused for its door version is told its own command. Pruning old images.
- **Go back a version** (D2), to this release or later.
- **Backups and restore.** The two restore commands, and that `--from-backup` is never put in `compose.yaml`.
- **Move the hub, or change its address.** `docker compose down`, copy the hub directory and the backups directory, `hub init --address <new>` there (with `--backup-dir` when the backups directory has another path there), start it, and `amoeba join --address <new>` on each machine. The tokens and the certificate moved with `state/`, so no machine needs a new code.
- **Take over a hub the old set-up script made** (D3). The page describes the script and names neither deleted file.
- **Undo.** `amoeba leave` on a machine. `amoeba hub empty`. Removing a hub: `docker compose down --rmi all`, then delete the hub directory and the backups directory.
- **When the hub does not start.** Kept from the present page, with a port already taken, and for a hub that cannot use a file (the store says `cannot use store at <path>: <error>`) the owner commands from `hub init`'s rejection. The hub prints no new message for it.

`tests/test_contract_docs.py` asserts the page names every `amoeba hub` action, `adopt`, `join` and `leave`. Before `tests/test_container_files.py` is deleted (D2), its compose assertions (one service named `hub`, the three mounts, both restore commands in the comment, no `--from-backup`) move to the generated `compose.yaml` in `tests/hub/test_hub_init.py`.

**Nothing names the deleted files** except the changelog's past entries and the planning documents, which are history. A test searches `src`, `tests`, `scripts`, `docker`, `README.md` and `docs` for `hub_setup` and `compose.example`, skipping its own file.

### D7 — The hub's missing-file message
Status: decided

A hub that finds no `hub.yaml` or `config.yaml` says today to see the config contract "in the hub image" at `/usr/share/amoeba/config-contract.md`. An image built from PyPI has no such file. The message becomes: no file at the path, and `amoeba hub init` on the hub machine writes it. These go: `IMAGE_CONTRACT_DOC`, the line in `hub.yaml.example`'s header and the sentence in `docs/config-contract.md`. `tests/hub/test_admin.py` and `tests/hub/test_hub_config.py` each import the constant at module level (lines 21 and 10) and assert it (lines 401 and 110): the imports go and the two assertions check the new message. Its third importer, `tests/test_container_files.py`, is deleted with `docker/Dockerfile` (D2), so D7 is done after that deletion.

### D8 — Tests, and the run against Docker
Status: decided

- `tests/hub/test_hub_init.py`: the cases under Test Cases, with the home directory set to a temporary one. The owner check is tested with a faked uid.
- `tests/hub/fixtures/script_made_compose.yaml`: the text of `docker/compose.example.yaml` as the script copied it, so the backups reader is tested on the real file.
- `tests/cli/test_version_cli.py`: the rows of D4 against the in-process hub.
- `tests/load/test_hub_version_load.py`: many `client.hub_version` calls at once against a listener that accepts and never answers; each returns inside the connect plus read time it was given. `hub_version` takes the times as an argument that defaults to `TICK_TIMES`, as `client.call` does, so the test passes short ones.
- `tests/scripts/test_update_live_joined.py`: the joined cases, with the fake steps `tests/scripts/test_update_live.py` already uses, moved with its loader to `tests/update_live_support.py` (that file is already near 1000 lines). Its one test that runs a joined home through `update()` (`test_a_joined_machines_closed_local_store_is_not_read_back`) is rewritten for the joined path and moves there.

**The run against Docker** is a task of the slice, done on the laptop (Docker 28.1.1, checked 20261208), with the commands under Verification Walkthrough. It is done before the script is deleted, because its first step runs the script: the script makes a real hub directory, a client joins it, and `hub init` takes that directory over. It then covers a second `hub init`, a restart, and a first set-up in an empty directory.

The run's shell sets `HOME` to a temporary directory, so `~/amoeba-hub` is under it for the script, for `docker compose` and for `hub init` alike, and nothing is made in the real home. `DOCKER_CONFIG` and `UV_CACHE_DIR` keep pointing at the real ones; `docker info` and `uv run amoeba --version` were checked to work that way when this was written. The script's owner step runs only on Linux, so it is skipped on the laptop.

The script builds its image from the checkout, so before the take-over `amoeba --version` shows the hub's version. After it the hub is the generated `Dockerfile` built from PyPI. The checkout's version is not always on PyPI, so the run builds with `docker compose build --build-arg AMOEBA_VERSION=<newest on PyPI>`, a standard Compose option, and starts with `docker compose up -d`. That released hub has no `hub_version` yet, so `amoeba --version` then shows the `version unknown` row. The released hub must be able to open the store the script's hub made, so the run's first step checks that no store migration separates the release from the checkout and stops if one does.

The laptop runs no real hub, so the project name `amoeba` and port 8443 are free; the run's first step checks that and stops if a container `amoeba-hub-1` exists. A join from a second physical machine is not part of the slice.

### Departures from the parent documents

None. The plan entry and the architecture's operator walkthrough (`260-arch.the-hub.md`, step 1) were amended with this design on 20261209 in the two places it differed from them: a first `hub init` also needs `--backup-dir DIR`, because the backups directory has no default (D1), and the command that upgrades the tool is `UPGRADE_COMMAND`, `uv tool install --force amoeba-ai`, the one the product prints in a door refusal, `hub machines` and `status`.

## Implementation Details

### Migration Plan

Existing hubs: D3. No store or state file changes shape. The deleted and moved files are in D6 and D7.

### API Contracts

```
amoeba hub init [--address HOST:PORT] [--backup-dir DIR]
amoeba --version
```

`hub init` exits 0 done; 1 rejected (no address, an address that is not `host:port`, no backups directory, a `compose.yaml` that cannot be read, a config file that does not validate, directories owned by another user); 3 a path that cannot be written.

`hello`'s result: `machine`, `work`, and now `hub_version`.

## Integration Points

Provides `hub init`, which every later slice that adds a config key to either file relies on to reach a hub (add the key to `starter_config.yaml` or `hub.yaml.example` and the next update adds it), and `hub_version` in `hello` with `client.hub_version`. Consumes 260 to 264 and 270, as listed under Interfaces Required.

## Success Criteria

### Functional Requirements

- `hub init --address <host:port> --backup-dir <dir>` with no hub directory writes a hub that starts: both config files load, and `docker compose up -d --build` serves on the address's port.
- `hub init` run on a hub directory the script made keeps its config, state and backups, and the hub starts on the PyPI image with its machine still joined.
- A second `hub init` keeps both config files, adds a key either file lacks, and writes the installed version into `compose.yaml`.
- `hub init` changes nothing in the machine's own Amoeba homes, joined or not.
- `scripts/hub_setup.py`, its tests, `docker/compose.example.yaml` and `docker/Dockerfile` are gone, and D6's test finds no name of the script or the example.
- `amoeba --version` prints one line when not joined, and one of D4's second lines when joined, with exit 0 and inside 13 seconds.
- The live update on a joined fixture home opens no local store and no local config and makes neither, installs, checks, and on a failed check reinstalls the previous version. On a home that is not joined its existing tests pass unchanged.
- The run against Docker passes each step, with the client still joined after the take-over, after the rebuild and after the restart.

### Technical Requirements

- `ruff`, `pyright` strict and the full `pytest` run pass.
- The wheel holds both templates.
- `docs/cli-contract.md` has `hub init`, `--version`'s second line, `hello`'s `hub_version` and what `amoeba init` does on a joined machine; `docs/config-contract.md` says where a hub's two config files are and that `hub init` writes them and adds their keys.

### Integration Requirements

- A machine with no hub is not changed: `amoeba --version` prints what it printed, and the live update does what it did.

### Verification Walkthrough

Run 20261210 on the finished slice. The tests:

```bash
uv run pytest tests/hub/test_hub_init.py tests/cli/test_version_cli.py tests/cli/test_init_command.py tests/scripts tests/test_contract_docs.py
uv run pytest
```

Both pass (the whole suite: 6535 passed). The whole suite takes about 16 minutes in one process; `uv run --with pytest-xdist pytest -n 8` takes about 5.

The run against Docker, from the checkout on the laptop, in one shell. `amoeba` is defined in the block as the checkout's. The old set-up script is deleted by this slice, so steps 1 and 3b run it from a temporary worktree at `27c1c620`, the last commit that holds it. Every step below passed.

Caveats:

- A laptop that already has an `amoeba-hub` image loses its tag to the run and the image to step 6. Tag it aside first (`docker tag amoeba-hub amoeba-hub-preserved`) and tag it back afterwards.
- Right after `docker compose up -d` the hub may not serve yet. `serving` below waits for its line; `--version` asks only once.
- `RELEASED` was 0.3.4, the same number as the checkout. The released 0.3.4 predates this slice, so it gives `version unknown`.

```bash
docker ps -a --filter name=amoeba-hub-1 --format '{{.Names}}'    # must print nothing; stop if it does
CHECKOUT=$(pwd)
amoeba() { uv run --project "$CHECKOUT" amoeba "$@"; }
serving() { until docker compose logs hub 2>&1 | grep -q 'serving on'; do sleep 2; done; }   # Ctrl-C if it never comes
LAN=<the laptop's LAN address>
RELEASED=<the newest amoeba-ai version on PyPI>
git diff --stat "v$RELEASED" -- src/amoeba/store/schema          # must print nothing; stop if it does
REAL_HOME="$HOME"
export DOCKER_CONFIG="${DOCKER_CONFIG:-$REAL_HOME/.docker}" UV_CACHE_DIR="$(uv cache dir)"
RUN_HOME=$(mktemp -d); CLIENT=$(mktemp -d)
export HOME="$RUN_HOME"                                  # ~/amoeba-hub is now under a temporary directory
HUB="$RUN_HOME/amoeba-hub"
OLD="$RUN_HOME/old-checkout"; git worktree add --detach "$OLD" 27c1c620

# 1. The script makes a hub, on its own image built from the checkout.
python3 "$OLD/scripts/hub_setup.py" --host "$LAN" --invite try-client    # the serving line, the join command and a code

# 2. A client joins through the LAN address.
AMOEBA_HOME="$CLIENT" amoeba join "$LAN:8443" --id try-client --code <code>
AMOEBA_HOME="$CLIENT" amoeba --version                   # second line: hub ...: <the checkout's version>
AMOEBA_HOME="$CLIENT" amoeba standing --text "try"

# 3. Take-over, with the page's commands.
cd "$HUB"
docker compose down --rmi all                            # the script's container and image
sed -i '' '/^invite_minutes/d' config/hub.yaml           # so the run shows a key being added
amoeba hub init                                          # hub.yaml: added invite_minutes; config.yaml kept; backups read from compose.yaml
docker compose build --build-arg AMOEBA_VERSION="$RELEASED"
docker compose up -d; serving
AMOEBA_HOME="$CLIENT" amoeba list standing               # "try" is there; still joined, no new code
AMOEBA_HOME="$CLIENT" amoeba --version                   # second line: hub ...: version unknown (older than 0.3.4)

# 3b. Going back from the take-over to the script's hub, then taking over again.
docker compose down --rmi all
rm compose.yaml
cd "$CHECKOUT"
python3 "$OLD/scripts/hub_setup.py" --host "$LAN"        # the serving line; it writes its own compose.yaml again
AMOEBA_HOME="$CLIENT" amoeba --version                   # second line: hub ...: <the checkout's version>
AMOEBA_HOME="$CLIENT" amoeba list standing               # "try" is there; still joined
cd "$HUB"
docker compose down --rmi all
amoeba hub init                                          # both configs kept
docker compose build --build-arg AMOEBA_VERSION="$RELEASED"
docker compose up -d; serving
AMOEBA_HOME="$CLIENT" amoeba list standing               # "try" is there

# 4. A second run keeps both config files, and a restart keeps the client.
amoeba hub init                                          # both configs kept; compose.yaml and Dockerfile written again
docker compose restart; serving
AMOEBA_HOME="$CLIENT" amoeba list standing

# 4b. A restore, as the page gives it.
docker exec amoeba-hub-1 amoeba hub backup               # /backups/timed/<stamp>
STAMP=$(ls backups/timed | tail -1)
docker compose stop
docker compose run --rm --service-ports hub --from-backup "/backups/timed/$STAMP"    # exit 3: already holds a working hub
mv state/amoeba.sqlite3 ../amoeba.sqlite3.before-restore
docker compose run -d --rm --service-ports --name amoeba-restore hub --from-backup "/backups/timed/$STAMP"
until docker logs amoeba-restore 2>&1 | grep 'serving on'; do sleep 1; done          # the old files moved to state/replaced-<stamp>
docker stop amoeba-restore
docker compose up -d; serving
AMOEBA_HOME="$CLIENT" amoeba list standing               # "try" is there

# 5. A first set-up with no hub directory.
docker compose down --rmi all
cd "$CHECKOUT"; rm -rf "$HUB"
amoeba hub init --address "$LAN:18443" --backup-dir "$RUN_HOME/hub-backups"
cd "$HUB"
docker compose build --build-arg AMOEBA_VERSION="$RELEASED"
docker compose up -d; serving
docker compose logs hub                                  # the serving line
docker compose port hub 8443                             # 0.0.0.0:18443
docker exec amoeba-hub-1 amoeba hub invite other-client  # the join command, with <LAN>:18443, and a code

# 6. Clean up.
docker compose down --rmi all
cd "$CHECKOUT"; export HOME="$REAL_HOME"
git worktree remove --force "$OLD"
rm -rf "$RUN_HOME" "$CLIENT"
docker ps -a --filter name=amoeba-hub-1 --format '{{.Names}}'    # prints nothing
```

Output that proves each step (20261210):

| Step | Output |
|---|---|
| 1 | `amoeba hub: serving on 0.0.0.0:8443`, then `on try-client run: amoeba join <LAN>:8443 --id try-client` and a code |
| 2 | `joined the hub at <LAN>:8443 as try-client`; `0.3.4` / `hub <LAN>:8443: 0.3.4`; `given: standing answer #1` |
| 3 | `config/hub.yaml: added invite_minutes`, `config/config.yaml: kept`, `backups: .../amoeba-hub/backups (read from compose.yaml)`; `try` listed; `version unknown (older than 0.3.4)` |
| 3b | the script's `serving on` line; `hub <LAN>:8443: 0.3.4`; `try` listed both times |
| 4 | `config/hub.yaml: kept`, `config/config.yaml: kept`; `try` after the restart |
| 4b | `error: HubStartError: ... already holds a working hub`; after the `mv`, `the old files were moved to .../replaced-<stamp>` and the serving line; `try` listed |
| 5 | the serving line; `0.0.0.0:18443`; `amoeba join <LAN>:18443 --id other-client` and a code |
| 6 | no container, no `amoeba-hub` image, both directories gone |

The run starts no Squadron pipeline and registers no Context Forge project, and touches neither of the PM's Amoeba homes: the client's home is `$CLIENT`, and the hub directory is under `$RUN_HOME`.

### Test Cases

`hub init`:

- No `hub.yaml` and no `--address`: exit 1, saying what `--address` must be; nothing written.
- `--address` that is not `host:port`: exit 1; nothing written.
- No `compose.yaml` and no `--backup-dir`: exit 1, saying what `--backup-dir` must be; nothing written.
- `--backup-dir` whose parent directory does not exist: exit 1 naming the parent; nothing written.
- `.dockerignore` holds `*` after a first run and after a second.
- A second run with no flags: both config files byte for byte as they were; `compose.yaml` and `Dockerfile` written again.
- `--address` on a later run: only the `address` value in `hub.yaml` changes, comments kept, and the published port follows it.
- `hub.yaml` with `address : host:1` spaced oddly, or with a trailing comment on the line: `set_address` still replaces the value.
- `hub.yaml` lacking `invite_minutes`: appended with the example's value; the file loads.
- `hub.yaml` lacking `address`, `--address` given: appended.
- `hub.yaml` lacking `backup_dir`: exit 1 naming the file and the key; nothing written.
- `hub.yaml` with an unknown key: exit 1 naming the file and the key; no file written, the generated ones included.
- `config.yaml` lacking a key: appended; a `config.yaml` with an unknown key: exit 1, nothing written.
- A `config.yaml` that is a link: the link is still a link and its target has the new text.
- A leftover `config.yaml.tmp` from a killed run: the run succeeds and the file is whole.
- The published port is the address's port and the container port is `hub.yaml`'s `port`, for 8443 and for 18443 with `port: 8443`.
- `--backup-dir /mnt/disk/backups`: in `compose.yaml`; a later run without the flag keeps it.
- The script-made `compose.yaml` fixture: the backups source `~/amoeba-hub/backups` is kept as written; a fixture with the backups line changed to another path keeps that path.
- An existing `compose.yaml` that is not YAML, has no `services.hub`, has a volume in the mapping form, or has no mount at `backup_dir`: exit 1 naming the file; nothing written. The last one with `--backup-dir` given: written.
- `config`, `state` or the backups directory owned by another uid: exit 1 naming them, both uids and the three commands; nothing written. The same for a backups directory outside the hub directory.
- Run in a joined home, a hub home and an empty home, and with `AMOEBA_HOME` set to a relative path: neither home changes and the run succeeds.
- The hub directory cannot be written: exit 3 with the path, and no traceback.
- Run as uid 0: exit 1 saying to run without `sudo`, with no `chown` command; nothing written.
- `hub.yaml` still holding the example's placeholder host, whatever its port, and no `--address`: exit 1 saying what `--address` must be; nothing written.

`--version`:

- No client file: one line. `-v` the same.
- A hub that answers with a version and one that answers without: the first two rows, exit 0.
- A hub that refuses (`door_version` and a removed machine), one that is down, one with another certificate, a saved certificate that is missing, and a client file that cannot be read: the third row with that error's message, exit 0, the first line still printed.
- A hub that accepts the connection and never answers: returns inside connect plus read time.
- A hub home: one line.

`amoeba init`, joined:

- No local `config.yaml`: none is made; the hooks are set; exit 0.
- A local `config.yaml` that lacks a key, and one that is not valid: byte for byte as it was; exit 0.

The live update, joined:

- No local store file and no local `config.yaml`: `update` succeeds; neither is opened or made.
- `main(["update"])` on a home with no `config.yaml`, with `install_hooks` running `amoeba init` in the test's process: the file is not made.
- A local `config.yaml` that lacks a key: byte for byte as it was after `update`.
- The first `update` on a machine with no backups directory: it succeeds and the directory is made.
- `update` writes `joined-previous-version` and no backup set; a set taken before the machine joined is as it was.
- Two updates in a row: the second's `joined-previous-version` is the first one's version.
- An update killed after its install and run again: `joined-previous-version` still names the version from before the first run.
- A failed read-back: the previous version is reinstalled; exit 1.
- A failed read-back whose reinstall also fails, joined or not: exit 1 naming both failures and saying the installed version is unknown.
- A failed read-back where the hub refuses with `door_version`: the message says to update the hub first and gives the three commands.
- Success with the hub on another version: both versions and the three commands. On the same version: one line. With a hub that gives no `hub_version`: the `version unknown` line and the three commands. With a `hello` that fails: the error's line and no commands.
- `restore`: the recorded version is reinstalled; a store, a config and a backup set that are there are untouched.
- `restore` with no `joined-previous-version`: exit 1; nothing installed.
- A machine that is not joined, with a `joined-previous-version` left from before a `leave`: `update` and `restore` do what they do today.
- `installed_version()` on two lines of output: the first.

## Risk Assessment

### Technical Risks

- **Docker's file ownership differs between a Mac and Linux.** The run in D8 is on a Mac, where any container user can write a mounted directory. The owner check and the container's user matter on Linux, which is where the PM's hub is.

### Mitigation Strategies

- The owner check is plain `stat` against the invoking uid and is unit-tested with a faked uid, so it does not depend on the platform. A Linux hub that still cannot write a file says which one when it starts, and the page's last section sends the person to the owner commands. The PM's take-over on Linux is the first real use. It changes only `compose.yaml`, `Dockerfile` and missing config keys, so `state/` and `backups/` are as they were whatever happens to the build or the start.

## Implementation Notes

### Development Approach

1. `hello`'s `hub_version`, `client.hub_version` and `amoeba --version`.
2. The text-returning key-adder, `hub_config_from_text`, `fill_missing_hub_keys` and `set_address`.
3. The two templates, the compose reader and `hub init`, with the owner check.
4. `amoeba init` on a joined machine, and `update_live.py` on a joined machine.
5. The run against Docker, while the script still exists.
6. The page, the README and the contract documents.
7. Delete the script, its tests, the compose example, `docker/Dockerfile`, `.dockerignore` and `tests/test_container_files.py`; move the compose tests and add D6's no-names test.
8. The missing-file message (D7).

### Special Considerations

- **The live install.** No task touches the PM's store, config or hub. The walkthrough's hub directory and client home are temporary.
- **Secrets.** `hub init` writes none. Tokens are made at the join, on the hub.
- **File size.** `scripts/update_live.py` is already long; the joined path goes in as small functions beside the ones it replaces, not as branches inside `update`.

## Operator Walkthrough

Done as the PM taking over his hub on the Linux machine, then keeping it, and as a new person setting one up. Only what this slice adds to the parent's walkthrough is listed.

- **Start, new hub.** Four commands. `hub init` says what it wrote and what to run next. With no `--address` or no `--backup-dir` it is rejected, saying what each must be. Exit: `docker compose down --rmi all` and delete the two directories.
- **The port is taken.** `docker compose up` fails naming the port. `hub init --address <host:other>` and start again.
- **Take-over, PM's hub.** `docker compose down --rmi all`, install the tool, `hub init`, `up -d --build`. `hub init` reports `hub.yaml` and `config.yaml` kept and the backups directory it read from the old file. The machines are still joined because `state/` was not touched.
- **Take-over, the directories belong to uid 1000 and the PM is another uid.** `hub init` writes nothing and prints the `chown`. After it, `hub init` again. Nothing is half done at any point.
- **Take-over, a hand-edited `compose.yaml`.** The backups line is kept; anything else is replaced, and the page says so before the command. A file `hub init` cannot read is rejected with nothing written; `--backup-dir` names the directory and the run goes through.
- **`hub init` is killed while it writes.** Every file is whole, old or new. Run it again.
- **The build fails** (no network, PyPI lacks the version). On an update the old container is still running. When the release added a config key it refuses calls that need the config until the build works; run it again, or go back a version (D2). On a take-over the hub is down until the build works.
- **The new hub fails to start** (a bad key, a migration that fails, a file it cannot write). `restart: always` shows it as a restart loop; `docker compose logs hub` names the file and the key. After a take-over, going back is the take-over section's own route to the script's hub (D3). Otherwise going back is the page's section: with a migration in between, the older hub is started once from the backup in `pre-migration/` and never on the migrated store, so it does not loop.
- **A release.** The PM updates the hub with the three commands, then runs the live update on the laptop, which prints both versions. If the door version changed, the laptop's old client is refused with its own upgrade command until the live update has run. If the PM runs the live update first and the door version changed, the read-back fails, the previous version goes back and the message says to update the hub first.
- **The first release after this slice.** The PM's hub is the script's and gives no version. The live update succeeds, prints `version unknown` and the three commands; the PM's way on is the take-over section.
- **The live update fails on a joined machine for another reason.** The previous version is back; the message says what failed. `restore` by hand does the same. No local store or config is needed for either, and none is touched or made, by the update or by the `amoeba init` it runs.
- **The live update is killed after its install.** Run it again. It installs the same version, and its restore point is still the version from before the first run.
- **The hub's address changes, or the hub moves.** `hub init --address <new>`, `up -d`, and `amoeba join --address <new>` on each machine. No new code.
- **Old images pile up.** One per update, untagged. The page's `docker image prune -f` removes them, with every other untagged image on the machine.
- **Removing the hub.** `amoeba leave` on each machine, `docker compose down --rmi all`, delete the hub directory and the backups directory.

**Dead ends found.** Seven, all closed in this design.

- An image built from PyPI told a person with a missing config file to read a file the image does not hold (D7).
- A machine that joined from an invite and never ran `amoeba init` has no local `config.yaml`, and the 20261208 text stopped its live update before the install and sent the person to write a config nothing reads. The joined update no longer reads that file (D5, the PM's ruling of 20261209).
- The live update ran `amoeba init` after it succeeded, which wrote that same file with placeholder models, and failed after a finished update when a local config was not valid. `amoeba init` leaves a joined machine's config alone (D5).
- The joined update's failure path went through a restore that refuses a backup with no store, so the previous version could not be put back. It now reinstalls from one recorded version (D5).
- A joined update run twice, or killed and run again, lost the version to go back to. The previous version comes from the record a finished update writes last (D5).
- Going back over a migration started the older hub on the migrated store, where it restarted in a loop. The page's sequence starts it from the backup (D2).
- A `hub init` killed during a config write left a cut-off file the next run rejected. Every write is whole (D1).
