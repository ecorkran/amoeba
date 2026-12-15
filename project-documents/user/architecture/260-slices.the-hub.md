---
docType: slice-plan
layer: project
project: amoeba
parent: user/architecture/260-arch.the-hub.md
archIndex: 260
component: the-hub
audience: [human, ai]
description: Slice plan for Amoeba initiative 260. The hub process, its door and machines; then members known by name across machines; then the work that needs local files, run through the hub; then sessions across machines; then adoption, the command that moves a machine's store to an empty hub; then hub basics, which set a hub up and keep it current; then one switch between the two ways and the 228 state move deleted; then members in several programs; and, at any point, the start gate, readable status and list output, joining by a typed code, and the user's words on record.
dateCreated: 20261120
dateUpdated: 20261215
status: complete
---

# Slice Plan: The Hub

## Parent Document

`260-arch.the-hub.md`

## Planning Context

Architecture-level. Initiatives 100 to 240 left a store, operations with two doors (CLI and MCP), an MCP server with push and presence, and waking, all on one machine. This plan puts the store behind one always-up process and makes every machine a client. Four things shape it:

- **The PM's install keeps working on its local store until he runs `amoeba adopt` (264).** Which way a machine runs is decided on every call by one thing: whether it has a client file (architecture, "How the build gets there"). The PM's laptop has none until he adopts it. A machine with no hub never has one, and that way stays (architecture, amended 20261127). Every slice is proven with fixtures: one hub and two client homes with different machine names on one computer.
- **Each slice widens what the door serves.** With a client file, an operation the door does not serve yet fails and says so. 260 serves the operations that name no member, 261 the ones that do, 262 the ones that need local files, 263 the session's own calls.
- **Schema changes reach the local store at each release.** Each is an ordinary migration. The release's last step runs `scripts/update_live.py update`, which backs up the live store and config first; `scripts/update_live.py restore` is the restore path. Adoption in 264 copies a store that is already at the current schema.
- **The largest risk is third.** Pulling `handle_pause` and the resume apart needs machines and named members first, so it cannot go earlier.

Slice numbers are execution order. The first slice takes the plan's index (260).

## Foundation Work

