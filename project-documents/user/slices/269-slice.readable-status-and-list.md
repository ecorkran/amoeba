---
docType: slice-design
slice: readable-status-and-list
project: amoeba
parent: user/architecture/260-slices.the-hub.md
dependencies:
- 263
interfaces:
- 267
dateCreated: 20261130
dateUpdated: 20261130
status: complete
turns: 26
promptTokens: 2133250
cachedTokens: 1978501
cacheWriteTokens: 154711
completionTokens: 34348
durationSeconds: 378.2
costUsd: 4.245631
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 4.2456311
    completionTokens: 34348
---

# Slice Design: readable-status-and-list

## Overview

`amoeba status` and `amoeba list` in a member checkout each take about three seconds and print the same block of indented lines. This slice gives them tables, makes bare `list` a list of members, runs `status`'s `sq` and `cf` calls together, and gives every command `cf`'s help layout. Closes `ecorkran/amoeba#44` and `ecorkran/amoeba#40`.

## Value

User value. One look at `status` tells the user what is live and what needs them, and one look at `list` tells them what is registered. In the trace made for this design `status` took 3.1 s and should take about 2.0 s; the 1.4 s that remains in `sq runs list` is Squadron's own start-up. (The plan's 3.5 s is the PM's own run the same day; the count of `cf` calls varies with the run directories listed.)

## Technical Scope

Included:

- A table renderer and its use in `status`, `list`, `list members`, `list programs`, `list dependencies` and `list standing`.
- Section titles that say what they cover.
- The **Behind the hub** section folded into a version column and one line.
- Bare `list` as the members view; `status --all` for what `list --all` used to expand.
- The concurrent gather for `status`.
- The help layout for every parser.
- Documents: `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/squadron-hook.md`, `docs/store-contract.md` (its `machine_runs` and sweep paragraphs name `list`) and `README.md`.
- Source text: every text that tells a reader to run bare `amoeba list` to see a question, a request or a run, and the docstrings that say `list` stores the run report or runs the sweep (`store/machine_runs.py`, `operations/message_sweep.py`, `wire/protocol.py`).
- The architecture, amended with this design: bare `list` joins its "Changes to earlier decisions" table, and the three places that say `list` shows requests, questions, sessions and runs now say `status`.

Excluded:

- The text of every other command's result (`send`, `inbox`, `decisions` and the rest). They already print plain text with a `-j` form, which is the convention #40 asks for. Only their help layout changes.
- Squadron's start-up time.
- No new dependency: the table is about forty lines of padding, and `rich` would be a new package for that.

The programs column for a member in several programs belongs to whichever of 267 and 269 is built second (slice plan). 267 has no design today, so 269 builds the Program column of D2 and 267 changes it. If 267 has merged when 269 is implemented, 269's members table shows every program of a member in that column.

## Dependencies

### Prerequisites

- 263 (complete): the session rows with `client_version`, `door_version` and `behind`, and `StatusResult.machines`.

### Interfaces Required

- `operations.status.status` and its `StatusResult` document, unchanged.
- `operations.list_registry.members_view` and the other three views, unchanged.
- `Deps.cf_run` and `Deps.list_runs`, the two edges the gather calls. Fakes passed in tests must tolerate being called from worker threads.
- `cli.render.style.Painter` and `painter_for`, which already turn color off for a pipe, `NO_COLOR` and a dumb terminal.

## Architecture

### Component Structure

