---
docType: slice-design
slice: session-report
project: amoeba
parent: user/architecture/380-slices.hub-view.md
dependencies:
- 380
interfaces:
- 382
- 383
- 384
dateCreated: 20261217
dateUpdated: 20261224
status: complete
turns: 39
promptTokens: 1825375
cachedTokens: 1552685
cacheWriteTokens: 272662
completionTokens: 35777
durationSeconds: 423.3
costUsd: 6.13128
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 6.1312801000000015
    completionTokens: 35777
---

# Slice Design: session-report

## Overview

Each live session says what it is doing: working, waiting on a person, or idle, with one line of text. `status` and the hub's page show that state and how old it is.

There is one record and there are two ways to write it. An agent on any client calls a new MCP tool, `report_state`. In Claude Code, Amoeba's hooks write the same record at each turn's start and end, around a question dialog and at a permission prompt, so the state there does not depend on the agent remembering.

## Value

User value. The PM can tell from one list which sessions are working and which stopped to ask him something, without opening each window. Slices 382 (the board), 383 (what needs him) and 384 (the activity list) all read this record.

## Technical Scope

Included:

- The table `session_reports` and the column `sessions.client_process` (migration `020`).
- The step `session_report`, used by the tool and the hooks.
- The MCP tool `report_state` and the text in the server's instructions that says when to call it.
- The internal command `amoeba report-turn`, its five hook entries, and the stand-in reporting the end of a turn.
- The config key `session_silent_seconds`.
- A `report` on each session in `status` and `list sessions`, in text, in `-j` and on 380's page.
- Door version 8.
- The contracts: `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`, `docs/config-contract.md`, `docs/hub-setup.md`.

Excluded:

- **The board and a session's page**, which show reports over time (382).
- **Counting a waiting session as needing the PM** (383). Here it changes neither `Nothing needs you.` nor any count.
- **Interrupted turns.** See D6.

## Dependencies

### Prerequisites

- 380: `list sessions`, the page, its fixtures and its browser tests. It comes first for all of this slice: the store opens only when its migrations run without a gap, so `020` needs 380's `019`.
- 260 to 271, complete. Used most: the session tick (263), steps (262), the hook installer, the detached hook child and the day log (271), and the stand-in's turn-end hook (320).
- No new package.

### Interfaces Required

- `wiring_door.steps_for` with `TICK_TIMES`: one attempt on a joined or an unjoined machine.
- `operations.stand_in.hands_off`: the one test of whether a closing message hands something to the user. `handoff_line` is added beside it (D5).
- `cli.day_log`: the failure log `status` reads.
- `mcp.presence.PresenceState`: the server's own session id, and whether it has a member.

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Schema | `store/schema/020_session_reports.sql`, `store/migrations.py` | The table, its trigger and indexes, the new column; `EXPECTED_SCHEMA_VERSION` 20 |
| Store | `store/session_reports.py`, `store/sql_session_reports.py` | Add, find a session by its client process, newest per live session, delete old |
| Pruning | `store/message_sweep.py` | Calls the delete, and counts it in `sweep_due` (D9) |
| Table lists | `store/adoption.py` | `STORE_TABLES`, `COPY_RUNTIME_TABLES` (D9) |
| Config | `config/user_config.py`, `config/starter_config.yaml` | `session_silent_seconds` |
| Door version | `wire/times.py` | 8 |
| Vocabulary | `store/vocabulary.py` | `SessionState` and `ReportSource` |
| Step | `operations/steps/models_report.py`, `operations/steps/report.py` | `session_report` |
| Step lists | `operations/steps/models.py`, `operations/steps/dispatch.py`, `wire/protocol.py`, `hub/call_sessions.py` | Where the step is registered (D1) |
| Client process | `operations/client_process.py` | The client a process was started by (D2) |
| Tick | `mcp/presence_task.py`, `mcp/presence.py`, `mcp/tick.py`, `operations/steps/models_session.py`, `operations/steps/session.py`, `store/sessions.py`, `store/sql_sessions.py`, `store/models.py` | the presence task finds the client process once, in a worker thread before the first tick, and `PresenceState` holds it; each tick's request carries it; the session's row stores it |
| Tool | `mcp/session_tools.py`, `mcp/server.py`, `mcp/presence.py` | `report_state` |
| Hook command | `cli/report_turn_command.py`, registered in `cli/parser.py`, `cli/main.py` and `cli/wake_command.py` | Reads the event, starts the child; the child sends the report |
| Turn end | `cli/stand_in_command.py`, `cli/stand_in_report.py`, `cli/stand_in_input.py`, `cli/turn_events.py` | Starts the same child once the turn's end is judged |
| Installer | `cli/claude_hooks.py` | Several entries per event |
| View | `operations/session_report_view.py`, `operations/status_models.py`, `operations/status_sessions.py`, `operations/list_sessions.py` | A row to what is shown, silence included |
| Text | `cli/render/sessions.py` | The State and Doing columns; its docstring no longer says sessions set no notice |
| Warning | `cli/commands.py` | Failed reports, and 271's warning, from one function (D3) |
| Page | `page/` | State, line and age on each session row |

