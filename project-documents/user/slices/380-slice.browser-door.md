---
docType: slice-design
slice: browser-door
project: amoeba
parent: user/architecture/380-slices.hub-view.md
dependencies:
- 260
- 261
- 262
- 263
- 264
- 265
- 266
- 267
- 268
- 269
- 270
- 271
interfaces:
- 381
- 382
- 383
- 384
- 385
- 386
dateCreated: 20261217
dateUpdated: 20261221
status: complete
turns: 39
promptTokens: 1983846
cachedTokens: 1696310
cacheWriteTokens: 287514
completionTokens: 41775
durationSeconds: 398.4
costUsd: 6.610995
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 6.6109954
    completionTokens: 41775
---

# Slice Design: browser-door

## Overview

The hub serves a web page. `amoeba view` on a joined machine prints a one-time link and opens it; the browser is then signed in as the owner and shows the PM's machines and live sessions. On a machine with no hub, the same command serves the same page on loopback from the local store until it is stopped.

The slice has four parts:

1. **The sign-in.** A one-time code, a cookie, and a way to end every sign-in.
2. **Reading as the owner.** A short list of operations a sign-in can reach, run on a connection that cannot write and waits behind no call.
3. **The page.** A React app, its look defined in one place, a live development server, and fixture data.
4. **The package.** The page built at release, shipped in the wheel and the source archive, checked in CI.

## Value

User value. The PM sees which machines and sessions are up without running a command in each window, and has a page he can restyle while it is open. Slices 381 to 386 each add a panel to this page and reuse its sign-in, reads, build and look.

## Technical Scope

Included:

- `amoeba view [--no-open] [--port N]` and `amoeba view --sign-out-all`.
- `amoeba list sessions`, the read behind the page's sessions, also given by the MCP `list` tool.
- The hub's `/view/` routes, two tables (migration `019`) and the config key `view_sign_in_hours`.
- The tables these join. For the steps: `STEP_CALLS`, `STEP_MODELS` and `STEP_FUNCTIONS`. For the refusal codes: `RefusalCode` and `REFUSAL_STATUS`. For the subject: `ListSubject`, `SUBJECT_ALIASES`, `ALL_NOT_ACCEPTED`, `PROGRAM_NOT_ACCEPTED`, `ListOutcome`, the places D7 names, and the MCP `list` description. For the store: `STORE_TABLES`, `COPY_RUNTIME_TABLES` and `EXPECTED_SCHEMA_VERSION` (19).
- The React app in `page/`, its development server and its fixture data.
- The package build, a CI job for the page, and the publish job's page build. This changes `.gitignore` (`/src/amoeba/hub/page/` and `node_modules/`), `pyproject.toml` (the artifacts, the source archive target, the build hook, `playwright`, and `--ignore=tests/browser`), the new `hatch_build.py`, and `.github/workflows/ci.yml`.
- The existing tests that pin what this slice adds to: the table count and the emptied set in `tests/store/test_store_tables.py`, the table count in `tests/test_contract_docs.py`, the refusal and step counts in `tests/wire/test_protocol.py`, the aliases in `tests/operations/test_list_view.py`, the openers (D4), the wheel's contents in `tests/test_wheel_contents.py` and `tests/answering/test_wheel_contents.py` (D13) and the CI gate (D14). The new required config key goes into `src/amoeba/config/starter_config.yaml`, the `user_config` builder in `tests/user_configs.py`, which most config tests use, and `TOP_LEVEL_KEYS` in `tests/config/test_user_config.py`.
- `docs/cli-contract.md`, `docs/config-contract.md`, `docs/store-contract.md`, `docs/mcp-server.md`, `docs/hub-setup.md`, `README.md`, and the release skill's check list.

Excluded:

- **Any write by the page** other than signing in. The first is in 383. The check that a request comes from the hub's own page is built here and covers every request the page sends.
- **What a session is doing** (381) and the agents board (382).
- **A light/dark switch in the page.** It follows the browser's setting.
- **Any change to the hub's certificate, to tokens or to the door version.**

## Dependencies

### Prerequisites

- 260 to 271, complete. Used most: the call handler and its lock (260, 263), the steps (262), `hub init` filling in new config keys (265), the join exchange as the model of a route without a token (270).
- New Python development dependency: `playwright`, for the browser tests. No new runtime dependency.
- Node and `pnpm` on a machine that builds or develops the page, at the versions `page/package.json` names (`engines` and `packageManager`). Running Amoeba needs neither.

### Interfaces Required

- `wiring_door.steps_for`: one way to run a step on a joined or an unjoined machine.
- `operations.served.run_served`, and `list_registry.machines_view` behind `list machines`.
- `store.sessions.live_sessions`: the one rule for which sessions are live. It keeps a removed member's session, which D7 leaves out.
- `hub.call_refusals.Refuser`: refusals and their log lines.
- `tests/hub_fixture.two_machine_hub`: a real hub and two client homes.

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Command | `cli/view_command.py` | Runs the two steps, prints the link and fingerprint, opens the browser; with no hub, starts the loopback server |
| Loopback server | `cli/view_local.py` | `uvicorn` on `127.0.0.1`; `open_state_store` for the sign-in exchange, `open_state_store_for_reading` for reads (D4) |
| Steps | `operations/steps/view.py`, `models_view.py` | `view_code` and `view_sign_out_all` |
| Store | `store/view_sign_ins.py`, `sql_view_sign_ins.py`, `schema/019_view_sign_ins.sql` | Codes and sign-ins: insert, spend, find, sweep, delete all |
| Read-only store | `Store.open_for_reading` in `store/store.py` | A connection whose statements cannot write (D4) |
| Page operations | `operations/page_calls.py` | The one list of what a sign-in can reach |
| Sessions read | `operations/list_sessions.py`, `cli/render/sessions.py` | `list sessions` and its text |
| Routes | `hub/view_routes.py`, `hub/app.py` | The `/view/` routes, mounted by the hub's app and by the loopback server. `create_app` takes the page handlers, their store openers and the read limiter as arguments, so its two callers change: `cli/hub_commands.py` and `tests/hub/in_process_hub.py` |
| Sign-in exchange | `hub/view_sign_in.py` | Code in, cookie out |
| Page calls | `hub/view_calls.py` | Cookie in, one read run, reply out |
| Page files | `hub/view_page.py`, `hub/page/` (built, not committed) | The built files and their headers |
| The app | `page/` | React source, tests, fixture data |

