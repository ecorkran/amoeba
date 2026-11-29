---
docType: slice-design
slice: adoption
project: amoeba
parent: user/architecture/260-slices.the-hub.md
dependencies:
- 260
- 261
- 262
- 263
interfaces:
- 265
- 300
dateCreated: 20261120
dateUpdated: 20261127
status: not_started
---

# Slice Design: adoption

This design replaces the 264 design of 20261120, which also held the release through the hub (now 265) and the deletion of the local-store way (dropped: the way is kept, and 266 tidies it). It was cut down on 20261127, when the PM kept the no-hub way for a machine that is not joined. Decision numbers here are new; the old design and its reviews are in git history.

## Overview

`amoeba adopt <join line>` copies a machine's local store and config to an empty hub and joins the machine, in one command that is safe to run again.

- The PM runs it once, on the laptop, when the hub is up. No release runs it.
- The store that was handed over stays at its path, marked, and takes no writes. `amoeba leave` puts the machine back on it.
- A machine that never runs `adopt` is not changed by this slice.

## Value

User value. The PM's decisions, messages and sessions become one store that every machine he works on reads and writes, and the way back is one command.

## Technical Scope

Included:

- `amoeba adopt`, and the three hub calls behind it: the check, the upload and the config write.
- Migration 015: the `adoption` row and the closed mark's reason.
- The load on the hub, which replaces a store that is being served, under a loading mark.
- What `amoeba leave` does for an adopted store, and the handover lock.
- The stand-in hook reading standing answers through `wiring.invoke`, so it works on a joined machine.
- The entries for these in `docs/cli-contract.md` and `docs/store-contract.md`.

Excluded:

- The release script on a joined machine, the hub scripts, `amoeba hub add-config-keys` and `docs/hub-setup.md` (265).
- Tidying the two ways and deleting the 228 state move (266).
- Any change to `amoeba join` or `join --set-aside-local`. They stay as 260 built them.
- Merging two stores. `adopt` loads into an empty hub only.
- A command that deletes a handed-over store. The store is one file, it is the copy to go back to, and `leave` is its exit.

## Dependencies

### Prerequisites

- Slices 260 to 263, complete. After 263 every operation and every entry point is served through the door (263 D14), so a machine works the moment it is joined.
- No new package.

### Interfaces Required

- 260: the join line, the certificate fetch and `hello` of `join` (D4), `client.call`, `handle_call`, the closed mark and the check of it in every write transaction, `open_hub_store`, which never creates a store (D12), the hub-home check (D1, D2), `put_back` in `store/set_aside.py`, which `leave` runs, the in-process hub helper and `tests/hub_fixture.py`.
- 261: `operations.naming.name_members`, which the local opener runs on every open.
- 262: the fix that gives old question and wake rows the `local` machine (262 D14), which the local opener also runs.
- 263: the heartbeat test inside `LIVE_SESSION` in `store/sql_sessions.py`, which this slice names `FRESH_HEARTBEAT` (D2), and the session row's `door_version` (263 D13).

## Architecture

### Component Structure

| Package | Modules | Change |
|---|---|---|
| `amoeba.store` | `schema/015_adoption.sql`, `adoption` (new) | The `adoption` row. `STORE_TABLES`, the one list of table names, with the row counts and the content digest built from it (D1, D3). |
| | `handover` (new) | The handover lock, and the read-only read of a store's adoption id and mark (D5). |
| | `store`, `sql_machines`, `machines`, `set_aside`, `vocabulary` | The closed mark gets a reason, and its refusal a text for each (D4, D5). |
| | `sql_sessions` | `FRESH_HEARTBEAT` (D2). |
| `amoeba.operations` | `adopt_local` (new) | The laptop's side of adoption: the checks, the lock, the copy, the mark. |
| `amoeba.hub` | `adoption` (new), `upload` (new) | The check, the load and the config write; the upload route. |
| | `app`, `calls`, `call_work`, `serve` | The route is added. The two JSON calls are dispatched. A loading mark left by a crash is cleared at start (D4). |
| `amoeba.wire` | `protocol`, `times` | `ADOPT_CALLS`, the upload path, the three header names, four refusal codes, `ADOPT_UPLOAD_SECONDS`, `UPLOAD_IDLE_SECONDS`. |
| `amoeba.client` | `adopt` (new) | The upload. |
| `amoeba` (wiring) | `wiring_adopt` (new), `wiring_door` | `wiring_adopt` builds the steps of `adopt`. `leave` takes the handover lock and deletes a left-over copy. |
| `amoeba.cli` | `adopt_command` (new), `join_command`, `parser`, `main`, `stand_in_command` | `adopt`. `leave`'s output. The stand-in hook reads through `wiring.invoke`. |

### Data Flow

`amoeba adopt <line>` on the laptop, against an empty hub. This is the full flow, row 7 of D1.

1. **Reach the hub.** Parse the line, fetch and check the certificate, and call `hello` (260 D4, steps 3 and 4). `hello` gives the machine's name.
2. **Ask the hub.** `adopt_check` carries the laptop's adoption id, if it has one, and the store's schema version. The hub answers `empty` or `holds_this`, or refuses (D3). This is the early refusal, made before anything on the laptop is written. The id and the mark are read on a read-only connection, and a missing table means none (D5).
3. **Read the config.** Load the local `config.yaml` with the config loader. A file that is missing or does not load stops `adopt` here, before anything is written. A missing file's message names `amoeba init`, which writes one.
4. **Open.** Test that the store file exists, then open it with the local opener, as any command on this machine does. Refuse a store that holds more than the `local` machine, and one with an unnamed member (D2). List the sessions to restart (D2). Write the adoption id if the store has none, and commit.
5. **Lock, count, copy.** Take the store's write lock on one connection and hold it. Count the rows of every table outside `HUB_OWN_TABLES` (D3). On a second, read-only connection, copy the store with SQLite's backup call to `<state home>/adoption-copy.sqlite3`, mode `0600`, and work out the copy's content digest (D1). Tried on 20261120 with Python 3.13.7 and SQLite 3.50.4: the second connection copies every committed row while the first holds the lock, and a backup from the lock-holding connection itself does not return. A test pins the first.
6. **Load.** Call `adopt_check` again, now with the digest, and the hub says whether to load (D1). If so, upload the copy with its SHA-256 and the counts. The hub prepares it and makes it the hub's store (D4).
7. **Config.** `adopt_config` sends the text of the local `config.yaml`. The hub validates it and writes it, or keeps the one it has and says so (D3).
8. **Switch.** In the transaction that holds the lock, write the closed mark naming the hub, with the reason `handed_over`, and commit. That one commit sets the mark and releases the lock. Then write the client file, delete the copy, and print the result.