### State Management

A report row is written once and never changed. A session's state is its newest row.

| What is shown | When | How it ends |
|---|---|---|
| `working` | The newest report says so and is within the limit | The next report, or it turns silent |
| `silent` | The newest report is `working` and older than `session_silent_seconds` | The next report |
| `waiting` | The newest report says so | The next prompt, dialog answer, turn end or report; one the agent reported itself is not ended by a hook's `idle` (D5) |
| `idle` | The newest report says so | The same |
| no report | The session has never reported | Its first report |

A session's state also ends when its row in `sessions` goes, at exit or when its heartbeat is stale: what is shown is read through the live rows only. Nothing here needs a person to clear it.

## Technical Decisions

### D1 — One step writes every report
Status: decided

`session_report` is a step, as `said_record` is. Its request:

| Field | Value |
|---|---|
| `session` | The session's id, or the client process: exactly one |
| `state` | `working`, `waiting` or `idle`; the tool sends no `idle` (D7) |
| `line` | Text, or null |
| `hook_order` | A whole number from a hook, null from the tool (D4) |
| `here` | The Context Forge project of the hook's directory, which its child gathers as `record-said`'s does; null from the tool |

A report with a session id is stored with source `agent`, one with a client process with source `hook`. The hub stamps the time. It looks only at live sessions of the acting machine, by `LIVE_SESSION`, the one rule for live.

The reply is one word: `recorded`, `superseded` (D4, D5), `no_session`, or `not_member`. Only `recorded` writes. The step looks for the session first. When a hook's report finds none, `here` decides: `not_member` when that checkout is no member's, otherwise `no_session`.

The step cleans the line in one place for both sources: runs of white space become one space, characters that cannot be printed go, and it is cut to 200 characters with `…`. A line left empty is null.

It keeps no result for a repeated call (`writes=True, keeps_result=False`), as the tick does. It is registered in `STEP_MODELS`, `STEP_FUNCTIONS` and `STEP_CALLS`, as every step is, and in `SESSION_CALLS`, because a server still running from before an upgrade would otherwise put its older program version back on the machine's row.

Rejected: an operation with a CLI form. It would need a second way for a shell command to say which session it speaks for, and nobody types a report. The plan's rule that each panel is an operation covers what a person reads or does, and it now says that a program's own report is a step. What is read here, `status` and `list sessions`, are operations.

### D2 — A hook is tied to its session by the nearest client process
Status: decided

`amoeba-mcp` and a hook are both started by the client. Each finds that process with the same function: it goes up from its own parent, skips programs that only start others (`sh`, `bash`, `dash`, `zsh`, `fish`, `uv`: one named constant), and takes the first that is left. It reads one `ps -axo pid=,ppid=,comm=`, which took 0.05 seconds. `comm` can be a path (`/bin/zsh`) or a login shell's name (`-zsh`), so the last part of the path, without a leading `-`, is what is compared with the list. Linux cuts `comm` to 15 characters, which is longer than any name in the list. The server does this once at start and sends the number with each tick; the hook does it each time, before it starts its child, because a detached child's parent is gone.

The hub compares the two numbers on one machine. If two live sessions match, as they can for a moment after a client restarts its MCP server, the newest by `started_at` gets the report.

**Only the nearest, not every process above.** A `claude -p` started from a session's shell has that outer `claude` above it as well. If the inner one loads no `amoeba-mcp`, its hooks would match the outer session and mark it idle while it works.

Checked 20261217 on both clients the PM uses. In the VS Code extension each `amoeba-mcp` is a direct child of its `claude`. In the terminal client (2.1.325) an MCP server and a hook started by one session both reached the same `claude`, the hook with or without a shell between.

Codex has no Amoeba hooks, so nothing there depends on this; it reports through the tool.

`ps` is given 2 seconds (a named constant). When it fails, runs out of time or finds no client, the server logs one warning and sends null with its ticks, and the tool still works. A hook in the same case starts no child and logs `no_session` with the reason.

### D3 — The hook never waits for the hub
Status: decided

`report-turn` and the stand-in start a detached child and exit, as `record-said` does. The hook itself costs one start of the `amoeba` command. It prints nothing and exits 0, also after a failure it could log. When it cannot log either, it writes one line to stderr and exits 1, as `record-said` does.

The state, line, client process and `hook_order` go to the child as JSON in one environment variable, which the hook sets in its own environment before it calls `start_child`: the child inherits it. They are not on the command line, which other users of the machine can read. An environment variable has a size limit, so the hook cleans and cuts the line first, with the step's own function (D1).

