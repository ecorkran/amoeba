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
dateUpdated: 20261202
status: complete
---

# Slice Design: adoption

This design replaces the 264 design of 20261127. The PM cut it down on 20261129: `adopt` loads into an empty hub and nothing else. The rules for running it again against a hub that already holds the data (the adoption id, the content digest, the second load, `both_changed`) are gone. A cut-off adoption that reached the hub is ended by emptying the hub and running the command again. Decision numbers here are new; the older designs and their reviews are in git history.

## Overview

`amoeba adopt <join line>` copies a machine's local store and config to an empty hub and joins the machine.

- The PM runs it once, on the laptop, when the hub is up. No release runs it.
- The store that was handed over stays at its path, marked, and takes no writes. `amoeba leave` puts the machine back on it.
- `amoeba hub empty` empties a hub that holds records, so an adoption that was cut off can be run again.
- The stand-in hook reads standing answers from the hub on a joined machine.
- A machine that never runs `adopt` is not changed by this slice.

## Value

User value. The PM's decisions, messages and standing answers become one store that every machine he works on reads and writes. Getting there is one command, and so is going back.

## Technical Scope

Included:

- `amoeba adopt`, and the two hub calls behind it: `adopt_begin` and the upload.
- The load on the hub, which replaces a store that is being served, under a loading mark.
- `amoeba hub empty`.
- Migration 015: the `adoption` row and the closed mark's reason.
- Two small changes to `amoeba leave`.
- The stand-in hook reading standing answers through `wiring.invoke`.
- The entries for these in `docs/cli-contract.md` and `docs/store-contract.md`.

Excluded:

- Setting a hub up, updating it, and showing its version (265).
- Tidying the two ways and deleting the 228 state move (266).
- Any change to `amoeba join` or `join --set-aside-local`.
- Merging two stores, and loading into a hub that holds records. Both are refused.
- A command that deletes a handed-over store. It is one file, it is the copy to go back to, and `leave` is its exit.

## Dependencies

### Prerequisites

- Slices 260 to 263, complete. After 263 every operation and every entry point is served through the door, so a machine works the moment it is joined.
- No new package.

### Interfaces Required

- 260: the join line, the certificate fetch and `hello` of `join` (D4), `client.call`, `handle_call`, the closed mark and the check of it in every write transaction, `open_hub_store`, which never creates a store (D12), the hub-home check (D1, D2), `put_back` in `store/set_aside.py`, which `leave` runs, `admin.backup`, the in-process hub helper and `tests/hub_fixture.py`.
- 261: `operations.naming.name_members`, which the local opener runs on every open.
- 262: the fix that gives old question and wake rows the `local` machine (262 D14), which the local opener also runs.

## Architecture

### Component Structure

| Package | Modules | Change |
|---|---|---|
| `amoeba.store` | `schema/015_adoption.sql`, `adoption` (new) | The `adoption` row. `STORE_TABLES`, the one list of table names, with the row counts, the emptiness check and the emptying built from it (D2, D5). |
| | `sql_machines`, `machines`, `set_aside`, `vocabulary` | The closed mark gets a reason, and its refusal a text for each (D4, D6). |
| `amoeba.operations` | `adopt_local` (new) | The laptop's side: the checks, the lock, the copy, the mark. |
| `amoeba.hub` | `adoption` (new), `adoption_load` (new), `upload` (new) | `adopt_begin` and the start's clean-up; the load (D3), in its own module to keep each under 300 lines; the upload route. |
| | `admin`, `app`, `calls`, `call_work`, `start` | `empty`. The route is added and `adopt_begin` dispatched; `handle_call` takes the paths `adopt_begin` writes to (`AdoptionPaths`), since it knows no path. A loading mark and a left-over upload are cleared in `prepare_start` (D3). |
| `amoeba.wire` | `protocol`, `times` | `ADOPT_BEGIN_CALL`, the upload path, two header names, three refusal codes, `ADOPT_UPLOAD_SECONDS`, `UPLOAD_IDLE_SECONDS`. |
| `amoeba.client` | `adopt` (new) | The upload. |
| `amoeba` (wiring) | `wiring_adopt` (new), `wiring_door` | `wiring_adopt` builds the steps of `adopt`. `leave` deletes a left-over copy. |
| `amoeba.cli` | `adopt_command` (new), `hub_commands`, `parser`, `main`, `stand_in_command` | `adopt` and `hub empty`. The stand-in hook reads through `wiring.invoke`. |

### Data Flow

`amoeba adopt <line>` on the laptop, against an empty hub:

1. **Look at the laptop.** D1's table decides whether to go on. Nothing is written.
2. **Read the config.** Parse the line, then load the local `config.yaml` with the config loader. A file that is missing or does not load stops `adopt` here, before the hub is called. A missing file's message names `amoeba init`, which writes one.
3. **Reach the hub.** Fetch and check the certificate, and call `hello` (260 D4). `hello` gives the machine's name. `client.join.join` does this, and steps 4 to 8 run as its `between` step, with a probe client file as `hello` has.
4. **Begin.** `adopt_begin` carries this release's schema version and the config text. The hub refuses unless it is empty and at the same schema, then writes the config (D2). This is the early refusal, made before the laptop's store is opened.
5. **Open.** Test that the store file exists, then open it with the local opener, as any command on this machine does. That migrates it and names its members (it calls `cf`). Refuse a store that holds more than the `local` machine.
6. **Lock, count, copy.** Take the store's write lock on one connection and hold it. Count the rows of every record table (D2). On a second, read-only connection, copy the store with SQLite's backup call to `<state home>/adoption-copy.sqlite3`, mode `0600`, and take the file's SHA-256. Tried on 20261120 with Python 3.13.7 and SQLite 3.50.4: the second connection copies every committed row while the first holds the lock. A test pins it.
7. **Upload.** Send the copy with its SHA-256 and the counts. The hub loads it (D3) and answers `loaded`.
8. **Switch.** In the transaction that holds the lock, write the closed mark naming the hub, with the reason `handed_over`, and commit. That one commit sets the mark and releases the lock. Then write the client file, delete the copy, and print the result.