The three `hub/view_*` handlers are plain functions, as `handle_call` and `handle_join` are, so they are tested with no network. They take their store openers as arguments. That is all that differs between the hub and the loopback server.

### Data Flow

**Signing in, joined machine**

1. `amoeba view` runs the step `view_code` through the door with the machine's token. The hub stores the code's hash and replies with the code and its end time.
2. The command prints `https://<address>/view/#code=<code>` and the pinned certificate's fingerprint, opens the link, and exits.
3. The browser loads the page's files, which hold no data and need no sign-in.
4. The page reads the code from the fragment, removes it from the address bar, and posts it to `/view/sign-in`.
5. The hub spends the code, stores a sign-in's hash, and sets the cookie.

**Reading**

1. The page posts `{"document": {"subject": "machines"}}` to `/view/call/list`, and the same for `sessions`.
2. The hub checks, in order: the request's origin, the cookie, the list of page operations. Then it runs the operation on a read-only connection in one read transaction.
3. The page repeats this every five seconds while its tab is visible.

### State Management

- **In the store:** codes and sign-ins, hashes only. Both end by time, by use (codes), or by `--sign-out-all`.
- **In the browser:** the cookie, which scripts cannot read, and the last replies in memory. Nothing goes in `localStorage`.
- **In the loopback server:** nothing. Its codes and sign-ins are in the local store like a hub's.

## Technical Decisions

### D1 — The code travels in the link's fragment
Status: decided

The code is 32 random bytes, good once, for five minutes (one named constant). It is in the link as `#code=...`. A browser never sends a fragment, so the code reaches no log, and a chat app that fetches a link to preview it does not use the code up. That matters because a link may be sent to a phone.

At 256 bits it needs no try counter, unlike a join code that a person types.

Rejected: a query parameter (logged, and spent by link previews).

### D2 — A code is spent by one exchange, under the call lock
Status: decided

`POST /view/sign-in` takes `{"code": "..."}`. It first looks the hash up on a read-only connection and refuses an unknown one, so a caller without a code never takes the write lock. Then, under `CALL_ORDER` and in one write transaction, it reads the row again, deletes it, and inserts the sign-in. Two browsers racing on one link cannot both win.

`view_code` needs the config, so when it cannot load, `amoeba view` fails in the terminal and prints no link. The exchange loads it again, before it spends the code. If it has broken since, the reply is `hub_error` with the error's text, which names the key, as for a call. The code is not spent, so the same link works once the config is fixed.