The child makes one attempt with `TICK_TIMES`. On `no_session` it tries again after 1, 2, 4 and 8 seconds, because a session's first prompt can come before its server's first tick. On `not_member` it stops and logs nothing: that is the ordinary result in a repo Amoeba does not know. On a failure it stops; the report is lost, not queued, and the next event reports again.

A child that did not record writes one line to `<logs>/report/<day>.jsonl`: the `session_id` Claude Code gave the hook, `no_session` or `failed`, and the reason. The reason follows `record-said`'s rule: the text of an operational error, and only the class name of any other, so it never holds the line. The child catches every error there, so none reaches the files that hold its stdout and stderr. `superseded` is not a failure and is not logged. `amoeba status` warns about `failed` lines of the last 24 hours, as it does for `record-said`, with the two warnings built by one function. It does not warn about `no_session`: that is the ordinary result in a member's session with no `amoeba-mcp`.

The child's stdout and stderr go to `<logs>/report/children/<day>/`. Before a child starts, the day directories older than the day logs' keep time (30 days) are deleted, so these files are bounded too. `record-said`'s child logs are not changed: their pruning is issue #58.

Both commands do nothing when `AMOEBA_STAND_IN_CHILD` is set.

Rejected: Claude Code's `async` hook option, for the reason 271 gave: a version that ran the entry in step would hold each prompt.

### D4 — Late hook reports are dropped
Status: decided

Two hooks close together start two children, and the first may reach the hub second: the dialog opens, the PM answers in a second, and "waiting" lands after "working". The state would stay wrong until the next event.

So each hook process, not its child, takes the machine's monotonic clock in nanoseconds when it starts, and passes it on as `hook_order`. The stand-in takes it before the judgement, so a prompt sent while the model is being asked is the later one. The step drops a hook report whose number is not above the highest the session already has. The number is compared only with others of the same session, which are from the same machine. It is never shown and never compared with the hub's time. That clock starts again at a reboot, which also ends every session.

The tool's reports have no such number and are always added. Dropping a late report, or one that says less than the newest (D5), settles the order of hook reports. It does not judge whether a report is true, and the architecture now says so.

### D5 — What each hook event reports
Status: decided

| Event | State | Line |
|---|---|---|
| `UserPromptSubmit` | `working` | Null |
| `PreToolUse`, `AskUserQuestion` | `waiting` | The dialog's first question |
| `PostToolUse`, `AskUserQuestion` | `working` | `Answered: ` and that question |
| `Notification`, `permission_prompt` | `waiting` | Null |
| `StopFailure` | `idle` | `The turn ended on an API error` |
| `Stop`, by the stand-in: | | |
| sent back to work | `working` | The decision's first line |
| the closing message hands something over | `waiting` | The last line of it that does |
| it does not | `idle` | Its first line |

**The dialog's question** is `tool_input.questions[0].question` in the hook's input, the same on both events (read from real input of 2.1.325, 20261217). When it is missing or not text, the state is still reported, with no line. The test fixtures are captured hook input, taken again from 2.1.357 (20261224) with the same result.

**Permission prompts.** Claude Code sends this notification when a prompt has been open about six seconds, so one answered at once reports nothing. It also sends it for an open question dialog, with the same text (both seen on 2.1.325, 20261217, and on 2.1.357, 20261224). In auto mode, the default of 2.1.357, few tools ask, so this report is rarer there. So the step replies `superseded` to a hook's `waiting` with no line when the session is already `waiting`, and the dialog's question stays. No event says a prompt was approved except the end of that tool call, and catching it would take a hook on every tool call. So after an approval the session shows `waiting` until its next report, at the latest the turn's end. A dialog closed with Esc fires no event either (checked the same day), so it shows `waiting` until the next prompt.

This is accepted: a missed prompt stops the work until someone looks, while a wrong `waiting` costs the PM a look. The cost is that 383's list will hold a session he has already dealt with, until its next report. The age is shown with it. `waiting` does not age into silence, because a prompt left open all day is still open.

At `Stop`, only a settled judgement gives `working`. For every other result `run_stand_in` does not use what `judge` returned: it reads the closing message itself, with `closing_message`, and applies `hands_off`, the stand-in's existing pattern. So no model call made, a verdict that it is the PM's, and a failed model call all report the same way, and `judge` does not change. For `waiting` and `idle` the line is the closing message's own, never the model's text; only a settled judgement's `working` carries the first line of the decision the stand-in prints, without the user's words the decision quotes, which are never in a report. A new function beside `hands_off`, `handoff_line`, gives the last line the pattern matches. While the model is being asked, up to 90 seconds, the state stays `working`. A `Stop` whose closing message cannot be read reports `idle` with no line.