A failure before the hub has loaded rolls the lock's transaction back and deletes the copy. The laptop is still on its own store and the same command is run again. The hub may by then hold the laptop's `config.yaml`, which changes nothing on an empty hub.

**How long the lock is held.** Only the upload runs under the laptop's write lock. It takes at most 153 seconds: 260's retry time of 30 and connect time of 3, and `ADOPT_UPLOAD_SECONDS`, 120, the longest one whole attempt may take (D2). The count and the copy are local work, well under a second for a store the size of the PM's. A command on the laptop that needs the store meanwhile waits the store's busy time of 5 seconds and fails with `StoreBusyError`, exit 3, as on any busy store today.

### State Management

| State | Where | Ends by |
|---|---|---|
| A local store that is handed over | The store path, with the closed mark, reason `handed_over` | `amoeba leave` clears the mark and the machine runs on it again (D4) |
| The copy being sent | `<state home>/adoption-copy.sqlite3`, mode `0600` | Deleted when `adopt` ends, however it ends. One left by a crash is overwritten by the next `adopt` and deleted by `leave` |
| The upload on the hub | `<hub state>/adoption-upload.sqlite3` | Deleted when the upload or the load ends, however it ends, and at every hub start |
| The loading mark | The hub store's `closed_mark`, reason `loading` | Gone with the copy that replaces the store. Cleared when a load fails, and at hub start |
| The `adoption` row | The hub's store, one row | `amoeba hub empty` deletes it. Otherwise kept: it says where the store came from |
| A hub loaded by an adoption that never switched | The hub's store | `amoeba hub empty --yes`, then `adopt` again (D1, D5) |
| A saved certificate with no client file | Client state directory (260 D1), after an `adopt` that was killed. `join` removes it when `adopt` fails | Overwritten by the next `adopt` or `join`; deleted by `leave` |
| The laptop's `config.yaml` after adoption | Client config directory, unchanged | Not read while the machine is joined. Read again after `leave` |

## Technical Decisions

### D1 — What `adopt` refuses, and what a cut-off leaves
Status: decided

`adopt` looks at the laptop first. The rows are tried in order and the first that matches decides. Rows 1 to 4 write nothing.

| | The laptop has | `adopt <line>` does |
|---|---|---|
| 1 | `hub.yaml` in its config directory | Fails with `HubHomeError`, as the local opener does (260 D1, D2). A hub's own store is never adopted |
| 2 | A client file | Rejected as `already_joined`, naming the hub. `amoeba leave` first. A new token for a joined machine is `amoeba join <line>`, as today |
| 3 | No store at the store path | Rejected as `no_store`: nothing to adopt; names `amoeba join`. When a store set aside by `join --set-aside-local` is there, it names that file and says `amoeba leave` puts it back |
| 4 | A store with the closed mark | Rejected as `store_closed`, naming the hub in the mark. `amoeba join <line> --set-aside-local` finishes joining that hub (260 D4); `amoeba leave` goes back to the store |
| 5 | A store with no mark | The full flow in Data Flow |

Only write transactions check the mark; `Store.read()` does not. So after a cut past the mark, every write on the laptop names the hub, and a read still shows the store as it was handed over.

The mark is read on a read-only connection (`relocate._open_read_only`, renamed `open_read_only`), which makes no schema check and never creates a file. A store with no `closed_mark` table has no mark.

Rejected is exit 1, and a rejection's result carries a `code`. A hub that cannot be reached, a local `config.yaml` that is missing or does not load, and a file the laptop cannot write are operational errors, exit 3.

**The hub decides whether it is empty.** `adopt_begin` and the upload each refuse a hub that holds any record, as `hub_not_empty`, with every table that has rows and its count. There are two ways on, and the refusal names both:

- Keep the hub's records: `amoeba join <line> --set-aside-local`. The laptop's records stay in the set-aside store and are on no hub.
- Keep the laptop's records: `amoeba hub empty --yes` on the hub machine (D5), then the same `adopt` again.

**Where a cut-off leaves things:**

| Cut off | The laptop | The hub | Then |
|---|---|---|---|
| Before the hub loaded | On its own store, unchanged | Empty | Run `adopt` again |
| The upload's reply was lost | On its own store, lock still held | Loaded | The client's retry sends the same file. The hub knows it by its SHA-256 and answers `loaded` again without loading (D3). `adopt` goes on |
| `adopt` was killed after the hub loaded, before the mark | On its own store, unchanged | Loaded | `adopt` again is refused as `hub_not_empty`. `amoeba hub empty --yes`, then `adopt` again |
| `adopt` was killed after the mark, before the client file | Row 4: every write fails naming the hub; a read (`list`, the stand-in hook) still shows the store as it was handed over | Loaded | `amoeba join <line> --set-aside-local` finishes it, or `amoeba leave` goes back |

The third row is the price of the cut. It needs the command to be killed in the moment between the hub's reply and the laptop's commit, and it costs two commands. The 20261127 design avoided it with an adoption id, a content digest and four rules for a second load.

**After `leave`, the same hub is not empty.** `adopt` again is refused as `hub_not_empty`, with the same two ways on. Coming back to a hub that carried on without the laptop is `join --set-aside-local`.