Every refused code gets one reply, `sign_in_refused`, whether wrong, used or expired. The log has the cause where it is known (`expired` or `no_such_code`; a used code's row is gone, so it logs as `no_such_code`).

### D3 — The sign-in is a cookie tied to the page
Status: decided

| Attribute | Value | Why |
|---|---|---|
| Value | 32 random bytes; the store keeps the SHA-256 | As a machine's token |
| `HttpOnly` | yes | Scripts cannot read it |
| `SameSite` | `Strict` | Not sent with a request another site started |
| `Secure` | on a hub; not on loopback, which is plain HTTP | Safari does not keep a secure cookie from `http://127.0.0.1` |
| `Path` | `/view` | Never sent to the machine door |
| `Max-Age` | the sign-in's length | |
| Name | `amoeba_view_<port>` | Cookies are shared by every port of a host, and a development and an installed page can both be open |

The end time is fixed in the row when it is written and compared with the hub's clock at each use, so using a sign-in writes nothing.

**Own page only.** Every `POST` under `/view/` must carry an `Origin` equal to the scheme and `Host` it was sent to, or it is refused as `wrong_origin` before anything else is read. One function does this for sign-ins, reads, and the writes 383 adds. The comparison is with `Host` and not with `hub.yaml`'s `address`, because a machine can reach the hub by another name (`amoeba join --address`). The architecture says the same. A rebound DNS name passes the comparison but brings no cookie.

### D4 — Page reads use a connection that cannot write, in their own threads
Status: decided

`Store.open_for_reading` opens the file with `mode=rw` and sets `PRAGMA query_only=ON`. It never creates, migrates or switches the journal mode, and it raises `StoreSchemaError` when the schema is not the one this code expects. Two functions call it, one in each existing opener module:

- `open_hub_store_for_reading` in `hub/store_open.py`, with two of `open_hub_store`'s guards: the home holds no client file, and the store exists. It does not call `name_by_id`, which writes when a member has no name; the hub's start has already done that.
- `open_state_store_for_reading` in `operations/local_store.py`, with `open_state_store`'s three guards. It does not act as `local`, give old rows a machine or name members, as `open_state_store` does. `amoeba view` opens the store the ordinary way once at its start, which does.

Each page read opens its own connection and closes it, so the guards run every time: a machine that joins a hub while its loopback page is open gets the store's own message at the next read.

`tests/test_store_opened_only_by_openers.py` matches only a call named `open` today. It is changed to match `open_for_reading` as well, with a case for it.

`mode=rw` and not `mode=ro`, because of what closing does. A `mode=ro` reader that closes last leaves the write-ahead log beside the store; with `query_only` the close folds it in (checked 20261217). The restore steps in `docs/hub-setup.md` move the store file by hand, so a leftover log could mean lost records.

**Threads.** Calls waiting for `CALL_ORDER` each hold a thread of the shared pool, so page reads in that pool could queue behind them. Page reads run under their own limiter of four threads, so at most four compete with the calls for the hub's one Python process; each takes milliseconds. A read that gets no thread within five seconds is refused as `hub_error`, saying the hub is busy, and the page asks again at its next turn. The load case below checks both numbers.

### D5 — The owner is a caller with no machine
Status: decided

The owner is set, never inferred. Once the cookie is checked, the page call runs `store.act_as_owner(owner_id)` with the sign-in's owner, beside today's `store.act_as(machine)`. A transaction's caller is then an `ActingMachine`, an `ActingOwner`, or not set. `Transaction.acting`, which gives a record its owner, raises for the last two.

The sign-in exchange does not ask `Transaction.acting`. On a hub it has no caller set. On loopback its store is opened by `open_state_store`, which acts as `local` and may run `cf` and `git` to name members, so the exchange opens the store first and takes `CALL_ORDER` after: no outside command runs under the lock. It writes the owner it read from the code's row into the sign-in's, and is the only insert that does not ask `Transaction.acting`.

`read_machines` is the one function in this slice's reads that asks who is calling. For an `ActingOwner` it lists every machine that may call, plus `local` on a machine with no hub, and marks none as `calling`. With no caller set it raises `NoActingMachineError`, as today. It finds which of the three it has through a new accessor, `Transaction.caller`, which returns the caller and does not raise; `acting_machine_name` still raises for an owner. A machine with no hub is told by its store: the machine named `local`, which has no token. 385 uses the same accessor.

383 adds the owner as a writer, in the same place.

### D6 — One list of what a sign-in can reach
Status: decided

`PAGE_CALLS` maps an operation's name to a test of its document. In this slice it holds one entry: `list`, for the subjects `machines` and `sessions`. Anything else, including `list members` and every step and admin call, is refused as `not_served` before the store is read for it.

The page has its own route, `/view/call/{name}`, and the machine door keeps `/call/{name}`. Each accepts one kind of credential: a cookie on `/call/` is `bad_token`, and a machine's token on `/view/call/` is `signed_out`. `handle_call` is not edited, except for the sweep (D8).

Rejected: teaching `/call/` to accept a cookie. Every existing call would then depend on a permission check being right.

### D7 — `list sessions` is the page's second read
Status: decided

`list` gains the subject `sessions` (alias `session`): every live session on the store, of every active member. It takes no `program` and no `all`, as `machines` does. The CLI, the MCP tool and the page give the same document.

`list_sessions` starts from `live_sessions`, drops each session whose member `get_member` no longer finds, and reads the programs with `programs_of`.

The result type is `SessionsView` in `operations/list_sessions.py`. Its rows extend `status`'s `SessionEntry` with the session's id, the member and the programs. It is added to `_LIST_VIEWS`, to the `ServedResult` and `OperationResult` unions, and to `render_result`. The `match` in `list_view` gains the subject's case, and `ListOutcome` its result. The text is the **Live sessions** table of `status`, with a Programs column: `_session_cells` in `cli/render/sessions.py` becomes public and both use it and `SESSION_HEADERS`. Directories are shown whole. `status` shortens those of the calling machine, and this result is the same for every caller, so it does not say which machine that is.

A new subject is a new request value, so the door version stays. `list machines` is unchanged for the same reason: a new key in its result would be refused by older clients.

### D8 — Codes and sign-ins are swept like other expiring rows
Status: decided

The hub's call scope, which already deletes expired results, invites and recorded words, also deletes expired codes and sign-ins. With no hub there is no such scope, so `view_code` deletes expired rows before it adds one. Both tables are bounded: by five minutes, and by the sign-in's length.

`view_code` and `view_sign_out_all` keep no result for a repeated call: their `Step` entries have `writes=True, keeps_result=False`, as `session_tick` has, and they stay out of `WRITING_STEPS`. A kept result would put the code itself in `call_results`. A repeated `view_code` makes a second code, which expires.

In `STORE_TABLES` both tables are `HUB_EMPTIED`: `amoeba hub empty` signs browsers out. The adoption load deletes them from the laptop's copy, for which both names are added to `COPY_RUNTIME_TABLES`, so a sign-in to a laptop's loopback page is never valid on a hub.

### D9 — The sign-in's length is `view_sign_in_hours` in `config.yaml`
Status: decided

Required, a whole number from 1 to 8760; the starter config has 72. It is in `config.yaml`, beside `said_keep_days`, and not in `hub.yaml`, because a machine with no hub has only `config.yaml`. `amoeba hub init` and `amoeba init` both add a missing key with the starter's value. A change applies to new sign-ins.

### D10 — The certificate is shown the way browsers show it
Status: decided

`amoeba view` prints the SHA-256 fingerprint in upper-case pairs joined by colons, the form certificate viewers use. `amoeba join`'s own output does not change.

Chrome reports the hub's certificate as an unknown authority (`ERR_CERT_AUTHORITY_INVALID`), its ordinary warning.

**A phone or tablet** uses the same link, page and warning; nothing is built for it alone. The link can be sent to it or typed, because the code is not spent by a preview (D1) or by a browser that stops at the warning: only the loaded page posts it. So a link a browser refused still works in another one until it ends. The PM's devices are a Mac, an Android phone and an iPad (PM, 20261218), so the browsers to support are Chrome on a Mac and on Android, and Safari on a Mac and on an iPad. Two browser tests sign in and read both lists: one in Chromium with an Android phone's profile, one in WebKit with an iPad's. The first task opens the fixture hub in the real Safari, on a Mac and in the iPad simulator, where the warning is the real one. The simulator needs an iOS runtime, which is not installed on this Mac (checked 20261217): `xcodebuild -downloadPlatform iOS`. Chrome on Android gives Chrome's own warning, which D10 has from the Mac; the task tries it in an Android emulator if one is installed, and otherwise the Chromium test stands for it. A browser that gives no way past the warning cannot open the page, and `docs/hub-setup.md` names it. That would be a limit of that browser: the certificate cannot change without breaking every joined machine's pin.

**What the browsers showed (20261221).** Task 1's own run could not take screenshots or script the browsers and recorded almost nothing, so the check was run again the same day after the slice merged, with screen recording allowed and the iOS 26.5 simulator runtime installed. Throwaway hubs on `127.0.0.1` (ports 8443 to 8446, temporary homes, a new certificate each) were opened on this Mac (macOS 26.5.1).

| Browser | Warning | Fingerprint readable | Way past the warning |
|---|---|---|---|
| Chrome 159, Mac (fresh profile, driven through its debugging port) | "Your connection is not private", `NET::ERR_CERT_AUTHORITY_INVALID` | Yes: Advanced, then "View Certificate"; "SHA-256 Fingerprints", "Certificate". Shown as 64 lower-case hex digits with no separators | Yes: Advanced, then "Proceed to 127.0.0.1 (unsafe)". The link's code survives the warning: the page loaded signed in (`live`, `alpha`) |
| Safari, Mac | "This Connection Is Not Private" | Yes: Show Details, "view the certificate", Details, "Fingerprints", "SHA-256". Shown as upper-case pairs separated by spaces | Yes: Show Details, "visit this website", then "Visit Website" on the question that follows. No password was asked and nothing was added to the keychain's trust settings. A link opened afterwards signed in |
| Safari in the iPad simulator (iPad A16, iOS 26.5) | "This Connection Is Not Private", the same page as on the Mac | not observed: the page offers the certificate under Show Details, but the viewer was not opened | Yes: Show Details, "visit this website", then "Visit Website". The link's code survives the warning: the page loaded signed in (`live`, `alpha`) |
| Chrome on Android | not observed: the Android SDK has `adb` and `avdmanager` but no `emulator` and no virtual device. The Chromium phone test of 11.2 stands for it (D10) | not observed | not observed |

Each fingerprint read in a browser equalled the one `amoeba view` printed, apart from its form: `amoeba view` prints upper-case pairs joined by colons, Safari separates the pairs with spaces, and Chrome shows lower-case digits with no separators. `docs/hub-setup.md` says so. No browser was found with no way past the warning, so no limit is named there.

### D11 — The app's stack
Status: decided

| Choice | Reason |
|---|---|
| React, TypeScript (strict), Vite | The PM chose React; Vite gives live editing and hashed file names |
| Tailwind 4 | The project's React rules, and what manta-templates uses |
| TanStack Query | The project's rule for server data; it has the timer, the stop while hidden, and keeping the last good reply |
| Zod | Checks each reply's shape where it enters the app |
| Vitest, Testing Library, ESLint with the guide's typed baseline | The project's TypeScript rules |

No router and no component library in this slice: there is one page. Versions are the current ones at implementation, pinned by `pnpm-lock.yaml`; TypeScript is the newest major that `typescript-eslint` supports.

The source directory avoids the names `lib`, `dist` and `build`, which `.gitignore` already ignores everywhere.

### D12 — The look is copied in and defined once
Status: decided

`page/src/look/tokens.css` holds every color, type size, spacing step, radius and shadow as a CSS variable, with its light and dark value. `page/src/look/` also holds the shared pieces: `Card`, `StateMarker`, `ListRow`, `Section` and `Age`. They start from manta-templates (`radixColors.css` and `semanticColors.css` for the teal scale, `ui/card.tsx`, `cn.ts`), copied and cut to what is used. Amoeba does not depend on that repo.

Panels use the pieces and fetch data; the pieces do neither. Dark follows `prefers-color-scheme`. The font is the system's, named in one variable. A bundled font is one file and that variable.

### D13 — A build with no page fails; a checkout without one still runs
Status: decided

`pnpm build` writes to `src/amoeba/hub/page/`. This slice adds that path to `.gitignore` and to Hatch's `artifacts` for both the wheel and the source archive. A build hook, `hatch_build.py`, stops either build when `index.html` is not there and names the command that makes it. It skips editable installs, so `uv sync` and the Python tests need no Node.

In a checkout with no built page the hub starts and serves everything else; `/view/` answers 503 with the command to run. A released package cannot be in that state.

Two tests build the real tree in the Python job, where there is no built page, so both change. `tests/test_wheel_contents.py` builds a copy of the tracked files, once with a stand-in page (the wheel made from the source archive has it) and once without (the build fails). `tests/answering/test_wheel_contents.py` takes its wheel from that first build instead of making its own, through one shared session fixture.

### D14 — Browser tests use the real hub fixture
Status: decided

They are in `tests/browser/`, in Python with Playwright, so they use `two_machine_hub` as it is. A bare `pytest` ignores them as it does `tests/live`, and the CI page job runs them after building the page. They run in Chromium, and the iPad case (D10) in WebKit. Their browser context ignores certificate errors, because the fixture hub's certificate is self-signed. `tests/test_ci_gates_load.py`, which pins the ignored list, is updated to allow this directory and to check that the page job runs it.

## Implementation Details

### API Contracts

**The command**

| Form | Joined machine | Machine with no hub |
|---|---|---|
| `amoeba view` | Prints the link, when it ends, and the fingerprint; opens the browser; exits 0 | Prints the link and that this is this machine's own store; opens the browser; serves until Ctrl-C |
| `--no-open` | Does not open the browser | The same |
| `--port N` | Refused, exit 1: it is for a machine with no hub | Listens on that port; without it, on a free one |
| `--sign-out-all` | Ends every sign-in and waiting code; prints how many sign-ins ended | The same, on the local store |

It is a CLI-only command with no MCP tool. In a hub's own home it fails as other commands do there (`HubHomeError`). When the hub refuses `view_code` as `not_served`, the message says the hub is older than this machine and is the one to upgrade.

Every other failure before the link is an existing operational error, reported as for any command: the error on stderr, exit 3, no link printed and no browser opened. That covers a hub that gives no reply (`HubUnreachableError`), a certificate that is not the pinned one (`HubCertificateError`) and a config that cannot load.

**The steps** (through `/call/`, with a machine's token)

| Step | Request | Reply | Writes | Config |
|---|---|---|---|---|
| `view_code` | none | `code`, `expires_at` | yes, no kept result | yes |
| `view_sign_out_all` | none | `signed_out` (the number of sign-ins that had not expired) | yes, no kept result | no |

**The routes**

| Route | Needs | Reply |
|---|---|---|
| `GET /view/` | nothing | `index.html`, or 503 with no built page |
| `GET /view/assets/...` | nothing | A built file |
| `POST /view/sign-in` | own origin, a code | An empty done reply and the cookie |
| `POST /view/call/{name}` | own origin, the cookie | The operation's done reply |

Replies use the door's done and refused shapes. Both `POST`s need a `Content-Length` within `MAX_CALL_BYTES`, as calls do. Done and refused replies to `/view/call/` also carry `Amoeba-Hub-Time` (the hub's clock), which the page works out every age from.

New refusal codes:

| Code | Status | When |
|---|---|---|
| `signed_out` | 401 | No cookie, or one that is unknown, expired or ended |
| `sign_in_refused` | 403 | A code that cannot be used |
| `wrong_origin` | 403 | `Origin` missing or not the hub's own page |

Only `/view/` sends them, so no client sees a new code.

Page files are sent with `nosniff`, `Referrer-Policy: no-referrer`, and a content security policy that allows scripts, styles, fonts, images and connections from the hub itself only, and no framing. `index.html` is sent with `no-cache`, because after an upgrade an old copy would name files that are gone. Replies to `POST`s are sent with `no-store`.

**`list sessions`**

`{"hub_door_version": 7, "sessions": [...]}`, oldest first. The version is there for the table's behind and ahead marks, as in `list machines`. Each row has the fields of `status`'s session entry (`client`, `directory`, `started_at`, `heartbeat_at`, `push_confirmed_at`, `machine`, `client_version`, `door_version`, `behind`) and `session_id`, `member_id`, `member_name` and `programs`. `session_id` is included now because 382 links to a session by it, and adding it later would change the door version.

### Database / Storage Schema

Migration `019_view_sign_ins.sql` only adds:

| Table | Columns |
|---|---|
| `view_codes` | `code_hash` (primary key), `owner_id`, `created_at`, `expires_at` |
| `view_sign_ins` | `sign_in_hash` (primary key), `owner_id`, `created_at`, `expires_at` |

Each has the owner trigger every table has, and an index on `expires_at`. A code's owner is the acting machine's; a sign-in's owner is copied from its code, which is how the owner is known with no machine.

The hub takes its usual backup before migrating. Going back a version is the existing procedure for a release with a migration.

### UI Specifications

```
┌──────────────────────────────────────────────────────────────┐
│ Amoeba          hammerhead:8443               read 3s ago  ● │
├──────────────────────────────────────────────────────────────┤
│ Machines                                                     │
│  desktop      0.5.0     last call 12s ago                    │
│  laptop       0.4.0     last call 2h ago       ▲ behind      │
│                                                              │
│ Sessions                                                     │
│  manta                                                       │
│    desktop                                                   │
│      amoeba      claude-code   ~/repos/amoeba    up 2h       │
│      squadron    codex         ~/repos/squadron  up 14m      │
│  trading                                                     │
│    laptop                                                    │
│      core        claude-code   ~/repos/core      up 1d       │
│  In no program                                               │
│    laptop                                                    │
│      notes       claude-code   ~/repos/notes     up 5m       │
└──────────────────────────────────────────────────────────────┘
```

This shows what is on the page, not how it looks.

- A session is under each program its member is in, then by machine. Members in no program come last.
- A machine that has never called shows "no calls yet". With no hub, the one machine has no last call or version, and the row shows neither.
- On a phone's width each row stacks into two lines. Sections are headings and lists, so a screen reader can move through them. A state is never shown by color alone.

| State | What the page shows |
|---|---|
| Signing in | A short notice until the sign-in and the first read are answered |
| Not signed in, or a sign-in that ended | "Run `amoeba view` to sign in." It stops reading |
| A code that was refused | The same, and that the link was already used or has ended |
| The sign-in got `hub_error` | The hub's message, and to open the same link again once that is fixed |
| The sign-in got no answer | That the hub did not answer, and to run `amoeba view` again, because the code may be spent |
| No machines or no sessions | A line saying so |
| The hub does not answer | The last data, dimmed, with "cannot reach the hub since ..."; it keeps asking |
| The hub answered with an error | The last data and the hub's message; it keeps asking |

The page gives each request 15 seconds; after that it counts as no answer.

A sign-in that fails in any way does not sign out a browser that is already signed in: the page tries its reads first and shows the failure only if they are refused or get no answer.

**Working on it**

- `pnpm dev:fixtures` serves the page from `page/fixtures/*.json`, with no Amoeba running. `?fixture=<name>` picks a set: `full` (two machines, one behind, a member in two programs, one in none), `empty`, `signed-out`, `unreachable`.
- `pnpm dev` passes `/view/sign-in` and `/view/call/` to the `amoeba view` named in `AMOEBA_VIEW_URL`, and stops with a message when it is not set. It rewrites `Origin` and `Host` to that address, so the own-page check stays on.

A Python test reads the same fixture files into the operations' result models, and a Vitest test parses them with the app's Zod schemas. So the app and the hub cannot drift apart without a test failing.

### CI and release

- **`check`** (existing): unchanged, no Node.
- **`page`** (new), in order: set up `pnpm` and Node at the versions in `page/package.json`; set up `uv` and Python as `check` does, with `uv sync --dev`; `pnpm install --frozen-lockfile`, lint, typecheck, Vitest and `pnpm build`; `uv run playwright install --with-deps chromium webkit`; `uv run pytest tests/browser`.
- **`publish`**: needs both jobs. It gains the same `pnpm` and Node set-up, then `pnpm install --frozen-lockfile` and `pnpm build`, before `uv build`.
- **The installed package** is one of the browser tests. It runs `uv build` into a temporary directory, installs the wheel into a new virtual environment, and runs that environment's `amoeba view --no-open` in a throwaway home with no Node on its path. The other browser tests run the checkout.
- The release skill's local checks gain the page's lint, typecheck, test and build.

## Integration Points

### Provides to Other Slices

- **The sign-in and `PAGE_CALLS`** (all): a slice adds a read by adding an entry.
- **The owner as a caller for reads, and `Store.open_for_reading`** (all).
- **The own-page check** (383, 386): already on every page request.
- **`list sessions`** (381 adds the state; 382 builds cards from it).
- **`page/src/look/`, the query set-up and the fixture sets** (all).
- **`tests/browser/`** (all).

### Consumes from Other Slices

- The door, the steps and the two-machine fixture. A hub too old for `view_code` refuses it, and the command says so.
- The hub's certificate and each client's pinned copy, both unchanged.

## Success Criteria

### Functional Requirements

- From a fixture client, the link `amoeba view` prints signs a real browser in, and the page shows both fixture machines and their sessions under the right program and machine.
- A used, expired or wrong code signs nobody in, and the page names `amoeba view`.
- `--sign-out-all` ends an open page's sign-in at its next read.
- A sign-in still works after the hub restarts.
- With no hub, the page works on loopback, and Ctrl-C leaves no process and no open port.
- The page reads every five seconds, stops while its tab is hidden, and reads at once when it is shown again.
- A change to one value in `tokens.css` shows in the running development server without a reload, and changes every place that uses it.
- `amoeba list sessions` gives the document the page gets.

### Technical Requirements

- With a valid cookie, every name in `SERVED_OPERATIONS` and `STEP_CALLS`, `hello`, `adopt_begin`, and `list` with every other subject are refused on `/view/call/`. The test walks those lists, so a new operation is refused until it is added to `PAGE_CALLS`. The cookie grants nothing on `/call/`, `/adopt/store` and `/join`: the first two refuse the request, and `/join`, which takes no credential, ignores it.
- The store and the hub log hold no code and no sign-in value after a full sign-in.
- A page read completes while another connection holds the write lock and `CALL_ORDER` is taken.
- The load case of 50 ticking sessions, extended with ten pages that each make both reads every five seconds, as the page polls, keeps every tick within `MAX_TICK_SECONDS` and every gap within `MAX_GAP_SECONDS`.
- The wheel from `uv build`, installed in a clean environment with no Node on its path, serves the page. The installed-package test records every request and finds no other host.
- A wheel or source archive build with no built page fails and names the command to run.
- `DOOR_VERSION` stays 7, and the existing tests pass with only the changes Technical Scope lists.
- Format, lint, typecheck and tests pass for Python and for the page.

### Integration Requirements

- 381 can add a key to `list sessions` and show it without touching the sign-in, the routes or the build.
- 383 can add a write to `PAGE_CALLS` without changing how a request is checked.

### Verification Walkthrough

Run in Phase 6 on 20261221 (macOS, Node 22.23.1, pnpm 10.18.2, Chromium 1.66 through Playwright), with throwaway homes on one computer and never the live hub. Browser steps use a short Playwright script (certificate errors ignored once the warning has been shown) in place of a person's clicks. `~/.config/amoeba`, `~/.local/state/amoeba` and `~/.claude/settings.json` were checked before and after (step 11).

1. **Build the page and see it on fixtures.**

   ```bash
   cd page && pnpm install && pnpm dev:fixtures
   ```

   It prints `Local: http://localhost:5173/view/`; add `--host 127.0.0.1 --port <port> --strictPort` to choose the address. (A second `pnpm dev:fixtures` for this project is refused by Vite: `Found another Vite dev process for this project`; stop the first.) Observed, in Chromium with `?fixture=` for each file, in light and in dark:

   ```
   light full        body background oklch(0.984 0.004 174) | Amoeba / 127.0.0.1:5199 / read 0s ago / ● / live / Machines / desktop / 0.5.0last call 12s ago / laptop / 0.4.0last call 2h ago / ▲ / behind
   light empty       ...                                     | Amoeba / ... / ● / live / Machines / No machines. / Sessions / No sessions.
   light unreachable ...                                     | Amoeba / 127.0.0.1:5199 / ○ / cannot reach the hub / Cannot reach the hub. Still trying. / Machines / Reading… / Sessions
   dark  full        body background oklch(0.156 0.025 174)  (same text as light)
   ```

   Changing the accent color in `src/look/tokens.css` and saving changes the open page with no reload: `uv run pytest tests/browser/test_live_look.py` changes `--accent-text` in a copy of `page/`, waits until every element that showed it shows the new value, and checks that a marker on `window` survived (`1 passed`).

2. **One machine, no hub.** Stop the development server, then from the repo root:

   ```bash
   cd page && pnpm build && cd ..
   export AMOEBA_HOME=$(mktemp -d)
   uv run amoeba init && uv run amoeba view
   ```

   `amoeba init` printed `hooks: stand-in and record-said added or updated in $AMOEBA_HOME/claude-settings.json`; `~/.claude/settings.json` was byte-identical before and after. `amoeba view --no-open` printed (the script opens the link in Chromium in place of the system browser):

   ```
   open:         http://127.0.0.1:64138/view/#code=...
   this page shows this machine's own store, served from this process only: press Ctrl-C to stop it
   ```

   The page: `Amoeba / 127.0.0.1:64138 / read 0s ago / ● / live / Machines / local / this machine / Sessions / No sessions.` No warning.

3. **Open the same link again in a private window** (a new browser context). `Amoeba / 127.0.0.1:64138 / ○ / signed out / Run amoeba view to sign in. / This link was already used or has ended.`

4. **Sign out.** In a second terminal with the same `AMOEBA_HOME`, `uv run amoeba view --sign-out-all` printed `1` (exit 0). The first window, 4.8 s later: `... read 4s ago / ○ / signed out / Run amoeba view to sign in.` A page that is signed out stops reading, so it shows nothing about the server after this point; step 5 therefore starts a new run.

5. **Stop.** Run `amoeba view` again and sign a window in (`live`), then press Ctrl-C (SIGINT): exit code 0. The page, 5.3 s later: `Amoeba / 127.0.0.1:64156 / read 4s ago / ○ / cannot reach the hub / Cannot reach the hub since 05:46:02 PM. Still trying. / Machines / local / this machine / Sessions / No sessions.` `lsof -i :64156` prints nothing.

6. **A hub and a joined machine**, in two more throwaway homes. No Docker and no `amoeba hub init`, which would write to `~/amoeba-hub`. With no terminal to type the code into, the join takes it with `--code`.

   ```bash
   export HUB=$(mktemp -d) LAPTOP=$(mktemp -d) && mkdir $HUB/backups
   cp src/amoeba/config/starter_config.yaml $HUB/config.yaml
   sed -e 's/^bind: .*/bind: 127.0.0.1/' -e 's/^address: .*/address: 127.0.0.1:8443/' \
       -e "s|^backup_dir: .*|backup_dir: $HUB/backups|" \
       src/amoeba/hub/hub.yaml.example > $HUB/hub.yaml
   AMOEBA_HOME=$HUB uv run amoeba hub serve 2> $HUB/serve.err &
   for i in $(seq 30); do grep -q 'serving on' $HUB/serve.err && break; sleep 1; done   # the first start makes the store
   grep 'serving on' $HUB/serve.err || cat $HUB/serve.err   # an error here: stop and read it
   AMOEBA_HOME=$HUB uv run amoeba hub invite alpha          # prints a line `code: XXXX-XXXX`
   AMOEBA_HOME=$LAPTOP uv run amoeba join 127.0.0.1:8443 --id alpha --code <the code: line>
   AMOEBA_HOME=$LAPTOP uv run amoeba view
   ```

   Observed: `amoeba hub: serving on 127.0.0.1:8443`; `invite` printed `machine: alpha (new)`, `code: V9SC-BT48` and the join command; `join` printed `joined the hub at 127.0.0.1:8443 as alpha`; `view --no-open` printed

   ```
   open:         https://127.0.0.1:8443/view/#code=...
   good until:   17:51, for one browser
   certificate:  SHA-256 CC:72:38:A9:43:8D:5C:F1:7A:20:A2:34:7A:36:0B:DC:DB:D8:43:69:0D:D2:A3:FB:C3:19:D0:AA:FE:E6:5B:86
   ```

   The printed fingerprint equals the SHA-256 of the certificate the hub serves (computed with `ssl.get_server_certificate`). Chromium without accepting the warning: `net::ERR_CERT_AUTHORITY_INVALID`; with the error ignored (the person's click) the page shows `alpha` (`Machines / alpha / 0.4.0last call 0s ago / Sessions / No sessions.`). The warning screens of Chrome and Safari on a Mac and of Safari on an iPad are in D10; Chrome on Android is `not observed` there.

7. **A session appears.** In the joined home (with the stub `cf` and `sq` of `tests/hub_clients.py` first on `PATH`, because the real Context Forge does not know a throwaway checkout), a temporary checkout is registered with `amoeba add --program walk` (`added member walk-repo`), and `amoeba-mcp` is started there over stdio and taken through the handshake. The page showed the session 3.8 s later: `Sessions / walk / alpha / walk-repo / walk<checkout path> / up 3s`. `AMOEBA_HOME=$LAPTOP uv run amoeba list sessions` gave the same row: `walk-repo  walk  walk  alpha  <1m  <1m ago  ○ unconfirmed  0.4.0  <checkout path>`. The session ends with its stdin in step 11.

8. **Restart the hub** (SIGTERM, then `hub serve` again). Observed: the page, at its next read, `... read 4s ago / ○ / cannot reach the hub / Cannot reach the hub since 05:46:58 PM. Still trying.`, with the last good lists kept below; 4.3 s after the hub served again it was `live`, and the page had made 0 sign-in posts since.

9. **Try what is not allowed.** With the cookie from the browser context (`amoeba_view_8443`):

   ```bash
   curl -sk https://127.0.0.1:8443/view/call/send -H "Origin: https://127.0.0.1:8443" -b "$COOKIE" -d '{"document":{}}'
   curl -sk https://127.0.0.1:8443/view/call/list -H "Origin: https://example.com" -b "$COOKIE" -d '{"document":{"subject":"machines"}}'
   ```

   ```
   {"outcome":"refused","code":"not_served","message":"send is not served to the page"}
   {"outcome":"refused","code":"wrong_origin","message":"the request did not come from this page: Origin must be the address the page was loaded from"}
   ```

10. **The package.** Build into a new temporary directory (the checkout's `dist/` already holds files this walkthrough did not make), install the wheel into a new environment, and run its `amoeba view` with Node off the path:

    ```bash
    BUILD=$(mktemp -d) && uv build --out-dir $BUILD/dist
    uv venv $BUILD/venv && uv pip install --python $BUILD/venv/bin/python $BUILD/dist/*.whl
    PATH=$BUILD/venv/bin:/usr/bin:/bin AMOEBA_HOME=$BUILD/home $BUILD/venv/bin/amoeba init   # then: amoeba view --no-open
    ```

    Observed: `Successfully built ...amoeba_ai-0.4.0.tar.gz` and `...-py3-none-any.whl`; `which node` on that `PATH` is nothing; the link is `http://127.0.0.1:64347/view/#code=...`; the page is `Amoeba / 127.0.0.1:64347 / read 0s ago / ● / live / Machines / local / this machine / Sessions / No sessions.`; every request's host was `127.0.0.1`; Ctrl-C exits 0. With `src/amoeba/hub/page` moved aside, `uv build` exits 2: `RuntimeError: the sdist has no page: src/amoeba/hub/page/index.html is missing. Build it first with: pnpm --dir page install && pnpm --dir page build`. The page was moved back. `uv run pytest tests/browser/test_installed_page.py` does the first part.

11. **Clean up.** Stop the hub and remove the throwaway homes, the test environment and the build directory (`$BUILD`, not `dist/`). Observed after the run: `lsof -i :8443` prints nothing; the `ps` listing of `amoeba` and `vite` processes has no process that was not there before; `md5` of `~/.config/amoeba/client.yaml` and `config.yaml`, and the sizes and times of every file in `~/.local/state/amoeba`, are the same as before the walkthrough; `~/.claude/settings.json` is byte-identical; `git status` is clean. The walkthrough started no `sq` run.

### Test Cases

- The same link opened twice at once: one browser is signed in, the other is refused.
- A sign-in past its end time but not yet swept: refused.
- `config.yaml` lacks `view_sign_in_hours`, on a hub and on a machine with no hub: `amoeba view` exits 3 naming the key and prints no link.
- The config breaks after the link is printed: the sign-in gets `hub_error`, and the same link works once the config is fixed.
- `amoeba view` with the hub down: exit 3 with `HubUnreachableError`, and no advice about an unknown outcome.
- `amoeba view` when the hub's certificate is not the pinned one: exit 3 with `HubCertificateError`, and no link.
- A store at schema 18 is opened: it is at 19, its records are unchanged, and both new tables are empty.
- A used link opened in a browser that is already signed in: the lists show, and the sign-in stays.
- A laptop with a loopback sign-in is adopted by a hub: its cookie's value is refused there.
- A read during an adoption load: it answers or fails as `hub_error`, and the page recovers at a later read.
- A member removed while its session runs: the session is not listed.
- A path or member name holding markup: shown as text.
- A wrong code while calls are waiting: refused without taking the write lock.
- The machine joins a hub while its loopback page is open: the reads fail with the store's own message.
- `amoeba view` on a machine newer than its hub: the message says to upgrade the hub.
- `amoeba list sessions` on a machine newer than its hub: the hub's rejection is shown, with the same line saying the hub is older.
- `--port` on a port already taken: exit 3 naming the port, and no link is printed.
- A page read is the last connection to close: no `-wal` file is left beside the store.
- Four page reads are held and a fifth arrives: it is refused as `hub_error` after five seconds.
- `read_machines` on a store with no caller set: it raises.
- An Android phone's browser (Chromium, a phone's profile) and an iPad's (WebKit, an iPad's profile): the link signs each in and both lists show, with nothing wider than the screen.
- A link whose page never loads, as when a browser stops at the warning: it still signs in another browser.
- A hub store with an unnamed member: a page read answers and writes nothing.
- The sign-in's reply is lost: the page says to run `amoeba view` again, and a new link works.

## Risk Assessment

### Technical Risks

- **A browser may not let a person past the hub's certificate.** It is self-signed, has no expiry, and names no host. Chrome gives its ordinary warning (D10). Safari has not been tried, on a Mac or on an iPad.
- **A second toolchain.** A release can now fail because of Node packages.

### Mitigation Strategies

- The first task opens a fixture hub in the browsers D10 names and accepts the warning, before anything is built on it.
- The lockfile is frozen in CI, the page job runs on every push, and a tag publishes only after it passes.

## Implementation Notes

### Development Approach

Suggested order, each step leaving everything working:

1. The certificate check in real browsers.
2. Migration `019`, the store functions, the config key, the sweep, and the table list.
3. `open_for_reading`, the owner with no machine, and `list sessions`.
4. The steps, then the sign-in exchange, page calls and routes, tested in process.
5. `amoeba view` in both forms.
6. The app: look, fixtures, development server, then the page.
7. Packaging, the CI job, the publish job and the release skill.
8. Browser tests, the load case, and the documents.

Step 6 needs only the shapes in this document, so it can be built beside 2 to 5.

### Operator walkthrough

Stepped through as the PM.

| Moment | What happens | Way on |
|---|---|---|
| Upgrade | Hub first (`hub init` adds the key, the start migrates), then each machine | A machine upgraded first is told the hub is the one to upgrade |
| Upgrade, no hub | Until `view_sign_in_hours` is in `config.yaml`, commands that read it fail naming the key, `amoeba view` among them | `amoeba init` adds it; `scripts/update_live.py update` does so itself |
| First open | The browser warns; the fingerprint is in the terminal | A fingerprint that differs: do not accept it, and check the address |
| A browser cannot be opened (over `ssh`) | The link is printed either way | Open it on any device that can reach the hub |
| The link is opened late or twice | The page says so | `amoeba view` again |
| The sign-in ends, or the hub restarts | The first asks for a sign-in; the second recovers alone | `amoeba view`, or nothing |
| A laptop is lost | `--sign-out-all` from any joined machine | Its machine token is ended with `amoeba hub rm`, as today |
| A backup is restored | Sign-ins ended after the backup work again until their time | `--sign-out-all` after a restore; `docs/hub-setup.md` says so |
| `amoeba view` on the Docker host of the hub, which is not joined (the hub's own home is inside `~/amoeba-hub`) | It serves that machine's own empty store, and says so | Run it from a joined machine |
| Undo on a hub | `--sign-out-all`, or go back a version | `docs/hub-setup.md`, "Go back a version": restore the backup and delete `view_sign_in_hours` from the hub's `config.yaml`. A joined machine's own config is not touched |
| Undo on a machine with no hub | The older release refuses the new config key and the migrated store | `scripts/update_live.py restore` puts back both from the backup its update took, and is the only way back. A machine upgraded another way has no backup and stays on the new release, as after any release with a migration. `docs/hub-setup.md` says so |

No dead end found.

### Special Considerations

- **What a sign-in is worth.** Any program running as the PM on a joined machine can ask for a code, as it can already run `amoeba answer` there. In this slice a sign-in can only read two lists.
- **Other services on the hub's host** share its name, and a browser sends cookies to every port of a name. The path, `Secure` and `HttpOnly` limit this; they do not remove it. `docs/hub-setup.md` says not to run an untrusted HTTPS service on the hub's host.
- **Browsers may ask about the certificate again** after a while. The PM compares the fingerprint from a new `amoeba view`.