1. [x] **(260) Hub and Door** — The hub process, the door, and machines.
   - **The process.** `amoeba hub serve` in a container, with the image definition and an example `hub.yaml` shipped. `hub.yaml` holds `bind`, the port, the `address` clients are told (both added by the slice design), `backup_dir`, `backup_hours`, `backups_kept` and the log limits, each required with no default in code; a missing or bad key stops the start and names it. Store work runs in a worker thread on its own connection per request.
   - **Certificate.** Made at first start in the state directory, with an end date that is never a limit. `cryptography` becomes a direct dependency.
   - **Machines.** A migration adds machines (name, token hash, last-called time, client version), the owner, and the owner on every record. The local store gets one machine standing for the install. `amoeba hub invite` (a new machine, or a new token for an existing one), `amoeba hub machines`, `amoeba hub rm-machine` (ends the token and removes the machine's session rows; later slices add what else it must end).
   - **The client.** `amoeba join <line>` fetches the certificate, checks it against the fingerprint in the line and saves it; `--address` changes only the address; a machine with a local store is refused unless `--set-aside-local`. `amoeba leave` removes the client file and puts a set-aside store back (added by the slice design, so the joined state has an exit). The client file holds the address, machine name and token, with owner-only permissions. The client trusts only the saved certificate, checked while the connection is set up. The mode is decided on every call, and with a client file no local store is opened or created.
   - **The door.** HTTPS with JSON. The machine comes from the token. Every call carries a client-made id; a writing call's result is kept in the call's own transaction under the machine and the id, returned to a repeat, and deleted by the sweep after its fixed lifetime. The connect, read and retry times are constants shared by client and hub. Outcomes are done, refused and unknown. The door version is checked on every call.
   - **Served.** The operations that name no member: `decisions`, `mark_read`, `dismiss`, `retract`, `standing`, `withdraw`. Every other operation, called with a client file, fails and says the door does not serve it yet.
   - **Backups and log.** Timed backups (only when the newest is older than `backup_hours`), backups before a migration in their own rotation, each holding the store, certificate and key. `amoeba hub backup`, and `amoeba hub serve --from-backup`. The log rotates by size with a keep count, and refused calls are lines in it.

   **Value:** Architectural enablement. There is a hub that stays up, that a second machine can join, and that already gives both machines the same decisions list and standing answers.
   **Success Criteria:**
   - A fixture hub with two client homes: `standing` set from one is read by `decisions` and `standing` from the other.
   - A hub with the wrong certificate never receives a token. A call with no token, a bad token or a removed machine's token is refused and logged.
   - A writing call repeated with the same id returns the first result and applies once, including when the hub is killed between the commit and the reply. The same id from another machine does not return it.
   - A hub that is down gives an error naming its address after the retry time. With no client file, the same command runs on the local store as before, and every existing test still passes.
   - A client with a different door version refuses and prints both versions and the upgrade command.
   - A hub restarted in a loop takes no new timed backup. A hub started with `--from-backup` on another state directory accepts the same clients with no new invite.
   - `rm-machine` and a re-invite each end the old token at once.
   - The load test runs many clients calling while others write, and asserts a bound on call time.
   - The hub's log and its backups each stay inside their keep counts.
   - The release's live update (`scripts/update_live.py update`) backs up the live store and config before it migrates the store. The slice tests the migration against a fixture store at the previous schema, and the restore path is in the slice notes.

   **Dependencies:** 240 (complete).
   **Interfaces:** Provides the hub process, the door and its call rules, machines and tokens, the client file and the per-call mode switch, the owner, and backups. Every later slice serves more operations through this door.
   **Risk Level:** High. It is new network code, a new always-up process and the access control everything else trusts.
   **Relative Effort:** 5

## Feature Slices (in implementation order)

2. [x] **(261) Members by Name** — A member is known by a name on every machine.
   - **Schema.** A migration adds the member's name (unique) and its `origin`, and checkouts: a machine, that machine's Context Forge project id, the path, and the wake command, which moves here from the member's settings.
   - **Naming the members that exist.** The first call after the upgrade asks `cf` once for every member and records its name, checkout path and `origin`. A member `cf` no longer knows keeps its id as its name. Of two members with the same Context Forge name, the first registered gets it and the other keeps its id. Every other call runs this first if it has not run. `list` shows a member still named by its id.
   - **`add`.** It sends the checkout's `origin`, reduced to host and path. It looks for the `origin` first, then the name, with the four outcomes in the architecture. `--name` sets or changes the name. A wake command is accepted only for a checkout on the calling machine.
   - **`rm <name>`** works from any machine and directory, and cancels the member's open requests as `member_removed`.
   - **Lookup.** The caller is the member for the token's machine and the directory's Context Forge project id. A recipient is found by name in the store, with no `cf` call.
   - **Registration is cut down** to adding a checkout, setting a member's or a checkout's settings, and removing. The code that resolved other members through `cf` is deleted.
   - **Served.** `add`, `rm`, `inbox`, `reply`, `cancel`, `changes`, `report_release`, `send` for a recipient with no wake to start, and `list` and `status`, for which the client sends its machine's Squadron run listing. `rm-machine` now also removes the machine's checkouts.

   **Value:** User value. An agent on one machine can send a request to a repo and an agent in that repo on another machine reads it at its next `inbox`.
   **Success Criteria:**
   - The 240 three-repo chain runs between two fixture machines through the hub, by polling.
   - `add` on a second machine attaches to the member with the same `origin` when the SSH form is used on one and the HTTPS form on the other, and when the member was renamed.
   - `add` of a different repo under a taken name is refused with both remotes shown. A second checkout of a repo with no `origin` is refused and says why.
   - A wake command for another machine's checkout is refused.
   - Existing members are named on the first call after the upgrade, including the unknown-project case and the name clash, and no call ever sees an unnamed member.
   - `rm <name>` removes a member that has no checkout left.
   - Agents in two worktrees and on two machines of one repo read the same inbox, and the first `accept` wins.
   - With no client file, every existing behavior still passes on the local store, with recipients found in the store.
   - The release's live update (`scripts/update_live.py update`) backs up the live store and config before it migrates the store. The slice tests the migration against a fixture store at the previous schema, and the restore path is in the slice notes.

   **Dependencies:** 260.
   **Interfaces:** Provides member names, checkouts, the `origin` rule and both lookups. 262 uses checkouts to decide which machine work belongs to. 263 uses the caller lookup for a session's member.
   **Risk Level:** Medium. It changes the key every table refers to and deletes a large part of registration.
   **Relative Effort:** 4

3. [x] **(262) Local Work Through the Hub** — The commands that need local files run on their machine and make their store steps as hub calls.
   - **Two checks first,** from the architecture's note under Anticipated Slices: list every transaction in the pause path and the answering settle that runs a check or reads a local value inside it (`settle_answered` is the known case), and every store function that takes the current time from its caller or sweep that compares a client's time with a store time. The design states how each one moves before anything is split.
   - **`handle_pause`, the answering run's store reads and its settle, and the sweeps** become client-run with hub steps. The answer limit is applied on the hub. Settings come from the hub with the first call.
   - **`answer` and the resume.** The answer is recorded on the hub. The resume gets a real claim: taken only when the started mark is empty, or older than the resume's bound with no outcome. The bound allows for the network retry time. A refused resume is not handed out again.
   - **Waking.** `send` checks presence across machines and the wake goes to a checkout with a wake command. The wake wrapper's store steps are hub calls.
   - **Work that belongs to a machine.** Every hub reply carries a flag that this machine has work waiting. A client that sees it makes one claim call and starts the work detached: a resume, a `handle-pause` for a held question whose request ended, or a wake. On the same machine as the cause, the work starts in that call, as today. `answer`, `send` and `list` name the machine being waited on and when it last called.
   - **Unknown.** A command that runs by itself stops at the step that got no reply and logs it. Its claim runs out and the work is handed out again.
   - **The hub's clock.** No hub call takes the time from the client. A run's paused time is only an identifier.
   - **Clean-up of local files** runs on each machine on today's trigger and asks the hub which runs are open.
   - **`rm-machine`** now also closes the machine's open questions as `machine_removed`, marks answers waiting to be resumed there as not delivered, and ends a wake running there.
   - **Served.** `answer`, `handle_pause`, `send` with waking, and the internal wake command.

   **Value:** User value. A run paused on one machine can be answered from another and resumes on its own machine; a request can wake a repo on the machine that has it.
   **Success Criteria:**
   - A fixture pipeline paused on machine A and answered from machine B resumes on A at A's next call, and `answer` on B names A.
   - Three clients on one machine see the work flag at once: the resume starts once. The same for a held question and for a wake.
   - A claim whose reply was lost is handed out again after its limit, and not before. A resume that is slow to record its outcome because the hub was stopped and restarted is not started a second time.
   - A refused resume is not retried by later calls, and is retried by a new `answer`.
   - The hub is stopped in the middle of a `handle-pause`: the command stops and logs it, and the next call from that machine starts it again from what the store holds.
   - The 242 hold-and-release fixture and the 244 waking fixture pass between two fixture machines.
   - A request whose only wakeable checkout is on a machine that is not calling waits, `send` and `list` say which machine, and the request still expires.
   - Two answering runs settling at once cannot both pass the answer limit.
   - A client whose clock is an hour off changes no expiry, age or claim.
   - `rm-machine` leaves no question, answer or wake that still names the machine as pending.
   - Each machine's scratch and logs are still cleaned past `prune_after_days`.
   - With no client file, every existing pause, resume and wake test still passes on the local store.

   **Dependencies:** 260, 261.
   **Interfaces:** Provides the work flag and the claim call, the resume claim, and the hub steps of the pause path. 263's tick carries the work flag. 320 later replaces the answering run that uses these steps.
   **Risk Level:** High. It is the largest refactor, it resumes real runs, and it is where one piece of work could start twice.
   **Relative Effort:** 5

4. [x] **(263) Sessions Across Machines** — `amoeba-mcp` becomes a client.
   - **One tick.** Every `notify_poll_seconds`, one hub call reads the member's highest delivery number and refreshes the session row when a heartbeat is due. Its reply carries the work flag. Ticks run one after another, off the event loop, and do not retry.
   - **The directory.** A migration adds the client version and door version to a session row, the door version to a machine, and each machine's last reported runs (260 already added the machine, because its `rm-machine` removes a machine's sessions). `list` and `status` show who is working where, on which machine, and which sessions and machines are behind the hub's door version. Stale rows are judged on the hub's clock.
   - **Tools.** Every MCP tool goes through the door. The check that an `answer` fits inside the MCP call deadline runs on the hub with the network times added. The wake command field is never sent from MCP.
   - **Runs on other machines** show in `list` and `status` as last reported, with the machine named.
   - Channel events, the pinned handshake and the `inbox` rule are unchanged from 241.

   **Value:** User value. A session on one machine is told about mail sent from another within a tick, and `list` shows every session on every machine.
   **Success Criteria:**
   - The 241 live test passes with the request sent from a second fixture machine.
   - A session on each of two fixture machines appears in `list` from either, with its machine. A killed one reads as gone after `session_stale_seconds` on the hub's clock.
   - With the hub stopped, ticks do not pile up, tools return the error naming the hub, and push resumes at the first tick after it returns.
   - A session whose `amoeba-mcp` has an older door version gets the upgrade message from its tools, and `list` shows it as behind.
   - A tick's reply with the work flag set starts that machine's waiting resume.
   - The load test from 260 is extended to many ticking sessions with CLI calls writing, and asserts no tick is starved.
   - With no client file, the 241 tests still pass on the local store.

   **Dependencies:** 260, 261, 262.
   **Interfaces:** Provides the session rows of joined machines, which 262's cross-machine presence check reads, and the session directory. Consumes the work flag.
   **Risk Level:** Medium. The research-preview channel feature is unchanged; what is new is that every tick is a network call.
   **Relative Effort:** 2