| Module | Change |
|---|---|
| `cli/render/table.py` (new) | `table(headers, rows, paint, prose_last=False, wrap_last=False)` returns the lines and whether a cell was cut. The marks (`✓`, `○`, `—`) and the path shortener live here, each defined once. |
| `cli/render/style.py` | Gains two tones: a table header (bold) and a rule (dim). Section titles keep the tones they have. |
| `cli/render/sessions.py`, `machines.py`, `messages.py`, `registry.py` | Each section builds rows and calls `table`. `behind_the_hub_section` is deleted; `machines.py` gains the one behind line. |
| `cli/render/waiting.py` | Titles carry the scope. `settled` rendering moves out to the list renderer. `expand` comes from `status --all`. |
| `cli/render/runs.py` (new) | **Unplaced runs** and **Other runs**, moved out of `waiting.py`. |
| `cli/render/listing.py`, `here.py` (new) | The bare-`list` renderer (members table and Settled), and the `Here` line it shares with `status`. |
| `operations/list_view.py` | The default view becomes `DefaultListView` (D5). It no longer calls `status`. `ListResult` is deleted. |
| `operations/served.py`, `wiring_results.py`, `cli/render/dispatch.py`, `amoeba/wiring_gather.py`, `amoeba/wiring_steps.py` | The readers of `ListResult` (D5). |
| `operations/run_gather.py`, `run_lookups.py` (new), `amoeba/wiring_gather.py` | The gather runs its calls on a thread pool (D7); the run directories' lookups moved to `run_lookups.py`. |
| `client/call.py` | The door-version refusal names the side that is behind (D6). |
| `cli/help_format.py` (new) | One `argparse.HelpFormatter` subclass, and `top_parser`, `add_command` and `add_commands`, which make every parser (D8). |
| `wire/times.py` | `DOOR_VERSION` 4 → 5 (D6). |

### Data Flow

`status`: the gather of D7, then the `status` operation unchanged, then the renderer. Bare `list`: `cf get` for the working directory, then one store read; no `sq` call, no sweep, no run report.

### State Management

None added. Bare `list` stops doing two things `status` still does: the message and question sweeps, and storing this machine's run report. Each still has a trigger with nobody editing files: `status`, `handle-pause` and a session's tick (263). The prune of scratch and logs still runs after bare `list`: it stops pruning in its own placement (`pruned_list` is deleted) and `wiring_steps.after_operation` stops excepting it, so it prunes in the after-step as every other call does.

## Technical Decisions

### D1 — One table function
Status: decided

`table(headers, rows, paint, prose_last=False, wrap_last=False)` takes rows of cells; a cell is text and an optional tone, and `paint` is the `Painter` the renderers already take. It returns the lines and whether it cut a cell. `prose_last` says the last column is prose to cut; `wrap_last` says it is prose to wrap. Layout, copied from `cf list slices`: two-space indent, two spaces between columns, a header row, a rule of `─` as wide as each column, no trailing spaces. Widths are computed from the plain text with `len()` and the tone is applied after padding.

- **A row is one line**, except in the one table made with `wrap_last` (`list standing`): its last cell wraps, and continuation lines are indented to that column's start.
- **A path** is never cut and is the last column. A table with a path column is as wide as its longest path. A path on the calling machine under the home directory starts with `~`; a path on another machine is printed whole. The home directory is passed in by the CLI; renderers stay free of I/O.
- **Prose** (a subject, a detail, a question, a standing answer) is at most one column per table and is the last column; no table has both prose and a path. Its width is what is left of `COLUMNS` (100) after the other columns, and never less than a constant minimum of 20. It is cut to that width with `…`, or wrapped to it with `wrap_last`. A table that cut something is followed by one line naming the `-j` command that has it whole.

Rejected: `rich` or `tabulate` (a dependency for one function), and box-drawing borders (`cf` has none).

### D2 — Which sections are tables
Status: decided

| Section | Form | Columns |
|---|---|---|
| Waiting on you, Paused not handled | blocks, unchanged | Each entry is a question and commands to paste. |
| Problems, Closed by this check, Waking | lines, unchanged | Free text and a command. |
| Unplaced runs | as today: a run whose lookup failed keeps its own lines, with `amoeba status` as the command to run again; runs with no record are one count line and `amoeba status --all` | |
| Requests | table | Member, Id, With (`to X`, `from X`), State, Age, Waiting on, Subject (cut) |
| Rejected calls | table | Member, When, Operation, Code, Detail (cut). Five per member as today; one line under the table says how many more are in `-j`. |
| Live sessions | table | Member, Client, Machine, Up, Last beat, Push, Version, Directory |
| Runs on other machines | table | Machine, Version, Reported, Run, Pipeline, Status, Directory |
| `status --all`: Unplaced runs | table | Run, Status, Reason, Detail (cut) |
| `status --all`: Other runs | table | Member, Run, Pipeline, Status, Pause |
| `list`, `list members` | table | Member, Program, Rules, Machines, Path |
| `list programs` | table | Program, Members, Concept (member and path, last because it holds a path) |
| `list dependencies` | table | Provider, Consumer, Consumed |
| `list standing` | table | #, Reach, Given, Withdrawn (with `--all`), Text (wrapped) |
| `list --all`: Settled | table | When, Member, Ended, Question (cut) |