A failure at any step before 8 rolls the lock's transaction back and deletes the copy. Nothing on the laptop has changed except the adoption id and the saved certificate, the machine is still running on its own store, and the same command is run again.

That covers the laptop's own files too. A copy that cannot be written whole (a full disk, a directory that cannot be written) is deleted, and `adopt` stops with the path and the operating system's message. The copy is a store in WAL mode, so "the copy" here and below means the file and the two side files SQLite makes beside it when it is opened. One `adopt` runs at a time on a machine (the handover lock, D5), so a run only ever deletes a copy it made. A failure after the mark's commit, when the client file cannot be written, leaves row 5 of D1, and the same command finishes it.

**How long the lock is held.** Steps 6 and 7 are three hub calls made under the local store's write lock, and each has a longest time. `adopt_check` and `adopt_config` take at most 43 seconds each (260's `CALL_BOUND_SECONDS`: the retry time of 30, the connect time of 3 and the read time of 10). The upload takes at most 153: the retry time of 30, the connect time of 3 and `ADOPT_UPLOAD_SECONDS`, 120, which is the longest one whole attempt may take, sending and waiting together (D3). So the hub calls hold the lock for at most 43 + 153 + 43 = 239 seconds. The count, the copy and the digest in step 5 are local work, well under a second for a store the size of the PM's. A command on the laptop that needs the store meanwhile waits the store's busy time of 5 seconds and then fails with `StoreBusyError`, exit 3, as on any busy store today (D2).

### State Management

| State | Where | Ends by |
|---|---|---|
| The adoption id | `adoption`, one row, in the local store and then in the hub's | Never. It says where the store came from, and it is how a second `adopt` of the same store finds the hub that already loaded it (D1) |
| A local store that is handed over | The store path, with the closed mark, reason `handed_over` | `amoeba leave` clears the mark and the machine runs on it again (D5) |
| The handover lock | `<state home>/handover.lock`, one empty file | Kept. The lock on it ends with the process that holds it (D5) |
| The copy being sent | `<state home>/adoption-copy.sqlite3`, mode `0600` | Deleted when `adopt` ends, however it ends. One left by a crash is overwritten by the next `adopt` and deleted by `leave` |
| The upload on the hub | `<hub state>/adoption-upload.sqlite3` | Deleted when the upload or the load ends, however it ends, and at every hub start |
| The loading mark | The hub store's `closed_mark`, reason `loading` | Gone with the copy that replaces the store. Cleared when a load fails, and at hub start |
| A saved certificate with no client file | Client state directory (260 D1), after a failed `adopt` | Overwritten by the next `adopt` or `join`; deleted by `leave` |
| The laptop's `config.yaml` after adoption | Client config directory, unchanged | Not read while the machine is joined. Read again after `leave` |

## Technical Decisions

### D1 — What `adopt` refuses, and running it again
Status: decided

`adopt` looks at three things on the laptop: the client file, the closed mark and the adoption id. In a home whose config directory holds `hub.yaml` it fails first, with `HubHomeError` (D5).

The rows are tried in order and the first that matches decides:

| | The laptop has | `adopt <line>` does |
|---|---|---|
| 1 | No store at the store path | Rejected: nothing to adopt; names `amoeba join`. When a store set aside by `join --set-aside-local` is there (`amoeba.sqlite3.set-aside-<stamp>`, 260 D4), it names that file and says `amoeba leave` puts it back |
| 2 | A mark and no adoption id | Rejected. A `join --set-aside-local` was cut off (260 D4). Names the same `join` again, or `amoeba leave` |
| 3 | A mark for another hub | Rejected. The store was handed to the hub in the mark. Names that hub and `amoeba leave` |
| 4 | A mark for this line's hub, an adoption id, and a client file | After step 1's `hello`, writes the client file again from this line, as `join` does on a joined machine (260 D4), so a line from a new invite brings its new token. Then deletes a left-over copy and prints the result again |
| 5 | A mark for this line's hub, no client file | A switch that was cut off. When `adopt_check` answers `holds_this`: steps 7 and 8 without the mark write. When it answers `empty` or `hub_not_empty`, the hub at that address is no longer the one that was loaded: rejected, saying so and naming `amoeba leave`, after which `adopt` runs the full flow |
| 6 | No mark, and a client file | Rejected: the machine is joined; `amoeba leave` first |
| 7 | No mark, no client file | The full flow in Data Flow |

Rows 1 to 6 read the store on a read-only connection (D5) and never write it. Only row 7 opens it for writing.

Rejected is exit 1, and a rejection's result carries a `code`. A hub that cannot be reached, a local `config.yaml` that is missing or does not load, a file the laptop cannot write, a home that is a hub's and another hand-over command already running (`HandoverBusyError`, D5) are operational errors, exit 3. In every case the lock is released and the same command is run again.

Running it again after a lost reply or a failed switch follows the architecture's rule, with one case added:

| `adopt_check` finds | Then |
|---|---|
| The hub is empty (D3) | Load |
| The hub holds this adoption, and the laptop's digest equals the digest the hub loaded | Skip the load |
| The hub holds this adoption, the laptop's digest differs, and the hub's own digest still equals what it loaded | Load again, in place of the first |
| The hub holds this adoption, the laptop's digest differs, and the hub's has moved too | Refused as `both_changed` |
| Anything else | Refused as `hub_not_empty`, with each table that has rows and its count |

**The content digest** is what says a store changed. Row counts cannot: a recorded answer or a withdrawn standing answer changes a row and no count. `store.adoption.content_digest` is the SHA-256 of every row of every table outside `HUB_OWN_TABLES` (D3), read in the order of `STORE_TABLES` and, inside a table, by its primary key (`rowid` for a table that declares none). The laptop works it out from its copy, and the hub from the prepared upload (kept as `loaded_digest`) and from its own store when asked. Row counts stay as the check on the load itself (D4).