## Migration Work

Slices 264, 265 and 266 were one slice, 264, until 20261127. Its design ran to 12 decisions and its task breakdown to 19 sections, and it was split before any code was written. On the same day the PM kept the no-hub way for a machine that is not joined (architecture, "One code path, run in two places"), which removed the reason the old 264 had to adopt the laptop inside a release. On 20261129 the PM cut 264 and 265 down again: adoption loads into an empty hub only, and the release through the hub became hub basics. Each of the three can be released by itself.

5. [x] **(264) Adoption** — `amoeba adopt` copies a machine's local store and config into an empty hub and joins the machine.
   - **`amoeba adopt <join line>`:** the checks, the config, the copy under the local store's write lock, the load with row counts, and the switch with the mark. It is run by the PM, once, when the hub is up; no release runs it. It loads into an empty hub and nothing else.
   - **The hub's side.** Migration 015 (the adoption row and the closed mark's reason), `adopt_begin`, the upload on its own route, and the load that replaces the hub's store in one step under a loading mark.
   - **`amoeba hub empty`** empties a hub that holds records, after a backup, keeping its machines and certificate. It is the way on from an adoption that reached the hub and was cut off before the laptop switched.
   - **A store that was handed over** stays at its path, marked, and takes no writes. Nothing is backed up or copied aside, because nothing is deleted. `amoeba leave` clears the mark and puts the machine back on that store, as 260's `leave` already does for a marked store. `join` and `join --set-aside-local` are not changed.
   - **The hub's config.** `config.yaml` arrives from the laptop and replaces the empty hub's. The laptop's own file stays where it is, and is read again after `leave`.
   - **The stand-in hook on a joined machine** reads the PM's standing answers through the door. Today it opens the local store, which a joined machine does not have.
   - **Documents.** `docs/cli-contract.md` and `docs/store-contract.md` get the new commands, errors and columns.

   **Value:** User value. The PM's decisions, messages and standing answers become one store on every machine he works on, by one command, with a way back that is one command.
   **Success Criteria:**
   - A fixture laptop store with members, questions, requests, standing answers and wakes is adopted, and every record table's row count matches on the hub.
   - Adoption never waits on a local session. It is refused when the hub holds any record (sessions, reported runs and kept call results do not count), before the laptop's store is opened.
   - A command that was waiting on the store when it was handed over fails its write naming the hub.
   - A lost reply to the upload is finished by the client's own retry, with one copy of the data on the hub. An adoption killed after the hub loaded is refused when run again, and goes through after `amoeba hub empty --yes`.
   - `hub empty` changes nothing without `--yes`, takes a backup first, and keeps every machine's token working.
   - `leave` puts the machine back on its own store, with every record it held at adoption.
   - `adopt` never creates a store, and no command deletes a laptop's store.
   - The stand-in hook reads the hub's standing answers on a joined machine.
   - A machine that never runs `adopt` works exactly as before.

   **Dependencies:** 260, 261, 262, 263.
   **Interfaces:** Provides `amoeba adopt`, `amoeba hub empty` and the adopted mark's reason. 265's set-up page names the two commands.
   **Risk Level:** High. It is the code that moves the PM's live store, and the load replaces a store that is being served.
   **Relative Effort:** 3

