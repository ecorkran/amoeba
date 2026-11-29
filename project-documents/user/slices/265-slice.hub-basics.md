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
interfaces:
- 267
- 300
dateCreated: 20261127
dateUpdated: 20261129
status: not_started
---

# Slice Design: hub basics

This design replaces "release through the hub" of 20261127. The PM dropped that on 20261129: a release script that updates the hub and then the client and puts back whichever fails, three hub scripts and `live-update.yaml` are more than an update needs. A client is updated like any other tool, and so is a hub. What is left is what a person needs to set a hub up and keep it: one command that writes its files, its version shown on every client, and a page that says how. The older design and its review are in git history.

## Overview

- `amoeba hub init --address HOST:PORT` writes everything a hub needs into one directory. `docker compose up -d` then starts it.
- The hub's image installs `amoeba-ai` from PyPI, so the hub machine needs no checkout. Updating a hub is the same three commands as setting it up.
- `amoeba --version` on a joined machine also shows the hub's version.
- `docs/hub-setup.md` is the set-up page.
- The release's live update works on a joined machine.

## Value

User value. A hub is set up in three commands and updated in three, and a person can see from any machine which version each side runs.

## Technical Scope

Included:

- `amoeba hub init`.
- The generated `Dockerfile` and `compose.yaml`, shipped as package files.
- `hello` returning the hub's version, and `amoeba --version` showing it.
- `scripts/update_live.py` on a joined machine.
- `docs/hub-setup.md`, and the entries in `docs/cli-contract.md` and `docs/config-contract.md`.
- One run of the whole set-up against Docker on the laptop, reached through the laptop's LAN address.

Excluded:

- Updating every client from the hub, or telling a client that the hub has a new version. `amoeba hub machines` and `list` already show who is behind.
- A hub run without Docker as a supported set-up. `amoeba hub serve` in its own `AMOEBA_HOME` works and is what the tests use; the page does not describe it.
- A published image.
- Anything about adoption (264).

## Dependencies

### Prerequisites

- Slices 260 to 263, complete, and 264: the page names `amoeba adopt` and `amoeba hub empty`.
- Docker with Compose on the hub machine. Nothing new in the package.

### Interfaces Required

- 260: `hub.yaml` and its keys (D13), `hello` (D4), the door version check and its upgrade message (D11), the backup before a migration and `serve --from-backup` (D15), `docker/Dockerfile`.
- `config/starter.py`: `write_starter`, `fill_missing_keys` and `starter_values`, which `amoeba init` uses today.
- 263: `list` and `amoeba hub machines` showing which machines and sessions are behind the hub's door version.

## Architecture

### Component Structure

| Package | Modules | Change |
|---|---|---|
| `amoeba.hub` | `init` (new) | Writes the hub directory (D1). |
| | `hub.Dockerfile`, `hub.compose.yaml` (new package files) | The two generated files' templates (D2). |
| | `calls` | `hello` returns `hub_version` (D3). |
| `amoeba.wire` | `protocol` | `HELLO_VERSION_KEY`. |
| `amoeba.client` | `hub_version` (new) | One `hello`, with no retry (D3). |
| `amoeba.cli` | `hub_commands`, `parser`, `main` | `hub init`. `--version` becomes a command of its own (D3). |
| `scripts` | `update_live.py` | The joined path (D4). |
| `docs` | `hub-setup.md` (new), `cli-contract.md`, `config-contract.md` | D5. |
| `docker` | `Dockerfile`, `compose.example.yaml` | The example is deleted; `hub init` writes the real one. The `Dockerfile` stays for building a hub from a checkout, and its header says so. |

### Data Flow

Setting a hub up, on the hub machine:

```
uv tool install amoeba-ai
amoeba hub init --address <host:port>
cd ~/amoeba-hub && docker compose up -d --build
docker compose exec hub amoeba hub invite <machine>
```

Updating it:

```
uv tool install --upgrade amoeba-ai
amoeba hub init
cd ~/amoeba-hub && docker compose up -d --build
```

`hub init` writes the version of the `amoeba` that ran it into `compose.yaml`. The build installs exactly that version from PyPI. The hub migrates its store when it starts, after taking a backup (260 D15).

### State Management

| State | Where | Ends by |
|---|---|---|
| The hub directory | `~/amoeba-hub`, or `--dir` | Removed by the person, with the container. The page says how |
| `Dockerfile` and `compose.yaml` | The hub directory | Written again by every `hub init` |
| `config/hub.yaml`, `config/config.yaml` | The hub directory | Kept by `hub init`; `config.yaml` gains keys a release adds |
| Old images | Docker | `docker image prune`, named on the page. Each is one build |

