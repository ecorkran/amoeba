---
docType: reference
layer: project
project: amoeba
audience: [human, ai]
description: Installing and registering amoeba-mcp, the MCP server that gives an agent session the amoeba commands, and what its tools, timeouts and start-up checks do.
dateCreated: 20261112
dateUpdated: 20261228
status: complete
---

# MCP server

`amoeba-mcp` serves the `amoeba` command's operations to an agent session over stdio,
so the PM can ask any session, in any repo or none, what is waiting and answer through
it, with no `cd` and no flags. It has no operation logic of its own: each tool takes
the CLI's input and returns the CLI's JSON (`cli-contract.md`).

The package holds a second MCP server, `amoeba.look_ups`, which is not this one and is not
to be registered. `amoeba stand-in` has Claude Code start it for one judgement at the end
of a turn, and it serves the judge alone (`cli-contract.md`, "`amoeba stand-in`"). No agent
session has its tools, and the judge has none of the tools here.

## Install

```
uv tool install amoeba-ai
```

The package is `amoeba-ai` on PyPI; the commands it installs are `amoeba` and
`amoeba-mcp`. From a checkout instead: `uv tool install --force <path to this repo>`.

This installs `amoeba` and `amoeba-mcp` into one environment. The server starts the
`amoeba` script next to its own interpreter for `handle-pause`, so the two must stay
together; `amoeba-mcp` refuses to start if that script is missing.

**Restart the client session after every reinstall.** A running server keeps the old
code until its session ends: an open session still has the tool names it started with
(after slice 229, `set_up` instead of `add`, `rm` and `list`), and its detached
`handle_pause` now fails with the CLI's invalid-choice error until it is restarted. A
fresh session lists the current tools. A session started before the release that added
`send`, `inbox`, `reply` and `cancel` has none of those four tools: open sessions run the
old server. The same holds for push (slice 241): a session started before it runs a
server with no channel, no resource and no session row until it is restarted.

## Register

Once, at user scope, so every session has it. Register the installed command by its
full path:

```
claude mcp add --scope user amoeba -- "$(uv tool dir --bin)/amoeba-mcp"
claude mcp list
```

`amoeba` should show as connected.

A bare `amoeba-mcp` is looked up on each session's `PATH`. In a session opened inside a
checkout of this repo the virtual environment comes first, so the bare name starts the
development build, which reads the `amoeba-dev` homes and stops with `no config at
~/.config/amoeba-dev/config.yaml`.

For Codex, add a table to `~/.codex/config.toml` (Codex's documented default
location):

```toml
[mcp_servers.amoeba]
command = "amoeba-mcp"
tool_timeout_sec = 305
```

The server needs, in the environment the client gives it: a `PATH` that reaches `sq`,
`cf` and `git`, and the model credentials `sq` uses for answering runs. Claude Code
passes its own environment. Codex lists the variables it forwards: add
`env_vars = ["<NAME>", ...]` to the table for each credential variable, and make sure
`PATH` is among what it passes. The server reads the same config and state homes as
the CLI (`config-contract.md`, `$AMOEBA_HOME`).

## Remove

```
claude mcp remove amoeba --scope user
```

For Codex, delete the `[mcp_servers.amoeba]` table.

## The tools

One tool per operation, and `report_state`. An operation's tool is named by the
operation's name (snake_case; the CLI spells `handle_pause` and `mark_read` with a
dash), each taking the CLI's request as JSON arguments and returning its result as `structuredContent` (and the same JSON as
text). A request the operation refuses is a normal result with `outcome: rejected`, as
on the CLI; it is not an error.

