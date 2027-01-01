---
docType: reference
layer: project
project: amoeba
audience: [human, ai]
description: Runbook for hosting the Amoeba hub with `amoeba hub init` and Docker. Covers starting a hub, joining machines, updating, opening the page with `amoeba view`, going back a version, backups and restore, moving the hub, taking over a hub the old set-up script made, and what to check when the hub does not start.
dateCreated: 20261130
dateUpdated: 20261228
status: complete
---

# Hosting the hub

The hub is one container that serves Amoeba's store to every joined machine. The file
formats are in `config-contract.md` ("The hub and the client"), and the commands are in
`cli-contract.md` ("The hub and joined machines").

## Whether you need one

One machine needs no hub and nothing on this page: `amoeba init` is enough. A hub is
for sharing one store between machines.

## What is stored about you

**What you type in a Claude Code session on a set-up machine is stored on the hub.** Every
message you type there, and every answer you give in a question dialog, is kept as a
numbered record that any joined machine can read with `amoeba said`. The agent's words
just before it are kept with it.

- Each message is cut to 4,000 characters, the agent's words to their last 2,000.
- A record is kept until the first call after its keep time, `said_keep_days` days (30 in
  the example `config.yaml`). It stays in the hub's backups until they rotate.
- Nothing deletes one record early. A secret pasted into a message stays until then.
- A session that was already open when a machine was upgraded to this release records
  nothing until you restart it.
- A store set aside by `join` or `adopt` keeps the records it held, and nothing deletes
  them while it is aside: they go when `amoeba leave` puts it back and they expire, or
  when you delete the file.
- To stop recording on a machine, run `amoeba init --remove-hooks` there. This also
  removes the stand-in. The next `amoeba init` turns both back on.

**Each question an agent ends its turn on is stored as a case.** It holds the agent's
closing message, what Amoeba decided or why it left the question to you, the standing
answer and the words of yours it rested on, what the judge looked up, the model, its cost and its time, and, when
your next message in that session closed it, that message. `amoeba activity --kind case`
lists them from any joined machine, and `amoeba decisions` the ones Amoeba decided.

- The agent's closing message is cut to 12,000 characters, the judge's text and each of
  your messages to 4,000.
- A case waits for you `case_open_days` days (7 in the starter config), then closes by
  itself. It is deleted `case_keep_days` days after it opened (180), at the next call
  that sweeps. It stays in the hub's backups until they rotate.
- **What the judge looked up can hold text of your repos.** For each look-up the case has
  what was asked and the first 2,000 characters of the answer: lines of a file, a commit, an
  issue or a pull request, at most 20 of them. Any joined machine can read them, with the
  case. Files that git ignores, and files whose names say that they hold a secret, are never
  read. A secret in a file that git does not ignore can be.
- The words of yours copied into a case, and what was looked up, stay as long as the case, also when
  `said_keep_days` is shorter. Nothing deletes one case early.
- `stand_in_decides: false` in the hub's `config.yaml` stops the deciding on every
  machine: no model is called and no turn is sent back. The questions are still recorded,
  for you. Taking the hooks out stops the recording too.

On a machine with no hub the records and the cases are in its local store. A record is
deleted at the next record or `amoeba said` after its keep time, and a case at the next
record or case.

## Start a hub

