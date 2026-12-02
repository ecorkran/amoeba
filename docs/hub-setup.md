---
docType: reference
layer: project
project: amoeba
audience: [human, ai]
description: Runbook for hosting the Amoeba hub on a Linux machine with Docker and joining machines to it, using scripts/hub_setup.py. Covers first setup, joining, upgrades, backups and what to check when the hub does not start.
dateCreated: 20261130
dateUpdated: 20261201
status: complete
---

# Hosting the hub

The hub is one container that serves Amoeba's store to every joined machine. This
runbook sets it up on a Linux host with Docker, joins machines to it and keeps it
current. The file formats are in `config-contract.md` ("The hub and the client"), and
the commands are in `cli-contract.md` ("The hub and joined machines").

## What the host needs

- Docker with the compose plugin. On Ubuntu:
  `sudo apt install docker.io docker-compose-v2`, then `sudo usermod -aG docker $USER`,
  then log out and back in.
- `git` and `python3` (Ubuntu ships it). The setup script uses only the standard
  library.
- A clone of this repository. The image is built from the clone's current commit.

## First setup

On the host, from the clone:

```bash
python3 scripts/hub_setup.py --host <host-ip-or-name> --invite <machine> [--invite <machine> ...]
```

`--host` is the name or IP the other machines use to reach this host. It becomes the
hub's `address` (`<host>:8443`), and that address goes into every join command, so use one
that every client can resolve. Add `--config <path>` to use an existing `config.yaml`
(for example one copied from a machine that already runs Amoeba). Without it, the hub
gets Amoeba's starter config.

What the script does, in order:

1. Checks that `docker` and `docker compose` work.
2. Builds the `amoeba-hub` image from the clone (`docker/Dockerfile`).
3. Makes `~/amoeba-hub/config`, `~/amoeba-hub/state` and `~/amoeba-hub/backups`.
4. Writes `~/amoeba-hub/config/hub.yaml` (the example with the address set),
   `~/amoeba-hub/config/config.yaml` and `~/amoeba-hub/compose.yaml`. A file that
   already exists is kept.
5. Stops if the container's user (uid 1000) does not own the three directories, and
   prints the `sudo chown` to run before running the script again.
6. Runs `docker compose up -d` and waits up to 180 s for the line
   `amoeba hub: serving on 0.0.0.0:8443`. If the line does not come, it prints the
   hub's log and exits 1.
7. For each `--invite`, prints the machine's join command and its one-time code
   (below). The codes end after `invite_minutes` (10 in the example `hub.yaml`), so
   join soon, or run `amoeba hub invite` again later.

Then:

- **Open the port** if a firewall is on: `sudo ufw allow 8443/tcp`.
- **Set the model aliases** if the hub got the starter config: `answer_model` and
  `check_model` in `~/amoeba-hub/config/config.yaml` are placeholders. Set them to
  Squadron aliases, then run `docker compose restart` in `~/amoeba-hub`.

The hub's three directories are deliberately not `~/.config/amoeba` or
`~/.local/state/amoeba`. A config home that holds `hub.yaml` is a hub home, and
ordinary `amoeba` commands refuse to run there.

## Joining a machine

A machine joins with a one-time code. To make one, or a new one for a machine whose
token was lost or whose code ended (the machine's old token and any earlier code stop
working at once):

```bash
docker exec amoeba-hub-1 amoeba hub invite <machine>
```

It prints four lines: the machine, the command to run on it, the code (for example
`K7QM-3XRT`) and when it ends. The code is good for one join, `invite_minutes`
minutes, and five wrong tries. It is not a credential once used: the machine's token
is made at the join and saved in its client file, so the code can be said aloud or sent
in a message. On the machine joining, run the printed command and type the code at the
`code:` prompt (or pass `--code`):

```bash
amoeba join <address> --id <machine> --set-aside-local
```

- A refused code is one message whatever the cause (mistyped, expired, used, replaced);
  the hub's log (`~/amoeba-hub/state/logs/hub/hub.log`) says which, as `cause=...` on
  the `join_refused` line. Run `amoeba hub invite <machine>` again for a new code.
- If a join fails after the code was accepted, the message says the code was used:
  run `amoeba hub invite <machine>` for a new one. `amoeba hub machines` shows a
  waiting code as `code: until <time>`.

- The hub starts with an empty store. Joining does not copy local data up.
  `--set-aside-local` renames the local store to
  `amoeba.sqlite3.set-aside-<UTC stamp>` and stops using it. Without the flag,
  `join` refuses while a local store exists.
- Join when nothing is open locally (messages, questions, requests) and no pipeline run
  is using Amoeba on that machine. The run would otherwise write to two stores.
- After joining, register each checkout again on the hub with `amoeba add` in it.
- `amoeba leave` undoes a join: it removes the client file and puts the set-aside store
  back. It makes no hub call, so it works while the hub is down.

`docker exec amoeba-hub-1 amoeba hub machines` lists the joined machines, when each last
called, and whether its door version is behind or ahead of the hub's.

The container is named `amoeba-hub-1` (`name: amoeba` in `compose.yaml`), and
`docker exec` works from any directory. For a shell in it:
`docker exec -it amoeba-hub-1 bash`. A hub set up before 0.2.18 has no `name:` line and
its container is `amoeba-hub-hub-1`; to rename it, run `docker compose down` in
`~/amoeba-hub`, add `name: amoeba` as the first line of `compose.yaml`, then
`docker compose up -d`.

## Upgrading

```bash
git pull
python3 scripts/hub_setup.py --host <same host>
```

Running the script again rebuilds the image from the new commit and restarts the hub on
it. Every existing file is kept. The hub takes a backup before it migrates its store.

Release 270 added a required key to `hub.yaml`. Before you rebuild, add
`invite_minutes: 10` (how long a join code waits; any number above 0) to
`~/amoeba-hub/config/hub.yaml`. A hub started without it does not start: it prints
`error: HubConfigError: <path>/hub.yaml: invite_minutes: Field required` (see it
with `docker compose logs` in `~/amoeba-hub`) and exits. The same
release also changes `join` and `adopt`: they take the hub's address, `--id <machine>`
and a code from `amoeba hub invite`, and a hub older than this release cannot be
joined by code, so upgrade the hub first.

When a release changes the door version, a client and a hub on different door versions
refuse each other's calls, and the refusal says which side to upgrade. Upgrade the hub
and every joined machine (`uv tool install --upgrade amoeba-ai`) together.

## Backups and restore

The hub takes a timed backup into `~/amoeba-hub/backups` every `backup_hours` and keeps
`backups_kept` of each kind. `docker exec amoeba-hub-1 amoeba hub backup` takes one now.
For more safety, put `backups/` on another disk by changing its line under `volumes:`
in `compose.yaml`.

To restore, follow the steps in the comments at the top of `docker/compose.example.yaml`.
They come down to one hand-run start with `--from-backup`, with the service stopped.
Never put that flag in `compose.yaml`.

## When the hub does not start

- `cd ~/amoeba-hub && docker compose logs hub`. A start-up failure is one stderr line
  that names the file and the key or the cause. A `hub.yaml` problem lists every bad key
  in one pass.
- `restart: always` restarts a hub that fails to start, so a bad config shows as a
  restart loop. Fix the file, then run `docker compose up -d`.
- A client that cannot connect gets `HubUnreachableError`. Check the firewall, and check
  that `address` in `hub.yaml` is reachable from that client.
- The hub's own rotating log is `~/amoeba-hub/state/logs/hub/hub.log`.