## Technical Decisions

### D1 — `amoeba hub init`
Status: decided

```
amoeba hub init [--address HOST:PORT] [--dir DIR] [--backup-dir DIR] [-j]
```

It writes files in the hub directory and nothing else. It opens no store, reads neither of the machine's own Amoeba homes, and starts nothing, so it runs on any machine: one that is joined, one that is not, and one with no store. It is the one `hub` action that skips the hub-home guards, because it works on neither home.

The hub directory is `--dir`, else `~/amoeba-hub`. Its layout, and where each part is mounted in the container:

```
<hub directory>/
  compose.yaml          read by `docker compose` run in this directory
  Dockerfile            the build named in compose.yaml
  config/               -> /home/amoeba/.config/amoeba
    hub.yaml
    config.yaml
  state/                -> /home/amoeba/.local/state/amoeba
  backups/              -> /backups   (or --backup-dir)
```

These are the three mounts 260's compose example has, as subdirectories of one directory.

What each run does:

| File | First run | Later runs |
|---|---|---|
| `config/hub.yaml` | Written with exactly the eight keys `HubConfig` requires: `address` from `--address`; `bind: 0.0.0.0`, `port: 8443`, `backup_dir: /backups`, and `backup_hours`, `backups_kept`, `hub_log_max_bytes` and `hub_logs_kept` from the shipped `hub.yaml.example` | Kept. `--address` given: only `address` is changed |
| `config/config.yaml` | The starter config, written by `write_starter`: the same `UserConfig` file a client has | Keys the starter has and the file lacks are added, as `amoeba init` does. Nothing else is touched |
| `compose.yaml` | Written | Written again |
| `Dockerfile` | Written | Written again |
| `state/`, `backups/` | Made, mode `0700` | Left alone |