When a `status` table covers several programs, a Program column follows Member.

**Unplaced runs under `--all`.** The table has no column for how a run leaves it, so one line under it says so for each kind of row present: for `lookup_failed`, that it clears once `cf` answers, with `amoeba status` as the command to run again; for `no_directory` and `directory_missing`, that Amoeba has no record and the run leaves when Squadron stops listing it.

**Ages** (Up, Last beat, Age, Reported) are worked out as today, from the times in the document and the clock of the machine printing them. They are display only: staleness and expiry are judged on the hub before the document is made, so the document does not change.

**Standing answers.** A withdraw reason has no column: it is prose, and Text is already the table's one prose column. When any row is withdrawn, one line under the table says where the reasons are: `Withdraw reasons: amoeba list standing --all -j`.

**Push** is `✓ confirmed` (OK tone) or `○ unconfirmed`. **A machine with no runs** gets one row, so the reader still sees it and when it reported; one whose stored runs do not validate gets that row and one line under the table with the problem.

**Members.** Rules is `default`, the named entries, or `none`; when any row says `default`, one line under the table gives the default entries, read from those rows' `rules_paths` (`Default rules: CLAUDE.md, AGENTS.md`). Machines names every machine with a checkout. Path is the calling machine's checkout. A member named by its id gets one line under the table with the rename command. The id, `origin`, allow and deny keys, wake commands and other machines' paths are in `-j` only, and one line under the table says so with the command. Rejected: a second, detailed text form behind a flag. It is a second layout to maintain for fields a person reads rarely and an agent reads from `-j`.

### D3 — Titles say what they cover
Status: decided

The **Here** line stays first. A section about members ends its title with what it covers: `Live sessions: program squadron`, or `Live sessions: every program`. For `status` that is read from `StatusResult.programs`, which holds every program in scope, empty ones included: one program is named by its id, several are `every program`. This needs no new field, so the `status` document does not change. In a store with one program the title names it from any directory, which is what is covered.

The two machine-wide sections say that instead: `Unplaced runs: this machine` and `Runs on other machines: every program`.

Bare `list` uses the same rule on the `programs` its document carries (D5). The four subject views have no scope but `--program`: the CLI passes that argument to the renderer, and the title is `program <id>` when it was given and `every program` when not. **Settled** is titled the same way from `--program`.

### D4 — Behind the hub is a column and one line
Status: decided

The Version cell is the client version; with a door version below the hub's it reads `0.2.11 behind`, and above it `0.2.15 ahead`, both in the attention tone. The same cell is on the other-machines table, so a machine that is behind with no live session still shows.

Under the last table that has a marked row, one line each, as needed:

- `Behind the hub's door 5. Upgrade, then restart the sessions marked: uv tool install --force amoeba-ai` when a session row is behind
- `Behind the hub's door 5. Upgrade the machines marked: uv tool install --force amoeba-ai` when only machine rows are behind (there is no session to restart)
- `A version marked ahead means the hub is the one to upgrade.` when any row is ahead

The command is last on its line so it can be selected to the end. The **Behind the hub** section and its heading are deleted.

### D5 — Bare `list` is the members view
Status: decided