- Rejected: a file lock so that `adopt` and `leave` never overlap. A second `adopt` waits on the store's write lock and fails with `StoreBusyError`, or finds the mark. A `leave` during an `adopt` either fails on the busy store or, after the mark, leaves a machine that is joined with an unmarked store it does not read. Both are states a later `leave` or `adopt` handles.

### D2 — The two hub calls
Status: decided

Neither is an operation and neither is in `SERVED_OPERATIONS`. Both need the token. Neither keeps a result under 260's repeat rule: `adopt_begin` gives the same answer when repeated, and the upload is made safe by the SHA-256 (D3).

| Call | Carries | Answers |
|---|---|---|
| `POST /call/adopt_begin` | The schema version and the config text | `ready`, with `config`: `written` (the hub had none), `same` or `replaced`. Or a refusal |
| `POST /adopt/store` | The copy as the body. Headers: `Amoeba-Store-Sha256`, `Amoeba-Row-Counts` (a JSON object of table to count) | `loaded` with the counts, or a refusal |

**`adopt_begin`** refuses a hub that is not empty (`hub_not_empty`). It also refuses when the schema version the laptop sends is not the version of the hub's store (`schema_differs`, with both versions and which side to upgrade). The laptop sends its code's `EXPECTED_SCHEMA_VERSION`: step 5's open brings its store to exactly that version before anything is copied. It validates the text with the config loader; a config that fails is `hub_error` with the loader's message. It then writes `config.yaml` through a temporary file and a rename (`wire.atomic_file.write_through_rename`). A hub that already has a different `config.yaml` has it replaced, and the result says so: the hub is empty, so that file has governed nothing, and the laptop's is the one the PM's records were made under. A config directory it cannot write to is `hub_error` naming the path.

**The tables.** `STORE_TABLES` in `store.adoption` is a module-level tuple naming every table of the store, each marked as one of three kinds:

| Kind | Tables | Counted and checked for emptiness | Emptied by `hub empty` |
|---|---|---|---|
| Record | `programs`, `members`, `checkouts`, `dependency_pairs`, `releases`, `questions`, `answers`, `standing_answers`, `messages`, `deliveries`, `message_rejections`, `wakes` | Yes | Yes |
| The hub's own, kept | `machines`, `machine_runs`, `closed_mark` | No | No |
| The hub's own, emptied | `sessions`, `call_results`, `adoption` | No | Yes |
| One fixed row | `schema_meta`, `owners`, `pm_marker` | No | No |

The tables were read from a freshly migrated store on 20261129. `sessions` is emptied with the records because a session row refers to a member; each open session writes its row again at its next tick.

**Empty** means no row in any record table. So another machine's open session does not make a hub count as not empty. The emptiness check, the counts and the emptying are all built from this constant, so their SQL composes from constants only; no table name is read from `sqlite_master` or from a request and put into SQL. A test asserts the tuple holds exactly the tables of a freshly migrated store, so a table a later migration adds fails that test until it is listed. The `Amoeba-Row-Counts` header holds one count for each record table. It is parsed as JSON and checked against the record tables' names: a key that is not one of them, or one missing, is refused as `malformed_call`. 260's 64-character rule is for the call id and the client version, the values the hub stores and shows, and does not apply to it.

New refusal codes in `RefusalCode`, with their statuses in `REFUSAL_STATUS`: `hub_not_empty` and `schema_differs`, 409, as for `call_id_reused`; `copy_damaged`, 422.

`hub/calls.py::_check_without_store` admits `adopt_begin` beside `hello`, `SERVED_OPERATIONS` and `STEP_CALLS`, and `hub/call_work.py::call_result` sends it to `hub/adoption.py`. It runs inside `store.call_scope()` like every hub call, so the loading mark refuses it with no check of its own.

**The door version does not change.** These are added calls and added codes. `ADOPT_UPLOAD_SECONDS` and `UPLOAD_IDLE_SECONDS` are used by the upload alone and nothing is worked out from them, so they stay outside 260's pinned tuple (the architecture already makes this exception).

**The upload** is the one call whose body is not JSON, so it has its own route. The token is checked before any of the body is read. The route takes the body in chunks. Each chunk's write and hash, and the whole of the load, run in worker threads through `anyio.to_thread.run_sync`, as 260's calls do. Every refusal is a line in the hub's log (260 D16).

| Case | The hub |
|---|---|
| No `Content-Length`, or a missing header | Refuses as `malformed_call` before reading the body |
| Another upload is in progress (one in-process flag) | Waits for it, up to `upload_seconds`, so a retry is not refused by its own first attempt. Once it holds the flag it answers `loaded` from the `HEADER_STORE_SHA256` value when the `adoption` row holds it, before reading the body. It refuses as `hub_error`, saying an adoption is loading, only when the wait runs out |
| The connection closes before `Content-Length` bytes arrive | Deletes the partial file and logs one line. The client sees no reply and retries. A client that closes its TLS socket without a close-notify may be noticed only when the idle time below runs out |
| No body bytes arrive for `UPLOAD_IDLE_SECONDS` (30) | Deletes the partial file, logs one line, and answers an empty-body 408 with `Connection: close`. That is not the door's envelope, so the client reads it as no reply (260 D6) and retries. ASGI has no way to close a connection with nothing sent |
| The disk fills while the body, the prepared copy or the store is written | Refuses as `hub_error` with the operating system's message and the path. The hub's store is untouched. The exit is freeing space |
| The whole body arrived and its SHA-256 is not the header's | Refuses as `copy_damaged` |