- **`--address` is required on the first run** and names what other machines connect to: the hub machine's LAN name or address, and the port. `localhost` and `127.0.0.1` are accepted with a line saying that only this computer can then join. With no `hub.yaml` and no `--address` it is rejected, saying so.
- **The port.** Inside the container the hub always listens on 8443 (`hub.yaml`'s `port`). `compose.yaml`'s one `ports` entry is `"<P>:8443"`, where `<P>` is the port in `hub.yaml`'s `address`, read from that file on every run. `invite` prints the address in the join line, so a client dials `<host>:<P>` and reaches the hub. A test asserts the published port equals the address's port, for 8443 and for another.
- **The version** written into `compose.yaml` is the installed distribution's, `importlib.metadata.version("amoeba-ai")`, the value `amoeba --version` prints.
- **`--backup-dir`** is the directory on the hub machine that the container's `/backups` is mounted from. Default `<hub directory>/backups`. The page says to put it on another disk. `hub.yaml`'s `backup_dir` is always `/backups`. The value is kept in `compose.yaml`; a later run with no `--backup-dir` reads it back from there and keeps it.
- **The user.** `compose.yaml` runs the container as the user who ran `hub init` (the numeric user and group ids), with `HOME` set to the image's home directory, so the three mounted directories are writable with no `chown`.
- **Writing.** Each file is written through a temporary file and a rename (`wire.atomic_file.write_through_rename`). A directory that cannot be written is exit 3 with the path. Running it again finishes whatever a cut-off run left.
- **Output.** What it wrote, kept and added, and the next commands: `docker compose up -d --build`, then `invite`. On the first run it says, as `amoeba init` does, that `answer_model` and `check_model` in `config.yaml` are placeholders, and that `amoeba adopt` brings the laptop's config and replaces this one.

`compose.yaml` and `Dockerfile` are generated, and each starts with a comment saying it is written by `amoeba hub init` and that an edit is lost at the next run.

- Rejected: `amoeba hub add-config-keys` as a command of its own, run inside the image. `hub init` already has the starter values and runs before the hub starts, where no guard refuses it.
- Rejected: a shell script per task on the hub machine. Three commands that are the same every time need no script.

### D2 — The image
Status: decided

The generated `Dockerfile` installs `amoeba-ai` at the version `compose.yaml` passes as a build argument, from PyPI, into a `python:3.13-slim` image, and runs `amoeba hub serve` as its entry point in exec form, as 260's does. It copies nothing from the hub machine, so the build needs no checkout.

`compose.yaml` holds one service, `hub`: the build with its version argument, the published port, the three mounts, the user and `restart: always`. The image is tagged `amoeba-hub:<version>`.

**Going back a version.** `uv tool install amoeba-ai==<old>`, `amoeba hub init`, and one start with `--from-backup` on the backup the newer hub took before it migrated (260 D15), when the newer release had a migration. Without one, `docker compose up -d --build` is enough. The page gives both.

**A version PyPI does not have** (a development build that ran `hub init`): the build fails naming the version. `docker/Dockerfile` builds a hub from a checkout, for development, and its header says which is which.

The two templates are package files beside `hub.yaml.example`, read with `importlib.resources`, and are added to the wheel's `artifacts` list in `pyproject.toml` beside it. A test builds the wheel's file list and asserts both are in it.

`docker/Dockerfile` and the generated one are two files for two jobs: the first builds whatever the checkout holds, with `uv sync --locked`, for development; the second installs a released version and is the one a hub runs. `tests/test_container_files.py` reads `docker/compose.example.yaml` today; its compose assertions (one service named `hub`, the three mounts, no `--from-backup` in the file) move to the generated `compose.yaml`, and its restore-command assertions to the page.

### D3 — The hub's version
Status: decided

`hello`'s reply gains `hub_version`, the hub's package version. An added field does not change the door version.

`amoeba --version` prints the installed version on its first line, exactly as today, so anything that reads it keeps working. On a machine with a client file it prints a second line:

| The hub | Second line |
|---|---|
| Answers `hello` with a version | `hub <address>: <version>` |
| Answers with no `hub_version` (a hub older than this release) | `hub <address>: version unknown (older than <this release>)` |
| Refuses (a removed machine's token, another door version) | `hub <address>: refused (<code>)`, and for `door_version` the upgrade command the refusal carries |
| Does not answer | `hub <address>: not reachable` |

With no client file there is no second line. In a hub's own home, the container included, there is none either: the first line is the hub's version. The exit code is 0 in every case; `--version` reports, it does not check.

It makes one `hello` attempt with `CONNECT_SECONDS` (3) and `READ_SECONDS` (10) and no retry, so a hub that is down costs at most 13 seconds and not 260's retry time of 30. `client.call` raises for a refusal and for no reply; `--version` catches those two error types, prints the row for each, and still exits 0. Every row is reachable inside the 13 seconds, since a refusal is a reply.

`hello`'s result gains a key, so the two hub tests that assert its exact result are updated to the new one. `-j` is not added: `amoeba --version` has never taken it.

`--version` stops being `argparse`'s version action and becomes a flag `cli/main.py` handles before any command, since it now reads the client file.

### D4 — The release's live update on a joined machine
Status: decided

`scripts/update_live.py update` today backs up the local store and config, installs the new version, and reads the store back. A joined machine has no local store in use, so its read-back would fail on the first release after the PM adopts.

On a machine with a client file, `update`:

1. Writes the previous version to `<state home>/backups/joined-previous-version`, one line, replacing what was there. The previous version is `--previous`, else the recorded installed version, else the first line of `amoeba --version`, as today.
2. Installs the new version from PyPI.
3. Runs `amoeba --version` and `amoeba list`.
4. Reads the MCP tool list, as today.

It takes no backup set, does not add config keys, does not run `amoeba status`, and runs none of the store checks (`check_store`, `check_status`): the store and the config are the hub's, and the hub backs itself up. If step 3 or 4 fails it reinstalls the version in that file directly, without the backup-set restore, and exits 1 saying what failed. A door refusal is known by the `door_version` code in `amoeba list -j`'s error. When the failure is the hub refusing the new client's door version, it says to update the hub first and gives the three commands. On success it prints the hub's version beside the client's, and the three hub commands when they differ.

`restore` on a joined machine reinstalls the version in `joined-previous-version` and touches nothing else. With no such file it exits 1 saying no update has run on this machine since it joined. The file is one line, replaced by each update.

Anything that reads `amoeba --version` in the script takes its first line.

On a machine with no client file both commands do exactly what they do today.

- Rejected: the script updating the hub over `ssh`. It needs the hub machine's address, user and directory written down somewhere, and a put-back for each side. The hub is updated by the person, with three commands, when the release says the versions differ.

### D5 — The set-up page
Status: decided

`docs/hub-setup.md`, linked from the README. In order:

1. **Whether you need one.** One machine needs no hub and nothing on this page.
2. **Start a hub.** The four commands. What `--address` must be, the firewall prompt on a Mac, and putting backups on another disk.
3. **Join a machine.** `invite`, `join`, then `amoeba add` in each repo.
4. **Bring an existing store.** `amoeba adopt`, and that it replaces the hub's `config.yaml`.
5. **See what runs where.** `amoeba --version`, `amoeba hub machines`, `amoeba list`.
6. **Update.** The client's one command and the hub's three, and that a client refused for its door version is told its own.
7. **Go back a version.**
8. **Move the hub to another machine.** `docker compose down`, copy the hub directory to the new machine, `hub init --address <new>` there, start it, and `amoeba join --address <new>` on each machine. The certificate, machines and tokens are in the state directory, so no new invite. (The architecture's way, a backup started with `--from-backup`, also works; copying a stopped hub is fewer steps.)
9. **Undo.** `amoeba leave` on a machine. `amoeba hub empty`. Restoring a backup. Removing a hub: `docker compose down`, then delete the hub directory.

`tests/test_contract_docs.py` asserts the page names every `amoeba hub` action and `adopt`, `join` and `leave`.

### D6 — Tests, and the run against Docker
Status: decided

- `tests/hub/test_hub_init.py`: the first run's files load (`hub.yaml` with the hub's own loader, `config.yaml` with the config loader, `compose.yaml` as YAML with the port, mounts, user and version checked); a second run keeps both config files byte for byte; `--address` changes one key; a `config.yaml` lacking a key gains it; `--backup-dir` is kept by a later run without it; no `--address` on a first run is rejected; it runs in a joined home, a hub home and an empty home without touching any of them.
- `tests/cli/test_version.py`: the four rows of D3 against the in-process hub, the no-client-file case, and that a hub that never answers returns inside the connect and read times.
- `tests/scripts/`: `update` and `restore` on a joined fixture home with a fake `uv`; the existing tests of the path that is not joined pass unchanged.

**The run against Docker** is a task of the slice, done on the laptop, where Docker is installed (checked 20261129). It runs the page's commands as written, with `--dir` in a scratch directory and `--address` the laptop's LAN address, not `127.0.0.1`: `hub init`, build, start, `invite`, a `join` from a throwaway client home, `amoeba --version`, `standing` and `list`, a second `hub init` and rebuild, a restart of the container with the client still joined, and `docker compose down`. That proves the generated files, the published port and the address a second machine would use. A join from a second physical machine is not part of the slice: no task waits on one.

The run needs no release. Between releases the checkout's version is the one on PyPI (0.2.11 on 20261129; the version is bumped as a release's first step), so the image it builds is the released hub, joined by a client from the checkout. That hub has no `hub_version` yet, so the run's `amoeba --version` shows the `version unknown` row; the row with a version is covered by the in-process hub in `tests/cli/test_version.py`.

### Departures from the parent documents

| Parent says | This design | Why |
|---|---|---|
| `docker/hub-update.sh --address <host:port> <commit>` writes `hub.yaml` and starts the container, and later releases run it | `amoeba hub init`, then `docker compose up -d --build` | The image installs a released version, so there is no commit to check out (D1, D2) |
| A fresh hub's `hub.yaml` and `config.yaml` are written by the person from the image's examples | `hub init` writes both | One command (D1) |
| The release updates the hub first, then the client, and puts back whichever fails | Each is updated by itself; the client's update says when the hub differs | PM, 20261129 (D4) |
| `docker/hub-restore.sh --empty` empties a hub | `amoeba hub empty`, in 264 | It keeps the certificate and the machines |

The architecture's set-up and update text is amended in the same commit as this design.

## Implementation Details

### Migration Plan

Nothing is migrated. No hub exists yet outside tests. `docker/compose.example.yaml` is deleted, and its comments' content moves to the page.

### API Contracts

```
amoeba hub init [--address HOST:PORT] [--dir DIR] [--backup-dir DIR] [-j]
amoeba --version
```

`hub init`'s result: `dir`, `address`, `version`, and `files`, each with `written`, `kept` or `added_keys`. Exit 0 done, 1 rejected (no address on a first run, an address that is not `host:port`), 3 error.

`hello`'s result: `machine`, and now `hub_version`.

### Database / Storage Schema

None.

## Integration Points

### Provides to Other Slices

- **The hub directory and `hub init`,** which every later slice that adds a config key relies on to reach a hub.
- **`hub_version` in `hello`.**

### Consumes from Other Slices

260 to 263. 264 for the two commands the page names.

## Success Criteria

### Functional Requirements

- `hub init --address <host:port>` in an empty directory writes a hub that starts: the two config files load, and `docker compose up -d --build` serves on the address's port.
- A second `hub init` keeps `hub.yaml` and `config.yaml` as they were, writes the new version into `compose.yaml`, and adds a config key the file lacks.
- `hub init` changes nothing in the machine's own Amoeba homes, joined or not.
- `amoeba --version` prints one line when not joined, and the hub's version, `version unknown`, `refused` or `not reachable` on a second line when joined, with exit 0 and inside 13 seconds.
- `update_live.py update` on a joined fixture home installs, checks and takes no store backup; a failed check reinstalls the previous version; a door refusal says to update the hub first. On a home that is not joined its existing tests pass unchanged.
- The run against Docker in D6 passes each step, with the client joined through the LAN address and still joined after the hub was rebuilt and restarted.
- `docs/hub-setup.md` names every `amoeba hub` action, `adopt`, `join` and `leave`.

### Technical Requirements

- `ruff`, `pyright` strict and the full `pytest` run pass.
- The wheel holds both templates.
- `docs/cli-contract.md` has `hub init`, `--version`'s second line and `hello`'s `hub_version`; `docs/config-contract.md` says where a hub's two config files are and who writes them.

### Integration Requirements

- A machine with no hub is not changed: `amoeba --version` prints what it printed, and the live update does what it did.

### Verification Walkthrough

These are the slice's commands and test files as they will be named:

```bash
uv run pytest tests/hub/test_hub_init.py tests/cli/test_version.py tests/scripts
uv run pytest
```

By hand, on the laptop, the run in D6:

```bash
amoeba hub init --dir /tmp/hub-try --address <the laptop's LAN address>:18443
cd /tmp/hub-try && docker compose up -d --build
docker compose exec hub amoeba hub invite try-client        # prints a join line

AMOEBA_HOME=/tmp/try-client amoeba join <line>
AMOEBA_HOME=/tmp/try-client amoeba --version                # two lines; the hub's is "version unknown" until a release carries this slice
AMOEBA_HOME=/tmp/try-client amoeba standing --text "try"
AMOEBA_HOME=/tmp/try-client amoeba list standing

amoeba hub init --dir /tmp/hub-try                          # keeps both config files
docker compose up -d --build
AMOEBA_HOME=/tmp/try-client amoeba list standing            # still there, still joined
docker compose down
```

## Risk Assessment

### Technical Risks

- **Docker's file ownership and networking differ between a Mac and Linux.** The run in D6 is on a Mac.

### Mitigation Strategies

- The container runs as the invoking user, which is the usual cause removed. The page says what to check on Linux (the three directories' owner) and names the firewall. A Linux hub that fails to start says which file it could not write, as 260's start does.

## Implementation Notes

### Development Approach

1. `hello`'s `hub_version` and `amoeba --version`.
2. The two templates and `hub init`.
3. `update_live.py` on a joined machine.
4. The page and the contract documents.
5. The run against Docker.

### Special Considerations

- **The live install.** No task touches the PM's store or config. `hub init` in the walkthrough uses a scratch directory.
- **Secrets.** `hub init` writes none. Tokens are made by `invite`, on the hub.

## Operator Walkthrough

Done as the PM setting up his first hub on a LAN machine, then keeping it.

- **Start.** Four commands on the hub machine. `hub init` says what it wrote and what to run next.
- **No `--address`.** Rejected, saying what it must be.
- **`--address localhost`.** Written, with a line that only this computer can join.
- **Docker is not installed or not running.** `docker compose` says so; `hub init` has already written the files and is not run again.
- **The port is taken.** `docker compose up` fails naming the port. `hub init --address <host:other>` and start again; no machine has joined yet.
- **A machine cannot reach the hub.** `join` fails naming the address after 260's retry time. The page lists the three causes: the address is not the hub machine's LAN address, a firewall, the container is not running (`docker compose ps`).
- **`config.yaml` still has placeholder models.** The hub serves, and an answering run fails naming the key. Edit the file on the hub; it is read on the next call. `amoeba adopt` replaces it with the laptop's.
- **A release.** The laptop's live update installs the client and says the hub is on another version, with the three commands. Until then the client works unless the door version changed, in which case it is refused with the upgrade command and the live update puts the old client back.
- **The hub update fails to build.** The old container is still running: `docker compose up` replaces it only after the build. Fix and run it again.
- **The new hub fails to start** (a bad config key, a migration that fails). `docker compose logs hub` names it. The backup taken before the migration is in the backup directory. Going back is the page's three commands.
- **The hub's address changes.** `hub init --address <new>`, restart, and `amoeba join --address <new>` on each machine.
- **Moving the hub to another machine.** Stop it, copy the hub directory, then as above.
- **Removing the hub.** `amoeba leave` on each machine, `docker compose down`, delete the hub directory.

**Dead ends found.** None.
