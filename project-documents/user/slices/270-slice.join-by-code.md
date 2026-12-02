---
docType: slice-design
slice: join-by-code
project: amoeba
parent: user/architecture/260-slices.the-hub.md
dependencies:
- 260
- 264
interfaces: []
dateCreated: 20261202
dateUpdated: 20261202
status: complete
turns: 20
promptTokens: 1393625
cachedTokens: 1235359
cacheWriteTokens: 158240
completionTokens: 33220
durationSeconds: 341.8
costUsd: 4.108391
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 4.1083906
    completionTokens: 33220
---

# Slice Design: join-by-code

## Overview

A machine joins a hub today with a join line: an address, a 64-character certificate fingerprint and a 43-character token, on one line. It only moves by copy and paste, and the first real hub (hammerhead) printed one that could not be typed on the machine that needed it.

This slice replaces the line with three things a person can type: the hub's address, the machine's name, and a one-time code of eight letters and digits. The client and the hub prove to each other that they know the code, with the hub's certificate inside the proof, and the hub then hands the machine its token over that connection. The join line, its parser and every command form that takes or prints one are deleted.

## Value

User value. A hub on another machine can be joined, or adopted into, by reading `K7QM-3XRT` off one screen and typing it on another. The token and the fingerprint never pass through a person, so neither ends up in a chat window, a shell history or a clipboard manager.

## Technical Scope

Included:

- The code: its alphabet, how it is typed, its lifetime (`invite_minutes` in `hub.yaml`) and its wrong-try limit.
- `amoeba hub invite` printing the address, the code and its end time, in text and JSON.
- The exchange: one route the hub answers without a token, and the client's side of it.
- `amoeba join <address> --id <machine> [--code CODE]` and `amoeba adopt <address> --id <machine> [--code CODE]`.
- `amoeba hub machines` showing a waiting code.
- Migration 016 (three columns on `machines`). The door version stays 5 (Departures).
- `scripts/hub_setup.py`: it prints what `invite` prints.
- Deleting `amoeba.wire.join_line`, `normalize_fingerprint`, the line forms of `join` and `adopt`, and their tests. Fixtures join by code. Every message that names `join <line>` or `adopt <line>` is reworded (Migration Plan).
- Documents: `docs/cli-contract.md`, `docs/config-contract.md`, `docs/store-contract.md` (the new columns), `docs/hub-setup.md`, `hub.yaml.example`, `README.md`, the comment block in `docker/compose.example.yaml`, and the architecture (`260-arch.the-hub.md`), amended with this design.

Excluded:

- Finding hubs on the network (`ecorkran/amoeba#54`, open, read 20261202).
- `join --address`, `leave`, `--set-aside-local`, the client file's three keys and the pinned certificate: unchanged.
- 264's checks, upload and load: unchanged, apart from the message wording and the three columns the load carries.
- No new dependency.

## Dependencies

### Prerequisites