The fourth row is what the architecture leaves out. After a first load that did not reach its switch, the laptop has no mark and no client file, so it carries on writing its own store, and another joined machine can write to the hub. The same holds after `amoeba leave`: the laptop is back on its own store, and the hub it left may still be in use.

**A second load keeps what the hub wrote for itself** where a repeat depends on it: the hub's kept call results are carried into the new copy (D4), so a writing call repeated after the load still gets its first result. The other machines' session rows and stored runs are not carried. Each is written again by that machine's next tick or `list` (263 D2, D11).

**`both_changed` and `hub_not_empty` are dead ends for one of the two stores,** because two stores are never merged. The refusal says so and gives both ways on:

- Keep the hub's records: `amoeba join <line> --set-aside-local` (260 D4). The laptop's records stay in the set-aside store and are on no hub.
- Keep the laptop's records: empty the hub, invite the laptop again and adopt into it. Emptying a hub is `docker/hub-restore.sh --empty` on the hub machine, which 265 ships; it sets the hub's store, certificate, key and backups aside, and the emptied hub has a new certificate, so every machine already joined needs a new invite and `join` (260 D5). Until 265 is merged, the same thing is done by starting the hub on an empty state directory with an empty `backup_dir` (260 D5), and the refusal's text names the script.

### D2 — The local store, and the sessions on it
Status: decided

`adopt` does not get an opener of its own. The full flow opens the store with the local opener that every command on a machine with no client file uses (`open_state_store`). That opener migrates the store and runs its three fixes on every open: make the `local` machine (260 D12), give old question and wake rows that machine (262 D14), and name the members (261 D4, which calls `cf`). So by the time `adopt` reads the store it is at this release's schema and its members are named, and `adopt` runs no migration and no fix itself.

The one thing `adopt` adds is that it must not create a store. It tests that the file exists before it opens it, while it holds the handover lock (D5). With no file it is row 1 of D1.

A store that holds more than the one `local` machine is not a local store and is rejected. After the open `adopt` checks, as the architecture says, that no member is unnamed, and refuses if one is. The opener names every member or raises, so this is a guard on the opener.

`cf` is called only inside the open, in step 4. No `cf` call is made once step 5 has taken the write lock.

**Sessions.** `adopt` neither waits on an open session nor refuses because of one. A session on the laptop is one of two kinds:

- **A program of this release.** It decides which way to go on every call (263 D1). Until the mark it writes the local store, and those writes are in the copy, because the copy is taken under the write lock. While the lock is held its store calls wait 5 seconds and fail with `StoreBusyError`. A write that gets the lock after the switch meets the mark and fails naming the hub (D5). From its next call after the client file is written it uses the hub. Nothing is lost and it is not restarted.
- **A program of an earlier release.** It opens a new connection for each store use and refuses a store whose schema is newer than it expects (`store/migrations.py`; checked 20261121 in `wiring_presence.py`). Migration 015 is in this release, so its tools have been failing since the first command of this release migrated the store. It must be restarted.

The `sessions` table is not carried to the hub (D4). After the open `adopt` reads the live rows. Live is a fresh heartbeat and nothing more: `FRESH_HEARTBEAT`, a constant this slice adds to `store/sql_sessions.py` holding the heartbeat test that 263's `LIVE_SESSION` already contains. `LIVE_SESSION` is then composed from it and the door-version test, so the heartbeat rule is still written once. `adopt` cannot use `LIVE_SESSION` itself, because that leaves out a row with no door version (263 D13), and those are the sessions that must be restarted. It is judged with `session_stale_seconds` from the local `config.yaml` and the laptop's clock, since the rows are the laptop's own. The result carries them as `sessions_to_restart`, each with what happens next: one whose row has this release's `DOOR_VERSION` uses the hub from its next tick; one with another version or none must be restarted.

**A pause hook that fires during the adoption** is a program of this release. Before the lock it writes the local store and its question is in the copy. During the lock it fails with `StoreBusyError`. After the mark it fails naming the hub, or, once the client file is there, goes to the hub. A hook that failed leaves a run that shows on `list` as a paused run with no record, with the command to handle it, as a missed hook does today.

### D3 — The hub calls
Status: decided

`adopt` makes three hub calls. `ADOPT_CALLS` in `wire.protocol` holds the two that are JSON calls, `adopt_check` and `adopt_config`. The upload is a route of its own, and its path is a constant of its own beside them. None is an operation and none is in `SERVED_OPERATIONS`. All three need the token. None keeps a result under 260's repeat rule. Each is made safe to repeat by what it carries: the adoption id and digest for the first two (D1), and the config text for the third.