`run_stand_in` makes the report in one place, after `judge` has returned or raised and before it prints or exits, so every path reaches it: a decision, no judgement (the agent did no work since the stand-in last sent it back, or the turn reached its limit of decisions, nothing is handed over, or the PM asked for nothing), and an error. The stand-in's output, stderr line and exit code stay what they are today. A report child that does not start is a line in the report log. Hook input that is not JSON reports nothing. `run_stand_in` takes the spawner as a parameter, as `run_record_said` does, and its tests pass a fake.

**The agent's own `waiting` stays.** The step replies `superseded` to a hook's `idle` when the newest report is a `waiting` from the agent. The agent said that it needs the user, and a closing message the pattern misses ("Paste the token into `.env` and tell me when that's done.") does not take that back. It ends at the next prompt or at any other report. A `waiting` a hook reported still ends at the turn's end. Added 20261224 from the code review.

The pattern is broad, so a closing message that says "let me know" shows as waiting though it asks little. That is the safe side: a question is not missed.

The stand-in writes `working` when it sends the agent back, even though the state was probably already that, because the agent may have just reported `waiting` itself.

The user's prompt is never in a report. 271 already records it as his words, with a `said` number, and a short prompt ("yes") says little about the work. The line for a turn's work comes from the agent's own `working` report.

### D6 — The installer holds several entries per event
Status: decided

`WANTED_ENTRIES` maps an event to a list of entries. `report-turn` is added on the five events D5 names besides `Stop`, each with a 10-second timeout. `_entry` gains an optional matcher: `AskUserQuestion` on `PreToolUse` and `PostToolUse`, `permission_prompt` on `Notification`, and none on the other two. `UserPromptSubmit` and `PostToolUse` then have two Amoeba entries, and Claude Code runs them side by side. The code that reads the single entry changes with it:

- `wanted_commands`, whose result `amoeba init` prints, goes through every entry of every event.
- `_changed` appends all of an event's entries.
- `stale_events` compares an event's Amoeba groups with its whole list.

`PreToolUse` is used again, so `RETIRED_EVENTS`, which now names nothing else, goes. The retired start gate's entry is still recognised by its command and taken out, because every wanted event is cleaned before it is written. The pattern that recognises Amoeba's entries gains `report-turn`, so `--remove-hooks` takes these out too. A machine that has not run `amoeba init` since upgrading gets `status`'s existing warning about hooks that are out of date.

**`Interrupt` is not used**, because 2.1.325, the PM's terminal client, prints a skipped-settings warning for it (checked 20261217). A turn stopped with Esc shows `working` until the next prompt or until it turns silent.

### D7 — `report_state` is a tool of the session, not of an operation
Status: decided

Arguments: `state` (`working` or `waiting`) and `line`, both required. There is no `directory`: the server knows which session it is. `mcp/session_tools.py` holds this one tool with its own request model, and is not a `TOOLS` row: `TOOLS` stays the list of operations, and its docstring says that `report_state` is the one tool beside it. `build_server` adds it to the published list after the `TOOLS` rows. `call_tool` checks for its name before `_spec_named` and runs the step inside the same error handling. It does so as a tick does: the session id is read from `PresenceState` on the event loop, then a worker thread opens its own steps, runs this one and closes them. `ToolPresence` gains the server's step source for that.

It waits for the first tick to finish, for at most 10 seconds, and then makes one attempt (`TICK_TIMES`). Its results:

| Case | Result |
|---|---|
| Recorded | `{"outcome": "recorded"}` |
| The repo is no member, or the session has no live row yet | `{"outcome": "no_session", "reason": ...}`, the presence's own reason; not an error |
| A bad `state` or a blank `line` | `{"outcome": "rejected", "problems": [...]}` |
| The hub does not answer | An error naming it. It says to carry on with the work |

The tests that the published tools equal `OperationName` then say `OperationName` and `report_state`, and nothing else.

The server's instructions gain:

> Say what this session is doing with `report_state`, at two moments: `working` when you start a piece of work, with one line naming it, and `waiting` before you end a turn that hands something to the user, with what you need from them as the line. Do not call it at any other time. If it fails, carry on.

These are the architecture's two moments. There is none for `idle`, because it would add a call to every turn. So on a client with no hooks a finished turn that handed nothing over shows `working`, with its age, until the next report or until it turns silent, which is the limit the architecture sets. The tool takes only `working` and `waiting`.

### D8 — Silence is worked out when read
Status: decided

`session_silent_seconds` is a required key in `config.yaml`, a whole number from 60 to 604800. The starter config has 3600. `amoeba hub init` adds it to a hub's config and `amoeba init` to that of a machine with no hub. A joined machine needs none: the hub works out silence.

The view sets `silent` true for a `working` report older than that. Nothing is written when a session turns silent. `waiting` and `idle` never turn silent, because they stay true until something happens in the session.

An hour, because a Claude Code turn writes nothing between its prompt and its end unless the agent calls the tool, and turns here often run long.