The client sends the body in chunks, with 260's retry. One attempt may take `ADOPT_UPLOAD_SECONDS` (120) from its first byte to the reply. The client checks the time between chunks and sets what is left as the socket's wait, so a slow upload cannot hold the laptop's lock past the bound in Data Flow. A store too large to send in that time fails with `HubUnreachableError`, giving the store's size and the time allowed. A lost reply is retried only while the retry time (30 s) from the first attempt's start has not run out, so an attempt that itself ran longer is not followed by another (the 153-second bound holds). The hub keeps its own limits, in `UploadTimes`: a declared length above `ADOPT_MAX_BYTES` (1 GiB) is refused as `malformed_call` before any body byte is read, and a body not whole after `upload_seconds` is stopped like an idle one, so a machine with a token cannot fill the state disk with one request. The ways on are a faster connection to the hub, or `join --set-aside-local`. Both sides read their limits from an `UploadTimes` dataclass in `wire.times` (the pattern of 260's `DoorTimes`), so a test passes shorter ones.

### D3 — The load
Status: decided

The hub's store is replaced whole, in one SQLite backup call.

1. Write the body to `adoption-upload.sqlite3` and check its SHA-256.
2. **A repeat.** When the hub's `adoption` row holds this SHA-256, answer `loaded` with the stored counts and load nothing. The route makes this check once it holds the upload flag, from the header's value before it reads the body (D2); `load` makes it again.
3. In one write transaction on the hub's store: refuse unless it is empty (D2), read the hub's machines, set the loading mark, and commit.
4. Prepare the upload, in one transaction on that file:
   - delete every row of its `sessions`, `machine_runs` and `call_results`, which describe programs on the laptop;
   - rename its `local` machine to the calling machine's name and give it the token hash the hub holds for that machine. This row stands for the calling machine from here on, in place of the row `invite` made on the hub;
   - insert each of the hub's machines other than the calling one, with a new id and the copy's owner;
   - write the `adoption` row: the SHA-256, the time, and the counts.
5. Count the upload's record tables and compare them with the header. A difference is `copy_damaged` and stops here, so the hub's store has not been touched.
6. Copy the upload into the hub's store with the backup call, in one step. The prepared upload has no mark, so this also ends the loading mark. The destination is opened without creating it, as `open_hub_store` does (260 D12).
7. Answer `loaded` with the counts. In a `finally`: clear the loading mark if step 6 was not reached, and delete the upload with its side files. The clear is made on a plain connection, as 260 clears a mark in `leave`, because a store write would be refused by the mark it is clearing.

Step 6 was tried on 20261120 with Python 3.13.7 and SQLite 3.50.4, with the destination in WAL mode and other connections open on it. The copy lands as one transaction: a writer that arrived during it waited and then saw the new rows, a reader inside a transaction kept its old view until it ended, and the `AUTOINCREMENT` counters came with the copy. `tests/hub/test_adoption_load.py` pins this.

**The loading mark.** Between the read in step 3 and the copy in step 6, a write to the hub's store would be removed by the copy. That includes a `hub rm-machine` or a re-invite, whose old token would work again. So step 3 sets 260's closed mark on the hub's store, with the reason `loading` (D6). Every write transaction checks the mark right after it takes the lock (260 D4), in the serving process and in an admin command alike, and fails saying an adoption is loading. A call is refused as `hub_error`; an admin command exits 3. Either is run again. A hub that crashes between steps 3 and 6 leaves the mark set, and `amoeba hub serve` clears a `loading` mark, and deletes a left-over upload, when it starts (`hub/start.py::prepare_start`, after the store is opened and migrated), since no load can be running then.

The load takes well under a second for a store the size of the PM's (280 KB on 20261129). A tick that arrives while the mark is set is refused at once, not held, and is a skipped tick (263 D4).

- Rejected: `ATTACH` and `INSERT ... SELECT` per table. It has to order tables for foreign keys and carry the sequence counters by hand.
- Rejected: replacing the store file. A call that had the old file open would write into it after the rename.

### D4 — A store that was handed over, and `leave`
Status: decided

A store that `adopt` handed over stays at the store path with the closed mark. Nothing is copied aside and nothing is deleted, so there is no moment when the laptop's records exist only on the hub.

**What the mark does.** Every write transaction checks the mark right after it takes the lock (260 D4) and fails with `LocalStoreClosedError`. That check is 260's and does not change. Its text does: with the reason `handed_over` it names the hub and says `amoeba leave` puts the machine back on this store, or `amoeba join <line> --set-aside-local` finishes joining. With the reason `loading` it says an adoption is loading and to run the command again (D3).

**`amoeba leave` is the undo, and it already works.** 260's `leave` runs `put_back`, which clears the mark in place when the marked store is at the store path, and then deletes the client file and the certificate. After it the machine runs on its own store as it did before the adoption. This slice changes two things in `leave`:

- It deletes a left-over `adoption-copy.sqlite3` with its side files.
- When it cleared a mark in place, its output says the machine is back on its own store as it was when it was handed over, and that what the hub recorded since is not in it.

`amoeba join` and `join --set-aside-local` are not changed.

- Rejected: copying the store aside and deleting the original, as 260's set-aside does. An older program that finds no file at the store path creates an empty store there.
- Rejected: a backup before `adopt`. `adopt` deletes nothing; the store itself is the copy to go back to.

### D5 — `amoeba hub empty`
Status: decided

A hub admin command, run on the hub machine, in the container with `docker exec`. It is the exit for a hub that holds records nobody wants there: a cut-off adoption (D1), or a hub the PM wants to adopt into after trying it out.

- `amoeba hub empty` with no flag changes nothing. It prints each table that has rows with its count, and says to add `--yes`. Exit 1.
- `amoeba hub empty --yes` takes a backup first with `admin.backup` (260 D15) and prints its path. Then, in one write transaction that holds the hub's write lock from start to end, it deletes every row of every record table and of `sessions`, `call_results` and `adoption` (D2). It prints the counts it deleted.