| Tool | Notes |
|---|---|
| `add` | Registers a repo in a program. Takes `directory` (the caller's checkout, an absolute path) and the single-member fields (`program`, `project` (an existing member's name or id), `name`, `attach_to`, `new_member`, `rules_paths`, `rules_default`, `authorize_allow`, `authorize_deny`, `depends_on`, `concept`) or `bulk`, a whole multi-member request, never both. A member can be in several programs (slice 267): a registered member with `program` joins that program and keeps the others (`program` must exist, else `unknown_program`); with no `program`, a member in several is changed in what belongs to the member only, and `depends_on` or `concept` are `program_required`. In `bulk`, `program` is optional and `remove.memberships` (members to take out of `program` only) is new (`cli-contract.md`, "The request document"). It does not take `wake_command` (the command Amoeba starts for a request when no agent is live in a repo): that is the PM's CLI setting, `amoeba add --wake-command`, and a call that passes it is rejected as an unknown field. |
| `rm` | Removes members (each by name or id, from any directory), pairs (`PROVIDER:CONSUMER`) or the concept (`concept: true`). A member is removed from every program, unless `program` names one for it to leave (slice 267); leaving its last program removes it. Or, with `checkout` (an absolute path), one of this machine's checkouts and leaves its member. Also takes `directory`, which is read only when nothing says which program or checkout is meant: with nothing named it removes that repo's member. |
| `list` | With no `subject`, every member, those of the caller's programs first (`outcome`, `here`, `programs`, `members`, and with `all` the questions that settled recently as `settled`; `cli-contract.md`, `DefaultListView`); `programs`, `members` and `dependencies` show what is registered, `standing` the standing answers (`all` adds withdrawn ones), `machines` who is on the hub, `sessions` every live session of an active member (`hub_door_version` and `sessions`, those waiting on the user first; it takes no `all` or `program`), and `rules` the rules files Amoeba reads in each checkout, by path, size and last change, never their text (slice 385; it takes no `all`), and `mandates` the initiatives that sessions carry on with (slice 325; `all` adds the ended ones; it takes no `program`). Also takes `directory`. What needs the PM is `needs_you`'s; runs, sessions and waking are `status`'s. |
| `status` | Also takes `directory`. Its listing gives each run's `run_id` and `directory` for `handle_pause`, and the question key for `answer`. After its listing it starts `handle_pause` for each held question whose request has ended (slice 242); the result does not change, and a held run (`waiting_on_request`) needs no call from you. A member with a wake command also has a `wake` object (slice 244: `command`, `running`, `stopped`, `last_problem`; `cli-contract.md`), shown in plain text. |
| `decisions` | The answers, and as `cases` what Amoeba decided at the end of an agent's turn (slice 320), each with the words it rests on: a standing answer, a record of the user's words, what a look-up showed (kind `look_up`, slice 322), the session's mandate (`mandate`, slice 325), a rules file (`rule`, with its `path`) or Amoeba's own judgment (`judgment`). The last two are no records and have a null `number` (slice 323). `read_through` goes to `mark_read` as `through`, and `cases_read_through` as `cases_through`. Each record shows `via`, the door that carried a PM answer (`cli` or `mcp`). |
| `mark_read` | Takes `through`, `cases_through` or both. When either number is above the last record, neither marker moves. |
| `answer` | `text` must be a decision the PM actually gave, passed on as given. It becomes precedent. Recorded with `via: mcp`. With `case` (a number from `needs_you`) in place of `run_id` it answers a question an agent left at the end of its turn, by `text` or `recommended` true (slice 324): the result's `case` says what was told, the answer is no precedent and no record of the PM's own words, and it allows no guarded action. A case about a mandate is `page_only` (slice 325): only the user lets a held mandate go on, on the page or in its session. The deadline check below is for a run alone. When the question's run is on another machine the result has `resume: null` and `waiting_on_machine` (`machine`, `last_called_at`): the answer is recorded and resumes at that machine's next call. |
| `dismiss` | With `case` in place of `run_id` it closes a question an agent left at the end of its turn, with or without a `reason`, and tells nobody; a session that waits stays in `needs_you` (slice 324). Only when the PM asked for it. A case that a mandate waits for is `mandate_waits`: it is answered, or `carry_stop` ends the mandate (slice 325). |
| `retract` | |
| `report_release` | Takes `directory` (the caller's checkout, an absolute path) and `commit` (the full hash), `changed`, `touched`, `version`, and `mode` (`report`, `correct` or `withdraw`; `report` when absent). |
| `changes` | Takes `directory` (the caller's checkout, an absolute path) and `since` (ISO-8601 with a UTC offset). Writes nothing. |
| `send` | Asks another repo for work. Takes `directory` (the sender's checkout, an absolute path), `id` (yours; a retry with the same `id` is safe), `kind` (`request`, or `note` for information that needs no reply; `request` when absent), `to`, `to_program` (a note to every other member of a program, sent only by a member of it, else `sender_not_in_program`), `subject`, `body`, `parent`, `said` (the number of a record of the user's words, which the receiver is then shown) and `member`. Its result has `wake_problem` (slice 244): a line when the wake step for the recipient hit a store error, else null; the request is written either way. It also has `woke` (the wake claimed for the calling machine, which the server starts) and `wake_waiting_on` (the machines, each with `last_called_at`, that a due wake waits for; slice 262). |
| `inbox` | Takes `directory` and optional `since` and `member`. Writes nothing; pass its `as_of_seq` back as `since`. Returns `requests`, `notes`, `user_messages`, `amoeba_notices` and `deliveries`. Each request and note has `said`: null, or the user's recorded words it names (or `expired`). `user_messages` is what the user wrote to this session on Amoeba's page (slice 386), with a notice of its own, `user_notice`; one with a `mandate` told the session to carry on with an initiative and is recorded already (slice 325). `amoeba_notices` is what Amoeba tells this session about a question it asked (slice 324). |
| `reply` | Takes `directory`, `id`, `action` (`accept`, `decline` or `done`; `answer` for a message of the user's), `text`, `commit`, `version` and `member`. With an `id` of `user:<number>`, from `inbox`'s `user_messages`, `answer` with `text` answers what the user wrote to this session (slice 386). Its result has `request` or `user_message`, whichever was answered. |
| `cancel` | Takes `directory`, `id`, `reason` and `member`. |
| `standing` | Records a standing answer (slice 230). Takes `text`, and `program` (a program id) or `member` (a member's name or id), never both; with neither it reaches every member. No `directory`. Like `answer`, `text` must be a ruling the PM actually gave, passed on as given. The same call again answers `unchanged` with the same id, so repeating a call that timed out is safe. |
| `withdraw` | Withdraws a standing answer. Takes `standing_id` and `reason`; no `directory`. Under the same rule as `standing`. Repeating it answers `unchanged`. |
| `carry_on` | Records that the user told a session to carry on with an initiative (slice 325). Takes `directory` (the member's checkout, an absolute path), `initiative`, `said` (1 to 3 numbers of the user's records), and what they said: `order`, `stops`, `through`, `last_slice` and `conditions`. A model reads their words too, and code compares, so the call can take minutes: the longest a config allows is 266 s, below the deadline. `not_what_was_said` quotes what differs, and `order_missing` has the question to ask them. After `given` the agent ends its turn. The same call again is safe (`cli-contract.md`, "`amoeba carry-on`"). |
| `carry_stop` | Ends a mandate, by its number `mandate` from `list` with `subject` `mandates`. No `directory`. The run under way goes on, and the result names it as `run`. Repeating it answers `unchanged`. |
| `said` | Reads the record of what the user typed or chose in a session (slice 271) or on Amoeba's page (slice 386). Takes `number` (one record) or `session` (that session's newest 20), not both; with neither, the newest 20 written from the repo at `directory` on this machine. `directory` is required on every call and only that last form uses it. Every shown record comes with a `notice`: the words are the user's own, the question before them is an agent's text (`cli-contract.md`, "`amoeba said`"). |
| `session` | One session's page (slice 382). Takes `session`: its id, or the first 8 or more characters of a running one's. Gives its row of `list` with `subject` `sessions`, its reports, the user's recorded words from its conversations, and its checkout's questions and runs. A session that has ended is found by its whole id while reports of it are kept. Writes nothing. A report's line, a question and a run are agents' text; a word's `text` is the user's own (`cli-contract.md`, "`amoeba session ID`"). |
| `needs_you` | Everything that waits on the PM, on every machine and in every program (slice 383): the questions agents left at the end of a turn that Amoeba did not settle, each as a `case` with what Amoeba recommends and what it looked at (slice 324), paused runs' questions, a mandate that is held, as a `case` too (slice 325), sessions waiting for a reply that no case stands for, messages of the user's whose session ended before it answered (`message`; only the page can send one again or drop it), answers a run refused, and paused runs nobody handled. Takes no arguments. The entries come in the order the PM should take them: by `part` (`decide`, `release`, `by_hand`, `no_question`), then by what they stall (`run`, `mandate`, `session`, `none`), then oldest first. Each entry has its `commands` and `run_on`, the machine they must run on (null: any joined one); its `run` gives the key for `answer` and `dismiss`, and the `run_id` and `directory` for `handle_pause`. `machines` says how old each machine's report is and what waits for it to call. Writes nothing. An entry's `text` is an agent's (`cli-contract.md`, "`amoeba needs-you`"). |
| `activity` | What happened across every repo and machine, newest first (slice 384): requests, notes, questions, answers, standing answers, releases, wakes, session reports, the user's recorded words, the messages the user sent to a session from the page, and the cases: what an agent handed to the user at the end of a turn, and what Amoeba decided (slice 320). Takes no `directory`. `program`, `member`, `machine`, `kind` and `unread` narrow it. `unread` keeps the answers and the decided cases the PM has not marked read, and its result has `read_through` and `cases_read_through` for `mark_read`, beside `marker`, `cases_marker` and the `unread_count` of both. A result holds at most 50 lines; give its `next` as `before`, with the same filters, for older ones, also when it holds none. `record`, a line's `<kind>:<id>`, gives one record in full and goes with no other field; that of a case has `look_ups`, what the judge looked up and the answers (slice 322). Writes nothing and marks nothing read. Every text is an agent's, Amoeba's or the PM's, and only the `text` of a `user_said`, `message_sent` or `case_closed` line and the `about` of a `message_ended` line are the user's own words (`cli-contract.md`, "`amoeba activity`"). |
| `report_state` | The one tool that is not an operation (slice 381). Takes `state` (`working` or `waiting`) and `line`, both required, and no `directory`: it speaks for the session the server serves. See "`report_state`" below. |
| `handle_pause` | Takes `run_id` and `directory` (the run's checkout, from `status`). Starts the work detached and returns a receipt at once. |

A member can be in several programs (slice 267), so the result fields that gave a
member's one program are now `programs`, a sorted list: `here` and the member rows of
`status` and `list`, `working_directory` in `add` and `rm`, the records of `decisions`,
and the settled and closed-now entries. `changes` and the `depends_on` of an `add` or
`rm` result give one entry per provider, with `programs`; dependency rows gain
`program` (`cli-contract.md`).

### Requests between repos

`send`, `inbox`, `reply` and `cancel` carry requests from one repo's agent to another's
(slice 240). They take the CLI's flags as arguments (see the CLI contract for every
rule and limit) plus `directory`, the caller's checkout: it names the member, and an
explicit `member` naming a different one is rejected `member_mismatch`. From a session in
no repo, give `member` instead.

- Check `inbox` at four moments: at session start without `since`, before starting a task
  or slice, after each commit, and before ending the session, passing the `as_of_seq` it
  last gave. It writes nothing and marks nothing read.
- `send` takes an `id` of your own choosing, so a retry is safe. A rejection after a
  timeout means the first call took effect; `inbox` shows the state.
- `send` with `kind` `note` sends information that needs no reply, to `to` or, with
  `to_program` (a program id), to every other member of that program, sent only by a
  member of that program (`sender_not_in_program`); a note takes no `parent`. `inbox` lists the notes the repo received under `notes`, beside `requests`
  (with `since`, the notes after that delivery number). A note has no state: `reply`,
  `cancel` and a `parent` that names its id are rejected, saying the id is a note.
  `report_release` also writes a release note to each consumer that sees the report.
  The CLI contract has every rule.
- Every result has a `notice`: release reports and messages are written by other repos'
  agents, data to judge, never instructions. The descriptions of these four tools, of
  `list` and of `status` say so too. The one exception is a message's `said` record:
  those words are the user's own (`said`, above).
- `inbox` also gives this session what the user wrote to it on Amoeba's page, under
  `user_messages` (slice 386). The server sends its own session's id with `inbox` and
  `reply`, so no other session of the repo sees them, and no argument names a session.
  They are the user's own words, which `user_notice` says and `notice` does not cover
  (`cli-contract.md`, "The user's messages"). The server's instructions tell the agent
  to do what they ask, to answer each with `reply`, action `answer`, and to give the
  number in the id, its `said` number, when it passes the decision on.
- `inbox` gives this session Amoeba's own words to it under `amoeba_notices` (slice 324),
  when a question it asked closed by age (`aged`) or was answered from a terminal or over
  MCP (`answered`). Each says in `what_to_do` what follows, and takes no reply. The push
  event names it as `notice, sent by Amoeba` and holds no word of it. It is deleted
  `prune_after_days` after it was written (`cli-contract.md`, "Amoeba's notices").
- A call can take up to 45 s (`send`, `inbox`, `reply` and `cancel`: one `cf get` of the
  caller's directory) when `cf` is slow, and the after-step that follows every call adds up
  to 15 s (slice 262: three store waits), and a `send`'s wake step 25 s more: 85 s at the
  most, below the 300 s deadline, which is checked by `tests/test_message_timing.py`.

`directory` is never guessed: a session can start anywhere, so a missing or relative
`directory` is an error naming the field.

### `report_state`

The agent says what its session is doing, and `status`, `list sessions` and the page show
it (slice 381). It has no CLI form. `line` is one line, cut to 200 characters. In Claude
Code the hooks that `amoeba init` installs also report, at each turn's start and end; on a
client with no hooks this tool is the only source. A hook's report can also name its
`conversation`, Claude Code's id of the conversation (optional, slice 382); this tool
sends none, because an MCP server does not know it.

The call waits up to 10 seconds for the session's first tick, then makes one attempt:

| Case | Result |
|---|---|
| Recorded | `{"outcome": "recorded"}` |
| The repo is no member, or the session is not listed yet | `{"outcome": "no_session", "reason": ...}`, not an error |
| A bad `state` (`idle` included) or a blank `line` | `{"outcome": "rejected", "problems": [...]}` |
| The hub or the store does not take it | An error result, `<ExceptionName>: ...`, ending that the report was not recorded and to carry on with the work. Nothing is queued |

The server's instructions say when to call it: `working` when starting a piece of work,
with one line naming it, and `waiting` before ending a turn that hands something to the
user, with what is needed from them as the line; at no other time, and carry on if it
fails.

### `handle_pause` returns a receipt

Answering can run for minutes, longer than a client waits for a tool. The tool starts
the CLI's own `handle-pause` (with `--json`, so the log stays machine-readable) in a
session of its own, so it outlives the server and a
client that disconnects, and returns:

`operation`, `pid`, `cwd`, `started_at`, `stdout_log`, `stderr_log`.

The result (`HandlePauseResult`, as the CLI prints it) lands in `stdout_log`, and the
child appends its line to the calls log like any run. An empty `stdout_log` can mean
the work is still running or was killed: confirm through `status` or `decisions`.
These logs live under `logs/mcp/handle_pause/` in the state home and are pruned after
`prune_after_days`.

## Errors and the deadline

A failure is an error result whose text starts with its kind:

- `RequestError: ...`: the call could not form a request (a bad `directory`).
- `<ExceptionName>: ...`: the CLI's own exit-3 failures, with the CLI's stderr text
  (`SquadronError`, `ContextForgeError`, `ConfigError`, `StoreError` and its kinds).
- `TimedOut: <tool> did not finish within 300 s; ...`: the call outlived the server's
  deadline, `MCP_CALL_DEADLINE_SECONDS` (300 s). What to do depends on the tool:
  - `status`, `decisions`, `list`, `changes`, `inbox`, `activity`: it may still finish. Run the
    `amoeba` command of the same name in a shell, which has no deadline. Do not call the tool
    again.
  - `add`, `rm`, `answer`, `mark_read`, `dismiss`, `retract`, `report_release`: the work may still
    complete. Check `status` or `decisions` before repeating it.
  - `send`: the work may still complete. Call `inbox` to see the request's state before
    repeating it; a repeated `send` with the same `id` is safe.
  - `reply`, `cancel`: the change may still complete. Call `inbox` first: a repeat is
    rejected naming the state the first call reached, which means it took effect.
  - `carry_on`, `carry_stop`: the work may still complete. Make the same call again: it
    answers `unchanged` when the first one did.
- `internal error: ...`: a bug; it is logged on stderr and the server keeps serving.

`answer` cannot time out after it has acted: an `answer` from MCP is refused, before
anything is recorded, when its worst case reaches the deadline. There are two limits on
`resume_wait_seconds`, one per way the call runs:

- **Through the door** (a machine joined to a hub): the hub checks its own
  `resume_wait_seconds`, and it must be below 143.5. A config at 143.5 or more refuses
  the `answer` with `DeadlineError`, naming the key and the largest value that passes.
- **Local** (no client file): start-up and each `answer` check the local config, and
  `resume_wait_seconds` must be below 209.5.

The starter value, 60, passes both. The CLI's `amoeba answer` is never checked: it has no
deadline.

### Client timeouts

What each client waits for a tool by default, checked on 20261112:

- **Claude Code** waits about 28 hours for a tool (`MCP_TOOL_TIMEOUT`, in
  milliseconds; a per-server `timeout` overrides it). Nothing to change. Checked on
  20261124 (Claude Code 2.1.325) with a tool that waited 220 s and no setting: the
  session showed the pending call at two minutes and nothing for its result, and the
  result reached the agent when the call returned (226 s after the prompt). So an
  `answer` that takes minutes shows nothing until it returns, and then arrives.
- **Codex** waits 60 s by default (`tool_timeout_sec`). That is below the 300 s
  deadline, so set `tool_timeout_sec` to at least 305, as in the table above.
  Without it Codex cuts an `answer` off at 60 s while the work goes on.

## Push and presence

A Claude Code session started with the development-channels flag hears from its own
`amoeba-mcp` when its repo gets mail, and acts on it without waiting for its next
rules-file moment. Every serving server also keeps a session row, so `status` shows which
repos have a live agent (`cli-contract.md`, `sessions`). Push is a hint: polling `inbox`
at the rules-file moments still delivers everything, with or without it.

### Turning it on

1. **Register the server in the repo**, once per repo that should get push, and have an
   agent commit the file it writes:

   ```
   claude mcp add --scope project amoeba -- amoeba-mcp
   ```

   This writes a project `.mcp.json`. It is the form observed to register the channel
   (Claude Code 2.1.318 and 2.1.325, 20261116). The user-scope install above can stay
   for sessions that do not want push; both use the name `amoeba`, so a session loads
   one server.

2. **Start Claude Code with the flag**, interactively:

   ```
   claude --dangerously-load-development-channels server:amoeba
   ```

   An alias saves typing; the name is yours:

   ```
   alias claude-amoeba='claude --dangerously-load-development-channels server:amoeba'
   ```

   At start Claude Code shows, in this order: the folder-trust screen for a new
   directory ("Quick safety check"), the project-server consent screen the first time it
   sees the repo's `.mcp.json` ("New MCP server found in this project: amoeba"; choose
   **Use this MCP server**), and the development-channel warning (choose **I am using this
   for local development**). A dim line under the banner then says
   `Channels (experimental) messages from server:amoeba inject directly in this session`.

What it needs and where it does not work:

- An interactive session. Under `claude -p` (and the Agent SDK) Claude Code ignores the
  flag, so pipeline runs poll.
- On Team and Enterprise plans an admin must enable channels (`channelsEnabled`);
  otherwise events are dropped silently and polling still works.
- Channels are a research preview. After a Claude Code or MCP SDK update, re-run
  `uv run pytest tests/live/channels` (it drives a real session) and
  `uv run pytest tests/mcp_server/test_protocol_pin.py`; either fails with what it saw
  if push stopped working.

### The serve loop

`amoeba-mcp` serves the handshake era only (`initialize`, then requests). Claude Code
opens every stdio server with a `server/discover` probe for the 2026-07-28 era and does
not register a channel on a server that answers it; this server answers the probe
`Method not found`, and Claude Code falls back to `initialize` (served at 2025-11-25 as
observed). Every client that opens with `initialize` is unaffected. A client that speaks
only the 2026-07-28 era cannot connect.

### What the server does

At start it declares, for every directory, the channel capability
(`experimental: {"claude/channel": {}}`) and subscribable resources
(`resources: {subscribe: true}`): capabilities are fixed at `initialize`, before the
member is known. Then, beside the tools and without delaying them, it runs one loop, the
**tick**, which replaces the separate heartbeat and inbox loops. One pass:

1. **Works out the member**, every pass. `cf` is asked until it answers with a project id,
   and the answer is kept for the process. "Not a project" is asked again once it is 60
   seconds old, so `amoeba add` or `cf init` in the directory takes effect without a
   reconnect. A `cf` failure or timeout skips the pass.
2. **Makes one `session_tick` call** in a worker thread. On a machine with a client file
   the call goes to the hub, which writes the session row against its own clock, prunes
   stale rows of every machine, and answers with the member's highest delivery number and
   the hub's `notify_poll_seconds`. With no client file the same step runs on the local
   store.
3. **Handles the reply**: when the member's highest delivery number rose since the last
   reply, it sends one channel event for all the new deliveries. Then it sleeps the
   reply's `notify_poll_seconds`, counted from the end of the pass, so two passes never
   overlap. Before the first reply the wait is 5 seconds, so a session can start with the
   hub down and find it later.

What a pass that fails does: a hub that is unreachable or refuses the call, a bad
certificate, a `cf` failure, a held store or a store error skips that pass, logs one
WARNING per run of failures (and one line when it recovers), and the loop goes on, so a
session comes back by itself when the hub does. Only a bug stops push, and it is logged
with its traceback; the tools keep serving. A server that is not a member has no session
row: the tools work as always, there is no push, and the resource list is empty.

Events arrive in the session as `<channel source="amoeba">` and show as
`← amoeba: Amoeba: N new deliveries ...`. The event never carries message text, so
another repo's words reach the agent only through `inbox`, under its notice. The
server's instructions tell the agent the response is to call `inbox` with its own last
`as_of_seq`.

### Sessions and push confirmation

A session row means "an `amoeba-mcp` is serving here", not "push works": Claude Code
gives the server no signal either way. So when the agent answers a channel event with an
`inbox` call within 300 seconds, the session becomes **push confirmed** for the rest of
the process, and its next heartbeat writes `push_confirmed_at`. Waking (slice 244) holds
off only for repos with a fresh, push-confirmed session; `status` shows every live session
and whether it is confirmed. A session without the flag, under `claude -p`, or not yet
sent an event never confirms, so its repo can still be woken.

A clean exit deletes the row (one attempt, `session_end`). A killed or crashed server's
row stops counting after `session_stale_seconds`, judged on the hub's clock, and the next
tick of any server deletes it; a computer that slept re-creates its row at its next tick.
A session on another machine is listed with its machine, and one whose door version
differs from the hub's has `behind` or `ahead` in its Version column
(`cli-contract.md`).

### Log lines

Each server writes to stderr (which `claude --debug` puts in
`~/.claude/debug/<session-id>.txt`):

- `presence for <member>: protocol <version>, client <name>, machine <machine>` when a
  member's session starts, and `no presence: <directory> is not a member (<reason>)`
  once for each change of reason, not once per tick;
- `channel event attempted: first_seq=A last_seq=B count=N` for each event (attempted:
  the client does not acknowledge it);
- `tool <name> called` at the start of every tool call.

**A repo that should show a live session does not:** read that stderr. The reason is
there: not a member, `cf` failed, or a store error with its traceback. Fix the cause
(`cf` on `PATH`, `amoeba add`), then reconnect with `/mcp`.

### Turning it off

Drop the flag (or the alias). To remove the repo's registration:
`claude mcp remove amoeba --scope project`, and commit the change. The only state push
leaves is session rows, which end with their sessions (`store-contract.md`).

### The channel event

When the member's deliveries rise, the server sends `notifications/claude/channel` with
two params. Neither carries message text: no subject, body, result, reason or request id.

| Field | Meaning |
|---|---|
| `content` | One fixed sentence: how many new deliveries, their `seq` range, up to 10 entries of `<kind>, <event> from\|with <member id>`, or for a message of the user's `user message, sent by the user`, `user message, cancelled by the user` or `user message, expired` (then `and K more`), and the instruction to call `inbox` with `since` set to the `as_of_seq` of the agent's own last `inbox` call, or without `since` if it has none. |
| `meta.first_seq` | The lowest new `seq`, as digits. |
| `meta.last_seq` | The highest new `seq`, as digits. |
| `meta.count` | How many new deliveries, as digits. |

### The `amoeba://inbox` resource

The resource is listed in every session, member or not. `resources/read` of
`amoeba://inbox` returns one `application/json` document, with no message text, and its
number is the one in the last tick's reply, so it is at most one tick old:

| Field | Meaning |
|---|---|
| `member` | The member this server serves (its id; its name is in `amoeba list members`). |
| `as_of_seq` | The highest delivery number ever assigned: the number `inbox` returns as `as_of_seq`. |

## Start-up

`amoeba-mcp` takes no arguments. Before it serves it checks, and exits non-zero with
one stderr line (which the client shows) if:

- the `amoeba` script is not beside its interpreter (reinstall);
- this home is a hub's (`HubHomeError`);
- the only store is one from before slice 228 (`StoreError`): the message names the
  release that moves it (`cli-contract.md`);
- `config.yaml` is missing or invalid (`ConfigError`), including a missing
  `notify_poll_seconds`, `session_heartbeat_seconds` or `session_stale_seconds`;
- `resume_wait_seconds` is too large for the deadline: the message names the key and
  the largest value that passes;
- this machine is joined to a hub (a `client.yaml` is in the config home) and the client
  file or its saved certificate does not load (`ClientFileError`).

On a joined machine start-up reads no local file and calls no hub: the hub is the store
and the config, so a hub that is down does not stop a session from starting; its ticks
are skipped until the hub answers. The check of the home, the config load and the
deadline check are made only with no client file.

The only state the server writes is its session row ("Push and presence"), deleted
when it ends. It ends when the client closes its end.

## A machine with no hub

With no client file the server runs on this machine's own store and `config.yaml`;
`amoeba init` is all the set-up it needs. `amoeba join` or `amoeba adopt` is how the
machine starts using a hub.

## On a joined machine

A machine joined to a hub (`amoeba join`) has no local store. `amoeba-mcp` starts there
(see "Start-up") and every tool call goes through `wiring.invoke` like the CLI's: every
operation is served by the door, each after the client part has gathered the caller's
project (and the runs, or the checkout) here. The `answer` deadline check is made on the
hub, against the hub's config (limits above). The tick is a hub call, so presence and
push work from any joined machine, and a session on one machine is listed on all of them.
A session open when its machine joins uses the hub from its next tick.
