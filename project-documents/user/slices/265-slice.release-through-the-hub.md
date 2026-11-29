---
docType: slice-design
slice: release-through-the-hub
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
dateUpdated: 20261127
status: not_started
---

# Slice Design: release through the hub

This slice was part of the 264 design of 20261120 (its D10 to D12) and was split out on 20261127. Decision numbers here are new. Two things changed in the split, both because the PM kept the no-hub way for a machine that is not joined: the release no longer adopts the laptop, and the release script keeps what it does today for a machine with a local store.

## Overview

A hub and its clients are kept in step by the release, and a hub has commands for everything done to it.

- On a joined machine `scripts/update_live.py update` updates the hub first, then the client it runs on, and lists the machines and sessions that are behind. Whichever side fails is put back.
- On a machine that is not joined the script does what it does today.
- Three shell scripts on the hub machine set a hub up or update it, restore or empty it, and print a join line. `amoeba hub add-config-keys` completes the hub's config.
- `docs/hub-setup.md` is the set-up page, and it starts by saying that one machine needs none of it.
- `amoeba adopt` (264) is rehearsed on a copy of the PM's live store, against a hub in Docker on the laptop.

## Value

User value. After the PM adopts, a release is still one command, and a failed release leaves a hub and a laptop that work.

## Technical Scope

Included:

- The joined path of `scripts/update_live.py`: `update`, `restore`, `restore --hub`, and `live-update.yaml`.
- `docker/hub-update.sh`, `docker/hub-restore.sh`, `docker/hub-invite.sh`, and `amoeba hub add-config-keys`.
- `hello` returning the hub's version.
- Tests of moving a hub and of a fresh hub.
- `docs/hub-setup.md`, the `live-update.yaml` entry in `docs/config-contract.md`, `hub add-config-keys` in `docs/cli-contract.md`, and the release skill's last step.
- The rehearsal.

Excluded:

- Adopting the PM's laptop. He runs `amoeba adopt` from the set-up page when the hub is up. Nothing in this slice or in a release runs it.
- Any change to what the script does on a machine that is not joined.
- Tidying the two ways (266).

## Dependencies

### Prerequisites

- Slices 260 to 264, complete.
- For the PM's own hub, not for any task: a LAN machine the laptop reaches by `ssh`, with Docker and a clone of this repo. The machine's `ssh` name is in no project document. Every task in the slice runs on fixtures and on a hub in Docker on the laptop.
- No new package.

### Interfaces Required

- 260: backups and `serve --from-backup` with its `restore.partial/` and `replaced-<UTC stamp>/` (D14, D17), the start table that refuses a lost hub (D5), `amoeba hub invite`, `hello`, `docker/compose.example.yaml`, `src/amoeba/hub/hub.yaml.example`, and `tests/hub_fixture.py`.
- 263: the behind list in `list` (D12).
- 264: `amoeba adopt`, and the loading mark that a hub clears when it starts.
- `config/starter.py` (`fill_missing_keys`, `starter_values`) and `config/starter_config.yaml`, shipped in the wheel since `amoeba init` (20261122).
- `scripts/update_live.py` and `.claude/skills/release/SKILL.md` as they are today. The script installs a version from PyPI and tracks versions, not git refs: `backups/installed-version`, `--previous VERSION`.

## Architecture

### Component Structure

| Package | Modules | Change |
|---|---|---|
| `scripts` | `update_live.py`, new sibling modules `update_live_*.py` | The joined path (D1). The file is 606 lines today, so it is split into modules of about 300 first, with no behavior change; `update_live.py` stays the entry point |
| `docker` | `hub-update.sh`, `hub-restore.sh`, `hub-invite.sh`, `hub-common.sh` (new); `compose.example.yaml` | D2. `hub-common.sh` holds the directories, file names and times the three share |
| `amoeba.config` | `starter` | `fill_missing_keys` is split so that completing a config text is one pure function (D3) |
| `amoeba.hub`, `amoeba.cli` | `admin`, `hub_commands` | `hub add-config-keys` (D3) |
| `amoeba.hub` | `calls` | `hello` returns `hub_version` (D4) |
| `docs` | `hub-setup.md` (new) | D6 |

### Data Flow

A release on a joined machine, `uv run python scripts/update_live.py update`:

1. Read `live-update.yaml`.
2. Record what `amoeba list -j` shows, and the installed version.
3. Run the hub's update command with the release's tag.
4. Wait for the hub to report the release's version.
5. Install the release on this machine.
6. Read back.
7. Print who is behind.
8. Record the installed version.