Machines, their tokens, the certificate, `config.yaml` and each machine's reported runs are kept, so no machine needs a new invite. A session's row is written again at its next tick.

The deletes run with `PRAGMA defer_foreign_keys = ON`, so the tables need no order: every table that refers to a record table is emptied in the same transaction (the foreign keys were read from the schema on 20261129: no kept table refers to an emptied one), and the check is made once at the commit. Tried on 20261129 with SQLite 3.50.4. A test empties a fully seeded hub store and asserts the commit succeeds and `PRAGMA foreign_key_check` is clean.

It can run while the hub serves. A machine that calls afterwards finds no members and no records, as on a new hub. The undo is 260's restore: stop the hub, move `amoeba.sqlite3` out of the state directory (a restore refuses a directory that holds a working hub), and start the hub once with `--from-backup <path>`. The backup is a timed one, so it is kept until `backups_kept` newer timed backups exist: two weeks at the shipped values of 14 kept and one a day.

The command needs a ready hub, like `invite` (260's guard). While a loading mark is set its write is refused by the mark, like any admin command's (D3), with exit 3 and the text that an adoption is loading. A second `hub empty` started while one runs waits on the write lock and then finds nothing to delete.

- Rejected: emptying by starting the hub on a new state directory. It makes a new certificate, so every machine needs a new invite, and it is done by moving files.

### D6 — The schema: migration 015
Status: decided

`015_adoption.sql` adds one table, `adoption`, holding at most one row: `loaded_sha256` (text), `loaded_at`, and `counts` (the JSON the load answered with). A local store's is always empty; only a load writes it.

`closed_mark` gains `reason`, nullable text, one of `handed_over` and `loading`, pinned to the enum `ClosedMarkReason` in `store/vocabulary.py` by the vocabulary test (`ClosedReason` there is a question's). The migration sets a row written before it to `handed_over`, which is what every mark before this slice meant, so the column is never null in a migrated store; `Store._refuse_if_closed` refuses a null as store damage and never reads it as a reason. `SELECT_CLOSED_MARK` keeps its two columns, because `set_aside._mark_of` reads a store set aside by an older release on a read-only connection with no migration; a new `SELECT_CLOSED_MARK_REASON` is read only by `Store._refuse_if_closed`, which runs on a migrated store. `REPLACE_CLOSED_MARK` and its writers (`write_closed_mark` in `store/machines.py`, `_write_mark` in `store/set_aside.py`) take the reason.

`EXPECTED_SCHEMA_VERSION` becomes 15. The migration runs on a hub at its next start, with the hub's own backup before it (260 D15), and on a local store at its next command, with the release script's backup before it as for every migration.

### D7 — The stand-in hook on a joined machine
Status: decided

`gather_standing` in `cli/stand_in_command.py` opens the local store and reads the standing answers from it. A joined machine has no local store in use, so the hook reads nothing there, or fails on a marked store.

It calls the `list` operation's standing view through `wiring.invoke` instead, as the CLI's `amoeba list standing` does, with `after_step=False` so that the hook starts no clean-up or waiting work. That goes to the hub on a joined machine and to the local store on one that is not. `list` needs a directory, so `gather_standing` takes the hook's `cwd`. `wiring.invoke` gains a `door_times` keyword that it passes to `client.call`, and the hook passes `TICK_TIMES` (one attempt, at most `TICK_BOUND_SECONDS`), so a dead hub cannot push the hook past its 120-second limit. The result is a `StandingView`; the hook builds the same `- [reach] text` line from each row's `reach` and `text`, and the view leaves withdrawn answers out unless asked. A hub that cannot be reached gives the line the hook already prints when the store cannot be read, with the error's text, and the hook goes on without standing answers, as it does today for a store it cannot read. A rejected result is handled the same way.

### D8 — Tests
Status: decided

Adoption's tests are in `tests/hub/test_adopt*.py`, on a fixture laptop home (`tests/laptop_home.py`): a store seeded with `tests/store/seed.py`, with members, questions, answers, a note and a request, wakes and standing answers, a `config.yaml` copied from `config/starter_config.yaml`, and no client file. The hub is 260's in-process hub.

A cut is made with a hook on `adopt_local` (`AdoptHooks`, the pattern of 260's `DoorHooks`): after the upload's reply and after the mark. The load takes `LoadHooks` the same way: `after_loading_mark`, `before_copy` (between steps 5 and 6, so a writer can wait on the copy) and `before_reply` (so a test can lose the upload's reply after the load). The upload route takes `UploadHooks.after_chunk`, so a test can make the hub read slowly.

`tests/load/test_no_cf_under_write_lock.py` gains a case for `adopt`: every `cf` call is made with no write lock held. The door load test (260 D18) runs unchanged.

### Departures from the parent documents

The architecture's adoption section is amended in the same commit as this design, so that the two agree. What still differs:

| Parent says | This design | Why |
|---|---|---|
| The store is renamed to a dated backup | It stays at its path, marked | Nothing is deleted by `adopt`, and an older program that found no file would create an empty store (D4) |
| The door is HTTPS with JSON | The upload's body is the store copy, on its own route | A store is not a JSON document (D2) |
| Every writing call keeps its result for a repeat | The two adoption calls keep none | A repeat is answered from the hub's state and the SHA-256 (D2, D3) |

### Amendments to 260

| Design says | This slice |
|---|---|
| 260 D4: `leave` puts a set-aside store back and deletes the client file and the certificate | Also: it deletes a left-over `adoption-copy.sqlite3`, and says what it put the machine back on (D4) |
| 260 D4: the closed mark's refusal names the hub and `amoeba leave` | One text for each reason, `handed_over` and `loading` (D4) |
| 260 D12: `closed_mark` holds `hub_address` and `closed_at` | Also `reason` (D6). With reason `loading` the hub writes the path of its own store in `hub_address`, as it has no address there; the mark's refusal text for `loading` does not read it |
| 260 D13: the hub admin commands are `serve`, `invite`, `machines`, `rm-machine`, `backup` | Also `empty` (D5) |
| The stand-in hook (20261121) reads standing answers from the local store | It reads them through `wiring.invoke` (D7) |

## Implementation Details

### Migration Plan

- **The data.** A store is copied, not transformed: the hub's store is the laptop's store with one machine renamed (D3).
- **Behavior kept.** Every operation's document and result are unchanged. A machine that does not run `adopt` sees one change, migration 015, which adds an empty table and an empty column.
- **What changes for the PM after he adopts:** the config is edited on the hub, and the laptop needs the hub to be up.

### API Contracts

```
amoeba adopt <line> [-j]
amoeba hub empty [--yes] [-j]
```

`adopt`'s result: `outcome` (`adopted`), `hub`, `machine`, `counts`, `config` (`written`, `same`, `replaced`) and `store` (the handed-over store's path). Its text ends with one line saying that an agent session opened before this release must be restarted, and that one opened since uses the hub from its next call. A rejection's result has a `code`: `already_joined`, `no_store`, `store_closed`, `hub_not_empty`, `schema_differs`. Exit codes are today's: 0 done, 1 rejected, 2 usage, 3 error.

`hub empty`'s result: `emptied` (true or false), `backup` (the path, when emptied) and `counts`.

`adopt` is registered in `cli/parser.py::build_parser` from `cli/adopt_command.py`, dispatched in `cli/main.py`'s CLI-only chain, and joins `CLI_ONLY_COMMANDS`.

### Database / Storage Schema

Migration 015 as in D6. `tests/store/test_migration_015.py` covers a schema-14 fixture's row counts unchanged, an empty `adoption` table, a second `adoption` row refused, and `closed_mark.reason`.

## Integration Points

### Provides to Other Slices

- **`amoeba adopt` and `amoeba hub empty`,** which 265's set-up page names.
- **`tests/laptop_home.py`,** a seeded home that is not joined.

### Consumes from Other Slices

260 to 263, as listed under Interfaces Required.

## Success Criteria

### Functional Requirements

- A fixture laptop store with members, questions, requests, standing answers and wakes is adopted. The count of every record table on the hub equals the laptop's, and `list` from the laptop shows the same records as the store held. The laptop's own session rows, reported runs and kept results are not on the hub.
- The laptop's machine on the hub has the name in the join line, and its checkouts, questions and wakes belong to it. A second machine invited before the adoption still joins with its line afterwards, and a session of it open during the adoption does not make the hub count as not empty.
- Adoption into a hub that holds a member is refused as `hub_not_empty` by `adopt_begin`, with the tables and counts and both ways on. Nothing on the laptop is opened or marked.
- `adopt` on a joined machine, with no store, with a marked store, and in a home that holds `hub.yaml` is each refused as D1 says, and leaves no new file and the store's rows as they were.
- `adopt` with no local `config.yaml`, and with one that does not load, each stop with exit 3 before the hub is called. Every `cf` call is made with no write lock held.
- A command that was waiting on the store's lock when it was handed over fails its write with `LocalStoreClosedError` naming the hub, and the store's counts do not change.
- The upload's reply is lost and the client's retry sends the file again: the hub answers `loaded`, loads once, and `adopt` finishes.
- The machine that uploads is removed from the hub during the upload: the load is refused as `hub_error`, no `loading` mark is left, and the hub takes writes.
- A reply to the upload that does not say `loaded` stops `adopt` with a `hub_fault` refusal before the laptop's store is marked. A fault inside the hub's load is a `hub_fault` reply with its traceback in the hub log.
- A closed mark whose reason is null is refused as store damage, not read as `handed_over`; a store with an older mark has its reason set by migration 015.
- `gather_standing` given a result that is neither the standing view nor a rejection returns the "could not be read" line.
- `hub empty --yes` takes its backup while holding the write lock, so no call commits between the backup and the delete.
- A hub that deletes the upload file with an error still frees the upload flag; a declared length over the maximum, and a body that trickles past the total time, are refused or stopped with no file left.
- `adopt` cut off after the upload's reply: the laptop is unmarked and works on its own store, and `adopt` again is refused as `hub_not_empty`. After `amoeba hub empty --yes` the same `adopt` adopts, and the hub holds one copy of the data, with a row written locally between the attempts in it.
- `adopt` cut off after the mark: every write names the hub, and `list` still reads the store as it was handed over. `join <line> --set-aside-local` leaves the machine joined with the hub's records, and in a second run `leave` puts it back on its own store.
- An upload cut off partway, and one that sends nothing for `UPLOAD_IDLE_SECONDS`, each leave no file on the hub and the hub's store as it was. A full disk is refused as `hub_error` with the store as it was. An attempt still sending after `ADOPT_UPLOAD_SECONDS` (set small by the test) is stopped by the client, and `adopt` fails with the store's size and the time allowed, with the lock released and nothing marked.
- An upload with a wrong SHA-256 or a wrong count is refused as `copy_damaged`, and one whose count header names an unknown table or lacks one as `malformed_call`; the hub's store is as it was. A call from another machine during a load is refused and nothing of it is stored. A `hub rm-machine` during a load is refused, and a hub started with a `loading` mark clears it. A tick during a slow upload is answered inside the load test's 2 seconds.
- The hub with no `config.yaml` gets the laptop's (`written`); one with a different file has it replaced (`replaced`); the same call again says `same`. The laptop's file is not changed.
- `hub empty` with no flag changes nothing and prints the counts. With `--yes` it prints a backup's path, every record table is empty, the machines and their tokens still work, and a hub whose store file was moved away and started once with `--from-backup` on that path holds the records again. It is refused during a load.
- `leave` after an adoption clears the mark, deletes the client file, the certificate and a left-over copy, and says what the machine is back on. `list` then shows the records the store held at adoption. `adopt` with a new line for the same hub is then refused as `hub_not_empty`; for a second, empty hub it adopts.
- The stand-in hook on a joined machine reads the hub's active standing answers, on a machine that is not joined reads the local store's, and with the hub down prints its could-not-read line and goes on.
- Every existing test of `join`, `join --set-aside-local` and `leave` passes with its assertions unchanged, apart from the mark's text and the reason parameter.

### Technical Requirements

- `ruff`, `pyright` strict and the full `pytest` run pass. The door load test passes its bounds.
- `STORE_TABLES` equals the tables of a freshly migrated store, and no statement in `store.adoption`, `hub.adoption` or `hub.admin` is built from a name read at run time (an AST test).
- `docs/cli-contract.md` has `adopt`, `hub empty`, the three refusal codes and `leave`'s new output; `docs/store-contract.md` has migration 015. `tests/test_contract_docs.py` pins them.

### Integration Requirements

- A machine that never runs `adopt` works as before: the whole existing suite passes.

### Verification Walkthrough

Run on 20261202 by the implementing agent. The test files, in this order:

```bash
uv run pytest tests/hub/test_adopt.py tests/hub/test_adopt_cut_off.py tests/hub/test_adoption_load.py tests/hub/test_hub_empty.py
# 37 passed
uv run pytest tests/hub        # 520 passed
uv run pytest --ignore=tests/hub   # 5877 passed (the full suite is 6397 tests, 0 failed)
```

By hand, in throwaway homes under `/tmp/walk264` (removed at the end), with no
Squadron or Context Forge state touched. The hub home holds `hub.yaml` (`bind:
127.0.0.1`, a free `port` and the same in `address`, `backup_dir`, `backup_hours: 24`,
`backups_kept: 14`, `hub_log_max_bytes`, `hub_logs_kept`). The laptop home is seeded
by `tests/laptop_home.py`'s `make_laptop_home` (run from a script with
`AMOEBA_HOME=/tmp/walk264/laptop/home`), and its `cf` stub directory is put first on
`PATH`, since the seeded store holds a member with no name.

```bash
AMOEBA_HOME=/tmp/walk264/hub-home amoeba hub serve &      # amoeba hub: serving on 127.0.0.1:<port>
AMOEBA_HOME=/tmp/walk264/hub-home amoeba hub invite laptop  # prints the join line <address>,<fingerprint>,<token>

export AMOEBA_HOME=/tmp/walk264/laptop/home PATH=/tmp/walk264/laptop/laptop-bin:$PATH
amoeba list standing      # two standing answers, from the local store
amoeba adopt <line> -j    # {"outcome": "adopted", "hub": "127.0.0.1:<port>", "machine": "laptop", "counts": {"programs": 1, "members": 2, "checkouts": 2, "dependency_pairs": 1, "releases": 1, "questions": 1, "answers": 1, "standing_answers": 2, "messages": 2, "deliveries": 2, "message_rejections": 1, "wakes": 1}, "config": "written", "store": ".../amoeba.sqlite3"}
amoeba list standing      # the same two, now from the hub
amoeba leave              # this machine is back on its own store, as it was when it was handed over; what the hub recorded since is not in it
                          # removed .../client.yaml
                          # removed .../pinned-hub-cert.pem
amoeba list standing      # the same two, from the local store
amoeba adopt <line> -j    # {"outcome": "rejected", "code": "hub_not_empty", "message": "...the hub already holds records: programs (1), members (2), ... Either keep the hub's records with `amoeba join <line> --set-aside-local` ..., or keep the laptop's: run `amoeba hub empty --yes` on the hub machine and then the same `amoeba adopt <line>` again"}  (exit 1)

AMOEBA_HOME=/tmp/walk264/hub-home amoeba hub empty        # "the hub holds:" and each table's count, "nothing was changed; add --yes to delete these" (exit 1)
AMOEBA_HOME=/tmp/walk264/hub-home amoeba hub empty --yes  # backup: /tmp/walk264/backups/timed/<stamp>, then "deleted:" and the counts (exit 0)
amoeba adopt <line>       # adopted: ...; "the hub's config.yaml: same"; ends with the line about agent sessions (exit 0)
amoeba list standing      # the two answers, from the hub
amoeba leave              # back on the local store
```

The undo of `hub empty --yes`, run on the same hub (it held the second adoption):

```bash
export AMOEBA_HOME=/tmp/walk264/hub-home
amoeba hub empty --yes                         # backup: <path>, deleted: ...
amoeba hub empty                               # the hub holds no records; nothing to delete (--yes not needed)
# stop the hub, then move the store out of the state directory:
mv /tmp/walk264/hub-home/amoeba.sqlite3* /tmp/walk264/moved/
amoeba hub serve --from-backup <path>          # amoeba hub: the old files were moved to .../replaced-<stamp>
                                               # amoeba hub: serving on 127.0.0.1:<port>
amoeba hub empty                               # the hub holds: programs: 1, members: 2, ... (the records are back)
```

Clean-up: stop the hub (`pkill -f "amoeba hub serve"`) and `rm -rf /tmp/walk264`.

## Risk Assessment

### Technical Risks

- **The PM's live store is copied to a hub by this slice's code,** when he runs the command.
- **The load replaces a store that is being served.**
- **`hub empty` deletes records.**

### Mitigation Strategies

- The laptop's store is never renamed or deleted by `adopt`. Its one lasting change is the mark, and `leave` clears it. So the worst outcome of any failure is a laptop still on its own store.
- The backup call's behavior was tried before design and is pinned by a test with a writer and a reader open during the load (D3).
- `hub empty` does nothing without `--yes`, takes a backup first, and its undo is one start of the hub.

## Implementation Notes

### Development Approach

1. Migration 015, `store.adoption`, the mark's reason and texts.
2. The hub's side: `adopt_begin`, then the upload route and the load with its mark.
3. `hub empty`.
4. `adopt` on the laptop, with the cuts.
5. `leave`, and the stand-in hook.
6. The documents.

### Special Considerations

- **Security.** The upload is the whole store. It goes over the pinned connection, the token is checked before the body is read, and both copies are mode `0600` and deleted when the call ends.
- **Destructive statements.** `hub empty --yes` is the one place a `DELETE` runs against a store in use. The person who runs it on a hub designates that hub by running it. Every test of it runs on a fixture hub the test made.
- **The live store.** No task in the slice touches it. The PM's `adopt` writes one thing to it, the mark.
- **The hub's `PATH`** still holds no `cf`, `sq` or `git`. `cf` is called on the laptop only.

## Operator Walkthrough

Done as the PM running it, from a laptop with a local store to a laptop that is a client, with every way it can be cut off and the way back.

**Getting there**

- **Start.** With a hub up and empty: `amoeba hub invite laptop` on the hub machine prints a join line, and `amoeba adopt <line>` on the laptop does the rest. It prints the counts and what happened to the hub's config.
- **Sessions were open on the laptop.** `adopt` goes through. A session of this release uses the hub from its next call. An older one was already failing, since the store was migrated, and must be restarted; `adopt`'s last line says so.
- **The local `config.yaml` is missing, or holds a wrong value.** Exit 3 before the hub is called, with the file and key named. Run again.
- **The hub is not empty.** Refused before the laptop's store is opened, with what the hub holds. Keep the hub's records with `join --set-aside-local`, or the laptop's with `amoeba hub empty --yes` on the hub machine and `adopt` again.
- **The hub is on another release.** Refused as `schema_differs`, with both versions and which side to upgrade.
- **The hub cannot be reached.** The error names the address. Nothing changed. Run it again.
- **`cf` fails while the members are named.** Exit 3 before the store is copied or anything is uploaded. The hub may hold the laptop's `config.yaml` by then, which changes nothing on an empty hub. Run it again.
- **The laptop's or the hub's disk is full.** Exit 3, or refused, with the path. The partial file is deleted. Free space and run again.
- **The upload stalls, drops, or is too slow.** The hub deletes what it received. The laptop retries, then fails naming the address, or the size and the time allowed. Nothing is marked. Run it again on a better connection.
- **`hub rm-machine` or `hub invite` is run during a load.** It fails saying an adoption is loading. Run it again; the load takes under a second.
- **The hub crashes during a load.** It clears the loading mark when it starts, and its store is as it was. Run `adopt` again.
- **A pause hook fires on the laptop during the adoption.** Before the lock its question is in the copy. During the lock, or after the mark, it fails, and its run shows on `list` afterwards as a paused run with no record, with the command to handle it, as a missed hook does today.

**Cut off partway**

- **Killed after the hub loaded, before the mark.** The laptop is still on its own store and works. `adopt` again is refused as `hub_not_empty`. On the hub machine `amoeba hub empty --yes`, then `adopt` again.
- **Killed after the mark, before the client file.** Every write on the laptop fails naming the hub and the two commands that end it (a read such as `list` still shows the store as it was handed over): `amoeba join <line> --set-aside-local` finishes, `amoeba leave` goes back.

**As a client, and going back**

- **Changing a setting.** Edit `config.yaml` on the hub. The laptop's own file is still there and is not read while the machine is joined.
- **Leaving.** `amoeba leave` puts the machine back on its own store, as that store was when it was handed over. It says that what the hub recorded since is not in it.
- **Coming back after leaving.** The hub is not empty. `join --set-aside-local` joins it and sets the laptop's store aside; or `hub empty --yes` and `adopt` puts the laptop's store on it in place of what it held.
- **Emptying the hub by mistake.** Stop the hub, move `amoeba.sqlite3` out of the state directory, and start it once with `--from-backup` and the path `hub empty` printed.
- **A machine that never adopts.** Nothing changes for it.

**Dead ends found.** None that needs a file edited. One choice has no merge: when the hub holds records and the laptop does too, one store is served and the other is not. Every refusal that meets it names the command that keeps each, and neither choice deletes the laptop's store.

## Slice Notes

Written 20261202 while implementing and running the walkthrough above.

- Every step of the walkthrough gave the result the design states. The full suite passed (6397 tests, 0 failed).
- The `hub empty` undo needs the store moved out of the state directory first: `--from-backup` refuses a directory that holds a working hub (design text corrected in task 4).
- `adopt` text output was run once without `-j` (second adoption); the first used `-j` as the sequence says.
- The stand-in hook's standing read now goes through `wiring.invoke`, which loads `config.yaml`. A machine with no `config.yaml` gets the could-not-read line where the old direct store read worked; `amoeba init` writes one. A broken `AMOEBA_HOME` still fails the hook before the model is asked.
- uvicorn hands the upload route the 240 KB copy in about two body chunks, not one per `chunk_bytes`, so the too-slow test pauses 1.5 s per hub-side chunk and gives the client one attempt (`DoorTimes(retry_seconds=0.0)`).
- No dead end found that needs a file edited.