- **Request.** `amoeba list [--all] [--program ID]`. The scope comes from `resolve_scope`, the function `status` uses: `--program`, else the program of the member whose checkout this is, else every program. An unknown `--program` is rejected as today.
- **Result.** A new model, `DefaultListView`: `outcome` (`listed`), `here` (as in the `status` document), `programs` (the ids in scope), `members` (each as in `list members -j`) and `settled` (present only with `--all`, with today's entries and today's filter: `--program` only).
- **Text.** The Here line, then the members table of D2.
- **Rejection.** A rejected `list`, with or without a subject, is a rejected `StatusResult`, whose document is today's.
- **Gather.** `here` only. `served.gather_needed` stops asking for `runs`.
- **`list members`** is unchanged in scope (every program unless `--program`) and in JSON, and still runs no `cf`.

`ListResult` is deleted. Its readers: `list_view` returns `DefaultListView` or a rejected `StatusResult`; `served._list_result` reads a reply whose `outcome` is `rejected` as `StatusResult` and any other by the request's subject, with `DefaultListView` for none; `result_document` loses its `ListResult` branch; `is_rejected` loses its `ListResult` case (the `StatusResult` one covers it); `render_result` gains a `DefaultListView` case; `wiring_gather.pruned_list` and the `list` clause of `after_operation` are deleted.

### D6 — `status --all`, and the door version
Status: decided

`list --all` used to print each unplaced run and the **Other runs**. Both belong to "what needs you", so they move to `status --all`. The flag is a render option of the CLI, not a field of the request: the `status` document already holds every run, and the MCP tool does not gain it.

The reply of bare `list` changes shape, so `DOOR_VERSION` goes to 5, as its rule says ("raised when the call format or a time changes"). Without the bump an old client would fail to parse the new reply with no advice. The client's refusal text always says "Upgrade this client" today, which is wrong for a new client against an old hub. It now compares its own door version with the one in the hub's reply header: below the hub's, it says to upgrade this client with the command; above, it says the hub is the one to upgrade.

Texts that send a reader to bare `list` now name `status`: the advice for an unknown `send`, `reply`, `cancel` and `answer` in `wire/protocol.py`, the "question cut with …" line, the "run this again" line under a run whose lookup failed, the MCP server's `instructions` and the `list` tool description, and the documents in Technical Scope.

### D7 — The gather runs its calls at the same time
Status: decided

Traced in this checkout on 20261130 (`amoeba` 0.2.14), `status` makes seven calls one after another: `cf get` for the working directory (0.2 s), `sq runs list --json --all` (1.4 s), then `cf get` for each of five run directories (0.15 to 0.25 s each), one of which is the working directory again.

After the slice, in this order on the main thread:

1. Submit the working directory's `cf get` and the `sq` listing to the pool.
2. Wait for the `cf get`. If it failed, raise `ContextForgeError`: no hub call has been made and no later step starts, as today.
3. Make the `open_runs` step, on the main thread, while the listing runs. The store connection never leaves the thread that opened it.
4. Wait for the listing. If it failed, return the listing problem as today.
5. Build the set of distinct run directories on the main thread, leave out the working directory (its answer is reused), and submit one `cf get` for each. The `RUNS_GATHER_SECONDS` budget starts here, as it does today, and a lookup that would start after it is spent is recorded as failed with today's text.

The total is the listing's time plus the slowest lookup: about 0.3 s of imports, 1.4 s and 0.25 s.

Mechanism: one `concurrent.futures.ThreadPoolExecutor` per gather. `gather_runs` takes the worker count as an argument whose production value is a constant, `GATHER_WORKERS = 8`; more directories than that queue. Each call keeps its own timeout. When the main thread raises (a failed working-directory lookup, an `open_runs` refusal or a hub that is down), calls not yet started are cancelled and the pool is awaited: a call already running ends by itself or at its own timeout, normally within the listing's second and a half. Ctrl-C reaches the child processes as well, so they end at once.