| Call | Carries | Answers |
|---|---|---|
| `POST /call/adopt_check` | The adoption id or null, the schema version, and on the second call the laptop's digest | `empty`, or `holds_this` (with whether to load, when the digest was sent), or a refusal |
| `POST /adopt/store` | The copy as the body. Headers: `Amoeba-Adoption-Id`, `Amoeba-Store-Sha256`, `Amoeba-Row-Counts` (a JSON object of table to count) | `loaded` with the counts, or a refusal |
| `POST /call/adopt_config` | The adoption id and the config text | `written`, `same` (the hub's file already holds this text) or `kept` (the hub has a different one) |

**The tables.** `STORE_TABLES` in `store.adoption` is a module-level tuple that names every table of the store and marks the ones below that are not record tables. The emptiness check, the counts and the digest are all worked out from it, so their SQL is built from that constant alone. No table name is ever read from `sqlite_master` or from a request and put into SQL (the repo's rule that SQL composes from constants only). A test asserts the tuple holds exactly the tables of a freshly migrated store. So a table added by a later migration fails that test until it is listed, and it is then checked and digested unless it is marked here. The `Amoeba-Row-Counts` header holds one count for each table in the tuple outside `HUB_OWN_TABLES`. A key that is not one of those names, or one of them missing, is refused as `malformed_call`; the header's names are only ever compared, never run.

| Table | Why it is listed | Checked for emptiness | In the digest |
|---|---|---|---|
| `machines` | The hub's own; the load carries them over | No | No |
| `sessions` | Written by each open session's tick | No | No |
| `machine_runs` | Written by each machine's `list` | No | No |
| `call_results` | Written by every writing call | No | No |
| `closed_mark` | The loading mark | No | No |
| `adoption` | Read by the check itself | No | No |
| `schema_meta`, `owners`, `pm_marker` | One fixed row that a new store already holds | No | Yes |

The first six are `HUB_OWN_TABLES`. **Empty** means no rows in any table not in this list, and no `adoption` row. So another machine's open session does not make a hub count as not empty.

New refusal codes in `RefusalCode`: `hub_not_empty`, `both_changed`, `schema_differs` (the message holds both versions and says which side to upgrade) and `copy_damaged` (the SHA-256 or a count does not match; the hub's store is untouched).

Their statuses in `REFUSAL_STATUS`: 409 for `hub_not_empty`, `both_changed` and `schema_differs`, as for `call_id_reused`, because the hub's state conflicts with the call; 422 for `copy_damaged`.

The two JSON calls run inside `store.call_scope()` like every hub call, so the loading mark refuses them with no check of their own (D4). `hub/calls.py::_check_without_store` admits `ADOPT_CALLS` beside `hello`, `SERVED_OPERATIONS` and `STEP_CALLS`, and `hub/call_work.py::call_result` sends them to `hub/adoption.py` before its `run_served` fallback. They stay out of `WRITING_CALLS`, so no result is kept.

**The door version does not change.** These are added calls and added codes, and no existing call changes. `ADOPT_UPLOAD_SECONDS` and `UPLOAD_IDLE_SECONDS` are used by the upload alone. The architecture says a changed network time changes the door version, because a kept result's lifetime, the claim limits and the `answer` deadline are worked out from those times and must agree on both sides. Nothing is worked out from these two, and the client's one and the hub's one do not have to agree. So they are not in 260's pinned tuple, and that exception is in the departures table.

**The upload** is the one call whose body is not JSON, so it has its own route. The token is checked before any of the body is read. There is no fixed size limit; the limit is the time one attempt may take, below. Every refusal in the table is a line in the hub's log, as any refused call is (260 D16).

The route takes the body in chunks. Each chunk's write and hash, and the whole of the load (D4), run in worker threads through `anyio.to_thread.run_sync`, as 260's calls do, so no file or store work runs on the event loop. What can go wrong on the hub, and what it does:

| Case | The hub |
|---|---|
| No `Content-Length`, or a missing header | Refuses as `malformed_call` before reading the body |
| Another upload is in progress (one in-process flag, since the upload has one file) | Refuses as `hub_error`, saying an adoption is loading, without reading the body, and closes the connection |
| The hub already holds this adoption and the body's digest equals `loaded_digest` (a repeat after a load whose reply was lost) | Answers `loaded` with its counts and loads nothing |
| The connection closes before `Content-Length` bytes arrive | Deletes the partial file and logs one line. There is nobody to reply to; the client sees no reply and retries |
| No body bytes arrive for `UPLOAD_IDLE_SECONDS` (30, in `wire.times`) | Closes the connection, deletes the partial file and logs one line |
| The disk fills while the body, the prepared copy or the store is written | Refuses as `hub_error` with the operating system's message and the path. The hub's store is untouched. The exit is freeing space |
| The whole body arrived and its SHA-256 is not the header's | Refuses as `copy_damaged` |

The client sends the body in chunks, with the usual retry. One attempt may take `ADOPT_UPLOAD_SECONDS` (120, in `wire.times`) from its first byte to the reply, sending and waiting together. The client checks the time between chunks and sets what is left as the socket's wait, and an attempt that reaches the limit is stopped and counts as no reply. So a slow but steady upload cannot hold the laptop's lock past the bound in Data Flow. A store too large to send in that time on this network fails with `HubUnreachableError`, which gives the store's size and the time allowed. The ways on are a faster connection to the hub, or `join --set-aside-local`.

No reply inside the retry time is an unknown outcome, and the error says to run `amoeba adopt` again, which reads what the hub holds. A connection the hub closes while the client is still sending counts as no reply: the client retries, and if that goes on past the retry time it fails with `HubUnreachableError`, saying the hub closed the connection during the upload.

The client's upload and the hub's route each read their limits from an `UploadTimes` dataclass in `wire.times`, whose defaults are the two constants (the pattern of 260's `DoorTimes`), so a test passes shorter ones.

`adopt_config` requires the hub to hold that adoption. It validates the text with the config loader. A config that fails is refused as `hub_error` with the loader's message; the laptop validated the same text first, so this means the two sides are different releases. With no `config.yaml` it writes one through a temporary file and a rename (`wire.atomic_file.write_through_rename`). A config directory it cannot write to is `hub_error` naming the path; the compose example's config mount is therefore not read-only.

### D4 — The load
Status: decided


The hub's store is replaced whole, in one SQLite backup call, and never built up table by table.

1. Write the body to `adoption-upload.sqlite3` and check its SHA-256.
2. In one write transaction on the hub's store: check the hub against D1's table, read the hub's machines and kept call results, set the loading mark, and commit.
3. Prepare the upload, in one transaction on that file:
   - delete every row of its `sessions`, `machine_runs` and `call_results`, which are the laptop's own and are not carried (D2, D3);
   - rename its `local` machine to the calling machine's name and give it that machine's token hash;
   - insert every other machine the hub has, with a new id and the copy's owner;
   - insert the hub's kept call results under their machines' new ids (D1);
   - set `loaded_at` and `loaded_digest` on the `adoption` row.
4. Count the upload's rows and compare them with the header, for every table outside `HUB_OWN_TABLES` (D3). The six tables in `HUB_OWN_TABLES` are not compared, because step 3 has just changed them: it emptied three, and wrote the hub's machines and kept results into two. A difference is `copy_damaged` and stops here, so the hub's store has not been touched.
5. Copy the upload into the hub's store with the backup call, in one step. The prepared upload has no mark, so this also ends the loading mark. The destination is opened without creating it, as `open_hub_store` does (260 D12): a hub store that has gone missing is `HubStoreMissingError`, refused as `hub_error`, and no empty store is made for the copy to land in.
6. Answer `loaded` with step 4's counts. In a `finally`: clear the loading mark if step 5 was not reached, and delete the upload with its two side files. The clear is made on a plain connection, as 260 clears a mark in `leave` (260 D4), because a store write would be refused by the mark it is clearing.

Step 5 was tried on 20261120 with the project's Python 3.13.7 and SQLite 3.50.4, with the destination in WAL mode and other connections open on it. The copy lands as one transaction: a writer that arrived during it waited and then saw the new rows, a reader inside a transaction kept its old view until it ended, and the `AUTOINCREMENT` counters came with the copy. `tests/hub/test_adoption_load.py` pins this.

Nothing is compared after step 5, so `copy_damaged` always means the hub's store is as it was. The counts were checked in step 4 on the very file that step 5 copies, and the copy is one SQLite call that lands whole or not at all. A count of the hub's store after the copy could only fail with that store already replaced, with no way on but emptying the hub, so there is none. The test above asserts the counts and the digest of the hub's store after a load.

**The loading mark.** Between the read in step 2 and the copy in step 5, a write to the hub's store would be removed by the copy, or put back from the step-2 read. That includes a `hub rm-machine` or a re-invite, whose old token would work again. So step 2 sets 260's closed mark on the hub's store, with the reason `loading` (D6). Every write transaction checks the mark right after it takes the lock (260 D4), in the serving process and in an admin command alike, and fails saying an adoption is loading. A call is refused as `hub_error`; an admin command exits 3. Either is run again.

A hub that crashes between steps 2 and 5 leaves the mark set. `amoeba hub serve` clears a `loading` mark when it starts, the same way, since no load can be running then.

The load takes well under a second for a store the size of the PM's (160 KB on 20261120). A tick that arrives while the mark is set is refused at once, not held, and is a skipped tick (263 D4). `tests/hub/test_adoption_load.py` sends ticks during an upload whose body arrives slowly and during the load, and asserts each is answered inside the load test's 2 seconds. It also runs `hub rm-machine` between steps 2 and 5, and asserts it is refused and that the machine's token still works after the load, then ends when the command is run again.

- Rejected: `ATTACH` and `INSERT ... SELECT` per table. It keeps the hub's machine ids, but it has to list tables, order them for foreign keys and carry the sequence counters by hand.
- Rejected: replacing the store file. A call that had the old file open would write into it after the rename.

`loaded_digest` is the content digest of the upload as it arrived, worked out before step 3 changes the file. It is the value that D1's table and the repeat check compare. The repeat check is made first, after step 1's SHA-256 check and before step 2: when the hub holds this adoption and the upload's content digest equals `loaded_digest`, the hub answers `loaded` with its counts and loads nothing.

### D5 — A store that was handed over, and `leave`
Status: decided

A store that `adopt` handed over stays at the store path with the closed mark. Nothing is copied aside and nothing is deleted, so there is no moment when the laptop's records exist only on the hub, and no file that a later command has to find and put back.

**What the mark does.** Every write transaction checks the mark right after it takes the lock (260 D4) and fails with `LocalStoreClosedError`. That check is 260's and does not change. Its text does: with the reason `handed_over` it names the hub and says `amoeba leave` puts the machine back on this store, or to run the same `amoeba adopt` or `amoeba join` again if it stopped. With the reason `loading` it says an adoption is loading and to run the command again (D4). An older program still running on the laptop is refused by the schema before it reaches the mark (D2).

**`amoeba leave` is the undo.** 260's `leave` already runs `put_back`, which clears the mark in place when the marked store is at the store path (`store/set_aside.py`), and then deletes the client file and the certificate. So after `leave` the machine has no client file and an unmarked store, and runs on it as it did before the adoption, with every record it held then. This slice changes three things in `leave`:

- It takes the handover lock for its whole run, and fails at once with `HandoverBusyError` when an `adopt` holds it. A `leave` run during an `adopt` would clear a mark the `adopt` had just written.
- It deletes a left-over `adoption-copy.sqlite3` with its side files.
- When it cleared a mark with the reason `handed_over`, its output says the machine is back on its own store as it was when it was handed to that hub, and that what the hub recorded since is not in it. `leave -j` gains `copy_deleted`.

The adoption row is kept across `leave`. So `adopt` run later with a line for the same hub carries the same id, and D1's second table decides: skip the load, load again in place of the first, or `both_changed`. With a line for another hub that is empty, it loads.

`amoeba join` and `join --set-aside-local` are not changed. A store set aside by `join` is a file beside the store path, `leave` puts it back as it does today, and `adopt` then adopts it (D1, row 1).

**One hand-over command at a time.** `adopt` and `leave` each hold an exclusive, non-blocking file lock on `<state home>/handover.lock` from their first read of the store to their end. A second one fails at once with `HandoverBusyError`, exit 3, saying another is running. The operating system releases the lock when its holder exits, however it exits, so a killed command never leaves it held.

**Reading without writing.** `store.handover.read_handover_facts(path)` opens the store on a read-only connection (`relocate._open_read_only`, renamed `open_read_only`), which makes no schema check and never creates a file, and returns the adoption id and the closed mark (hub address, reason). A missing table means none: a store below schema 15 has no `adoption` table, and one below 11 has no `closed_mark`. Rows 1 to 6 of D1 use it. Tried on 20261120 with SQLite 3.50.4: a `mode=ro` open fails on a missing path and creates no file, and reads the committed rows of a store in WAL mode.

**A hub home.** The local opener raises `HubHomeError` in a home whose config directory holds `hub.yaml` (260 D1, D2). `adopt` makes the same check before it reads anything, so a hub's own store is never marked or adopted.

- Rejected: copying the store aside and deleting the original, as 260's set-aside does. An older program that finds no file at the store path creates an empty store there.
- Rejected: a backup before `adopt`. `adopt` deletes nothing, and its open migrates the store only as any command of this release would; the store itself is the copy to go back to.
- Rejected: a command that deletes a handed-over store. It is one file of bounded size, and deleting it removes the undo.

### D6 — The schema: migration 015
Status: decided

`015_adoption.sql` adds one table, `adoption`, holding at most one row: `adoption_id` (text), `started_at`, `loaded_at` (null until a hub loads it) and `loaded_digest` (text, null until then). It is a single fixed row like `schema_meta`, so it has no owner.

`closed_mark` gains `reason`, nullable text, one of `handed_over` and `loading`, pinned to an enum in `store/vocabulary.py` by the vocabulary test. A row written before this migration has no reason and is read as `handed_over`, which is what every mark before this slice meant. `REPLACE_CLOSED_MARK` and its writers (`write_closed_mark` in `store/machines.py`, `_write_mark` in `store/set_aside.py`) take the reason.

`EXPECTED_SCHEMA_VERSION` becomes 15. The migration runs on a hub at its next start, with the hub's own backup before it (260 D15), and on a local store at its next command, with the release script's backup before it as for every migration.

### D7 — Tests
Status: decided

Adoption's tests are in `tests/hub/test_adopt*.py`, on a fixture laptop home (`tests/laptop_home.py`): a store seeded with `tests/store/seed.py` at the test's `AMOEBA_HOME` store path, with members, questions (open, claimed, answered), answers, a note and a request, deliveries, sessions, wakes and standing answers (one active, one withdrawn), a `config.yaml` copied from `config/starter_config.yaml`, and no client file. The hub is 260's in-process hub (the real app in a thread, with a real certificate).

A cut is made with a hook on `adopt_local` (`AdoptHooks`, the pattern of 260's `DoorHooks`): after the load, after the config, and after the mark. The load takes `LoadHooks` the same way: after the loading mark is set, and after the upload is prepared.

`tests/load/test_no_cf_under_write_lock.py` gains a case for `adopt`: its lock-probing `cf` shows every `cf` call is made with no write lock held, and none after step 5.

The door load test (260 D18, as widened by 261 to 263) runs unchanged, and its bounds still hold. Adoption adds no call to the steady state.

### Departures from the parent documents

| Parent says | This design | Why |
|---|---|---|
| Adoption is refused if a member is unnamed | Kept. `adopt` also runs the naming fix first | The local opener that ran it is deleted |
| The store is renamed to a dated backup | It stays at its path, marked. Nothing is backed up | Nothing is deleted by `adopt`, and an older program that found no file would create an empty store (D5) |
| The lock is held until the client file is written | The mark is written in the lock's own transaction, and the client file after it | SQLite releases the lock at the commit; a writer that gets it next meets the mark |
| A count mismatch empties the hub back to its owner and machines | Counts are checked before the hub's store is touched | The store is replaced in one step (D4) |
| Matching row counts mean the hub already holds the data | A digest of the rows decides; counts check the load | A changed row changes no count (D1) |
| A hub that already holds the adoption with other counts loads the new copy | Only if the hub's own digest has not moved | Another machine may have written to the hub (D1) |
| A hub is empty when it holds nothing but its owner and its invited machines | Sessions, last reported runs and kept call results do not count either. The load drops the first two and carries the third | A joined machine writes them by itself, and writes them again at its next tick or `list` (D1, D3) |
| No transaction spans two network calls | The laptop's local write lock is held across three, for at most 239 seconds of hub calls | The architecture's own step 3 holds it to step 6. It is a lock on the store being handed over, not a hub transaction |
| The door is HTTPS with JSON | The upload's body is the store copy, on its own route. Its refusals are logged like any other | A store is not a JSON document (D3) |
| A changed network time changes the door version | `ADOPT_UPLOAD_SECONDS` and `UPLOAD_IDLE_SECONDS` are outside the pinned tuple | Only the upload uses them, nothing is worked out from them, and the two sides need not agree (D3) |
| With a client file, no local store is ever opened or created | `adopt` run again on a joined machine opens the handed-over store read-only, for its id and mark. Nothing creates one | Row 4 of D1 has to know what the store is (D5) |
| Every writing call keeps its result for a repeat | The three adoption calls keep none. Other calls' kept results are carried across a load | A repeat is answered from the adoption id, the digest and the config text (D3) |
| The hub's config directory holds two files and nothing else | Unchanged. It must be writable | Adoption writes `config.yaml` there |
| Every row count matches on the hub | Every count outside the six hub-own tables matches. The laptop's own session rows, reported runs and kept results are not carried | They describe programs on the laptop, and each is written again by a tick or a `list` (D4) |

### Amendments to 260 and 263

| Design says | This slice |
|---|---|
| 260 D4: `join` on a joined machine replaces the client file after a successful `hello` | `adopt` does the same in D1's row 4 |
| 260 D4: `leave` puts a set-aside store back and deletes the client file and the certificate | Also: it takes the handover lock, deletes a left-over `adoption-copy.sqlite3`, and says what it put back (D5) |
| 260 D4: the closed mark's refusal names the hub and `amoeba leave` | One text for each reason, `handed_over` and `loading` (D5) |
| 260 D12: `closed_mark` holds `hub_address` and `closed_at` | Also `reason` (D6) |
| 263 D13: two predicates in `store/sql_sessions.py`, `LIVE_SESSION` and the waking rule | A third, `FRESH_HEARTBEAT`, the heartbeat test alone. `LIVE_SESSION` is composed from it and means what it meant (D2) |
| The stand-in hook (20261121) reads standing answers from the local store | It calls the `standing` operation through `wiring.invoke`, so it reads the hub's on a joined machine |

## Implementation Details

### Migration Plan

- **The data.** A store is copied, not transformed: the hub's store is the laptop's store with one machine renamed (D4).
- **Behavior kept.** Every operation's document and result are unchanged. A machine that does not run `adopt` sees one change, migration 015, which adds an empty table and an empty column.
- **What changes for the PM after he adopts:** the config is edited on the hub, and the laptop needs the hub to be up.

### API Contracts

```
amoeba adopt <line> [-j]
```

`adopt`'s result: `outcome` (`adopted`, `already_adopted`), `hub`, `machine`, `load` (`loaded` when this run sent the store and the hub loaded it; `skipped` on every other run that goes on, rows 4 and 5 of D1 included), `counts`, `config` (`written`, `same`, `kept`), `store` (the handed-over store's path) and `sessions_to_restart`. A rejection's result has a `code`, and an error's result names its error type. Exit codes are today's: 0 done, 1 rejected, 2 usage, 3 error. The hub calls are in D3.

`adopt` is registered in `cli/parser.py::build_parser` from `cli/adopt_command.py`, dispatched in `cli/main.py`'s CLI-only chain, and joins `CLI_ONLY_COMMANDS`. `HandoverBusyError` (new, in `store/errors.py`) joins `wiring.OPERATIONAL_ERRORS`.

`leave -j` gains `copy_deleted`.

### Database / Storage Schema

Migration 015 as in D6. `tests/store/test_migration_015.py` covers a schema-14 fixture's row counts unchanged, an empty `adoption` table, a second `adoption` row refused, and `closed_mark.reason`.

## Integration Points

### Provides to Other Slices

- **`amoeba adopt`,** which 265's rehearsal and set-up page use.
- **The loading mark and its clearing at hub start,** which 265's hub scripts rely on when they restart a hub.
- **`tests/laptop_home.py`,** which 265's tests of a machine that is not joined can use.

### Consumes from Other Slices

260 to 263, as listed under Interfaces Required. If the hub cannot be reached, `adopt` changes nothing that matters and is run again.

## Success Criteria

### Functional Requirements

- A fixture laptop store with members, questions, requests, standing answers and wakes is adopted. The count of every table outside `HUB_OWN_TABLES` on the hub equals the laptop's, and `list` from the laptop shows the same records as the store held. The laptop's own session rows, reported runs and kept results are not on the hub.
- The laptop's machine on the hub has the name in the join line, and its checkouts, questions and wakes belong to it. A second machine invited before the adoption still joins with its line afterwards.
- A second load onto a hub that holds kept call results of another machine is not refused as `copy_damaged`. An upload whose count header names a table that is not in `STORE_TABLES`, or lacks one, is refused as `malformed_call`. `STORE_TABLES` equals the tables of a freshly migrated store, and no statement in `store.adoption` or `hub.adoption` is built from a name read at run time.
- Adoption is refused as `hub_not_empty`, with the tables and counts, when the hub holds a member. Nothing on the laptop is marked.
- Adoption goes through with a local session row live. Its `sessions_to_restart` names each live session, one whose row has no door version included, and says which must be restarted.
- `adopt` in a home that holds `hub.yaml` fails with `HubHomeError` and leaves the store's rows as they were. A second `adopt`, and a `leave`, started while an `adopt` runs each fail at once with `HandoverBusyError`, and the first one's copy is untouched.
- No store is created by mistake. `adopt` run in a home with no store, with and without a client file, leaves no file at the store path. `adopt` run again on a joined machine opens the handed-over store read-only.
- `adopt` with no local `config.yaml`, and with one that does not load, each stop with exit 3 before the store is written. Every `cf` call is made with no write lock held, and none is made once the lock is taken.
- A command that was waiting on the store's lock when it was handed over fails its write with `LocalStoreClosedError` naming the hub, and the store's counts do not change. A write made after `leave` succeeds.
- Adoption cut off after the load, after the config and after the mark is finished by the same command, and the hub holds one copy of the data. A row written to the local store between two attempts, and a row changed there with no count changed, are each on the hub afterwards.
- With the hub changed and the laptop changed between two attempts, adoption is refused as `both_changed` and neither store is changed. The same holds when the hub's change is to a row and no count.
- Adoption cut off after the mark, before the client file, is finished by the same command. A marked store whose hub answers `empty` is rejected naming `amoeba leave`, and after `leave` the same `adopt` loads it.
- An upload cut off partway, and one that sends nothing for `UPLOAD_IDLE_SECONDS`, each leave no file on the hub and the hub's store as it was. A full disk is refused as `hub_error` with the store as it was. A tick during a slow upload is answered inside 2 seconds. An attempt still sending after `ADOPT_UPLOAD_SECONDS` (set small by the test) is stopped by the client, and `adopt` fails with the store's size and the time allowed, with the lock released and nothing marked. Each upload refusal is a line in the hub's log.
- An upload with a wrong SHA-256 or a wrong count is refused as `copy_damaged`, and the hub's store is as it was. A call from another machine during a load is refused and nothing of it is stored. A `hub rm-machine` during a load is refused, and a hub started with a `loading` mark clears it.
- A writing call repeated with its call id after a second load returns its first result and applies once. An upload repeated after a load answers `loaded` and loads nothing.
- The hub with no `config.yaml` gets the laptop's; a hub that has a different one keeps it and the result says `kept`; the same call again says `same`. The laptop's file is not changed.
- `leave` after an adoption clears the mark, deletes the client file, the certificate and a left-over copy, and says what the machine is back on. `list` then shows the records the store held at adoption. A row written to the store after `leave`, then `adopt` with a new line for the same hub: the hub holds that row, with one copy of the data. With nothing written, the load is skipped.
- `adopt` after `leave`, with a line for a second, empty hub, adopts the same store into it.
- A store set aside by `join --set-aside-local` is named by `adopt`, which is rejected; after `leave` puts it back, `adopt` adopts it.
- The stand-in hook on a joined machine reads the hub's active standing answers, and on a machine that is not joined reads the local store's, as today.
- Every existing test of `join`, `join --set-aside-local` and `leave` passes with its assertions unchanged, apart from the mark's text and the reason parameter.

### Technical Requirements

- `ruff`, `pyright` strict and the full `pytest` run pass.
- The door load test passes its bounds.
- `STORE_TABLES` equals the tables of a freshly migrated store, and no statement in `store.adoption` or `hub.adoption` is built from a name read at run time (an AST test).
- `docs/cli-contract.md` has `adopt`, `HandoverBusyError`, the four refusal codes and `leave`'s new output; `docs/store-contract.md` has migration 015. `tests/test_contract_docs.py` pins them.

### Integration Requirements

- A machine that never runs `adopt` works as before: the whole existing suite passes.
- 265 can run `amoeba adopt` against a hub in Docker with no change to this slice's code.

### Verification Walkthrough

These are the slice's commands and test files as they will be named:

```bash
uv run pytest tests/hub/test_adopt.py tests/hub/test_adopt_rerun.py tests/hub/test_adoption_load.py tests/hub/test_adopt_calls.py
uv run pytest
```

By hand, with a hub started on one computer in its own home and a throwaway laptop home:

```bash
AMOEBA_HOME=/tmp/hub-home amoeba hub serve &            # a hub home with hub.yaml (260's set-up)
AMOEBA_HOME=/tmp/hub-home amoeba hub invite laptop      # prints a join line

export AMOEBA_HOME=/tmp/laptop-home                     # holds a seeded local store and config.yaml
amoeba list                                             # the seeded members and questions, from the local store
amoeba adopt <line> -j                                  # outcome: adopted, with counts
amoeba list                                             # the same, from the hub
amoeba adopt <line> -j                                  # outcome: already_adopted
amoeba leave                                            # back on the local store; says so
amoeba list                                             # the same again, from the local store
amoeba adopt <line> -j                                  # outcome: adopted, load: skipped
```

## Risk Assessment

### Technical Risks

- **The PM's live store is copied to a hub by this slice's code,** when he runs the command.
- **The load replaces a store that is being served.**

### Mitigation Strategies

- The laptop's store is never renamed or deleted by `adopt`, and is migrated only as any command of this release would migrate it. Its one lasting change is the mark, and `leave` clears it. So the worst outcome of any failure is a laptop still on its own store.
- The backup call's behavior was tried before design and is pinned by a test with a writer and a reader open during the load (D4).
- 265 rehearses the command on a copy of the live store before the PM runs it on the real one.

## Implementation Notes

### Development Approach

1. Migration 015, `store.adoption`, the mark's reason and texts.
2. The hub's side: the two JSON calls, then the upload route and the load with its mark.
3. `store.handover` and the client's upload.
4. `adopt` on the laptop, with the cuts and the re-run rules.
5. `leave`, and the stand-in hook.
6. The documents.

### Special Considerations

- **Security.** The upload is the whole store. It goes over the pinned connection, the token is checked before the body is read, and both copies are mode `0600` and deleted when the call ends. The config text holds no secret today; the same rule applies if it ever does.
- **The live store.** No task in the slice touches it. The PM's `adopt` writes two things to it, the adoption id and the mark, and runs no migration of its own.
- **The hub's `PATH`** still holds no `cf`, `sq` or `git`. `cf` is called on the laptop only.

## Operator Walkthrough

Done as the PM running it, from a laptop with a local store to a laptop that is a client, with every way it can be cut off and the way back.

**Getting there**

- **Start.** With a hub up and empty: `amoeba hub invite laptop` on the hub machine prints a join line, and `amoeba adopt <line>` on the laptop does the rest. It prints the counts, whether the hub took the config, and the sessions to restart. (265 adds the scripts that set a hub up and print the line.)
- **Sessions were open on the laptop.** `adopt` goes through. Nothing has to be closed. A session of this release uses the hub from its next tick. Each older one is named in `sessions_to_restart`; its tools were already failing, since the store was migrated, and it must be restarted.
- **The local `config.yaml` is missing, or holds a wrong value.** Exit 3 before anything is written, with the file and key named. For a missing file the message names `amoeba init`. Run again.
- **The laptop's disk is full.** Exit 3 with the path. The partial copy is deleted and the lock released. Free space and run again.
- **Another machine has a session open on the hub.** It does not make the hub count as not empty.
- **The hub is not empty.** Refused with what it holds. Dead end for one store. Keep the hub's with `join --set-aside-local`, and the laptop's records are on no hub. Or keep the laptop's by emptying the hub, which sets the hub's records aside and means a new invite and `join` for every machine (D1).
- **The hub cannot be reached, or a reply is lost.** The error names the address. Run the same command again; it loads only if the hub does not already hold the data.
- **`cf` fails while the members are named.** Exit 3 before anything is sent. Run it again.
- **The upload stalls or the connection drops.** The hub deletes what it received. The laptop retries, then fails naming the address. Run it again.
- **The upload is too slow to finish.** Each attempt is stopped after 120 seconds, and `adopt` fails with the store's size and the time allowed. The lock is released and nothing is marked. A faster connection to the hub, or `join --set-aside-local`.
- **The hub's disk fills during the upload or the load.** Refused with the operating system's message, and the hub's store is as it was. Free space and run it again.
- **`hub rm-machine` or `hub invite` is run during a load.** It fails saying an adoption is loading. Run it again; the load takes under a second.
- **The hub crashes during a load.** It clears the loading mark when it starts. Run `adopt` again.
- **A pause hook fires on the laptop during the adoption.** Before the lock its question is in the copy. During the lock, or after the mark, it fails, and its run shows on `list` afterwards as a paused run with no record, with the command to handle it.

**Cut off partway**

- **The command is killed after the hub loaded.** No client file and no mark, so the laptop is still on its own store and works. Run `adopt` again; it skips the load, or loads again if the laptop wrote anything since, and finishes. If the join line is gone, `amoeba hub invite laptop` gives a new one.
- **Another machine wrote to the hub between two attempts and the laptop's store also changed.** Refused as `both_changed`. The same dead end as a hub that is not empty, and the same two ways on.
- **The store is marked for a hub that has since been emptied or replaced.** Rejected, saying the hub no longer holds this adoption. `amoeba leave`, then `adopt <line>` adopts the store into it.
- **The command is killed after the mark, before the client file.** Every command on the laptop fails naming the hub and the two commands that end it. Run `adopt` again and it writes the client file. Or `amoeba leave` goes back.
- **Two hand-over commands at once.** The second fails at once and says another is running. Run it again when the first has ended.

**As a client, and going back**

- **Changing a setting.** Edit `config.yaml` on the hub. The laptop's own file is still there and is not read while the machine is joined; `adopt`'s output says so.
- **Leaving.** `amoeba leave` unjoins the machine and puts it back on its own store, as that store was when it was handed over. It says that what the hub recorded since is not in it.
- **Adopting again after leaving.** `adopt` with a new line for the same hub: it skips the load if neither side changed, loads the laptop's store again if only the laptop changed, and is refused as `both_changed` if the hub changed too. For another, empty hub it loads.
- **A store set aside by `join --set-aside-local`.** It lies beside the store path under a `set-aside-` name. `adopt` names it and says `leave` puts it back.
- **A machine that never adopts.** Nothing changes for it.

**Dead ends found.** One, and it is stated in every refusal that meets it: two stores are never merged. When the hub is not empty, or both sides changed between two attempts, one store's records are served and the other's are not. The refusal names the command that keeps each, and neither store is deleted by either choice.

One limit: the command that empties a hub is 265's script. Until 265 is merged the refusal names a script that is not in the repo yet, and the hub is emptied by 260's own way, an empty state directory with an empty `backup_dir`.