D1 gives each step and what a failure at each does.

### State Management

| State | Where | Ends by |
|---|---|---|
| The script's two version files | `<state home>/backups/installed-version` and `backups/previous-version`, one line each | Each is overwritten by the next `update` that writes it |
| A local store's backup set from before the machine joined | `<state home>/backups/<stamp>/` | Deleted by the first joined `update` that succeeds (D1) |
| The store a failed hub update set aside, the store and backups `hub-restore.sh --empty` set aside, or the files 260's own `serve --from-backup` moved away (260 D14) | `<hub state>/replaced-<UTC stamp>/` | `hub-restore.sh --put-back` or `--discard` (D2) |
| `config.yaml.before-keys` and `pre-update-backups`, the names of the pre-migration backups that existed before the update | Hub state directory | The first is moved back by `hub-restore.sh`, and the second deleted by it once the restore is done. Both are deleted by the next `hub-update.sh` to another ref, once it has finished a restore that was cut off, and by `hub-restore.sh --empty`. `--put-back` deletes the second |

## Technical Decisions

### D1 — `update_live.py` on a joined machine
Status: decided

The script asks one thing first: does the installed home hold a client file. With one it takes the path below. Without one it takes today's path, unchanged: back the local store and config up, install, migrate, read back, and restore by itself on failure.

On a joined machine `update` does this, in order:

1. Read `live-update.yaml` in the installed config directory (D5). A missing file or key stops the script and names it, with nothing changed.
2. Record what `amoeba list -j` shows, and the installed version. The version is the one in `backups/installed-version`, which today's script writes after each update, or the one given with `--previous VERSION`. With neither, the script stops here and names the flag, as today. It writes that version to `backups/previous-version`, which is what `restore` installs.
3. Run `hub_update_command` with the release's tag, `v<version>`, as its last argument, for at most `HUB_COMMAND_SECONDS` (900, a constant in the script; the command builds an image). A command still running then is stopped and counts as failed. The release skill has pushed that tag before this step.
4. Call `hello` until the hub answers with the release's version as `hub_version` (D4), for at most `HUB_UPDATE_WAIT_SECONDS` (300, a constant in the script). The call is made with the checkout's client code and the installed home's client file. A refusal for the door version means the old hub is still serving, and counts as not yet.
5. Install the release from PyPI with `uv tool install`, as today.
6. Read back: `amoeba list -j` succeeds and shows the same members as step 2, and `amoeba-mcp` lists its tools.
7. Print the machines and sessions that are behind, from `list` (263 D12), with the upgrade command for each.
8. Write the release's version to `backups/installed-version`, as today. Delete every `backups/<stamp>/` directory. Each is a backup of a local store taken before this machine joined; if it were left, a `restore` run after a later `amoeba leave` would put that old store back over the one `leave` reopened.

What a failure does depends on which side failed:

- **Step 3 or 4,** the hub's side: the script runs `hub_restore_command` with the previous version's tag, under the same time limit, and exits 1 with what it did. The laptop has not been touched. If the restore command itself fails or runs out of time, the script exits 1 saying the hub may be down and printing the restore command, which is safe to run again.
- **Step 6,** the laptop's side: the script reinstalls the previous version on the laptop and exits 1. The hub is left as it is, because it is serving. If the release changed the door version, the laptop's commands then refuse with the upgrade command. The script's output says so and names the two ways on: `update` again with a fixed release, or `restore --hub`, which puts the hub back too.

`restore` on a joined machine reinstalls the version in `backups/previous-version`. `restore --hub` also runs `hub_restore_command`. With no `backups/previous-version` both stop with nothing changed and say that no update of this joined machine has run. `--hub` on a machine that is not joined is a usage error.

**A run that is killed** has changed nothing that the next `update` does not do again: step 2 writes the same previous version, because `installed-version` changes only in step 8, and both hub commands are safe to run again (D2).

**After `amoeba leave`** the machine has no client file, so the next `update` takes today's path and takes a backup of the reopened store first, as it always does.