The host needs Docker with the compose plugin and [uv](https://docs.astral.sh/uv/). On
Ubuntu, Docker is `sudo apt install docker.io docker-compose-v2`, then
`sudo usermod -aG docker $USER`, then log out and back in. No checkout of Amoeba is
needed.

```bash
uv tool install amoeba-ai
amoeba hub init --address <host:port> --backup-dir <dir>
cd ~/amoeba-hub && docker compose up -d --build
docker exec amoeba-hub-1 amoeba hub invite <machine>
```

- `--address` is the name or IP the other machines use to reach this host, with the port,
  as `host:port` (8443 is the usual port). It goes into every join command, so use one
  every machine can resolve. That port is the one the host publishes.
- `--backup-dir` is where the hub's backups go. Put it on another disk than
  `~/amoeba-hub`: a backup on the disk it protects is lost with it. `hub init` makes
  the directory itself, and only when its parent exists, so a disk that is not mounted
  never gets a stand-in on the system disk.
- Run `hub init` as the user who is to own the hub's files, without `sudo`. The
  container runs as that user.
- Open the port if a firewall is on: `sudo ufw allow <port>/tcp`.
- `answer_model` and `check_model` in `~/amoeba-hub/config/config.yaml` are
  placeholders. Set them to Squadron model aliases, then run `docker compose restart`
  in `~/amoeba-hub`. `amoeba adopt` (below) replaces that file with a machine's own.
- The hub is built from a released install of Amoeba. A development build's version is
  not on PyPI, and the image build fails naming it.

`hub init` writes `~/amoeba-hub` and starts nothing:

| Path | What it is |
|---|---|
| `config/hub.yaml`, `config/config.yaml` | Yours to edit. `hub init` keeps them and adds the keys a release adds |
| `compose.yaml`, `Dockerfile`, `.dockerignore` | Written again by every `hub init`; do not edit them |
| `state/` | The store, the certificate, machines and tokens, and the log |

The container is named `amoeba-hub-1`, and `docker exec` works from any directory. Its
entry point is `amoeba hub serve`. For a shell in it:
`docker exec -it amoeba-hub-1 bash`.

The hub's directories are deliberately not `~/.config/amoeba` or
`~/.local/state/amoeba`. A config home that holds `hub.yaml` is a hub home, and
ordinary `amoeba` commands refuse to run there.

## Join a machine

A machine joins with a one-time code. To make one, or a new one for a machine whose
token was lost or whose code ended (the machine's old token and any earlier code stop
working at once):

```bash
docker exec amoeba-hub-1 amoeba hub invite <machine>
```

It prints four lines: the machine, the command to run on it, the code (for example
`K7QM-3XRT`) and when it ends. The code is good for one join, `invite_minutes` minutes
(10 in the example `hub.yaml`), and five wrong tries. It is not a credential once used:
the machine's token is made at the join and saved in its client file, so the code can
be said aloud or sent in a message. On the machine joining, run the printed command,
type the code at the `code:` prompt (or pass `--code`), then run `amoeba add` in each
repo:

```bash
amoeba join <address> --id <machine> --set-aside-local
```

- A refused code is one message whatever the cause (mistyped, expired, used, replaced);
  the hub's log (`~/amoeba-hub/state/logs/hub/hub.log`) says which, as `cause=...` on
  the `join_refused` line. Run `amoeba hub invite <machine>` again for a new code.
  An accepted join is logged too, as `joined ... machine=<machine>`.
- If a join fails after the code was accepted, the message says the code was used:
  run `amoeba hub invite <machine>` for a new one. `amoeba hub list` shows a
  waiting code as `code: until <time>`.
- Joining does not copy local data up. `--set-aside-local` renames the local store to
  `amoeba.sqlite3.set-aside-<UTC stamp>` and stops using it. Without the flag, `join`
  refuses while a local store exists.
- Join when nothing is open locally (messages, questions, requests) and no pipeline run
  is using Amoeba on that machine. The run would otherwise write to two stores.

## Bring an existing store

To start the hub with one machine's records instead of an empty store, adopt them in
place of `join`, with a code from `amoeba hub invite`:

```bash
amoeba adopt <address> --id <machine>
```

The hub must hold no record. `adopt` hands the machine's store to the hub and
**replaces the hub's `config.yaml`** with that machine's. The other machines then
`join`.

## See what runs where

```bash
amoeba --version                                   # this machine, then the hub it joined
docker exec amoeba-hub-1 amoeba hub list           # each machine, its version, when it last called
amoeba list machines                               # from any machine: each one, its version, last call
amoeba status                                      # what is waiting and running, on every machine
```

## Open the page

`amoeba view` signs a browser in to a page of your machines and live sessions. Run it
on any joined machine:

```bash
amoeba view
```

It prints a link, when the link ends (five minutes), and the hub's certificate
fingerprint, and opens the link in the machine's browser. The link works once, for one
browser; if it was opened already or has ended, the page says to run `amoeba view`
again. Over `ssh`, or with `--no-open`, the link is only printed: open it on any device
that can reach the hub. The page then stays signed in for `view_sign_in_hours` (in the
hub's `config.yaml`, 72 to start with), reads every five seconds while its tab is
showing, and says so when it cannot reach the hub.

**Needs you**, at the top of the page, is everything that waits on you, on every machine:
each question a run asked, each session that waits on you, each answer a run did not take, and
each run that stopped where a command must start it again. Answer or dismiss a question
there. The answer is recorded at once, and the machine that holds the run hands it over at
its next call; the page says when that machine last called. For a stopped run the page
shows the command and the machine to run it on. `amoeba needs-you` is the same list in a
terminal. A message of yours whose session ended before it answered is there too, until
you send it to another session of that repo or drop it.

**Activity**, at the top of the page, is what happened in every repo and on every machine,
newest first: messages, answers, releases, sessions' reports, wakes, what you typed and
the cases: each question an agent ended its turn on, and what Amoeba decided.
Narrow it by program, member, machine or kind, and open a line for its whole record. The
answers and the decided cases since you last marked them read are apart, above the list,
until you mark them; that moves the markers `amoeba decisions` starts from. `amoeba activity` is the same
list in a terminal.

**What Amoeba knows**, at the top of the page, is how Amoeba is set up: each program, its
members and what they depend on, and each member's checkouts on every machine with the
rules files Amoeba reads there, by name, size and date. Below them are the standing
answers and the machines. A rules file that cannot be found is said with the reason, and
so is a member with no checkout. The files are the committed ones on the branch named.
Each machine reports them about every `machine_report_seconds` while a session or an
`amoeba` command runs on it, and never sends their text. `amoeba list rules` is the same
in a terminal.

The page opens on the board: a card for each live session, by program and machine or by
state, with the sessions waiting on you first. A card opens that session's own page: what
it reported, what you typed or chose there, and the questions and runs of its checkout.
Each has its own address, so a reload, the back button and a bookmark lead to it, from a
browser that is signed in.

**Write to a session** in the box on its page. The message goes to that session and to no
other, and your words are kept as what you type in its window is: `amoeba said <number>`
gives them, with the source `page`. The agent is told, reads the message when its turn
ends, and its answer shows under the message. The page says before you send when that
session cannot be told, so that it reads the message only when it next looks. Cancel a
message while it is open. One that is not answered ends after `request_open_ttl_hours`, or
when its session ends: then it is under "Needs you", and nothing sends it again but you.
A session that is behind has no box. No command and no tool writes to a session this way.
That is no guard against a program that runs `amoeba view` and signs in with its link: what
it writes is recorded as your words.

**The first time, the browser warns** that the connection is not private: the hub's
certificate is its own, not one a browser trusts. Open the browser's certificate
details and compare the SHA-256 fingerprint with the one `amoeba view` printed:

- **Chrome:** Advanced, then "View Certificate"; it is under "SHA-256 Fingerprints",
  "Certificate".
- **Safari:** Show Details, then "view the certificate", then Details; it is under
  "Fingerprints", "SHA-256".

The digits are what must match. `amoeba view` prints them as upper-case pairs joined by
colons; Safari separates the pairs with spaces, and Chrome shows lower-case digits with
no separators. If they are the same, accept the warning (Chrome: Advanced, then Proceed;
Safari: Show Details, then "visit this website", then Visit Website). The link still
signs you in after the warning. **If the fingerprint differs, do not accept it**, and
check the address in the link. The certificate has no expiry, but a browser may ask again
after a while; compare again.

**A phone or a tablet** takes the same link and shows the same warning. Send the link to
it or type it: the link is spent only by the page that loads, not by a preview or by a
browser that stopped at the warning, so it still works in another browser until it ends.
A browser that gives no way past the warning cannot open the page. Chrome and Safari on
a Mac and Safari on an iPad gave their ordinary way past it; no browser tried gave none.
The hub's certificate cannot change without breaking every joined machine's pin, so use
another browser.

**A machine with no hub** serves the same page on `127.0.0.1` until Ctrl-C, over plain
`http` and so with no warning. It shows that machine's own store.

**Sign everything out.** `amoeba view --sign-out-all` on any joined machine ends every
browser's sign-in and every unused link, and prints how many sign-ins it ended.

- **A lost laptop:** run `amoeba view --sign-out-all` from another joined machine, then
  end the lost machine's token with `docker exec amoeba-hub-1 amoeba hub rm <machine>`.
- **After a restore** (see "Backups and restore"): a sign-in that was made after the
  backup was taken is back until its end time, so run `amoeba view --sign-out-all`.

**Do not run an untrusted HTTPS service on the hub's host.** A browser sends a site's
cookies to every port of the same name, so another service on that host could receive the
page's cookie. The cookie's path, `Secure` and `HttpOnly` limit this; they do not remove
it.

## Update

The hub first, then each machine. On the hub host:

```bash
uv tool install --upgrade amoeba-ai
amoeba hub init
cd ~/amoeba-hub && docker compose up -d --build
```

Run the last two one after the other. When a release adds a config key (`said_keep_days`
is one), `hub init` adds it while the old hub is still running, and that hub refuses every call that needs the
config, naming the key, until `up` has replaced it. The hub takes a backup before it
migrates its store.

Then on each machine:

```bash
uv tool install --upgrade amoeba-ai
amoeba init
```

`amoeba init` writes the hooks the release added; until then `amoeba status` warns that
they are out of date. Restart open agent sessions there: a session from before the
upgrade is listed as `behind` and reports nothing of what it is doing. When a release changes the door version, a client
and a hub on different door versions refuse each other's calls, and the refusal says
which side to upgrade.

**Why the hub goes first:** a newer machine may send what an older hub does not know. The
release that added the board of sessions is one: its hooks send `conversation` with each
report, and an older hub refuses the whole report. The door version does not change, so
what that machine could do before still works. Until the hub is upgraded, that machine's
sessions show no new state, `amoeba session` is refused there, and `amoeba status` there
warns of reports that `failed`. Upgrading the hub ends it, with nothing to do on the
machine; the warning goes 24 hours after the last one that failed.

**The release that added "Needs you" changes the door version and adds a config key**,
`machine_report_seconds`. Take the steps above in the same order: the hub first, where
`amoeba hub init` adds the key and the start migrates the store, then each machine, then
restart the open sessions on it. Between the hub's upgrade and a machine's:

- Every call from that machine is refused, and the refusal says to upgrade it: its
  commands, its sessions' reports and its runs' answers. Its sessions show as behind, and
  its runs as it last reported them.
- An answer you give on the page for a run there is recorded. The machine hands it to
  the run at its first call after its own upgrade.
- A machine upgraded before the hub is refused too, and is told to upgrade the hub.

On a machine with no hub `amoeba init` adds the key; until then every command that reads
the config fails and names it.

**The release that added "Activity"** changes neither the door version, the config nor the
hooks. Its first start on the hub adds indexes to the store and changes no record. The
hub still goes first: a machine upgraded before it is told, by `amoeba activity`, that
the hub does not serve `activity`, and everything else there works as before. Upgrading the hub
ends it.

**The release that added "What Amoeba knows"** changes neither the door version, the config
nor the hooks. Its first start on the hub adds a table and a column to the store and
changes no record.
The hub still goes first. A machine upgraded before it reports its runs as before but no
rules files: the older hub refuses that part, and the refusal is in `<logs>/report-machine/`
on that machine (`<logs>` is `~/.local/state/amoeba/logs`). Upgrading the hub ends it. Until
a machine is upgraded itself, the page says "Not reported yet" for its checkouts.

**The release that added writing to a session** changes the door version, and neither the
config nor the hooks. The hub goes first, and its first start migrates the store. Then
upgrade each machine, and restart the open sessions on it. Between the hub's upgrade and a
machine's, every call from that machine is refused, as above. An open message to a session that
has not been restarted ends when that session next calls the hub: it comes to "Needs you",
since that session would never read it. Restart the session, then send the message again
from there. A machine upgraded before the hub is refused, and is told to upgrade the hub.
When one release brings this together with "Activity" or "What Amoeba knows", go by this
paragraph.

**The release that added cases** changes the door version and adds five config keys:
`judge_model`, `judge_turn_seconds`, `stand_in_decides`, `case_open_days` and
`case_keep_days`. The hub goes first: `amoeba hub init` adds the keys, and the first start
migrates the store. Then upgrade each machine **at once**, run `amoeba init` there, and
restart the open sessions on it. Between the hub's upgrade and a machine's:

- Every call from that machine is refused, as above.
- Its stand-in still decides, without your standing answers, because it cannot read
  them. It records no case: what it decided is only in `<logs>/stand-in/` on that machine,
  and those files are pruned by age once it is upgraded. That is why the machines
  should not wait.

A machine upgraded before the hub is refused too, and its stand-in decides nothing. From
this release on that holds whenever the hub cannot be reached: the agent's question
comes to you, and the session shows `amoeba stand-in: decided nothing:` with the reason.
On a machine with no hub `amoeba init` adds the keys; until then every command that reads
the config fails and names them.

**The release that lets the judge look things up** changes the door version, adds the
config keys `judge_runtime` and `judge_max_cost_usd`, and migrates the store (028 adds a
column to the cases and changes no record). The hub goes first: `amoeba hub init` adds the
keys, and the first start migrates. Then upgrade each machine **at once**, run
`amoeba init` there, and restart the open sessions on it. Until a machine is upgraded, every
call from it is refused, as above. A machine whose release has cases then decides nothing:
a question an agent ends its turn on comes to you, and no case is kept of it. One from
before cases goes on deciding, as the paragraph above says. The judge uses the `git`, `gh`,
`cf` and `sq` of the machine the session is on. One that is missing or not signed in stops
nothing: what it would have told is unknown.

**The release that checks each decision** changes the door version to 13, adds the config key
`judge_check_model`, and migrates the store (029 rebuilds the table of cases with two more
columns and three more reasons, and keeps every row). `judge_turn_seconds` may no longer be
under 30: set a lower one to 30 or more first, or the config is refused. The hub goes first: `amoeba hub init` adds the key, and the first start migrates. Then upgrade each
machine **at once**, run `amoeba init` there, and restart the open sessions on it. Until a
machine is upgraded, every call from it is refused, as above, and it decides nothing: a
question an agent ends its turn on comes to you, and no case is kept of it.

**The release that lists each question under "Needs you"** changes the door version to 14 and
migrates the store (030 rebuilds the tables of cases and of messages, adds columns to both,
and keeps every row). It adds no config key and changes no hook. The hub goes first: its
first start migrates, and leaves a backup from before it. Then upgrade each machine **at
once** and restart the open sessions on it. Between the hub's upgrade and a machine's:

- Every call from that machine is refused, as above, and it decides nothing: a question an
  agent ends its turn on comes to you, and no case is kept of it.
- A case that came from it before is listed on the hub, with the agent's own line as its
  question and no recommendation. You can answer it. A session there is not told while it
  runs the older release: the page says so by the question, and `amoeba answer` when you
  answer.

When one release brings this together with the three before it, do the steps once:
`amoeba hub init` adds the keys of those three, and each machine still needs its
`amoeba init`. To go back, see "Go back a version": this release had a migration.

**The release that carries on with an initiative** changes the door version to 15 and
migrates the store (031 adds the table of mandates and that of their steps, rebuilds the
table of cases with one more column, and keeps every row). It adds no config key and changes
no hook. The hub goes first: its first start migrates, and leaves a backup from before it.
Then upgrade each machine **at once** and restart the open sessions on it. Until a machine is
upgraded, every call from it is refused, as above: it decides nothing, and no session there
can carry on with anything. On the page, a session that was not restarted cannot be told to
either, and the form says so.

`stand_in_decides: false` in the hub's config stops the steps on every machine, and the
deciding with them. The page and `amoeba list mandates` then say so. To go back, see "Go back
a version": this release had a migration.

Each rebuild leaves the previous image untagged. `docker image prune -f` removes it,
**with every other untagged image on the machine**.

## Go back a version

`<old>` must be this release or later: an older release has no `hub init`. (To leave a
hub taken over from the old set-up script, see "Take over" below.)

**First, when `<old>` has no `report-turn` hook (0.5.4 and older), take the hooks out on
each machine, before you install the older release there:**

```bash
amoeba init --remove-hooks
uv tool install --force amoeba-ai==<old>
amoeba init                                        # writes the older release's own hooks
```

An older `amoeba` does not know `report-turn` and exits 2, which Claude Code takes as
"block this prompt". If you installed the older release first, every prompt is blocked,
and its `amoeba init` cannot take the hook out: install this release again, then run the
three commands above in order.

On the hub host:

```bash
uv tool install --force amoeba-ai==<old>
amoeba hub init
cd ~/amoeba-hub
```

Then one of two endings. A release that migrated the store left a backup, stamped with
the time of that update, under `pre-migration/` in the backups directory.

**The newer release had no migration:**

```bash
docker compose up -d --build
```

**It had one.** The older hub refuses a migrated store, and under `restart: always`
would restart in a loop, so do not start it on that store:

```bash
docker compose build
docker compose stop
mv state/amoeba.sqlite3 ../amoeba.sqlite3.from-newer
docker compose run --rm --service-ports hub --from-backup /backups/pre-migration/<stamp>
# when it prints its serving line, stop it (Ctrl-C)
docker compose up -d
```

What the newer hub recorded after that backup is not in it, **the answers you gave since
then included**: a run that was already resumed with one goes on, and one that was not waits
for its answer again. The messages you wrote to sessions since then are lost with their
answers and the record of your words. An agent that has read one keeps what it read. The
cases since then are lost as well: an agent that was sent back with a decision goes on
with it, and nothing lists it any more. A case from before the backup is open again,
whatever you answered since, and that answer allows nothing any more. Mandates
given since the backup are gone, so no session is given a next step for one; a run that a
step started goes on. Tell the session again once you have upgraded: it reads the plan as it
is then. When the newer
release also added a config key, the older hub does not start and names the key: delete
that line.
The release that added the page added `view_sign_in_hours`, the one that added
session reports added `session_silent_seconds`, the one that added "Needs you" added
`machine_report_seconds`, the one that added cases added `judge_model`,
`judge_turn_seconds`, `stand_in_decides`, `case_open_days` and `case_keep_days`, the one
that lets the judge look things up added `judge_runtime` and `judge_max_cost_usd`, and the one
that checks each decision added `judge_check_model`: delete each that `<old>` does not know
from the hub's `config.yaml` (`~/amoeba-hub/config/config.yaml`). A joined machine's own config is not
touched.

**A machine with no hub** has one way back: `scripts/update_live.py restore` puts back
the config and the store from the backup its `update` took, without the key a newer
release added and without the answers given since. Take the hooks out first
there too, as above. A machine upgraded another
way has no such backup and stays on the newer release, as after any release that
migrates the store.

## Backups and restore

The hub takes a timed backup every `backup_hours` and keeps `backups_kept` of each
kind. `docker exec amoeba-hub-1 amoeba hub backup` takes one now. To move the backups to
another disk, run `amoeba hub init --backup-dir <dir>`, then
`docker compose up -d` in `~/amoeba-hub`.

A restore is one start, run by hand, with the service stopped. A restore refuses a
working hub, so the store is moved out of `state/` first. In `~/amoeba-hub`:

```bash
docker compose stop
mv state/amoeba.sqlite3 ../amoeba.sqlite3.before-restore
docker compose run --rm --service-ports hub --from-backup /backups/timed/<stamp>
# when it prints its serving line, stop it (Ctrl-C)
docker compose up -d
```

Never put `--from-backup` in `compose.yaml`.

## Move the hub, or change its address

On the old host, `docker compose down` in `~/amoeba-hub`. Copy `~/amoeba-hub` and the
backups directory to the new host, then there:

```bash
uv tool install amoeba-ai
amoeba hub init --address <new-host:port>       # add --backup-dir <dir> if its path differs
cd ~/amoeba-hub && docker compose up -d --build
```

On each machine: `amoeba join --address <new-host:port>`. The certificate and tokens
moved with `state/`, so no machine needs a new code. To change only the address, run the
same `hub init` and `up` where the hub is.

## Take over a hub the old set-up script made

Releases before this one set the hub up with a script run from a checkout of the
repository. `hub init` takes that `~/amoeba-hub` over: the configs, the store, the
backups and every machine's join are kept.

**`compose.yaml` is replaced.** Only its backups directory is carried over; anything
else you changed in that file is lost.

On the hub host, in this order:

```bash
cd ~/amoeba-hub && docker compose down --rmi all
uv tool install --upgrade amoeba-ai
amoeba hub init
cd ~/amoeba-hub && docker compose up -d --build
```

The script's container ran as uid 1000. If your uid is another one, `hub init` writes
nothing and prints the commands that hand the directories to you; run them. Keep the
checkout until the new hub prints its serving line (`docker compose logs hub`): it is
the way back.

**To go back to the script's hub:**

1. `docker compose down --rmi all` in `~/amoeba-hub`.
2. Delete `~/amoeba-hub/compose.yaml`.
3. If the take-over changed the owner of the directories, give them back:
   `sudo chown -R 1000:1000` on `config`, `state` and the backups directory.
4. Run the set-up script from a checkout of `v0.3.4` again, with the same host. It keeps
   every file that exists and starts its own hub on the untouched store.

A `hub.yaml` key the checkout's hub does not know is named when it starts; delete that
line.

## Undo

- On a machine: `amoeba leave` removes the client file and puts a set-aside or adopted
  store back. It makes no hub call, so it works while the hub is down.
- On the hub: `docker exec amoeba-hub-1 amoeba hub empty` says what it would delete,
  and `--yes` deletes the records after a backup. Machines and tokens stay.
  `docker exec amoeba-hub-1 amoeba hub rm <machine>` removes one machine.
- The whole hub: `docker compose down --rmi all` in `~/amoeba-hub`, then delete
  `~/amoeba-hub` and the backups directory.

## When the hub does not start

- `cd ~/amoeba-hub && docker compose logs hub`. A start-up failure is one stderr line
  that names the file and the key or the cause. A `hub.yaml` problem lists every bad key
  in one pass.
- `restart: always` restarts a hub that fails to start, so a bad config shows as a
  restart loop. Fix the file, then run `docker compose up -d`.
- **The port is taken:** `docker compose up` fails naming the port. Run
  `amoeba hub init --address <host:other-port>`, then start again.
- **The hub cannot use a file** (for the store, `cannot use store at <path>: ...`): the
  directories probably belong to another user. In this order, with your own uid and gid
  (`id -u`, `id -g`):

  ```bash
  docker compose down                      # in ~/amoeba-hub
  sudo chown -R <uid>:<gid> <dirs>         # config, state and the backups directory
  amoeba hub init
  ```

  then `docker compose up -d --build`.
- A client that cannot connect gets `HubUnreachableError`. Check the firewall, and check
  that `address` in `hub.yaml` is reachable from that client.
- The hub's own rotating log is `~/amoeba-hub/state/logs/hub/hub.log`.