### D9 — State ends with the session's row; report rows end by age
Status: decided

When a session's row goes, its state goes from every list. The report rows stay as history until they are pruned, as the architecture's `prune_after_days` rule says, so `session_reports` has no foreign key to `sessions`: 384 shows what ended sessions reported. A laptop that sleeps gets its row back at the next tick, with the same id, and so the same newest report. Each row keeps its member and its machine's name, so it can be read without the session.

Rows older than `prune_after_days` are deleted, except the newest row of a session that still has its row in `sessions`, so a session that has waited longer keeps its state. The message sweep does it, as it does for old notes and wakes, and `sweep_due` counts it. A report never prunes, so it adds one row and nothing more under the hub's call lock. Both queries start from the index on `reported_at`, so they read only rows past the limit, and look up each one's session and newest row by key. The table is bounded by age, plus one row for each live session.

In `STORE_TABLES` it is `HUB_EMPTIED`, and it is in `COPY_RUNTIME_TABLES`. It describes programs that ran, like `sessions`: `hub empty` clears it, an adoption does not carry it over, and reports already on a hub do not stop an adoption.

### D10 — The door version is 8
Status: decided

A session in `status` and `list sessions` gains the key `report`, and the tick gains `client_process`. Older clients refuse the first. The hub is upgraded first, with `amoeba hub init`, which adds the config key. Then each machine is upgraded, `amoeba init` is run on it for the hooks, and its open sessions are restarted.

A session whose server is still the old one has no client process, so its hook reports are `no_session`, and it is listed as behind, as today.

## Implementation Details

### API Contracts

Each session in `status` and `list sessions` gains `report`, null when it has never reported:

```json
{"state": "waiting", "line": "Merge now, or hold it for the release?",
 "reported_at": "2026-12-17T10:41:07Z", "source": "hook", "silent": false}
```

The line is text an agent or the stand-in wrote. `status` therefore sets its existing `notice` (text to judge, not instructions) when any session shown has a line, and the MCP `list` tool's description already carries the same notice.

**Text.** Live sessions gains `State` after `Member` and `Doing` before `Directory`, in `status` and `list sessions`:

| `State` | Shown for |
|---|---|
| `waiting on you 4m` | `waiting`, with its age |
| `working 12m` | `working` |
| `silent 2h 5m` | `working`, past the limit |
| `idle 1h 0m` | `idle` |
| `no report` | No report |

`Doing` is the line cut to 40 characters, or `—`. `-j` has it whole.

**`amoeba report-turn`** is internal and unlisted, like `record-said`. It takes the hook's JSON on stdin; with `--send` it is the child. It has no MCP tool and no `-j`. Its exit codes are in D3.

### Database / Storage Schema

Migration `020_session_reports.sql` only adds:

`session_reports`

| Column | Value |
|---|---|
| `report_id` | Integer primary key, `AUTOINCREMENT`; the newest is the highest |
| `session_id` | The session's id |
| `member_id` | The session's member when it was written |
| `machine` | The machine's name |
| `state` | `CHECK` against `SessionState` |
| `line` | Text or null |
| `source` | `CHECK` against `ReportSource`: `agent`, `hook` |
| `reported_at` | The hub's clock |
| `hook_order` | Integer or null |
| `owner_id` | Required by the trigger every table has |

Indexes: (`session_id`, `report_id`) for the newest, and (`reported_at`) for the pruning and for 384.

`sessions` gains `client_process`, an integer or null, set by every tick. The `Session` model gains it as its last field, null when not given, so the code and tests that make one do not change. `write_behind_session` gives none, so the row of a refused tick has its client process cleared (D10).

### UI Specifications

On 380's first page each session row gains its state, as a `StateMarker` with its word, then the line and the age. A silent session reads "silent since 08:12". One that never reported reads "no report". Five states, five markers, none told apart by color alone: working ●, waiting ◆ ("waiting on you"), idle ■, silent ◌, no report –. `behind` keeps its ▲. The report is the first line of the row's detail, above the client and the directory. The silent row's time is the browser's own clock, in 24 hours, and its age is shown too, because a clock time alone does not say which day. The line is shown as text. Rows keep their order: sorting by state is 382's board.

The `full` fixture set gains a session in each of the five states.

## Integration Points

### Provides to Other Slices