- 260 (the door, machines, `invite`, `join`) and 264 (`adopt`), both merged.
- `hashlib.scrypt` and `hmac` from the standard library. Checked on this machine 20261202: scrypt with N=2^17, r=8, p=1 takes 0.24 s, and raises `memory limit exceeded` unless `maxmem` is passed (OpenSSL's default cap is 32 MiB).

### Interfaces Required

- `client.trust.fetch_certificate` and `client.join.join`'s steps after the fingerprint check (save the certificate, `hello`, `between`, client file).
- `hub.app.create_app`, `hub.call_refusals.Refuser`, `hub.hub_log.refusal_line`, `wire.protocol.parse_reply`, `client.call.result_of_reply` and the door-version header.
- `store.machines`: the machine row, `hash_token`, `list_machines`.
- `store.adoption.read_hub_machines`, which carries the hub's machines across an adoption load.

## Architecture

### Component Structure

| Module | Change |
|---|---|
| `wire/join_code.py` (new) | The code's alphabet and length, `new_code()`, `format_code()`, `normalize_code()`, `derive_key()`, `client_proof()`, `hub_proof()`, and the scrypt (with `SCRYPT_MAXMEM`) and limit constants. Shared by the hub and the client, like `wire/times.py`. |
| `wire/address.py` | `DEFAULT_HUB_PORT` and `with_default_port()`. |
| `wire/protocol.py` | `JOIN_PATH` and `RefusalCode.JOIN_REFUSED`. The exchange's request and result models (`JoinRequest`, `JoinResult`) live in `wire/join_code.py`, because `protocol.py` is already at the file-length limit. |
| `wire/join_line.py` | Deleted. `JoinError` moves to `client/errors.py`; `wiring.py` imports it from there. |
| `wire/fingerprint.py` | `normalize_fingerprint` deleted. `fingerprint()` stays: it is the certificate's part of the key's salt. |
| `store/schema/016_join_by_code.sql` (new) | Three columns on `machines`. |
| `store/machine_invites.py` (new) | `set_invite`, `read_invite`, `count_wrong_try`, `clear_invite`, `spend_invite`. SQL in `store/sql_machines.py`. |
| `store/machines.py` | `invite_machine` is deleted (D3). `MachineRow` gains the waiting code's end time. |
| `hub/join_exchange.py` (new) | The hub's side of the exchange. |
| `hub/app.py` | A third route, `POST /join`. `create_app` takes the join handler as a new argument; its callers are `cli/hub_commands.py` and `tests/hub/in_process_hub.py`. |
| `hub/calls.py` | `_CALL_ORDER` becomes the public `CALL_ORDER`, which `hub/join_exchange.py` imports. The door-version refusal message moves from `_check_without_store` into `door_version_message(door_version, sent)`, which the exchange also imports, so the message is defined once. |
| `hub/hub_log.py`, `hub/call_refusals.py` | `refusal_line` and `Refuser.refuse` take an optional cause (D4). |
| `hub/admin.py` | `invite` makes a code and no token. `machines` returns each machine's waiting code, if it has not ended. |
| `hub/hub_config.py` | `invite_minutes`. |
| `client/exchange.py` (new) | The client's side of the exchange. |
| `client/call.py` | The retry loop inside `call` becomes `send(address, context, path, body, headers, times)`, used by `call` and the exchange. `send` raises `NoReplyError(elapsed_seconds)` at the retry time and lets `ssl.SSLCertVerificationError` pass out, so `call` and the exchange each build their own unreachable and certificate errors. `result_of_reply` and `certificate_error` take the address and the machine's name in place of a `ClientFile`. |
| `client/trust.py` | `pinned_context` also takes a certificate held in memory. |
| `client/join.py` | `join` takes the address, the machine and the code in place of a `JoinLine`. Its `between` takes the probe `ClientFile` (address, `MACHINE_PLACEHOLDER`, the token from the exchange) as its one argument, because the token no longer exists before the exchange. |
| `wiring_door.py`, `wiring_adopt.py` | Take `address`, `machine` and a reader `Callable[[], str]` in place of a line's text. The reader only returns the already-checked `--code` or prompts at the terminal; the wiring calls it after its local checks and before the first network call. |
| `cli/join_command.py`, `cli/adopt_command.py`, `cli/hub_commands.py` | New arguments and output. `read_code` in `cli/join_command.py` reads the code for both commands. |
| `cli/main.py` | The error boundary prints an exception's notes after its message (D6). |
| `scripts/hub_setup.py` | Prints `invite`'s output. |

### Data Flow

Invite, on the hub machine:

1. `invite` reads `hub.yaml` and the certificate, makes a code with `secrets`, and works out the key: scrypt of the code, salted with the machine's name and the certificate's fingerprint.
2. In one transaction it creates the machine if it is new, sets its token hash to null, and stores the key, the end time (`now + invite_minutes`) and zero wrong tries.
3. It prints the address, the code and the end time. The code is stored nowhere.

Join, on the client:

1. Local checks, as today: not a hub home, no local store unless `--set-aside-local`. The code is read (D5) and checked for shape. Nothing has touched the network.
2. `fetch_certificate(address)` reads the certificate the hub presents, as today.
3. The client works out the key from the code, the machine's name and that certificate's fingerprint, and a proof from the key and a nonce it makes.
4. `POST /join` over a connection that trusts only that certificate, held in memory. The body is the machine's name, the nonce and the proof.
5. The hub checks the proof against the stored key. If it matches, in one transaction it makes a token, stores its hash, and clears the code. It replies with the token and its own proof.
6. The client checks the hub's proof. From here the steps are today's: save the certificate, `hello` with the token, `between` (set the local store aside, or for `adopt` the `adopt_begin`, upload and mark), write the client file.

### State Management

A waiting code is three columns on the machine's row. Each state has an exit that needs no file edited:

| State | Ends by |
|---|---|
| Code waiting | A join spends it; its end time passes; five wrong tries; a new `invite` replaces it; `rm-machine` deletes the row. |
| Code expired, columns still set | Cleared by the next exchange for that machine or the next `invite` for it, and deleted with the row by `rm-machine`. `hub machines` does not show it. At most one per machine, so they cannot pile up. |
| Machine with no token and no code (expired, or tries used up) | `amoeba hub invite <machine>` or `amoeba hub rm-machine <machine>`. |
| Machine with a token no client holds (the reply was lost, or a step after the exchange failed) | The same two commands. `hub machines` shows it as `token: yes  last call: never`. |

The client saves nothing until the exchange has passed. After it, a failure puts the saved certificate back to what it was: the previous one on a machine that was already joined, none otherwise (today's `finally` in `client.join.join`). A `join` that is killed, not failed, can leave the new certificate saved; the next `join` overwrites it and `leave` removes it.

## Technical Decisions

### D1 — The exchange is a stretched-key challenge and response
Status: decided

The plan asks for a proof that never sends the code, has the certificate inside it, and is answered by the hub's own proof and the token, in one call.

- **Key.** `K = hashlib.scrypt(code, salt=salt, n=2**17, r=8, p=1, maxmem=SCRYPT_MAXMEM, dklen=32)`, with `SCRYPT_MAXMEM` 256 MiB. The code is the ASCII bytes of its 8 characters after `normalize_code`. The salt is the bytes `amoeba-join-1`, the machine's name in UTF-8, one zero byte, and the 32 raw bytes of the SHA-256 of the certificate's DER form (`bytes.fromhex(fingerprint(pem))`).
- **Client's proof.** `HMAC-SHA256(K, b"client" + nonce)`, where the nonce is 32 random bytes from the client.
- **Hub's proof.** `HMAC-SHA256(K, b"hub" + nonce)`. The two labels differ so one proof can never be sent back as the other.
- **On the wire** the nonce and both proofs are lower-case hex. The HMAC input is always the raw bytes, never the hex text.
- **Compare** with `hmac.compare_digest` on both sides.

Why this meets the plan's two claims:

- **A machine in the middle** must present its own certificate, so the client's key is salted with that certificate and its proof does not match the key the hub stored. The hub refuses and counts a wrong try. The machine in the middle also cannot answer the client, because it cannot make the hub's proof without the code.
- **A hub that does not know the code** cannot make the hub's proof. The client saves nothing and says so.
- **The hub gives its proof only after the client's proof passed,** so a caller without the code gets nothing to test guesses against.

What is left, stated plainly: a machine in the middle of a join holds one proof made from the code and can test guesses against it on its own hardware. The code has 40 bits. Each guess costs one scrypt at 128 MiB and about a quarter of a second, so the expected 2^39 guesses are about four thousand CPU-years, and they are worth nothing once the code has ended, which is `invite_minutes` after it was made. A caller that only talks to the hub gets five guesses in 2^40.

Rejected:

- **A plain HMAC of the code.** A machine in the middle tests 2^40 guesses in minutes on one GPU, inside the code's lifetime. The stretch is what closes that.
- **A PAKE (SPAKE2).** It allows no guessing away from the hub at all. `cryptography` has none, so it means a new dependency (`spake2` has had no release since 2018) or hand-written curve arithmetic, and it needs two round trips with state on the hub between them, which is one more state that needs an exit. The stretch gives a margin of many orders of magnitude without either.
- **The scrypt on the hub at each try.** The salt is known at `invite`, so the hub stretches once there and stores the key. A try costs the hub one HMAC, and a caller without a token can never make the hub spend a quarter of a second or 128 MiB.

### D2 — The code
Status: decided

- Eight characters from Crockford's base-32 alphabet (`0123456789ABCDEFGHJKMNPQRSTVWXYZ`: no I, L, O or U), made with `secrets.choice`. Printed as two groups of four with a hyphen: `K7QM-3XRT`.
- `normalize_code` upper-cases, drops hyphens and spaces, and reads `O` as `0` and `I` and `L` as `1`. Anything that is then not eight characters of the alphabet is a usage error on the client, before any network call, and costs no try.
- **Lifetime:** `invite_minutes` in `hub.yaml`, required, a number above 0, no default in code. The example file ships 10.
- **Wrong tries:** `INVITE_WRONG_TRIES_MAX = 5`, a constant in `wire/join_code.py`. The fifth wrong proof clears the code in the same transaction that counts it.
- The length, group size, alphabet, scrypt parameters and try limit are each defined once in `wire/join_code.py`, and one test pins them. A change to any of them is a door version change, because the two sides must agree.

### D3 — `invite` ends the old token at once; the token is made at the exchange
Status: decided

- `invite` sets the machine's token hash to null. 260's rule that a re-invite ends the old token at once still holds, which is what a leaked token needs.
- The token is made by the hub in the exchange's transaction (`secrets.token_urlsafe(32)`, as today), stored as its hash, and exists in clear only in the reply and in the client file.
- A second `invite` overwrites the key, the end time and the try count, so the first code no longer matches.
- **`invite_machine` is deleted.** `set_invite` creates a machine that is new with no token, and nulls the hash of one that exists; `spend_invite` sets the hash. The 20 test modules that seed a machine with a token through `invite_machine` call `machine_with_token` instead, a helper this slice adds to `tests/hub/call_support.py` with the same arguments and result. `tests/store/test_machines.py`'s re-invite assertion becomes "a second `set_invite` leaves no token and only the second key".
- An adoption load carries the hub's machines into the loaded copy. `read_hub_machines` and the insert that follows it carry the three new columns too, so a code waiting for another machine survives the load.

Rejected: keeping the old token valid until the new code is used. A leaked token would stay good until someone typed a code.

### D4 — The hub's side: its own route, one refusal
Status: decided

`POST /join` is a third route beside `/call/{name}` and `/adopt/store`, handled by `hub/join_exchange.py` in a worker thread. `handle_call` is not changed: every line of it assumes a token.

Order of checks:

1. The body's declared length (the existing `MAX_CALL_BYTES` check) and the door-version header. Another version is refused as `door_version` with today's message, before anything about the code is looked at.
2. The body parses as the request model: a machine name (`is_machine_name`), a 64-character hex nonce, a 64-character hex proof. Otherwise `malformed_call`.
3. A plain read of the machine's row, with no lock. When there is no such machine, or its code columns are null, the hub makes one HMAC comparison against a fixed key, so the reply takes the same time for a name with no machine as for a machine with no code, and refuses as `join_refused`. A machine with a waiting code takes a write transaction, so its reply is slower: the time can tell that a code waits for a name, the reply cannot.
4. When the code columns are set, expired or not, the hub takes `CALL_ORDER` and a write transaction and reads the row again. Then one of:
   - the end time has passed on the hub's clock: clear the columns, refuse;
   - the proof does not match: count a wrong try, clear the columns at the fifth, refuse;
   - the proof matches: make the token, store its hash, clear the columns, reply.

An exception anywhere in the handler goes through `Refuser.for_exception`, as in `handle_call`: the transaction rolls back, the code is not spent, and the reply is `hub_error` (the store's own errors, the adoption load's `loading` mark among them) or `hub_fault`.

`join_refused` has one message for every cause, so the hub tells a caller without the code nothing, not even whether the machine exists:

> the hub did not accept the code for `<machine>`: it was mistyped, has expired, was already used, or was replaced. Type it again, or run `amoeba hub invite <machine>` on the hub for a new code.

The operator sees the cause on the hub. `refusal_line` gains an optional cause, written as ` cause=<cause>` at the end of the line, and each refused join passes one of `unknown_machine`, `no_code`, `expired`, `wrong_code`, `tries_used_up`. The fifth wrong try logs `tries_used_up`; a try after it logs `no_code`. The machine's name is written only when it passed `is_machine_name`, and the code is never logged. `hub machines` shows what is waiting. The log already rotates by size, so refused joins cannot fill the disk.

The done reply uses the door's `DoneReply` shape with `{"token", "hub_proof"}`, so the client reads it with `parse_reply`. No call id is sent and no result is kept: a kept result would put a token in the store in clear.

### D5 — `join` and `adopt` on the command line
Status: decided

```
amoeba join ADDRESS --id MACHINE [--code CODE] [--set-aside-local] [-j]
amoeba join --address HOST:PORT [-j]            (unchanged)
amoeba adopt ADDRESS --id MACHINE [--code CODE] [-j]
```

- **Address.** `host:port`, or a host alone, which gets `DEFAULT_HUB_PORT` (8443, the port in `hub.yaml.example` and `scripts/hub_setup.py`). `with_default_port` adds the port when the text has no colon or is a bracketed IPv6 host with nothing after the bracket. Text with more than one colon and no brackets is refused, saying to write an IPv6 host in brackets, because `split_address` would read `::1` as host `:` and port 1. A `ValueError` from it or from `split_address` becomes a `JoinError` (exit 3), as in `change_address`. The client file always holds `host:port`.
- **`--id`** is required with an address, and is checked with `is_machine_name` before any network call.
- **The code.** With `--code` it is taken from there. Without it and with a terminal on stdin, the command prints `code: ` and reads one line, echoed, because it is a one-time code and seeing it helps typing. Without it and with no terminal, it is a usage error (exit 2) that names `--code`. The CLI checks `--id`, a bad `--code` and "no `--code` and no terminal" before it calls the wiring, so each is exit 2 whatever the local state; the wiring reads the code after its own local checks. End of input at the prompt (Ctrl-D) is the same usage error, not a traceback. The prompt is written to stderr, so `-j` output on stdout stays one JSON document.
- **Argument names.** The positional address and `--address` get different argparse destinations (`hub_address` and `new_address`), so one can never overwrite the other; giving both is a usage error, and so is `--id` or `--code` with `--address` (they would otherwise be ignored without a word).
- A join line given as the address fails as a bad address. No special message is kept for it: no release printed a line that this one can still use.
- `join` on a machine that is already joined works as today: it replaces the client file, and a failure at any step puts the previous certificate back.

### D6 — After the exchange, a failure says the code is spent
Status: decided

Once the exchange has passed, the code is gone and the hub holds a token. If a later step fails (`hello`, the set-aside, `adopt_begin`, the upload), the client puts the saved certificate back to what it was (State Management) and writes no client file, as today, and the error gains one sentence:

> The code was used. Run `amoeba hub invite <machine>` on the hub for a new one before trying again.

- For an error, `client.join.join` adds it with `add_note` as it re-raises. The CLI's error boundary in `cli/main.py` prints only `error: <type>: <message>` today; it is changed to print each of the exception's notes on the lines after it. No other code adds a note.
- For `adopt`'s two rejections (`hub_not_empty`, `schema_differs`), it is appended to the rejection's message. Exit codes are unchanged.
- The token the client drops stays on the hub until that `invite`, which ends it.
- 264's two cut-off recoveries each gain one step, a new `invite`: after `amoeba hub empty --yes` when `adopt` was killed between the hub's load and the laptop's switch, and before `join --set-aside-local` when it was killed between the mark and the client file. The architecture's text is amended to say so.

Rejected: asking the hub whether it is empty before the exchange. That would be a second call without a token that answers something about the hub's records, which the plan rules out.

### D7 — How the exchange fails
Status: decided

Nothing is saved on the client in any of these.

- **Nothing at the address.** `fetch_certificate` runs first, makes one connection and does not retry, so this fails after the connect time (3 s) with `HubUnreachableError` naming the address.
- **No reply to the POST.** The client repeats the same request through `send`, for the door's retry time, so the exchange is bounded by `CALL_BOUND_SECONDS` like any call. If the first request was applied and its reply lost, the repeat is `join_refused`, whose message names `amoeba hub invite`. This is the one call whose repeat does not return the first result (Departures).
- **A hub from before this release** has no `/join` route. Its answer is not a door reply, so it is treated as no reply, as everywhere on the door: the status is not read. The unreachable error for this call adds that a hub older than this release does not serve join by code and must be upgraded.
- **Another certificate at the POST** than the one fetched: `HubCertificateError`, never retried, as in `call`.
- **A refusal other than `join_refused`** (`door_version`, `malformed_call`, `hub_error`, `hub_fault`): raised by `result_of_reply` with the hub's message, not retried. The code is not spent.
- **A reply whose hub proof is wrong:** not retried. The error says the hub at the address does not know the code.

### D8 — `invite` and `machines` output
Status: decided

```
$ amoeba hub invite desktop
machine: desktop (new)
on desktop run: amoeba join hammerhead.lan:8443 --id desktop
code: K7QM-3XRT
good for one join, until 2026-12-02T14:32:00+00:00 (10 minutes)
```

- JSON: `{"machine", "new", "address", "code", "expires_at"}`. `join_line` is gone.
- For a machine that already exists the first line ends `(any earlier token or code has ended)`, which is true whether or not the row held a token.
- `hub machines` stays a read: `admin.machines(layout, now)` nulls a stored end time at or before `now` (the hub's clock, passed by `cli/hub_commands.py`), and writes nothing. A machine whose code has not ended gets `code: until <time>` on its line, and every machine has `code_expires_at` in JSON (null when none, or ended).
- `scripts/hub_setup.py` prints `invite`'s four lines for each `--invite` as they are.

### D9 — Tests and fixtures
Status: decided

- `tests/hub_fixture.py`: `invite` returns the code from `invite -j`. `join` runs `join <address> --id <machine> --code <code>`. `hub.tokens` is filled from the client file `join` wrote, because `invite` no longer knows a token.
- `tests/hub/join_support.py`: `line_for` becomes `code_for(hub, machine)`, which sets a waiting code through `set_invite` and returns it. `InProcessHub` serves the exchange.
- There is no test-only scrypt setting: a way to make the stretch cheap would be a way to make it cheap in production. Tests that only need a machine with a token seed it with `machine_with_token` (D3) and pay nothing. Each real `invite` and each real `join` costs about a quarter second and 128 MiB, which the two-machine fixture pays twice per machine.
- The wrong-certificate test runs a second TLS server with its own certificate that relays `/join` bodies to the real hub.
- Existing tests whose expectations change:
  - `tests/wire/test_protocol.py`: `len(RefusalCode)` is 11, and `REFUSAL_STATUS` has `join_refused`.
  - `tests/hub/test_hub_config.py`: nine keys.
  - `tests/hub/test_hub_log.py`: `refusal_line` with and without a cause.
  - `tests/scripts/test_hub_setup.py`: the output holds `invite`'s four lines and no join line.
  - `tests/hub_fixture.py` (`write_hub_yaml`) and `tests/hub/start_support.py` write `invite_minutes` into the `hub.yaml` they make.
  - `tests/wire/test_times.py` is unchanged: the door version stays 5.
- No schema-15 fixture store exists; `tests/store/schema_15.py`, modeled on `schema_14.py`, is added for migration 016's test.
- `tests/wire/test_join_line.py` is deleted. Its test of `fingerprint()` moves to `tests/wire/test_fingerprint.py`.

### Departures from the parent documents

Each is edited into the parent document and committed with this design.

- **The join line.** Every place the architecture describes it (the admin table, the pinned certificate, Joining, the local-store refusal, a leaked token, adoption's steps and its two cut-off recoveries, the operator walkthrough) is rewritten to the code.
- **The door version is not raised.** The plan's entry said to raise it. The architecture's rule is that an added call does not change it, and the plan's own criterion, that a client joined before the upgrade still has its next call served, cannot be met if it is raised. Nothing an existing call sends or returns changes, so the version stays 5 and the plan's "The door" bullet is amended. A new client against an old hub gets D7's message; an old client has no join line to give a new hub.
- **A call with no token.** The architecture says every call carries the token. The exchange is the one exception, which the plan asks for, and the architecture's access-control text now says so.
- **A repeat that does not return the first result.** The architecture keeps every writing call's result for a repeat, apart from the two adoption calls. The exchange is a third exception: its result is a token, and a kept result would put it in the store in clear. The architecture's repeat rule now names it.
- **`hub.yaml` holds `invite_minutes`,** which an admin command reads, not the serving process. The architecture's sentence on what `hub.yaml` holds is widened to the hub's own commands.

## Implementation Details

### Migration Plan

- **Store.** Migration 016 adds three nullable columns, unused on a local store. It reaches a hub and the PM's live store the way every migration does (slice plan, Planning Context).
- **`hub.yaml`.** `invite_minutes` is required. A hub upgraded without it stops at start with the usual error naming the file and the key; `docs/hub-setup.md`'s upgrade section gives the line to add first. `hub.yaml` is a file a person writes, and 265's `hub init` keeps an existing one as it is. 265 writes the key into a new `hub.yaml` (its design says eight keys; whichever of 265 and 270 is built second makes it nine).
- **Clients.** A joined machine's client file and certificate are not touched, and it needs no upgrade to keep calling.
- **Consumers of the join line, in `src/` and `scripts/`.** Code: `hub/admin.py`, `client/join.py`, `wiring.py` (the `JoinError` import), `wiring_door.py`, `wiring_adopt.py`, the three CLI modules, `scripts/hub_setup.py`. Messages and comments that say `join <line>`, `adopt <line>` or "join line": `wire/__init__.py`, `wire/address.py`, `wire/fingerprint.py`, `client/trust.py`, `client/call.py` (the `bad_token` and certificate messages), `client/adopt.py` (`WAYS_ON`), `client/client_file.py` (`JOIN_AGAIN_ADVICE`), `operations/adopt_local.py` (`JOIN_COMMAND`, `JOIN_SET_ASIDE_COMMAND`), `hub/adoption.py` (`not_empty_message`), `hub/hub_config.py`, `hub/start.py`, `store/store.py` (the closed-store error). Each names `amoeba join <address> --id <machine>` or `amoeba adopt <address> --id <machine>` instead.
- **Consumers in `tests/`.** `hub_fixture.py`, `test_wiring.py`, `hub/join_support.py`, `hub/adopt_support.py`, `hub/two_homes.py`, `hub/test_join.py`, `hub/test_set_aside.py`, `hub/test_admin.py`, `hub/test_adopt.py`, `hub/test_adopt_begin.py`, `hub/test_adopt_cut_off.py`, `hub/test_adopt_refused.py`, `hub/test_door_client.py`, `hub/test_door_steps.py`, `hub/test_rm_machine_work.py`, `cli/test_stand_in_standing.py`, `load/test_no_cf_under_write_lock.py`, `operations/test_calls_log.py`, `operations/ways.py`, `store/test_closed_mark.py`, `wire/test_address.py`. All change in this slice; `wire/join_line.py` is deleted last.

### API Contracts

`POST /join`, no `Authorization` header. Headers: `Amoeba-Door-Version`, `Amoeba-Client-Version`.

```
request:  {"machine": "desktop", "nonce": "<64 hex>", "proof": "<64 hex>"}
done:     {"outcome": "done", "result": {"token": "<token>", "hub_proof": "<64 hex>"}}
refused:  {"outcome": "refused", "code": "join_refused" | "door_version" | "malformed_call" | "hub_error" | "hub_fault", "message": "..."}
```

`join_refused` travels with HTTP 403. Every reply carries the door-version header.

### Database / Storage Schema

`016_join_by_code.sql`, on `machines`:

| Column | Type | Meaning |
|---|---|---|
| `invite_key` | BLOB, null | The 32-byte key of the waiting code. Null when none waits. |
| `invite_expires_at` | TEXT, null | When it ends, on the hub's clock. |
| `invite_wrong_tries` | INTEGER NOT NULL DEFAULT 0 | Wrong proofs since the `invite`. |

`EXPECTED_SCHEMA_VERSION` becomes 16. Someone who can read the hub's store can use a waiting key until it ends; they can also read every record, so this adds nothing to what the store's file permissions already guard.

## Integration Points

### Provides to Other Slices

- `amoeba hub invite -j` with `address`, `code` and `expires_at`, which fixtures and 265's set-up page use.
- `with_default_port`, for `ecorkran/amoeba#54` when it prints addresses to join.

### Consumes from Other Slices

- 260: the machine row, `hello`, the client file, the pinned connection, the door reply shapes.
- 264: `adopt`'s `between` step and the adoption load, unchanged apart from the three columns the load carries and the reworded messages (Migration Plan).

## Success Criteria

### Functional Requirements

- [ ] In the two-machine fixture, `hub invite` and `join <address> --id <machine> --code <code>` leave the client joined with a `0600` client file and the pinned certificate, and its next call is served.
- [ ] `join <address> --id <machine>` on a terminal asks for the code and joins with what is typed.
- [ ] `adopt <address> --id <machine> --code <code>` into an empty fixture hub passes 264's adoption tests. Into a hub that is not empty it is rejected with exit 1, the message names `amoeba hub invite`, no client file or certificate is left, and the same code is refused on a second try.
- [ ] A wrong code is refused and leaves no file on the client. After five wrong tries the right code is refused.
- [ ] A used code, a code past `invite_minutes`, and a code replaced by a second `invite` are each refused, with the one `join_refused` message.
- [ ] A relay that presents another certificate gets the client's proof refused by the hub, counts one wrong try, and the client keeps no client file and no certificate.
- [ ] A server that answers `done` with a wrong hub proof leaves the client with nothing saved.
- [ ] `invite` for a machine that has a token ends that token at once: its next call is `bad_token`.
- [ ] `hub machines` shows a waiting code's end time, and not after the join, after expiry, or after five wrong tries.
- [ ] No token and no fingerprint is in any output of `invite`, `join`, `adopt` or `scripts/hub_setup.py`, text or JSON.
- [ ] A fixture client joined before the upgrade (a client file and certificate written by the old `join`, a token seeded on the hub) still has its next call served after it.

### Technical Requirements

- [ ] `amoeba.wire.join_line` is gone, and the search in the walkthrough's last step finds no join line in `src/`, `scripts/` or `docs/`.
- [ ] The scrypt parameters, alphabet, length and try limit are each defined once, and a test pins them.
- [ ] A refused join takes no lock unless the named machine's code columns are set. With them set it holds `CALL_ORDER` for one read and one single-row write, and never runs scrypt.
- [ ] Migration 016 is tested against a fixture store at schema 15.
- [ ] Format, lint, strict pyright and the full suite pass. The 260 door load test (`tests/load/test_door_load.py`) makes one `invite` and `join` for a third machine while its clients call, and its bound on call time holds.

### Integration Requirements

- [ ] Every fixture that joined by line joins by code, and the 261 to 264 two-machine tests pass unchanged apart from that.
- [ ] `docs/cli-contract.md`, `docs/config-contract.md`, `docs/store-contract.md`, `docs/hub-setup.md`, `hub.yaml.example`, `README.md`, `docker/compose.example.yaml` and the architecture describe the code and mention no join line.

### Verification Walkthrough

Refined at the end of Phase 6 (20261202) and run by the implementing agent. Everything runs in throwaway homes under a temporary directory, which is deleted at the end. No pipeline is started, so there are no Squadron runs to prune. A code, the times and the port below are from that run; yours differ.

Set-up: `AMOEBA_HOME` would put the hub and the clients in one home, so unset it. A development checkout reads `$HOME/.config/amoeba-dev` and `$HOME/.local/state/amoeba-dev`; an installed `amoeba` reads `amoeba` in place of `amoeba-dev`. Port 8443 must be free (`lsof -iTCP:8443 -sTCP:LISTEN` prints nothing); with another port, write it in `hub.yaml` and join `127.0.0.1:<port>`.

```bash
unset AMOEBA_HOME
WORK=$(mktemp -d)
HUB=$WORK/hub/.config/amoeba-dev
mkdir -p $HUB $WORK/backups $WORK/desktop $WORK/laptop $WORK/third
sed -e 's|^bind:.*|bind: 127.0.0.1|' -e 's|^port:.*|port: 8443|' \
    -e 's|^address:.*|address: 127.0.0.1:8443|' \
    -e "s|^backup_dir:.*|backup_dir: $WORK/backups|" \
    src/amoeba/hub/hub.yaml.example > $HUB/hub.yaml     # invite_minutes: 10 comes from the example
cp src/amoeba/config/starter_config.yaml $HUB/config.yaml   # what scripts/hub_setup.py writes
HOME=$WORK/hub uv run amoeba hub serve > $WORK/hub.out 2>&1 &
# $WORK/hub.out: amoeba hub: serving on 127.0.0.1:8443
```

(`hub.yaml` without `invite_minutes` does not start: `error: HubConfigError: <path>/hub.yaml: invite_minutes: Field required`.) Below, `A <home> <args>` stands for `HOME=$WORK/<home> uv run amoeba <args>`.

1. The slice's tests:

   ```bash
   uv run pytest tests/wire/test_join_code.py tests/hub/test_join_exchange.py \
     tests/hub/test_join.py tests/hub/test_adopt.py tests/hub/test_admin.py -q
   ```

   Expected: `102 passed`. The whole suite (`uv run pytest -q`) ends at `6517 passed`, and `ruff format --check .`, `ruff check .` and `pyright` are clean.

2. Invite a machine:

   ```bash
   A hub hub invite desktop
   # machine: desktop (new)
   # on desktop run: amoeba join 127.0.0.1:8443 --id desktop
   # code: G42H-2NYD
   # good for one join, until 2026-12-02T20:47:37.521387+00:00 (10 minutes)
   A hub hub machines
   # hub door version: 5
   # desktop  token: no  last call: never  client: unknown  door: unknown  code: until 2026-12-02T20:47:37.521387+00:00
   ```

3. Join with the code in lower case and no hyphen, leaving the port off (the default is 8443):

   ```bash
   A desktop join 127.0.0.1 --id desktop --code g42h2nyd
   # joined the hub at 127.0.0.1:8443 as desktop
   A desktop decisions       # no answers to show (marker at 0): served by the hub
   A hub hub machines
   # desktop  token: yes  last call: <time>  client: <version>  door: 5     (no code: part)
   ```

   `decisions` needs the hub to hold a `config.yaml`; without one it prints the hub's `ConfigError` (as a hub set up by hand and not by `scripts/hub_setup.py` would). The `cp` in the set-up is for that.

4. The prompt, by a person at a terminal: `A hub hub invite laptop`, then `A laptop join 127.0.0.1 --id laptop` with no `--code`. It asks `code: ` and joins with what is typed. The run captured it through a pseudo-terminal (Python `pty.fork`, which sends the code when `code: ` appears):

   ```
   code: TFN8-WJA2
   joined the hub at 127.0.0.1:8443 as laptop
   exit 0
   ```

5. The same code again from a third home is refused with the `join_refused` message (exit 3), that home has no client file, and the hub's log (`$WORK/hub/.local/state/amoeba-dev/logs/hub/hub.log`) names the cause:

   ```bash
   A third join 127.0.0.1 --id desktop --code G42H-2NYD
   # error: HubRefusedError: the hub at 127.0.0.1:8443 refused the call: join_refused: the hub did not accept the code for desktop: it was mistyped, has expired, was already used, or was replaced. Type it again, or run `amoeba hub invite desktop` on the hub for a new code.
   find $WORK/third -name client.yaml | wc -l      # 0
   grep join_refused <the hub log> | tail -1
   # ... WARNING amoeba.hub.call_refusals: refused <time> peer=127.0.0.1:<port> code=join_refused machine=desktop cause=no_code
   ```

   Wrong tries, expiry and adoption into a hub that is not empty are in step 1's tests.

6. No join line is left, and nothing secret was printed:

   ```bash
   grep -rniE "join[_ ]line" src scripts docs    # no match (exit 1)
   ```

   Then `grep -F` the token in each client file (`find $WORK/<home> -name client.yaml`, key `token`, 43 characters) over the captured output of steps 2 to 5, `$WORK/hub.out` and the hub's logs. It is not found.

7. Clean up: stop the hub the walkthrough started (`kill %1` in the shell that started it, or `kill <pid>` of the process listening on 8443 from `lsof -iTCP:8443 -sTCP:LISTEN`; not `pkill`, which would stop any other hub on the machine), `rm -rf $WORK`; `ls $WORK` then fails.

### Test Cases

- Code typed as `k7qm3xrt`, `K7QM 3XRT`, `K7QM-3XRT`, and with `O` for `0` or `l` for `1`: accepted.
- Code of seven characters, or holding `U` or `!`: usage error, no network call, no try counted.
- `--id` that is not a machine name: usage error, no network call.
- No `--code` and stdin not a terminal: exit 2 naming `--code`.
- End of input at the code prompt: exit 2 naming `--code`, no traceback, no network call.
- Address `host`, `host:9000`, `[::1]`, `[::1]:9000`: the first and third get port 8443. `::1` and `::1:8443` with no brackets: `JoinError` saying to use brackets, exit 3, no network call.
- A join line as the address: `JoinError`, exit 3.
- Nothing listening at the address: `HubUnreachableError` naming it after the connect time, nothing saved.
- A fixed code, machine name, certificate and nonce give the key and both proofs written in the test (a vector).
- Two right proofs for one code at the same time: one gets the token, the other `join_refused`.
- A right proof for machine A's code sent with machine B's name: refused, and B's try count goes up only if B has a code waiting.
- The fifth wrong try clears the code and the sixth, with the right code, is refused.
- A try against an expired code, right or wrong: refused, the columns are cleared, and the log line's cause is `expired`.
- The fifth wrong try's log line has `cause=tries_used_up`; the first four have `wrong_code`.
- `/join` while the adoption load's `loading` mark is set: `hub_error`, and the same code joins once the load is done.
- The hub presents another certificate at the POST than at the fetch: `HubCertificateError`, no retry, nothing saved, no try counted.
- The exchange's reply is lost after the hub committed: the client's repeat is `join_refused`, the client keeps nothing, `hub machines` shows `token: yes  last call: never`, and a new `invite` and join pass.
- A hub with no `/join` route: the client fails after the retry time, and the error says to upgrade the hub.
- A client at another door version: `door_version` refusal with the upgrade message, and the try count is unchanged.
- `/join` body over the size limit, not JSON, or with a nonce that is not 64 hex characters: `malformed_call`, no store read.
- `/join` for a machine with no code waiting: refused without taking a lock.
- `hello` fails after the exchange on a machine that was not joined: the certificate is removed, no client file, and the printed error ends with the code-was-used sentence.
- `join` again on a joined machine whose exchange is refused, and one whose `hello` fails after the exchange: the previous client file and certificate are as they were.
- `hub machines` for a machine whose code has ended but whose columns are still set: no code shown, and the store is not written.
- `invite` on a hub whose `hub.yaml` lacks `invite_minutes`: `HubConfigError` naming the key, and the machine's token is unchanged.
- An adoption load while another machine has a code waiting: that code still joins afterwards.
- `rm-machine` for a machine with a code waiting: the code is refused afterwards.

## Risk Assessment

### Technical Risks

- **The one call the hub answers without a token.** A mistake here is a way in without a credential.
- **Guessing against a captured proof** (D1). It depends on the scrypt cost and the lifetime staying what the design says.
- **Anyone on the LAN who knows a machine's name can use up its five tries** while its code waits. The join then fails and the PM runs `invite` again.

### Mitigation Strategies

- The handler reads no table but `machines`, writes only that machine's row, has one refusal message, and is tested with every malformed input in Test Cases.
- The parameters are constants pinned by a test, and `invite_minutes` ships as 10.
- The third is accepted: the code waits for minutes, the hub is on a LAN, and the cost is one command.

## Implementation Notes

### Development Approach

Suggested order. Effort: 3 of 5.

1. `wire/join_code.py` and `with_default_port`, with their tests.
2. Migration 016, `store/machine_invites.py`, `invite_minutes`.
3. `hub/join_exchange.py` and the route; `admin.invite` and `admin.machines`.
4. `client/exchange.py`, `client.join.join`, `wiring_door`, `wiring_adopt`, the CLI and the prompt.
5. Fixtures and the existing tests moved to the code.
6. `scripts/hub_setup.py`.
7. The reworded messages; delete `wire/join_line.py` and `normalize_fingerprint`.
8. Documents.

### Special Considerations

- The exchange's connection must be the pinned one built from the certificate that went into the salt. Fetching the certificate and then posting over an unchecked connection would let a machine in the middle show the real certificate to the first and take the second.
- The scrypt runs in `invite` (an admin command's own process) and on the client, never in the serving process, so it cannot block the hub's event loop or its workers.

## Operator Walkthrough

Done as the PM running it.

1. **Upgrade the hub that exists.** On hammerhead: `git pull`, add `invite_minutes: 10` to `~/amoeba-hub/config/hub.yaml`, then `python3 scripts/hub_setup.py --host <same host>`, which rebuilds and restarts. The hub backs up, then migrates. If the line was forgotten, the script prints the hub's start error, which names the file and the key; add it and run the script again. Joined machines keep calling as they are, and no machine joins again. A machine needs the new client only to run `join` or `adopt`.
   **A hub set up from nothing** is `python3 scripts/hub_setup.py --host <host> --invite <machine>` with `invite_minutes` already in the example `hub.yaml` it writes; its output ends with `invite`'s four lines for each machine, and step 2 goes on from there.
2. **A new machine.** On the hub: `docker exec amoeba-hub-1 amoeba hub invite desktop`. Read the address and the code off the screen. On the desktop: `amoeba join hammerhead.lan --id desktop`, type the code. Joined.
3. **A typo.** Refused, with the message that says to type it again or get a new code. Type it again. Nothing was saved in between.
4. **Too slow, or too many typos.** The same message. On the hub, `hub machines` shows no code waiting for `desktop`. `invite desktop` again.
5. **The wrong machine name.** `--id dekstop` is refused with the same message, and nothing on the hub changes, because no code waits for that name. `hub machines` shows the code still waiting for `desktop`.
6. **The wrong address.** Nothing there: unreachable after about three seconds, naming the address. Another TLS server there: its certificate goes into the proof, it cannot answer, nothing is saved, and no try is counted on the real hub.
7. **The join dies half way** (the laptop sleeps after the exchange). No client file; `amoeba leave` removes a certificate it left. The next `join` with the same code is refused, and the message names `invite`. `hub machines` shows `token: yes  last call: never`. `invite` again ends that token and gives a new code.
8. **Adopting the laptop.** `invite laptop`, then `amoeba adopt hammerhead.lan --id laptop` and the code. If the hub is not empty: rejected, the laptop stays on its own store, and the message gives both `amoeba hub empty` (264's) and `amoeba hub invite`. Empty the hub, invite, adopt again.
9. **A token leaks.** `invite <machine>` ends it at once. The machine's calls are `bad_token` until it joins with the new code. Its checkouts and records stay.
10. **Undo.** `amoeba leave` on the client, as today. `amoeba hub rm-machine` on the hub removes the machine and any code waiting for it.

Dead ends found: none. One thing costs a second trip to the hub: any failure after the exchange spends the code (step 7 and 8), and the message says so.