Rejected: resolving run directories from one `cf list projects --json` call, which would not wait for the listing. It would mean matching paths to projects in Amoeba, and Context Forge alone decides which project a worktree or a subdirectory belongs to (`project_of`'s own note). The saving is one `cf` call's time.

### D8 — Help follows `cf --help`
Status: decided

Every parser prints, in order: its `Usage:` line (`Usage: amoeba [options] [command]` for `amoeba`, `Usage: amoeba hub [options] [command]` for `amoeba hub`, `Usage: amoeba <command> [options] ...` with its own arguments for every other command), a blank line, a one-line description, `Arguments:` when it has positionals, `Options:` with `-h, --help` last, and, for `amoeba` and `amoeba hub`, `Commands:` with one aligned line per command and wrapped text continuing in the description column. No `{add,rm,...}` list is printed; a positional with fixed values is shown by its name, and its help names the values.

- One `HelpFormatter` subclass in `cli/help_format.py`, beside the one helper that calls `add_parser` (`add_command`); every registration goes through it, so a new command cannot miss the layout.
- The three internal commands (`wake-run`, `resume-run`, `stand-in`) are left out of `Commands:`. They still run and still answer `--help`.
- `-v, --version` stays on `amoeba` only. Exit codes do not change: `amoeba` with no command is still a usage error, exit 2.

Rejected: moving to `click` or `typer` to get the layout. It would rewrite every registration for a formatting change.

### Patterns and Conventions

- Column headers, marks and the under-table lines are constants in the module that renders the section.
- A renderer never branches on a title or a header text.

## Implementation Details

### API Contracts

Only bare `list` changes:

```
amoeba list -j
{"outcome": "listed",
 "here": {"kind": "member", "member": "amoeba", "program": "squadron"},
 "programs": ["squadron"],
 "members": [ <as list members -j> ],
 "settled": [ <as today> ]}        # only with --all
```

The MCP `list` tool returns the same document for a request with no `subject`.

### UI Specifications

`amoeba status`:

```
Here: amoeba, a member of program squadron

Unplaced runs: this machine
  56 runs Amoeba has no record of; each leaves when Squadron stops listing it
    to see each one:
      amoeba status --all

Live sessions: program squadron
  Member    Client       Machine  Up       Last beat  Push           Version        Directory
  ────────  ───────────  ───────  ───────  ─────────  ─────────────  ─────────────  ─────────────────────────────
  squadron  claude-code  local    12h 10m  <1m ago    ○ unconfirmed  0.2.11 behind  ~/source/repos/manta/squadron
  squadron  claude-code  local    1h 56m   <1m ago    ○ unconfirmed  0.2.14         ~/source/repos/manta/squadron
  Behind the hub's door 5. Upgrade, then restart the sessions marked: uv tool install --force amoeba-ai
```

`amoeba list`:

```
Here: amoeba, a member of program squadron

Members: program squadron
  Member    Program   Rules    Machines  Path
  ────────  ────────  ───────  ────────  ─────────────────────────────
  squadron  squadron  default  local     ~/source/repos/manta/squadron
  amoeba    squadron  default  local     ~/source/repos/manta/amoeba
  Default rules: CLAUDE.md, AGENTS.md
  Ids, origins, wake commands and every checkout: amoeba list members -j
```

`amoeba list programs`:

```
Programs: every program
  Program   Members                                   Concept
  ────────  ────────────────────────────────────────  ──────────────────────────────────────────────────────────────────────────
  squadron  squadron, amoeba                          —
  trading   trading-data, trading-ui, trading-engine  trading-data (project-documents/user/project-guides/000-concept.trading.md)
```

`amoeba --help` (first lines; the help lines are today's):

```
Usage: amoeba [options] [command]

Amoeba: the program tool.

Options:
  -v, --version   print the installed version and exit
  -h, --help      show this help message and exit

Commands:
  add             register this repo (or --project) as a member of a program
  rm              remove members, dependency pairs or the concept (default:
                  this repo)
  ...
```

Color at a terminal: section titles as today, table headers bold, rules dim, `✓` green, `behind` and `ahead` yellow. None when output is not a terminal.

## Integration Points

### Provides to Other Slices

- `cli/render/table.py`. 267 changes the Program column through it.
- The help helper, for any later command.

### Consumes from Other Slices

- 263's session and machine entries. Nothing in them changes.

## Success Criteria

### Functional Requirements

- Every step of the Verification Walkthrough gives the output it describes, and every Test Case passes.
- A call that fails or times out is reported as it is today while the others still finish.

### Technical Requirements

- `-j` output of `status` and of `list members`, `programs`, `dependencies` and `standing` is byte-for-byte what it was, checked against documents captured before the first change. One value differs, the door version, which reads 5 in three places: `hub_door_version`, each session's `door_version` and each machine's `door_version`. The comparison substitutes those three by field path. The fixture's sessions and machines are written at `DOOR_VERSION`, so no `behind` value changes.
- Every `add_parser` call in `cli/` goes through the help helper, asserted by a test that walks the parser tree.
- Format, lint, typecheck and the full test suite pass. Source files stay near 300 lines; `waiting.py` (346 today) gets shorter as `settled` leaves it.

### Integration Requirements

- A joined fixture client and hub both at door version 5 run `status`, `list` and `list --all` through the door.

### Verification Walkthrough

Run on 20261130 (macOS) from the repository root, after `uv sync`; step 5 needs `jq`. `tests/cli/test_readable_walkthrough.py` runs the same steps in `uv run pytest`.

**Setup.** `tests/readable_home.py` writes the fixture home into a directory that does not exist yet: programs `trading` (members `data` and `ui`) and `tools` (`lint`), a session behind the hub (client 0.2.11, one door version below) beside a current one, and stub `cf` and `sq` commands whose listing has runs in the three checkouts and one paused run with no directory. `<dir>/amoeba-here` runs this checkout's `amoeba` with `HOME`, `AMOEBA_HOME` and `PATH` inside `<dir>`.

```sh
T="$(mktemp -d)"
uv run python tests/readable_home.py "$T/walk"
uv run python tests/readable_home.py "$T/slow" --delay 1
A="$T/walk/amoeba-here"
cd "$T/walk/home/repos/trading-data"
```

1. `"$A" status` — the Here line, then (after the question waiting, the unplaced count line, and the Requests and Rejected calls tables, each followed by `Cut text is whole in: amoeba status -j`) the sessions. No line begins `Behind the hub`.

   ```
   Live sessions: program trading
     Member        Client       Machine  Up     Last beat  Push           Version        Directory
     ────────────  ───────────  ───────  ─────  ─────────  ─────────────  ─────────────  ────────────────────
     trading-data  claude-code  local    2h 0m  <1m ago    ○ unconfirmed  0.2.11 behind  ~/repos/trading-data
     trading-ui    claude-code  local    2h 0m  <1m ago    ✓ confirmed    0.2.14         ~/repos/trading-ui
     Behind the hub's door 5. Upgrade, then restart the sessions marked: uv tool install --force amoeba-ai
   ```

2. `"$A" status | cat -v | grep -c '\^\['` — prints `0`.
3. `"$A" status --all` — both run sections as tables. `diff <("$A" status -j) <("$A" status --all -j)` prints nothing.

   ```
   Unplaced runs: this machine
     Run          Status  Reason        Detail
     ───────────  ──────  ────────────  ──────
     run-nowhere  paused  no_directory  —
     no_directory, directory_missing: no Amoeba record; leaves when Squadron stops listing it

   Other runs: program trading
     Member        Run          Pipeline  Status   Pause
     ────────────  ───────────  ────────  ───────  ─────────────
     trading-data  run-data     p6        running  —
     trading-ui    run-waiting  p6        paused   waiting_on_pm
     trading-ui    run-ui       p6        running  —
   ```

   (The sessions section sits between the two.)
4. `"$A" list`, then `(cd "$T/walk/elsewhere" && "$A" list)`. The second prints `Here: not a Context Forge project` and `Members: every program` with all three members (`linter`, `trading-data`, `trading-ui`). The first:

   ```
   Here: trading-data, a member of program trading

   Members: program trading
     Member        Program  Rules     Machines  Path
     ────────────  ───────  ────────  ────────  ────────────────────
     trading-data  trading  default   local     ~/repos/trading-data
     trading-ui    trading  RULES.md  local     ~/repos/trading-ui
     Default rules: CLAUDE.md, AGENTS.md
     Ids, origins, wake commands and every checkout: amoeba list members -j
   ```

5. `"$A" list -j | jq -c keys` — `["here","members","outcome","programs"]`; `"$A" list --all -j | jq -c keys` — `["here","members","outcome","programs","settled"]`.
6. `for s in members programs dependencies standing; do "$A" list $s; done` — each starts with its title ending `every program`, then a header row and a rule: `Member Program Rules Machines Path`, `Program Members Concept`, `Provider Consumer Consumed`, `# Reach Given Text`.
7. `cd "$T/slow/home/repos/trading-data" && time "$T/slow/amoeba-here" status >/dev/null` — 2.4 s here with 1 s delays. The test delays each stub 2 s and bounds `status` at 3.5 delays (7 s), halfway between two delays (together) and five (one after another), so a slow process start-up on a CI runner does not fail it. `cat "$T/slow/bin/cf_get_directories.txt"` — three lines, the three checkouts, each once.
8. `"$A" --help`, `"$A" list --help`, `"$A" hub --help`. They start `Usage: amoeba [options] [command]`, `Usage: amoeba list [options] [SUBJECT]` and `Usage: amoeba hub [options] [command]`, then the description and `Options:`; the first and third list `Commands:`. `"$A" wake-run --help` prints the same layout, and `wake-run` is not in `"$A" --help`.

Caveats:

- `status` in this home warns on stderr that Amoeba's hooks are missing: the home has none. Expected.
- Up and Last beat count from when the home was written. Its sessions stay live for a day (`session_stale_seconds: 86400` in its config); after that, write a new home.
- The `cf` log appends: delete it before timing a second run in the same home.
- Step 7's time depends on the machine's load; the stubs are Python scripts with their own start-up.

**Operator walkthrough (done for this design).** Stepping through as the person at the terminal found these dead ends, each closed above:

- The count line under **Unplaced runs** told the reader to run `amoeba list --all`, and the line under a failed lookup to run `amoeba list` again. Both would now print members. They name `status --all` and `status` (D2, D6).
- The advice after an unknown `answer` or `send` said to look in `amoeba list`. It names `status` (D6).
- A machine behind the hub with no live session would have vanished with the old section. It keeps a row and a Version cell (D2, D4).
- A subject or detail cut with `…` had no pointer to the whole text. Each table that cuts names its `-j` command (D1).
- An old client against a new hub would have failed to parse bare `list`, and a new client against an old hub would have been told to upgrade itself. The refusal names the side to upgrade (D6).
- A user who only ever ran bare `list` no longer triggers the sweeps. The other triggers are listed under State Management.

### Test Cases

- A `status` section with no rows is left out; a `list` view with none prints its `No ...` line, as today.
- A cell with no value prints `—`.
- A path under the home directory on the calling machine starts with `~`; the same text on another machine's row is whole.
- A subject longer than its column ends in `…`, the line is at most 100 columns, and the `-j` pointer line follows the table.
- A standing answer of three hundred characters is printed whole on wrapped lines that start at its column.
- Output at a terminal with the escapes removed equals the piped output.
- Sessions of two programs in scope: the table has a Program column and the title says every program.
- One program in the store, called from a directory that is no project: titles name that program.
- A program with no members in scope beside one with members: `list` is titled every program.
- A session ahead of the hub reads `ahead` and the hub-upgrade line is printed; with none behind, the upgrade-command line is not.
- A machine with nothing reported: one row, `—` in the run cells, `never` under Reported.
- Every member on named rules: no `Default rules:` line.
- A joined client: the `Default rules:` line is printed from the reply.
- A member named by its id: the rename command is under the table.
- A run whose lookup failed: its own lines in plain `status`, with `amoeba status` as the command.
- `list --all` in a member checkout: `settled` holds every program's questions; with `--program`, that program's.
- `list --program nope -j`: the rejection document is byte-for-byte today's, exit code unchanged.
- Bare `list` when a prune is due: the after-step prunes.
- The working directory is also a run's directory: one `cf get` for it.
- Two runs in one directory: one `cf get` for it.
- The working-directory `cf get` fails while `sq` is still running: `ContextForgeError`, no `open_runs` call and no run-directory lookup.
- `open_runs` is refused while `sq` is still running: the refusal is reported once `sq` ends, and no run-directory lookup is made.
- The `sq` listing fails: the listing problem as today, and no run-directory lookup is made.
- Nine distinct run directories with eight workers: all nine are looked up.
- With one worker, a lookup due to start after `RUNS_GATHER_SECONDS` is recorded as failed with today's text.
- A client at door 4 against a hub at 5 is told to upgrade this client; a client at door 5 against a hub at 4 is told to upgrade the hub.
- `wake-run --help` prints the layout though `amoeba --help` does not list it.

## Implementation Notes

### Development Approach

Each step changes the existing tests it makes false, named here, in the same commit.

1. Capture today's `-j` documents for `status` and each `list` subject as fixtures, before any change.
2. `table.py` and the two tones, with their tests.
3. The registry views. Changes `tests/cli/test_list_cli.py` (programs and members text).
4. Bare `list` as members, `status --all`, the door version and the refusal text, and the texts that named bare `list`. Changes `tests/cli/test_list_cli.py` (default view and `--all`), `tests/cli/test_requests_scenario.py`, `tests/operations/test_list_view.py`, `tests/operations/test_served.py`, `tests/test_after_step.py`, `tests/hub/test_door_client.py` (the door-call count, which included bare `list`'s `open_runs`), `tests/wire/test_times.py` (the pinned version), and the two live walkthroughs that call bare `list` (`tests/live/mcp/test_mcp_walkthrough_live.py`, `tests/live/pause/test_status_walkthrough_live.py`).
5. The `status` sections, titles and the behind line. Changes `tests/cli/render/test_waiting.py` and `tests/cli/render/test_machines.py`.
6. The concurrent gather, with the sleeping stubs. `tests/operations/test_run_gather.py`'s budget test runs with one worker; fakes for `cf_run` that assert an order of calls assert the set instead.
7. Help. Changes the tests that pin argparse's usage text.
8. Documents.

### Operator Walkthrough, Implementation (20261130)

Run by the implementing agent in the home `tests/readable_home.py` writes, from `data`'s checkout unless said otherwise.

Steps: `status`, `status --all`, `list`, `list --all`, `list members`, `list programs --all`, `list dependencies`, `list standing`, `list standing --all`; `status --program tools`, `list --program tools`, `list --program nope` (exit 1, naming the known programs); `list` from the directory that is no project; `amoeba` alone (exit 2) and `--help` of `amoeba`, `list`, `hub`, `status` and `reply`. Then three changes to the home: a paused run in a directory where `cf` fails, a machine behind the hub with no session and nothing reported, and the waiting question's run taken out of the listing.

Each dead end of the design's walkthrough, checked:

- **Unplaced runs:** the count line names `amoeba status --all` and the failed lookup `amoeba status`, both plain and with `--all`.
- **Unknown `send`, `reply`, `cancel`, `answer`:** the advice names `amoeba status` (read in `wire/protocol.py`; pinned by tests).
- **A machine behind with no session:** it keeps a row reading `0.2.11 behind` and `never`. When it is the only row marked (`status --program tools`), the line says to upgrade the machines marked.
- **Cut text:** a cut Subject and Detail are followed by `amoeba status -j`, which has the subject whole.
- **Door versions:** the refusal naming the side to upgrade is covered by `tests/hub/test_access.py` and `tests/hub/test_call.py`; one checkout has only one door version, so it was not run by hand.
- **Sweeps:** bare `list --all` left open the question whose run had left the listing; the next `status` closed it under **Closed by this check**, and `list --all` then showed it settled.

Dead ends found: none.

### Special Considerations

- Raising the door version marks every session started before the upgrade as behind until it is restarted. That is the existing mechanism working, and the new line tells the user what to do.