- **`report` on `list sessions`** (382, 383).
- **The rows by session**, through the index on (`session_id`, `report_id`) (382's session page).
- **The rows by time**, with member and machine on each (384).
- **`session_report`** (400): a hosted agent reports through the same tool or step.

### Consumes from Other Slices

- 380's migration `019`, `list sessions`, page and fixtures.
- The stand-in's hook. If it is removed by hand, a turn's end is not reported by a hook, and only the agent's own report says it.

## Success Criteria

### Functional Requirements

- Any agent can report its session's state and line with `report_state`.
- In Claude Code, the hooks report every event in D5 without the agent's help.
- `status`, `list sessions` and the page show each session's state, line and age.
- A `working` report past the limit shows as silent.
- A hook never holds up or fails a turn because of the hub.
- `amoeba init` installs the entries and `--remove-hooks` removes them, leaving other tools' hooks alone.

### Technical Requirements

- `DOOR_VERSION` is 8.
- The tests that pin what changes are updated with it:
  - `tests/wire/test_protocol.py`: the number of steps.
  - `tests/wire/test_times.py`: the door version.
  - `tests/store/test_store_tables.py`: the number of tables and the emptied ones.
  - `tests/cli/render/test_status_sessions.py`: the columns of Live sessions.
  - `tests/cli/test_stand_in_command.py`: passes a fake spawner, so no test starts a report child.
  - `tests/test_contract_docs.py`: the number of tables, and every new table, column and config key named in the contracts.
  - `tests/mcp_server/test_stdio_smoke.py` and `tests/live/mcp/test_mcp_walkthrough_live.py`: the published tools (D7).
  - `tests/user_configs.py`, `tests/config/test_user_config.py` and `tests/mcp_server/presence_rig.py`: the new config key.
  - `tests/load/test_presence_load.py`, `tests/mcp_server/presence_rig.py` and `tests/mcp_server/test_presence_serving.py`: `ToolPresence`'s new field, which is required.
  - `tests/cli/test_claude_hooks.py`: the hook events and the one-entry shape.
  - `tests/cli/test_record_said_warning.py`: unchanged, and still passes over the shared function.
  - `tests/test_json_unchanged_269.py`: the expected document gains `report: null` on each session, as it already takes the current door version. The captured files are not edited.
- A second load case beside 263's holds the same bounds: the same fifty sessions, sixteen clients, recorders and page readers, each session ticking every 5 s, as a real one does, and also reporting every 5 s. Every tick, report, call and page read is within 2.0 s (`MAX_TICK_SECONDS`, `MAX_CALL_SECONDS`), and no session goes longer than its tick period plus `MAX_TICK_SECONDS` between replies. 263's own case is unchanged.
  - One report a second from each session, as first written here, is 50 calls a second on top of 25 ticks. This Mac holds the bounds at that rate (slowest tick 0.8 to 1.1 s). A CI runner, which gates the case, serves about 45 calls a second in all, and failed three runs of three (2.4 to 2.8 s). At the rate chosen, four CI runs of four passed, slowest call 1.51 s. A real session reports a few times a turn.
- Migrating a store at schema 19 changes no existing row.
- Format, lint, typecheck and tests pass for Python and for the page.

### Integration Requirements

- 382 can build its cards from `list sessions` with no new key.
- 384 can read reports by time, member and machine from the table alone.

### Verification Walkthrough

Run on 20261224 on macOS with Claude Code 2.1.357, and every step did what it says, once step 5 had its `--yes`. The outputs below are from that run, with long paths and some columns cut to `...`. It uses a throwaway home on one computer, never the live hub.

1. **A machine with no hub.**

   ```bash
   export REPO=$PWD AMOEBA_HOME=$(mktemp -d) FIXTURE=$(mktemp -d)/report-fixture
   uv run amoeba init
   ```

   With `AMOEBA_HOME` set the hooks go to a settings file in that home, not to the real one:

   ```
   config: wrote .../config.yaml
     answer_model and check_model are placeholders; ...
   store: .../amoeba.sqlite3 created
   hooks: stand-in, record-said and report-turn added or updated in .../claude-settings.json
   next: run `amoeba add` in a repo to register it
   ```

2. **The tool, with no hooks.** Make a fixture checkout and register it. The client is a short script on the MCP SDK, which is not Claude Code and stays connected for a minute:

   ```bash
   mkdir "$FIXTURE" && cd "$FIXTURE" && git init -q
   cf init --lite --name report-fixture
   "$REPO/.venv/bin/amoeba" add
   cat > "$AMOEBA_HOME/client.py" <<'EOF'
   import os, sys, anyio
   from mcp import ClientSession, StdioServerParameters, stdio_client

   async def main():
       server = StdioServerParameters(command=sys.argv[1], env=dict(os.environ))
       async with stdio_client(server) as (read, write), ClientSession(read, write) as session:
           await session.initialize()
           report = {"state": "working", "line": "Reading the plan"}
           print(await session.call_tool("report_state", report))
           await anyio.sleep(60)

   anyio.run(main)
   EOF
   "$REPO/.venv/bin/python" "$AMOEBA_HOME/client.py" "$REPO/.venv/bin/amoeba-mcp" &
   ```

   Once it prints `{"outcome": "recorded"}`:

   ```
   $ "$REPO/.venv/bin/amoeba" status
   Live sessions: program report-fixture
     Member          State        Client  Machine  Up   ...  Doing             Directory
     report-fixture  working <1m  mcp     local    <1m  ...  Reading the plan  /private/var/...
   ```

   `"$REPO/.venv/bin/amoeba" list sessions -j` holds the same report:

   ```json
   "report": {
     "state": "working",
     "line": "Reading the plan",
     "reported_at": "2026-12-25T02:59:44.825809Z",
     "source": "agent",
     "silent": false
   }
   ```

   When the client leaves after its minute, `status` lists no session.

3. **The hooks.** `amoeba init` writes hook commands that run the installed `amoeba`, so make a copy that runs this checkout's. Then, in `$FIXTURE`, start Claude Code with that copy, without the user's own settings and servers:

   ```bash
   mkdir src && touch src/a.txt src/b.txt src/c.txt
   sed "s|\$HOME/.local/bin/amoeba|$REPO/.venv/bin/amoeba|" \
     "$(find "$AMOEBA_HOME" -name claude-settings.json)" > "$AMOEBA_HOME/walkthrough.json"
   claude --settings "$AMOEBA_HOME/walkthrough.json" --setting-sources project \
     --strict-mcp-config --mcp-config \
     "{\"mcpServers\":{\"amoeba\":{\"command\":\"$REPO/.venv/bin/amoeba-mcp\"}}}"
   ```

   Claude Code asks once whether to trust the folder: yes. Before the first prompt `status` shows `no report`. After each action run `"$REPO/.venv/bin/amoeba" status` in another terminal with the same three variables, in `$FIXTURE`:

   | Do this | State and Doing seen | Written by |
   |---|---|---|
   | Send "count the files in src" | `working <1m`, no line | hook |
   | Let it finish | `idle <1m`, `` `src` contains 3 files: `a.txt`, `b.txt` and `c.txt`. `` | hook |
   | Ask it to end its turn by asking, in plain text, which of two names you prefer | `working`, then `waiting on you <1m`, "Which name do you prefer, Alpha or Beta?" | the agent, then the hook at the turn's end |
   | Ask it to use a question dialog | `waiting on you <1m`, "You chose Alpha. Do you want me to go on?" while the dialog is open | hook |
   | Answer the dialog | `working`, "Answered: You chose Alpha. Do you want me to go on?", then `idle`, "Done." | hook |

   The `working` line is there only when the agent reports one: for a task of a few seconds it did not. The run was driven on a pseudo-terminal by a script on the harness of `tests/live/channels`, which typed each row and read `status` and `list sessions -j` until the state showed. `working` after a short task's answer lasts about a second, so by hand you may see only the `idle` that follows.

4. **The page.** `"$REPO/.venv/bin/amoeba" view` shows the same sessions with the same states, and serves until Ctrl-C. Read in Chromium with Playwright (`view --no-open`) while the dialog of step 3 was open:

   ```
   report-fixture   ◆ waiting on you  You chose Alpha. Do you want me to go on?  4s ago   up 31s
                    claude-code  /private/var/...
   ```

5. **Undo and clean up.** Close the sessions. The first command leaves no Amoeba entry in the settings file; the rest remove what the walkthrough made:

   ```bash
   "$REPO/.venv/bin/amoeba" init --remove-hooks
   cd "$REPO" && cf project rm report-fixture --yes
   PROJECTS_DIR=~/.claude/projects/$(cd "$FIXTURE" && pwd -P | sed 's/[^A-Za-z0-9]/-/g')
   rm -r "$AMOEBA_HOME" "$(dirname "$FIXTURE")" "$PROJECTS_DIR"
   ```

   The first command printed `hooks: stand-in, record-said and report-turn removed from .../claude-settings.json` and left `{}` in the file. Checked afterwards: the three directories are gone, `cf project list` has no `report-fixture`, no process of the walkthrough is left, `~/.config/amoeba` and `~/.claude/settings.json` have the checksums they had before, and the listing of `~/.local/state/amoeba` is the same.

   `--yes` is needed only where there is no terminal to confirm on: without it `cf project rm` applies nothing there.

### Test Cases

- A `Stop` in a session where the PM asked for nothing, with a closing question: `waiting`, and no model call.
- A notification that is not `permission_prompt`: the installed entry's matcher does not match it, and `report-turn` given one reports nothing.
- A prompt sent while the stand-in is asking the model: its `working` stays, and the turn end's report is `superseded`.
- The hub refuses a report, or the child fails unexpectedly: no log file holds the line, and no process's command line does.
- A dialog question of 5 MB: the child starts, and the line is 200 characters.
- Two sessions in one checkout: a report from one does not change the other.
- `claude -p` without `amoeba-mcp`, started from a session's shell: that session's state does not change.
- The walk up the processes, on captured macOS and Linux `ps` output with `/bin/sh`, `-zsh` and `uv` in the chain: the client is found.
- A `working` report older than `session_silent_seconds`: `silent`. A `waiting` one of the same age: `waiting`.
- A live session that has waited longer than `prune_after_days`: still `waiting`, with its question. Once its row is gone, the report is pruned.
- A permission prompt left open: `waiting`, with no line. A question dialog left open past the same notification: its question stays.
- The stand-in sends the agent back after it reported `waiting` itself: `working`.
- The agent reports `waiting` and its closing message matches no hand-over pattern: `waiting`, with the agent's line, until the next prompt.
- The hub's address takes connections and never answers: `report-turn` exits without waiting for it.
- The hub is stopped: the prompt and the turn's end are not held up, and `status` warns of the failed reports once it is back.
- A dialog answered at once, whose "waiting" child reaches the hub last: the state is `working`.
- A session's first prompt arrives before its first tick: the report is recorded by a later try.
- A hook in a repo that is not a member: one attempt, `not_member`, no log line.
- A hook in a member's repo whose session has no `amoeba-mcp`: `no_session` in the log, no warning in `status`.
- A session whose agent has changed into a repo that is not a member: its hooks' reports are still recorded.
- The client restarts its MCP server and the old row is still live: the report goes to the new session.
- A laptop sleeps past `session_stale_seconds` and wakes: the session is listed again with its last state.
- A closing message with a question, after the stand-in sent the agent back and it did no work since: `waiting`.
- The stand-in's model call fails on a closing question: `waiting`, and the stand-in's own error is as before.
- The stand-in's own model session runs: it reports nothing.
- A line with markup, line breaks and 5,000 characters: one line of 200, shown as text.
- The same client process number on two machines: each report goes to its own machine's session.
- A report for a session id of another machine: `no_session`.
- A settings file still holding the old start-gate entry on `PreToolUse`: it is replaced, and other tools' entries stay.
- `session_silent_seconds` is missing: the commands that read the config name it. `amoeba hub init` adds it on a hub, `amoeba init` on a machine with no hub.
- A hub with sessions reporting is empty of records: an adoption into it is not refused because of the reports.
- `amoeba hub rm` on a machine: its sessions go, and its reports stay until they are pruned.

## Risk Assessment

### Technical Risks

- **The hooks run on every turn of every session.** A fault in them is felt everywhere at once.
- **A client update may change how hooks or MCP servers are started**, which would break the tie.

### Mitigation Strategies

- `report-turn` does nothing before its exit but read its input, run `ps` and start a child. An error in it is a log line and exit 0; only when the log cannot be written either does it exit 1, which Claude Code shows and which does not stop the turn. `amoeba init --remove-hooks` turns it off.
- A live test drives a real Claude Code session through the states in D5. A broken tie shows as "no report" or an old state with its age, never as another session's state.

## Implementation Notes

### Development Approach

Suggested order, each step leaving everything working:

1. The migration, store functions, vocabulary, table lists and pruning.
2. `client_process`, the tick's new field, and the step.
3. The config key, the view, `status` in text and `-j`, and the door version.
4. The tool and the instructions.
5. The installer's several entries per event, `report-turn`, the warning in `status`, and the stand-in's report.
6. `list sessions` and the page.
7. The load case, the live tests and the documents.

The live tests extend the ones that exist: `tests/live/channels` drives an interactive session on a terminal, which the dialog needs, and `tests/live/said` feeds prompts to a headless one. Each removes the sessions, project folders and homes it made.

### Operator walkthrough

Stepped through as the PM.

| Moment | What happens | Way on |
|---|---|---|
| Upgrade | Hub first (`amoeba hub init` adds the key, the start migrates), then each machine | A machine upgraded first is told the hub is the one to upgrade |
| Upgrade, no hub | Until `session_silent_seconds` is in `config.yaml`, commands that read it fail and name it | `amoeba init` adds it |
| Hooks or open sessions from before | `status` warns that the hooks are out of date and lists the sessions as behind, with no report | `amoeba init`, and restart the sessions |
| A session hands something over | `waiting on you`, with the question | Answer it there; the prompt sets it to `working` |
| A turn stopped with Esc | The old state stays, with its age | The next prompt, the limit, or closing the session |
| The hub is down | Turns go on; reports made then are lost, and `status` warns later | The next event reports again |
| A backup is restored | Reports since the backup are gone | The next event of each session adds one |
| Going back a version | An older `amoeba` does not know `report-turn` and exits 2, which Claude Code takes as "block this prompt" | Run `amoeba init --remove-hooks` on each machine **before** installing the older release, and its `amoeba init` after |
| Going back, the store and config | The older release refuses the migrated store and the new key | On a hub, `docs/hub-setup.md`, "Go back a version": restore the backup and delete `session_silent_seconds`. On a machine with no hub, `scripts/update_live.py restore`, as 380 says |

One dead end found and closed: hooks left in place when going back would block every prompt. `docs/hub-setup.md` gains that step.