6. [x] **(265) Hub Basics** — A hub is set up and updated with three commands, and every machine can see its version.
   - **`amoeba hub init --address HOST:PORT --backup-dir DIR`** (both needed on a first run only; the backups directory has no default and belongs on another disk) writes a hub directory: `hub.yaml`, `config.yaml` from the starter config, a `compose.yaml` and a `Dockerfile`. Run again it keeps the two config files, adds the keys a release requires to both (`hub.yaml` included: a hub whose `hub.yaml` lacked `invite_minutes` did not start after slice 270), and writes the new version into `compose.yaml`.
   - **`hub init` replaces `scripts/hub_setup.py`** (PM, 20261208). The script, built on 20261130 as a stopgap, builds the image from a checkout on the hub machine. It, its tests (`tests/scripts/test_hub_setup.py`) and `docker/compose.example.yaml` are deleted in this slice. A hub directory the script made (`~/amoeba-hub`; the PM's first hub was set up with it on 20261201) is taken over by `hub init` run in it: both config files, the state and the backups are kept, the compose project keeps the name `amoeba` so the container is still `amoeba-hub-1`, and the design says what happens to directories the script's image owned as uid 1000.
   - **The image** installs `amoeba-ai` from PyPI at the version of the `amoeba` that ran `hub init`, so the hub machine needs no checkout. Updating a hub is `uv tool install --force amoeba-ai` (the upgrade command the product prints everywhere), `amoeba hub init`, `docker compose up -d --build`.
   - **The hub's version.** `hello` returns it, and `amoeba --version` on a joined machine prints it on a second line, or says the hub is not reachable.
   - **`scripts/update_live.py` on a joined machine** installs the client and checks it, takes no store backup, and says when the hub is on another version. On a machine that is not joined it does what it does today. Release 0.3.2 (20261207) already made the script's read-back work on a joined machine; the design starts from the script as it is now.
   - **Documents.** `docs/hub-setup.md` exists since 20261130, written around the script. It is rewritten around `hub init`: start, join, adopt, see what runs where, update, go back, move, undo, taking over a hub the script made, and that one machine needs none of it. Joining is by one-time code (slice 270): `amoeba hub invite <machine>` prints the join command and a code, and there is no join line.
   - **A run against Docker** on the laptop, with a client joined through the laptop's LAN address.

   **Value:** User value. Setting a hub up and keeping it current takes no checkout, no script and no hand-written file.
   **Design status.** The design of 20261129 predated the set-up script, join by code and the 0.3.2 live-update fix. It was revised to this entry on 20261208. The image has one tag, `amoeba-hub`, and the version is its build argument in `compose.yaml`.
   **Success Criteria:**
   - `hub init` run in a hub directory the script made keeps its config, state and backups, and the hub starts on the released image with its machines still joined.
   - `scripts/hub_setup.py`, its tests and `docker/compose.example.yaml` are gone, and nothing names them but the set-up page's take-over section, the changelog's past entries and the planning documents.
   - `hub init` in an empty directory writes a hub that `docker compose up -d --build` starts, serving on the address's port.
   - A second `hub init` keeps both config files, adds a missing config key and writes the new version.
   - `amoeba --version` prints one line when not joined and the hub's version, or why it has none, when joined, with exit 0.
   - The live update on a joined fixture machine installs, checks and puts the previous version back when the check fails. On a machine that is not joined its existing tests pass unchanged.
   - The run against Docker passes with the client still joined after the hub was rebuilt and restarted.

   **Dependencies:** 260, 261, 262, 263, 264, 270.
   **Interfaces:** Provides `hub init`, which every later slice that adds a config key relies on to reach a hub, and `hub_version` in `hello`.
   **Risk Level:** Low. It writes files and adds one field; it changes no store and no existing call.
   **Relative Effort:** 2

7. [x] **(266) One Switch** — One function decides which way a call goes, and the 228 state move is deleted.
   - **The switch.** Whether a machine is joined is asked in one place. Today it is repeated as file-exists tests and type checks in six modules.
   - **Deleting.** The 228 state move, which is finished on the PM's install, with a message for a machine that still has state under `~/.config`. The local opener moves out of the state-move module. Code that only tests still call.
   - **Import rule.** `Store.open` is called in two modules only: the hub's opener and the local opener.
   - **Documents.** `docs/store-contract.md` loses its pre-228 section, and `docs/cli-contract.md` and `docs/mcp-server.md` say plainly what a machine with no hub does.

   **Value:** Developer value. 267 and 300 add an operation or a step in one place, and nothing has to remember which way it is running on.
   **Success Criteria:**
   - A client file that appears or goes away between two calls changes the way at the next call, in a session, a hook and a detached run alike, tested through the one function.
   - No test or source file names a deleted module or function.
   - Every existing test of the local way and of the door passes with its assertions unchanged.

   **Dependencies:** 260, 261, 262, 263. It does not need 264 or 265 and can be built before them.
   **Interfaces:** Provides the one switch and the local opener's new home.
   **Risk Level:** Low. It deletes finished code and moves a decision into one function; no behavior changes.
   **Relative Effort:** 2

## Feature Slices After Adoption

8. [x] **(267) Members in Several Programs** — A member can be in more than one program at once. Added by the PM 20261120: a repo that two programs both depend on (the agent kit is the first) has to be a member of both.
   - **Schema.** A migration adds a membership table keyed by member and program, fills it with one row per member from today's `program_id` column, and drops the column. Rules, authorize lists and checkouts stay on the member. Dependency pairs already name their program; the pairs table is rebuilt so its foreign keys point at the membership table and its key includes the program, so two repos that share two programs can depend on each other in each (slice design, D2).
   - **`add --program ID`** on a member that is already registered adds that program to it. It no longer moves the member and no longer refuses with `member_of_other_program`. The program must exist: an unknown one is refused with the known ids, so a typo makes no program (slice design, D4). `add` with no `--program` on a registered member changes no membership.
   - **`rm NAME --program ID`** takes the member out of that one program and deletes its pairs there. `rm NAME` with no `--program` removes the member from every program, as removal does today. Leaving the last program is removing the member.
   - **A command that works on one program** (`--depends-on`, `--pair`, `--concept`) uses the member's program when it has one. For a member in several it needs `--program`, and without it is refused with the member's programs listed. `rm --pair` with no `--program` means the program the pair is in, and needs `--program` only when the pair is in several (slice design, D4).
   - **Reads follow every membership.** `send` to a program reaches its other members, and the sender must be in it. `changes` and release notes cover the pairs in every program the member is in. A standing answer with reach `program` applies to a member in that program. An answering run reads the concept and sources of every program the member is in.
   - **Views.** `list` and `status` show a member under each of its programs, and `list members` shows all of them on the member's line. `--program` narrows as today.
   - **Documents.** `docs/store-contract.md`, `docs/cli-contract.md` and `docs/program-rules.md` are brought in line.

   **Value:** User value. One repo can serve two programs, and each program's members can message it and see its releases.
   **Success Criteria:**
   - A fixture member added to a second program appears in both in `list`, and a note sent to either program reaches it once.
   - A member in two programs sees a release report from a provider in each through `changes`.
   - A standing answer with reach `program` applies to a member in two programs when the question is in either, and one for a third program does not.
   - `rm NAME --program ID` leaves the member, its inbox and its other program untouched. Removing its last program removes the member and cancels its open requests as `member_removed`.
   - `--depends-on` with no `--program` on a member in two programs is refused and lists both.
   - After the migration every member has exactly the membership it had, with the row count checked, and the hub's before-migration backup path is in the slice notes.
   - No code reads a program from the member row.

   **Dependencies:** 260, 261, 266; 263 and 264 for its two-machine and adoption tests; 269 for the tables it changes.
   **Interfaces:** Provides membership as its own record. 320's stand-in reads a member's programs from it. Results that gave a member's one program give a list, so the door version is raised (slice design, D7 and D8).
   **Risk Level:** Low. It is wide (about 45 source files, listed in the slice design) but mechanical. The migration is an ordinary one: the hub runs it at its start, and a machine that is not joined runs it on its next command.
   **Relative Effort:** 3

9. [x] **(268) Start Gate** — In an agent session, only the user's own words start work. Added by the PM 20261129, after the stand-in answered a question with "go" and a pipeline was started that he had not asked for.
   - **The rule.** Starting work is running a start command: `sq run`, `sq review` and `cf build` as shipped. Resuming is not starting: `sq run --resume` and every read-only command stay free. The list and its free flags are fixed in code; changing it is a code change.
   - **The marker.** When the stand-in keeps a session going at the end of a turn, it records for that session that the turn is continuing on the stand-in's word. The user's next message ends it: the check reads the session's transcript for a newer message of the user's own. No hook does the clearing, because the hook that fires on a user's message also fires for a finished background task (slice design, D1 and D2).
   - **The check.** A hook that runs before a session's shell command refuses a start command while the marker is set. The refusal says that starting work takes the user's own words and tells the agent to end its turn. It is a yes or no from the marker and the list; no model is asked.
   - **The stand-in's part.** It stays on, so that questions inside work already under way do not reach the user. Its prompt says it cannot grant a start. When the agent's closing message asks whether to start something, the stand-in says nothing and the turn ends with the offer standing.
   - **Pronouns.** The stand-in's and the gate's texts say "the user", not "the PM", "he" or "his".
   - **Set-up.** The gate's hook entry is pasted into `~/.claude/settings.json` beside the stand-in's, once per machine; the docs give the entry. No install command.
   - **State.** The marker is one small file per session in the state directory. It stops counting at the user's next message and is deleted by the next start command; a session that never runs one leaves a file the existing prune removes after `prune_after_days`.

   **Value:** User value. A session does the thing the user said and stops; it cannot roll into a pipeline, a review or a build on a hook's guess. The stand-in keeps answering what is only a question.
   **Success Criteria:**
   - With the marker set, `sq run p56 264` from the session is refused with the gate's message, and `sq run --resume <id>` and `cf status` run.
   - After the user's next message, the same start command runs.
   - A closing message that asks to start something gets no stand-in text, and the turn ends.
   - A closing message that asks a question inside work under way is still answered by the stand-in.
   - The stand-in's and the gate's texts say "the user", never "the PM", "he" or "his".
   - A session with no marker, and a machine where the stand-in is off, behave exactly as before.

   **Dependencies:** None in this plan. It builds on the turn-end hook (built 20261121). 264 changes how that hook reads standing answers; the two do not overlap and either can go first.
   **Interfaces:** Provides the marker and the start-command list. 320's stand-in is held to the same rule: its answers settle questions and never start work.
   **Risk Level:** Low. It adds a refusal on a short list of commands, and only on turns the stand-in continued.
   **Relative Effort:** 2

10. [x] **(269) Readable Status and List** — `status` and `list` print aligned tables the way `cf` does, say what they cover, and stop waiting on other tools one at a time. Added by the PM 20261130, after `amoeba status` and `amoeba list` in a member checkout each took about four seconds and printed the same hard-to-read block. Closes `ecorkran/amoeba#44` and `ecorkran/amoeba#40`.
   - **Tables.** Every section whose rows share fields prints a header, a rule and one aligned row per item, modelled on `cf list slices`: live sessions, requests, runs on other machines, and the `list members`, `list programs`, `list dependencies` and `list standing` views. Paths are shortened with `~`. A value that is the same on every row (default rules) is said once under the table. Status marks and color follow `cf`, and color is off when output is not a terminal.
   - **Scope is named.** The **Here** line stays first. Each section title says what it covers: one program by id, or every program. A reader never has to know the scope rule to tell which sessions they are looking at.
   - **Behind the hub folds in.** A session's client version is a column in the sessions table, marked when it is behind the hub's door. The separate section becomes one line under the table giving the upgrade command and the restart. Unplaced runs stay one line with the count and the command that lists them, `amoeba status --all`.
   - **Bare `list` is a list.** `amoeba list` with no subject prints the members table for the scope. "What needs you" belongs to `status` alone, and so do the sweeps and the run report that bare `list` used to make. `list --all` keeps adding what settled recently, as a table. Each unplaced run and the other runs, which `list --all` used to print, move to `status --all` (slice design, D6).
   - **Speed.** `status` makes its `sq` and `cf` calls at the same time where one does not need another's answer, and makes no `cf` call whose answer another call already gave. The run-directory lookups need the `sq` listing first, so the time is the listing plus one lookup (slice design, D7). Bare `list` no longer calls `sq`. Measured 20261130 in a member checkout: 3.5s, of which one `sq runs list --json` call is 1.4s, seven `cf` calls are 1.2s and Amoeba's imports are 0.3s. Squadron's own start-up time (1.3s for `sq --version`) is Squadron's to change and is not part of this slice.
   - **Help.** `amoeba --help` and every subcommand's `--help` follow `cf --help`: a usage line, a one-line description, an options block, and one aligned line per command.
   - **JSON.** `-j/--json` output is unchanged for every command except bare `list`, whose result becomes the members view. Because that reply changes, the door version is raised. Exit codes are unchanged.
   - **Documents.** `docs/cli-contract.md` is brought in line.

   **Value:** User value. One look at `status` or `list` tells the user what is live and what needs them, and `status` comes back in about two thirds of the time; what is left is Squadron's own start-up.
   **Success Criteria:**
   - `amoeba status` in a fixture member checkout prints the Here line, then sections whose titles name the program, with sessions in one aligned table that has a client version column.
   - A fixture session on an older door version is marked in that column, and one line under the table gives the upgrade command. No **Behind the hub** section is printed.
   - `amoeba list` with no subject prints the members table, and `amoeba list members`, `programs`, `dependencies` and `standing` each print one row per item under a header.
   - With fixture `sq` and `cf` executables that each sleep a fixed time, `status` finishes in about the `sq` time plus one `cf` time, not the sum, and the count of `cf` calls is asserted.
   - A call that fails or times out is reported as it is today while the others still finish.
   - `-j` output of `status` and of every `list` subject is byte-for-byte what it was before the slice.
   - Piped output carries no color codes.
   - `amoeba --help` and each subcommand's help match the `cf` layout.

   **Dependencies:** 263 (the sessions and behind-the-hub sections it reshapes). None of 264 to 267. 267 adds a programs column to the members table; whichever of the two is built second makes that change.
   **Interfaces:** Changes the text output of `status` and `list`, the JSON of bare `list` and the door version. Nothing else reads either.
   **Risk Level:** Low. Rendering and call order change; the store, the door and the operations' results do not.
   **Relative Effort:** 3

11. [x] **(270) Join by Code** — A machine joins a hub with the hub's address, its own name and a short one-time code typed by hand, and the join line is deleted. Added by the PM 20261201, after the first real hub (hammerhead) printed a join line that could not be typed on the machine that needed it: the line is an address, a certificate fingerprint and a token, and it only moves by copy and paste. Rewritten by the PM 20261202: the line serves no case the code does not, on a LAN or wider (a hub reached across a WAN needs a VPN or a forwarded port either way, and then an address and a code work the same), so it goes rather than staying as a second path.
   - **The code.** `amoeba hub invite <machine>` prints the address to type (`address` in `hub.yaml`), a short code made of letters and digits that are hard to misread, in groups, and the time it stops working; `--json` gives the same three. A code is good for one join and for a short time set in `hub.yaml`. `scripts/hub_setup.py` prints the address and a code for each `--invite`.
   - **Joining.** `amoeba join <address> --id <machine>` asks for the code, or takes it with `--code`. The address may leave out the port. The end state is the one `join` reaches today: a client file with the address, the pinned certificate and the machine's token. `--set-aside-local` and every refusal of today's `join` apply unchanged.
   - **Adopting.** `amoeba adopt <address> --id <machine>` takes the code the same way, then runs 264's checks, upload and load unchanged. A refusal after the exchange (`hub_not_empty`, `schema_differs`, a failed upload) has spent the code: the client keeps no client file and its message says to run `amoeba hub invite` again.
   - **The exchange.** The client fetches the hub's certificate, as today's `join` does, and proves it knows the code without sending it, with the certificate it saw inside the proof. The hub checks the proof against its own certificate and answers with its own proof and the machine's token. A machine in the middle shows a different certificate, so its proof fails; a hub that does not know the code cannot answer. The token and the fingerprint never pass through a person.
   - **Every way a code ends.** It is used; it expires; it is given wrong a fixed number of times; or a new `invite` for the same machine replaces it. After any of these the client's message says to run `amoeba hub invite` again. `amoeba hub machines` shows a machine that has a code waiting and when it expires. Expired codes are deleted by the hub when it next looks at them, so none pile up.
   - **The join line goes.** No command takes or prints one: the line forms of `join` and `adopt` and `invite`'s line output are deleted, with `amoeba.wire.join_line` and its tests. The hub fixture, the two-machine fixture and their helpers join by code, reading it from `invite --json`. Machines already joined keep their client files and are not touched.
   - **The door.** The exchange is one new call a machine may make before it has a token. It is an added call, so the door version is not raised (amended 20261202 by the slice design: the architecture's door rule, and the criterion below that a client joined before the upgrade is still served). It answers nothing about the hub's records to a caller without the code.
   - **Documents.** `docs/cli-contract.md`, `docs/config-contract.md`, `docs/hub-setup.md` and `hub.yaml.example` are brought in line; the runbook's joining and adopting sections use the code, and no document mentions a join line.

   **Value:** User value. A hub on another machine can be joined, or adopted into, by reading eight or so characters off one screen and typing them on another. Today it cannot be joined at all without a shared clipboard or ssh.
   **Success Criteria:**
   - In the two-machine fixture, `hub invite` on the hub and `join <address> --id <machine> --code <code>` on a client leave the client joined, and its next call is served.
   - `adopt <address> --id <machine> --code <code>` into an empty fixture hub copies the store and joins the machine, as 264's tests do today. Into a hub that is not empty it is refused, the client keeps no client file, and a second try with the same code is refused with a message naming `amoeba hub invite`.
   - The code is accepted with or without its group separators and in either letter case.
   - A wrong code is refused and changes nothing on the client. After the fixed number of wrong tries the right code is refused too, and the message names `amoeba hub invite`.
   - A code used once is refused the second time. A code past its time is refused. A second `invite` for the machine ends the first code.
   - A fixture that answers with a different certificate from the hub's is refused by the hub's check, and the client keeps no client file and no certificate.
   - The token and the fingerprint appear in no output of `invite`, `join`, `adopt` or `scripts/hub_setup.py`.
   - `amoeba.wire.join_line` is gone, and a search of `src/`, `scripts/` and `docs/` finds no join line.
   - A fixture client joined before the upgrade still has its next call served after it.
   - `hub machines` shows the waiting code's expiry, and no longer shows it after the join.

   **Dependencies:** 260 (the door, machines, `join`, `invite`) and 264 (`adopt`). None of 265 to 269.
   **Interfaces:** Changes `amoeba join`, `amoeba adopt`, `amoeba hub invite` (text and JSON), `amoeba hub machines`, `hub.yaml` and the output of `scripts/hub_setup.py`. Deletes the join line. Finding hubs on the network is not in this slice; it is `ecorkran/amoeba#54`.
   **Risk Level:** Medium. It adds the one call the hub answers before a machine has a token.
   **Relative Effort:** 3

12. [x] **(271) The User's Words on Record** — What the user types, or answers in a question dialog (PM, 20261214), is recorded on the hub as he gives it, and a session that passes his decision on gives the record's number, so the session that receives it reads his words itself. Added by the PM 20261212, after a day of sessions refusing decisions he had already given: one session held a change he had approved until he repeated the yes in its own window, and this session twice refused to pass on a verdict he had asked for. Every agent is told to doubt a hook or a peer that says "the user approved this", and has nothing to check the claim against, so each falls back to the user typing in its own window.
   - **The record.** A hook on the user's message runs a CLI-only command that stores the message through the door: its text cut to a fixed length, the machine, the session, the repo, the time, and the end of what the agent said just before it (the question the message answers). No model is asked. The hook that fires on a user's message also fires for a finished background task (268, D1 and D2), so the command records only the user's own words, told apart the way 268 tells them: by the entry's origin in the session's transcript. That entry is written after the hook returns, so the command starts a detached child that waits a few seconds for it, and returns at once (amended 20261214 by the slice design, D1 and D2).
   - **Looking it up.** `amoeba said <number>` prints one record: his words, the question before them, where and when. `amoeba said` with no number lists the recent ones written from the caller's project on this machine, with their numbers, and `--session <id>` lists one session's, so a session that is about to pass a decision on can find it (amended 20261214 by the slice design, D4: a command does not reliably know which session ran it). Both are operations, so they are MCP tools as well, with the same result.
   - **Passing it on.** A request or note takes the number (`amoeba send --said <number>`) and `inbox` shows the record with it. A message sent another way carries the number in its text. When the stand-in's decision rests on one of the user's messages it names the number, and the hook adds his words in full with the command that shows them, as 0.3.8 does for a standing answer.
   - **What the rules say.** Amoeba's MCP server instructions and this repo's rules say that a passed-on decision whose record the session has read is the user's decision, and that a session checks the record instead of asking him again. A claim with no number, or a number whose record says something else, is still only a claim.
   - **Proof, never precedent.** Nothing reads these records to answer a question. They are not decisions or standing answers, they appear in neither list, and no answering run is shown them. A record that disagrees with an older one changes nothing, because nothing consults the older one.
   - **How a record ends.** Each record is deleted a fixed number of days after it is written (a config key, with no built-in default), by the hub at its next call, and by a machine with no hub when it next writes or looks one up. A record that is looked up after that answers that it has expired (amended 20261214 by the slice design, D5: nothing is kept of a deleted record, so no day is given).
   - **A machine that is not joined** stores the records in its own store, by the same code.
   - **When the hub cannot be reached,** the command makes one try with the tick's time limit and writes one line to the log. The user's message is never held, because the hook command only starts a detached child. That message has no record, `amoeba status` warns that a recording failed, and a session that needs the record says so in its relay.
   - **Set-up.** `amoeba init` adds the hook beside the stand-in's (the gate was removed on 20261207), and removes it with `--remove-hooks`.
   - **Documents.** `docs/cli-contract.md`, `docs/store-contract.md` and `docs/config-contract.md` get the command, the table and the key.

   **Value:** User value. The user says a thing once. A session that hears it from another session or from the stand-in can check it in one call and act, so his answer stops being asked for again in every window.
   **Success Criteria:**
   - In the two-machine fixture, a message typed in a session on one machine is shown by `amoeba said <number>` on the other, with the question before it.
   - A finished background task's notification, and a message the stand-in wrote, produce no record.
   - `amoeba send --said <number>` delivers a request whose `inbox` entry shows the user's words; a number with no record is rejected and nothing is sent.
   - A stand-in decision that names a message ends with that message quoted in full, its number and `amoeba said <number>`.
   - A record older than the configured days is deleted at the hub's next call, and looking it up says it expired.
   - With the fixture hub stopped, the command makes one call with the tick's time limit, the user's message is not held, and one log line says no record was made.
   - No answering run's prompt, and neither `decisions` nor `list standing`, contains a record.
   - A live test: a fixture session is sent a relayed decision with a record number, and it reads the record and does the work without ending its turn on a question to the user. The same relay with no number is the control: there the work is not done.

   **Dependencies:** 260 (the door), 263 (sessions as clients), 264 (the store's table list), 265 (`hub init` adds the config key), 267 (door version 6 and the send code as it left it) and 268 (telling the user's own words from other hook firings). Not 266 (amended 20261214 by the slice design).
   **Interfaces:** Adds the `said` operation (CLI and MCP), one table and its migration, one config key, one hook entry and `--said` on `send`. The request and note views inside the results of `send`, `reply`, `cancel` and `inbox` gain a key that a version 6 client cannot read, so the door version is raised to 7 (amended 20261214 by the slice design, D10). The stand-in's verdict gains the number of the message it rests on.
   **Risk Level:** Medium. A hook now runs on every message the user types, so it has to be fast and can never hold a message up; and whether sessions act on a checked record is only shown by the live test.
   **Relative Effort:** 3

## Implementation Order

`260 → 261 → 262 → 263 → 264 → 265 → 266 → 267`. `268` and `269` need none of the unbuilt ones and can be built at any point. `270` needs only 260 and 264, both built, and can be built at any point. `271` needs 260, 263, 264, 265, 267 and 268, all built, and is next (PM, 20261212).

- **Dependencies.** Each slice needs the ones before it. 261 needs machines for checkouts. 262 needs checkouts to know which machine work belongs to. 263 carries 262's work flag. 264 needs every operation served through the door, so that a machine works the moment it is joined. 265 needs `adopt` and `hub empty` for its set-up page. 266 needs only 263 and can move earlier. 267 is last so it is written once, against the one switch.
- **Risk.** 260 is first because everything trusts its access control. 262 is as early as its dependencies allow.

## Notes

- **Fixtures, not real use.** No slice waits on the PM using the hub. The two-machine fixture is one hub and two client homes on one computer.
- **Dated facts.** The Context Forge id format was read 20261120. 261 re-checks it, and 263 re-checks the Claude Code channel facts from 241.
- **Numbers in earlier documents.** The designs and reviews of 260 to 263 say "264" for everything the old slice 264 held, and "265" for members in several programs. Read "264 deletes the local-store way" as superseded (the way is kept, 266 tidies it), 264's release and hub scripts as dropped (265 is hub basics, and emptying a hub is `amoeba hub empty` in 264), and their "265" as 267.
- **380 is next (PM, 20261215).** This plan is finished. Waking a repo with no machine awake needs runs on the hub from a clone; 300, which held that runner, is retired, and it belongs to 400's agent host.

## Future Work

Living backlog; entries may be added during slice design, task breakdown, or implementation.