The two limits are read from an `UpdateTimes` dataclass whose defaults are the two constants (the pattern of 260's `DoorTimes`), passed in with the script's injected `Steps`, so tests pass short ones. `Steps` gains the hub commands and `hello`.

- Rejected: restoring the hub by hand, following `docs/hub-setup.md`. A hub that fails its migration is down for every machine, and today's script puts a failed update back by itself.
- Rejected: having `update` adopt a machine that has a local store. A release no longer takes the local way away, so there is nothing to force, and the old design's adoption path through the script was most of its size.

### D2 — The three scripts on the hub machine
Status: decided

Three scripts shipped in `docker/`, run from the clone that holds the compose file. Each takes a git ref where it needs one; `update` passes the release's tag.

- `hub-update.sh [--address <host:port>] <ref>`: fetch and check out the ref, build the image, run `amoeba hub add-config-keys` in the new image, write `pre-update-backups` (below), then `docker compose up -d`. The hub takes its own backup before a migration when it starts. `add-config-keys` opens no store, so it runs before the hub has one. These make it safe on a first run and on a later one:
  - When the config directory holds no `hub.yaml`, it first writes `hub.yaml` and the compose file from the shipped examples and prints both paths. So the first run sets the hub up. The example's `backup_dir` is a directory beside the state directory; `docs/hub-setup.md` says how to point it at another disk.
  - **The address.** `hub.yaml`'s `address` is what join lines carry (260 D14), and neither a container nor an example file knows the hub machine's LAN name. So a first run needs `--address`: it writes that value as `address` and its port as `port`, and without the flag it stops before it writes anything and names it. On a later run a given `--address` that differs from `hub.yaml`'s replaces it, through a temporary file and a rename, and the script prints the old and the new value. Only join lines made after that change; a machine already joined keeps the address in its client file until `amoeba join --address`. If the new address has another port than `hub.yaml`'s `port`, the script stops before anything changes and prints both, because the published port is in the compose file and moving it is a change to the hub's set-up (`docs/hub-setup.md`). `update` passes no address, so a release never changes it.
  - **Where the hub's directories are.** The example compose file mounts three directories under `~/amoeba-hub/` on the hub machine: `config/`, `state/` and `backups/`. They are never the machine's own Amoeba config and state directories. A home that holds `hub.yaml` is a hub home, where `join` and `adopt` are refused (264 D5), so a hub in Docker on a machine that is also a client, such as the laptop in the rehearsal, must not share them.
  - When the clone is not already at the ref, it deletes `config.yaml.before-keys` and `pre-update-backups` before anything else. Those files belong to an earlier update, and `hub-restore.sh` would otherwise put a months-old config back after a failed one.
  - **A restore that did not finish** is the one case where those files are still needed, so the script looks for it before that delete. The signs are a `restore.partial/` in the state directory, or all three of: `pre-update-backups` exists, `<backup_dir>/pre-migration/` holds a whole directory the file does not list, and the state directory holds no store. `hub-restore.sh` moved the store away and never brought the backup in. Then `hub-update.sh` finishes that restore first: it runs `hub-restore.sh` with the ref the clone is at, which is the one the restore checked out in its step 1, before the step that moved the store. The restore works from the list that is still there. When it has succeeded the update goes on as usual; when it fails, `hub-update.sh` stops there with its output, having deleted nothing, and is run again. A first run that failed has no pre-migration backup, so it never looks like this and is simply run again. A restore that failed before it moved the store leaves the migrated store in place under a stopped hub, and the update goes on from that store, which is the one the failed release left.
  - **`pre-update-backups`** is a file in the state directory that lists the names of the whole directories under `<backup_dir>/pre-migration/` just before the new image starts. It is written once per ref: a run that finds it leaves it. It is how `hub-restore.sh` tells the backup this update made from one an earlier release left.
- `hub-invite.sh <machine>`: runs `amoeba hub invite <machine>` in the running container and prints the join line.
- `hub-restore.sh <ref>`: the architecture's undo, the previous image with `serve --from-backup`, as one script. Its steps:
  1. `docker compose stop`, check out and build that ref, and move `config.yaml.before-keys` back over `config.yaml` if the update wrote one.
  2. Decide whether the store must go back. It must when `pre-update-backups` exists and `<backup_dir>/pre-migration/` holds a whole directory that the file does not list. That directory is the backup the failed update's migration made. 260 keeps one per schema version (260 D15), so there is one; if there are more, the newest is used. With no such directory the update did not migrate, the store is the previous release's own, and the script goes to step 5. With no `pre-update-backups` file a restore has already finished (step 4), and the script goes to step 5.
  3. Move the store with its side files, the certificate and the key into a new `replaced-<UTC stamp>/` in the state directory, each only if it is there. 260's `--from-backup` refuses a working hub and leaves it to this script to move the files first (260 D14).
  4. Make 260's one restoring start (260 D17): `docker compose run --rm --service-ports hub --from-backup <that directory>`, in the background, with its stderr read by the script. That start prints its one serving line on stderr when the restore is done and it is serving (260 D16). The script waits for the line for at most `RESTORE_START_SECONDS` (120, a constant in the script), then stops that container and deletes `pre-update-backups`. If the container exits first or the time runs out, the script stops the container, prints its stderr and exits 1, with the file still there.
  5. `docker compose up -d`.

  It stops at the first step that fails and can be run again from any point. Each move is made only when its file is there. Whenever it stops on a failure and a `replaced-<stamp>/` directory exists, its last line names the newest one with the full `hub-restore.sh --put-back <that dir> <ref>` command, so stacked failures never leave the operator to work out which set of files to bring back. A restore cut off inside step 4 leaves `restore.partial/`, and the next run's `--from-backup` finishes it (260 D14). A run killed between the serving line and the delete restores the same backup once more, which sets the just-restored files aside in one more `replaced-` directory and ends the same way. Until it finishes the hub is down.
- What was recorded after the update began is not on the restored hub. It is in `replaced-<stamp>/`, and the script prints that path. `hub-restore.sh --put-back <dir> <ref>` stops the hub, deletes `pre-update-backups` for the reason given under `--empty` below, moves the current three files into a new `replaced-<stamp>/`, moves that directory's files back, and starts the given ref, which is the fixed release. `hub-restore.sh --discard <dir>` deletes one. These two commands end every `replaced-<stamp>/` directory, whoever made it: this script, `--empty`, or 260's own `serve --from-backup` run by hand, which moves away a damaged hub's files or a stopped first start's (260 D14). Such a directory may hold only some of the three files. `--put-back` refuses a directory that lacks the store, the certificate or the key, names what is missing and changes nothing, because putting part of a hub back makes a hub that will not start; `--discard` is the end for that one.
- `hub-restore.sh --empty` stops the hub, deletes `config.yaml.before-keys` and `pre-update-backups`, moves the store, certificate and key into a new `replaced-<stamp>/`, in that order, then moves the `timed/` and `pre-migration/` directories of `backup_dir` into `replaced-<stamp>/backups/`, and starts the hub, which makes a new store and certificate. The backup lock file stays (260 D15). The backups have to move too: by 260's start table a state directory with no store beside a `backup_dir` that holds a backup is a lost hub and is refused, and with no store, no certificate, no key and no backup it is a first start (260 D5). A new hub must not rotate the old hub's backups out either. The order matters if the script is cut off and the container is started by something else, such as a reboot: with the store gone and a backup still there the start is refused, and no state in between makes a new certificate beside the old store. It is the command behind every "empty the hub" in this design (264 D1, and D6 here). The directory it leaves ends the same two ways. `--put-back` on a directory that holds `backups/` also sets the current backups aside with the current three files and moves the kept ones back into `backup_dir`, and `--discard` deletes them with the rest. It stops at the first step that fails and can be run again, as the restore can. The two files are deleted before the store moves, so a half-emptied hub never looks to `hub-update.sh` like a restore that did not finish, and no backup is restored into it.

`hub-common.sh`, sourced by the three, holds what they share: the host directories, `RESTORE_START_SECONDS`, the file names `pre-update-backups`, `config.yaml.before-keys`, `restore.partial` and the `replaced-` prefix, and a UTC stamp. `RESTORE_START_SECONDS` is replaced by `AMOEBA_RESTORE_START_SECONDS` when that is set, which is read in that one place so a test can pass a small value. Every script sets `set -euo pipefail`.

### D3 — `amoeba hub add-config-keys`
Status: decided

A release can require a config key the hub's `config.yaml` does not have. Today the release script adds such a key to the local config (`add_missing_keys`), and it keeps doing so for a machine that is not joined. The hub's file is on the hub, so the hub gets a command for it, and `hub-update.sh` runs it in the new image before the hub starts.

It works on top-level keys only, which is what every key in the config contract is. A key is missing when the parsed file's mapping does not have it. Each missing key is written as YAML at the end of the file, with the value from `starter_values()` (the starter config Amoeba ships), and a key the file already has is never touched or written twice. A wrong value inside a key is not this command's to fix; the loader reports it as today. A required key the starter config has no value for fails the command with the key named, and nothing is written. The existing test that the starter config loads as a valid config means that cannot happen in a release.

When it has a key to add, it first copies the file to `config.yaml.before-keys` in the state directory, unless that file is already there: a second run for the same ref must not replace the copy from before the first with a config that already holds the new keys, which the previous release's loader would refuse as unknown. Then it writes the new text through a temporary file and a rename (`wire.atomic_file.write_through_rename`) onto the file's resolved path, so a crash or a full disk partway leaves the old file whole and a `config.yaml` that is a link keeps pointing where it did. A write that fails is exit 3 with the path, and the command is run again. It prints the keys it added. With nothing to add, or with no `config.yaml` yet (a hub that is waiting for its adoption), it writes nothing. It opens no store.

Completing a text is one pure function in `config/starter.py`, `completed_text(path, text, values) -> (text, added)`, split out of `fill_missing_keys`. It reads and writes no file; `path` only names the file in the loader's errors. `amoeba init`'s writer calls it and keeps its behavior.

### D4 — `hello` returns the hub's version
Status: decided

`hello`'s reply gains `hub_version`, the hub's package version. An added field does not change the door version. It is how step 4 of D1 knows the new hub is the one answering.

### D5 — `live-update.yaml`
Status: decided

`live-update.yaml`, in the config directory of a joined machine that runs releases, holds two required keys, `hub_update_command` and `hub_restore_command`, because only that machine's set-up knows them. For the PM's hub each is `ssh`, the hub machine's name, and the path of the script in the clone there. For a hub on the same computer each is the script's path. The script appends the ref.

It is read only on the joined path. A machine that is not joined needs no such file.

The hub's address is not in it. A hub is set up once, by hand, with `hub-update.sh --address`, and later updates pass no address, so `hub.yaml` keeps the one it has (D2).

### D6 — Moving, undoing, and the set-up page
Status: decided

Nothing new is built for moving. The slice tests the architecture's path on the fixture and writes it down: `amoeba hub backup`, `amoeba hub serve --from-backup <dir>` on another state directory, `amoeba join --address` on each machine.

Undoing an adoption that went wrong, found later:

- **Back to the laptop's own store.** `amoeba leave` (264 D5). The store is as it was at adoption, so what was recorded on the hub since is not in it.
- **Adopt again into an emptied hub.** `amoeba leave`, `hub-restore.sh --empty` on the hub machine, `hub-invite.sh` for the laptop, `amoeba adopt <line>`. What the hub recorded since the adoption is kept in `replaced-<stamp>/` until `--put-back` or `--discard`. Other machines join the new hub with new invites.

`docs/hub-setup.md` is new. It opens with who needs it: a machine used by itself needs no hub, and `amoeba init` is its whole set-up. Then: the clone and `live-update.yaml`, starting a hub with `hub-update.sh --address`, invite, join, adopt, a fresh hub with no store to adopt (write `config.yaml` from the starter config), changing a setting, moving `backup_dir` to another disk, changing the hub's address, release and restore, emptying a hub, moving, and undo. The call format gets its section there, taken from 260 D6 to D10.

The release skill's step 7 stays one command, `update`, and reports what it prints: on a joined machine, the machines and sessions behind. The skill keeps its line that this is a release step and not a per-slice one.

### D7 — The rehearsal, and the PM's install
Status: decided

**The PM's install is not a task of this slice.** He sets the hub up on the LAN machine and runs `amoeba adopt` on the laptop, following `docs/hub-setup.md`, after this slice is released. It is three commands: `hub-update.sh --address <host:port> <ref>`, `hub-invite.sh laptop`, `amoeba adopt <line>`. If it goes wrong, the laptop is still on its own store or `amoeba leave` puts it back there (264 D5).

Implementation proves the same path without the PM's install:

- **The scripts against a hub in Docker on the laptop,** from a separate clone, never the working checkout, since `hub-update.sh` checks out a ref. Each mode is run once, as the Technical Requirements list.
- **The rehearsal,** the slice's last task. With that hub empty, a throwaway `AMOEBA_HOME` gets a copy of the live store, taken with SQLite's backup call on a read-only connection, and a copy of the live `config.yaml`. `hub-invite.sh` gives a line, and `uv run amoeba adopt <line>` from the slice's checkout adopts that home. `amoeba list -j` there must show the programs, members, open questions and requests that the installed release shows for the live store. What the installed release shows is read from a second throwaway copy, never the live home, because a local `list` runs the after-step, which can prune and claim work. Then `amoeba leave` in the throwaway home, and `list` shows the same again from the reopened store. The live store and the installed release are not written or changed. The output, with the row counts, goes in the slice notes.

The rehearsal's hub is on the laptop itself, so it cannot prove that the LAN machine's name resolves from the laptop or that its port is open. Those are first met when the PM runs `adopt`, in its first step, which fetches the certificate and calls `hello` before anything on the laptop changes. A wrong address fails there naming it.

### D8 — Tests
Status: decided

- **The split first.** `scripts/update_live.py` and `tests/scripts/test_update_live.py` (916 lines) are split into sibling modules with no behavior change and no assertion changed, in a commit of their own.
- **The joined path** is tested in a home that holds a client file, with the script's injected `Steps` faking the install, the hub commands, `hello`, `amoeba list -j`, the MCP tool list and a kill hook.
- **The path for a machine that is not joined** keeps its tests, unchanged.
- **The hub scripts** are tested in `tests/scripts/test_hub_scripts.py` with `HOME` set to a temp directory and fake `docker` and `git` first on `PATH`. The fakes record each call and act on the temp directories as the real ones would: the restoring start writes the store and prints the serving line on stderr, or is told to hang or exit. `shellcheck docker/*.sh` is clean.
- **Moving and a fresh hub** are tested on `tests/hub_fixture.py` in `tests/hub/test_move.py` and `tests/hub/test_fresh_hub.py`.

### Departures from the parent documents

| Parent says | This design | Why |
|---|---|---|
| The way to empty a hub is to start it on an empty state directory | `hub-restore.sh --empty` sets the store, certificate, key and backups aside and starts the hub, and keeps what it held | An exit should be a command, and 260's hub refuses an empty state directory beside a `backup_dir` that holds a backup (D2) |
| The release updates the hub first, then each client | The script updates the hub and the client it runs on, and lists the others | It cannot reach the other machines |
| Architecture walkthrough, step 1: a person writes `hub.yaml` on the LAN machine | `hub-update.sh --address` writes it on its first run | Setting a hub up is one command (D2) |

### Amendments to 260 and 263

| Design says | This slice |
|---|---|
| 260 D14: `replaced-<UTC stamp>/` has no command that ends it; this slice adds them | `hub-restore.sh --put-back` and `--discard`, for every such directory (D2) |
| 260 D14, D17: a restore is one start with `--from-backup`, run by hand with the compose service stopped | `hub-restore.sh` makes that start itself, after moving a working hub's three files away, and stops it at the serving line (D2) |
| 260 D14: `hub.yaml`'s `address` is written by a person | `hub-update.sh --address` writes it on a first run and replaces it on a later one (D2) |
| 260 D4: `hello` returns the machine's name | Also `hub_version` |
| 260 D17: the compose example's three mounts | The config mount is writable, and the three host directories are under `~/amoeba-hub/`, never a client's own home (D2) |
| 260 D19, 261 D16, 262 D14, 263 D14: read-back checks in `update_live.py` | Kept for a machine that is not joined. A joined machine has D1's read-back |

## Implementation Details

### Migration Plan

- Nothing is migrated. The script's existing path is not changed, and the joined path is new code beside it.
- `fill_missing_keys` keeps its behavior; the pure function is split out under it.

### API Contracts

```
amoeba hub add-config-keys [-j]

uv run python scripts/update_live.py update [--previous VERSION]
uv run python scripts/update_live.py restore [--hub]

docker/hub-update.sh [--address <host:port>] <ref>
docker/hub-invite.sh <machine>
docker/hub-restore.sh <ref>
docker/hub-restore.sh --empty
docker/hub-restore.sh --put-back <dir> <ref>
docker/hub-restore.sh --discard <dir>
```

`hub add-config-keys` exits 0 with the keys it added (an empty list when it wrote nothing), 3 when a write fails.

### Database / Storage Schema

None.

## Integration Points

### Provides to Other Slices

- **`update_live.py` on a joined machine,** which every later hub migration rides on at release. 267's is the first: an ordinary migration, run by the hub when `hub-update.sh` starts the new image.
- **The command that empties a hub,** which 264's refusals name.

### Consumes from Other Slices

260 to 264, as listed under Interfaces Required.

## Success Criteria

### Functional Requirements

- `update_live.py update` in a joined fixture home, with fake hub commands: it updates the hub before the client; a hub that never reports the new version runs the restore command and leaves the laptop alone; a failed read-back reinstalls the previous version and does not run the hub restore; a hub command that outlasts its time limit is stopped and counts as failed. A missing `live-update.yaml` or key stops it before anything runs. With no `installed-version` and no `--previous` it stops before anything runs and names the flag. A successful run deletes an old `backups/<stamp>/` directory and writes `installed-version`.
- `update` killed (a hook) after the hub command, and after the install, is each finished by running `update` again, and `previous-version` still names the version from before the first run.
- `restore` on a joined machine reinstalls the version in `previous-version`, and `restore --hub` also runs the hub's restore command. With no `previous-version` both stop with nothing changed.
- `update` and `restore` in a home with no client file do what they do today: every existing test of the script passes with its assertions unchanged.
- After `amoeba leave`, `update` takes the path for a machine that is not joined and backs the reopened store up.
- `hub-update.sh` on a first run without `--address` writes nothing and names the flag. With it, `hub.yaml` holds that address and the join line carries it. A later run with another address replaces it and prints both. `hub-restore.sh` after an update that migrated restores the backup that update made, and after one that did not migrate restores no store, with an older pre-migration backup present in both cases. Stopped inside its restoring start and run again, it finishes. `hub-update.sh` to another ref, run on a hub whose restore was stopped after the store was moved away, finishes that restore from the same backup before it updates, and deletes `pre-update-backups` only after. `hub-update.sh` run twice for one ref leaves `config.yaml.before-keys` as the first run wrote it.
- `hub add-config-keys` adds a missing required key with the value from the starter config and keeps a copy of the file in the state directory. With nothing missing, with the key already there, or with no `config.yaml`, it writes nothing. A write that fails partway leaves the old file whole. The starter config loads as a valid config and equals the contract's block.
- `hello` returns `hub_version`.
- Moving: after `hub backup`, a hub started with `--from-backup` on another state directory and port serves both clients after `join --address`, and `list` shows the same.
- A fresh hub with `config.yaml` written from the starter config serves a new machine's `add` and `send`.
- A bad edit to the hub's `config.yaml` fails `send` with the file and key named, and the fixed file is used by the next call with no restart.
- The rehearsal: a copy of the PM's live store is adopted into a hub in Docker on the laptop, and `list` in that home shows the programs, members, open questions and requests the installed release shows for the live store. After `leave` it shows them again from the reopened store. The live store is not written. The rehearsal's hub is set up with `--address`, its join line carries that address, and the laptop's own config directory holds no `hub.yaml` afterwards.

### Technical Requirements

- `ruff`, `pyright` strict and the full `pytest` run pass. `shellcheck docker/*.sh` is clean.
- `docs/hub-setup.md` exists, every command in it exists with the flags it shows, and `tests/test_contract_docs.py` pins the new entries in `docs/cli-contract.md` and `docs/config-contract.md`.
- The three shell scripts are run against a hub in Docker on the laptop: a first `hub-update.sh --address` that writes `hub.yaml` and the compose file from the examples, `hub-invite.sh`, an update to a second ref that leaves no older `config.yaml.before-keys`, `hub-restore.sh` stopped partway and run again, and `--empty`, `--put-back` and `--discard` each run once. `--put-back` is also run on a directory that lacks the key, and refuses. `--empty` is run on a hub whose `backup_dir` holds a backup, and the emptied hub starts. The output is in the slice notes.

### Integration Requirements

- The release skill's last step updates a joined machine's hub and client with one command, and a machine that is not joined as it does today.
- 267 can add a migration that the hub runs at its start with no change to the scripts.

### Verification Walkthrough

```bash
uv run pytest tests/scripts tests/hub/test_move.py tests/hub/test_fresh_hub.py tests/hub/test_add_config_keys.py
uv run pytest
shellcheck docker/*.sh
```

By hand, from a separate clone, with a hub in Docker on one computer and a throwaway laptop home:

```bash
docker/hub-update.sh "$(git rev-parse HEAD)"                              # first run without --address: stops, writes nothing
docker/hub-update.sh --address 127.0.0.1:<port> "$(git rev-parse HEAD)"   # writes hub.yaml and the compose file, starts the hub
docker/hub-invite.sh laptop                                               # prints a join line

export AMOEBA_HOME=/tmp/laptop-home                                       # holds a seeded local store
amoeba adopt <line> -j                                                    # outcome: adopted
amoeba list                                                               # the seeded members and questions, from the hub
amoeba leave                                                              # back on the local store
docker/hub-restore.sh --empty                                             # prints the replaced-<stamp> directory
docker/hub-restore.sh --discard <that directory>
```

`update` is not run by hand in the slice, because it installs over the PM's installed release. Its joined path is shown by the tests in `tests/scripts`.

## Risk Assessment

### Technical Risks

- **The hub's update and restore path** will be used on the hub that holds the PM's data.
- **Shell scripts that move a hub's files.**

### Mitigation Strategies

- A hub update takes the hub's own backup before a migration (260 D15), and `hub-restore.sh` restores only the backup that update made. Every set of files it moves away is kept in `replaced-<stamp>/` until a command ends it.
- The scripts are tested with fakes for every branch, and then run for real against a hub in Docker.
- The script's path for a machine that is not joined is not touched, and its tests are the check on the split.

## Implementation Notes

### Development Approach

1. Split `update_live.py` and its tests.
2. `completed_text`, `hub add-config-keys`, and `hello`'s `hub_version`.
3. The three hub scripts and their tests.
4. The joined path of `update` and `restore`.
5. The moving and fresh-hub tests.
6. `docs/hub-setup.md`, the contracts and the release skill.
7. The scripts against a hub in Docker, then the rehearsal.

### Special Considerations

- **The live store** is read once, to take the rehearsal's copy, with SQLite's backup call on a read-only connection. Nothing writes it.
- **`~/amoeba-hub/`** is created on the laptop by the Docker runs. It is never the laptop's own Amoeba config or state directory (D2).
- **Verify the other tools when the tasks are written:** the Docker and `shellcheck` versions on the laptop, and that the release skill's step 5 still pushes the tag before step 7.

## Operator Walkthrough

Done as the PM running it, from setting a hub up to every way a release can fail.

**Setting a hub up**

- **One machine.** Nothing here applies. `amoeba init` and use it.
- **Start.** On the hub machine, from the clone: `hub-update.sh --address <host:port> <ref>` writes `hub.yaml` and the compose file from the examples and starts the hub. Without the flag on a first run it stops and names it.
- **A laptop with a store.** `hub-invite.sh laptop`, then `amoeba adopt <line>` on the laptop (264).
- **A fresh hub, nothing to adopt.** Write `config.yaml` in the hub's config directory from the starter config, then `hub-invite.sh`, `join`, and `amoeba add` in each repo.
- **The address was wrong.** `hub-update.sh --address <new> <ref>` replaces it in `hub.yaml` and prints both. Join lines made after that carry the new one; a machine already joined runs `amoeba join --address`. A new port is refused, because the published port is in the compose file.
- **The hub's set-up or start fails.** The script stops with the output. Run it again.

**A release**

- **A release.** `update_live.py update` updates the hub, then the laptop, and lists the machines and sessions behind.
- **`live-update.yaml` is missing or lacks a key.** `update` stops and names it. Nothing has changed.
- **The hub's update fails.** The hub is put back, with its config as it was before this update's keys, and the script prints where the failed release's store is kept. The store goes back only if this update migrated it, and then from the backup this update made, never from an earlier release's. `hub-restore.sh --put-back` brings it back under a fixed release and `--discard` deletes it.
- **The laptop's update fails.** The laptop is put back to the previous version and the hub is left serving. If that release changed the door version, the laptop's commands refuse with the upgrade command until `update` is run with a fixed release, or `restore --hub` puts the hub back too. The script says which.
- **The hub's update command hangs.** It is stopped after 15 minutes and the hub is put back.
- **`hub-restore.sh` stops partway.** The hub is down and the script said which step failed. Run it again; it goes on from where it stopped. If its restoring start does not print its serving line inside two minutes, the script stops it and exits 1, and the same holds. If `update` is run before the restore is run again, `hub-update.sh` finishes the restore first and then updates.
- **`update`, `hub-update.sh` or `hub-invite.sh` is killed.** Run it again. An update killed before `docker compose up -d` leaves the old hub serving or, on a first run, no hub yet.
- **A machine that is not joined.** `update` does what it always did.

**Emptying, moving, undoing**

- **`hub-restore.sh --empty` is cut off.** Run it again. Until the backups have moved, a start is refused as a lost hub and makes nothing new.
- **Moving the hub.** `hub backup`, `serve --from-backup` on the new machine, `join --address` on each client.
- **Undo, back to the laptop's own store.** `amoeba leave`. What the hub recorded since the adoption is not on the laptop.
- **Undo, keeping a hub.** `leave`, `hub-restore.sh --empty`, `hub-invite.sh`, `adopt <line>`. What the hub recorded since the adoption is set aside in `replaced-<stamp>/`.
- **Sets of hub files that were set aside.** Each `replaced-<stamp>/` ends with `hub-restore.sh --put-back` or `--discard`, including one made by `serve --from-backup` run by hand. One that lacks the store, the certificate or the key cannot be put back; `--put-back` says what is missing, and `--discard` ends it.

**Dead ends found.** None. Every set of files a script moves away has `--put-back` and `--discard`, every script can be run again from where it stopped, and a release that fails on either side ends with a hub and a laptop that work.
