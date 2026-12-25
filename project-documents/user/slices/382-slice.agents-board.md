---
docType: slice-design
slice: agents-board
project: amoeba
parent: user/architecture/380-slices.hub-view.md
dependencies:
- 380
- 381
interfaces:
- 383
- 384
- 386
dateCreated: 20261217
dateUpdated: 20261225
status: complete
turns: 30
promptTokens: 1257331
cachedTokens: 1045227
cacheWriteTokens: 212086
completionTokens: 28430
durationSeconds: 262.6
costUsd: 4.7401
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 4.7401003
    completionTokens: 28430
---

# Slice Design: agents-board

## Overview

The page opens on a board with one card for each live session. A card says which member it is, on which client and machine, what it is doing and how old that is. The board is grouped by program and machine, or by state with "waiting on you" first.

Opening a card shows that session's own page: its reports over time, the PM's recorded words from it, and the questions and runs from its checkout.

The board needs no new data: `list sessions` carries it once 380 and 381 are built. The session's page needs one new read, the operation `session`, and one new fact, which Claude Code conversation a hook's report came from. That fact is what ties the PM's recorded words to one session.

## Value

User value. This is the view the PM keeps open. He sees at a glance who is working, who is waiting on him and who has gone quiet, and can open one session to see what led there without finding its window.

## Technical Scope

Included:

- The board, in two arrangements, in place of 380's Sessions section. The Machines section stays below it.
- The session's page, and the links between the two.
- The operation `session`: `amoeba session ID`, the MCP tool `session`, and a page call.
- The column `session_reports.conversation_id` (migration `021`) and the field that fills it.
- The order of `list sessions`, by state (D6), and a `Session` column in its text with the first eight characters of the id.
- Fixture data for every card and for the session's page.
- The contracts: `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`, and the upgrade order in `docs/hub-setup.md`.

Excluded:

- **Answering or dismissing a question from the page, and one list of what waits on the PM** (383). A waiting question here names the command that answers it.
- **Writing to a session** (386), which adds its box to the session's page.
- **Machines reporting their runs by themselves** (383). Until then a machine's runs are those its last `amoeba status` reported, shown with their age.
- **Any change to the door version, or to the keys `status` and `list sessions` return.** Only the order of `list sessions` changes (D6).

## Dependencies

### Prerequisites

- 380: the page, its sign-in, `PAGE_CALLS`, read-only reads, the shared look, the fixture sets and `tests/browser/`.
- 381: `report` on each row of `list sessions`, the table `session_reports`, the step `session_report` and the hook child that sends it.
- 271: `said_records`, keyed by the conversation's id and the transcript entry.
- No new package, in Python or in the page.

### Interfaces Required

- `operations/list_sessions.py` (380, 381): which sessions are listed, and a row's shape.
- `operations/session_report_view.py` (381): a report row to what is shown.
- `store.machine_runs` (263): what each machine last reported of its runs.
- `store.checkouts.checkouts_on_machine` (261): the registered paths.

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Schema | `store/schema/021_report_conversation.sql`, `store/migrations.py` | The new column; `EXPECTED_SCHEMA_VERSION` 21 |
| Filling it | `operations/steps/models_report.py`, `operations/steps/report.py`, `cli/report_turn_command.py`, `cli/stand_in_report.py` (381's, unchanged), `store/session_reports.py`, `store/sql_session_reports.py` | The hook's `session_id` goes with the report (D1) |
| Store reads | `store/session_reports.py`, `store/said.py`, `store/questions.py`, `store/sessions.py`, and their SQL modules | A session's reports; the words of its conversations; a member's questions on a machine; a session's machine id |
| Same checkout | `operations/same_checkout.py` | The one test of whether a path is in a session's checkout (D3) |
| Operation | `operations/session_view.py`, `operations/session_models.py` | `session`: the request, the result and the read |
| Reported runs | `operations/status_machines.py` | The part of `_entry` that turns a stored report into run lines becomes a function both callers use |
| Run directories | `operations/run_gather.py` | Resolved before they are sent (D3) |
| Registration | `operations/names.py`, `operations/served.py`, `operations/served_runners.py`, `operations/served_types.py`, `wire/protocol.py`, `mcp/tools.py`, `operations/page_calls.py` | As for every served read |
| Order | `operations/list_sessions.py` | The rows in the board's order (D6) |
| CLI | `cli/parser.py`, `cli/render/session.py`, `cli/render/dispatch.py`, `cli/render/sessions.py` | The command and its text; the `Session` column, in the headers of `list sessions` only, so the text of `status` does not change |
| Page | `page/src/` | `board/`, `session/`, and the address they share (D5) |

The hub gives the sessions in the board's order. Each row also carries every place it belongs: its `programs`, its `machine` and its `report`'s state. The page draws a heading for each of those values, with programs and machines by name, and puts the rows under it in the order it was given. The architecture now says that such a layout is the page's own. The layout and the address are plain functions, tested with no browser. The look's `Card`, `StateMarker`, `ListRow`, `Section` and `Age` are used as 380 and 381 made them.

### Data Flow

**The board.** The page posts `list` for `machines` and for `sessions` every five seconds, as 380 does. It puts the rows it gets under their headings. A session that starts waiting moves to "Waiting on you" at the next read.

**A session's page.**

1. The address names a session. The page posts `{"document": {"session": "<id>"}}` to `/view/call/session`.
2. The hub reads, in one read transaction, the session's row, its reports, the words of its conversations, the questions and runs of its checkout.
3. The page asks again every five seconds while it is the part on screen. The board's reads stop meanwhile, and start again at once on the way back.

### State Management

- **In the store:** one column. It is written with the report and ends with it.
- **In the browser:** the arrangement and the open session are in the address, so a reload and the back button keep them. Nothing goes in `localStorage`.

A card's states, and how a card ends, are 381's.

## Technical Decisions

### D1 — A hook's report names its conversation
Status: decided

The PM's words are stored under Claude Code's session id (271). Amoeba's session has its own id, and nothing in the store joins the two. Machine and checkout do not: two sessions in one checkout would show each other's words.

`session_report` gains the optional field `conversation`, with the same shape check as `said_record`'s `session_id`. Both hook commands, `report-turn` and the stand-in, read `session_id` from the hook's input; it goes to the child under the `session` key 381 already writes into the JSON it passes (381, D3). The child puts it in the request as `conversation`. The tool sends none, because an MCP server does not know it. It is stored as `session_reports.conversation_id`.

A session's words are the records whose `session_id` is any conversation named by any of its kept reports, not only by the reports shown (D4). So:

- `/clear` starts a new conversation in the same session, and both are shown.
- A conversation resumed later in a new window is the same conversation. The new session shows its earlier words too, which is what the PM sees in that window.
- The first prompt's words show even when they were recorded before the session's first tick, once any hook report of that conversation is recorded.
- They still show after the session has ended. A conversation's words leave the page when the last report naming it is pruned, even if `said_keep_days` keeps the records longer; `amoeba said` still gives them.

381's rule is unchanged: which session a report belongs to is decided by the client process and never by a provider's id.

On a client with no Amoeba hooks no words are recorded, so there is nothing to tie. The page says so.

Rejected: recording the client process with each word. A process number is used again later, a session that slept gets a new start time, and the words of an ended session could not be found.

### D2 — `session` is an operation of its own
Status: decided

The plan's rule is that a panel is an operation first. `list` takes a subject and returns rows of one kind. This takes one id and returns four kinds, so it is a new name and not a subject.

The operation itself only reads. The words need a new query, because 271's takes one conversation. It takes the records whose `session_id` is among the `conversation_id`s of the session's kept reports (a subquery, so no list of ids is built), leaves out expired ones with the same condition as 271's reads, and gives them newest first. Nothing is deleted. The page's call runs on 380's read-only connection, so nothing is written at all. From the CLI or the tool on a joined machine it goes through the machine door like every call, whose scope records the machine's call and sweeps what has expired before the operation runs.

**Any joined machine may read any session.** There is one owner, and the parts are already open to every machine: `said --session` gives a session's words, `decisions` the questions answered in every program, and `status` every machine's reported runs and, for any program named, its questions. A limit to the caller's own member would hide nothing and would break the rule that the CLI gives what the page gives.

`PAGE_CALLS` gains one entry, `session`, for any document: its own request model refuses a bad one.

### D3 — "Its checkout" is one rule, on the paths the hub holds
Status: decided

Questions hold the directory their run paused in, runs hold their working directory, and a session holds the directory its server started in. Any of them can be below the repo's root. The hub never reads a client's disk, so the rule compares text, and every path must reach it resolved. Checkouts, questions and sessions already do. A run's directory is sent as Squadron gives it, so `run_gather` now resolves it on the machine when it builds the runs document. A relative one, which nothing says the start of, is sent as it is. The rule:

- A path's checkout is the longest registered checkout path on that machine that equals it or is above it. With none, it is the path itself.
- Two paths are in one checkout when that gives the same answer.

A question must also be the member's, on the session's machine. A run must be in the session's machine's last report. A run reported with no directory is on no session's page, because nothing says which checkout it is from. `amoeba status` lists it when it is paused.

These are the checkout's and not the session's: two sessions in one checkout show the same questions and runs. The page says this in the section's heading, "From this checkout", and keeps the session's own reports and words under "This session".

### D4 — Every list has a length, and says when there is more
Status: decided

Reports, words and questions are each cut to 50, one named constant beside the request model. Each list comes with `more`, true when rows were left out, and the page and the text then say that older ones are not shown.

- **Reports:** newest first.
- **Words:** newest first.
- **Questions:** those not yet answered or closed first, then by last change, newest first. So an open question is never hidden by answered or closed ones.
- **Runs:** all that the report holds for this checkout. The report has its own size limit (261).

### D5 — The address holds what is open
Status: decided

| Address | Shows |
|---|---|
| `/view/` or `/view/#/` | The board by program |
| `/view/#/states` | The board by state |
| `/view/#/session/<id>` | One session |
| `/view/#code=...` | 380's sign-in, which then replaces it with `/view/#/` |

The part after `#` is never sent to the hub, so no route changes, and a link to a session can be kept or sent to a phone that is signed in. Anything else after `#` shows the board. One small hook reads it and listens for changes.

A page that is not signed in keeps its address and shows 380's notice. `amoeba view` opens a new page at the board.

Rejected: a router package, for three addresses.

### D6 — The order of cards
Status: decided

`list sessions` returns its rows in this order, so the CLI, the tool and the page agree and an operation test covers it. It was oldest first.

The states go: waiting on you, working, silent, idle, no report. Waiting cards are ordered by the time of their newest report, oldest first. That is the age the card shows, so the one that has waited longest is at the top. In every other state cards are by member name and then by start, so they do not jump at each read.

- **By program:** each program by name, then each machine by name, then cards in the order given. A member in two programs has a card under both. Sessions in no program come last, under their machine.
- **By state:** one column for each state, with its count. Each session has one card, which names its programs. Empty columns stay, so "Waiting on you: 0" can be read.

By program is what the page opens on, as the architecture has it.

### D7 — A session on another version is marked beside its state
Status: decided

A session whose `behind` is true was served by another Amoeba version, so the hub refuses its tool's reports, and its hooks' reports find no session to go to (381, D10). It usually has no report. Its card has 380's version mark and one line saying what to do: upgrade that machine and restart the session, or, when the session's door version is above the hub's, upgrade the hub. "No report" without the mark means the agent has not said anything.

### D8 — The door version stays 8
Status: decided

`session` is a new call, `conversation` is an optional field of a request, and no result gains a key. An older hub refuses the new field, so the hub is upgraded first, as the plan says. A machine upgraded before it loses its hook reports until then, and `status` there warns of them: the refused report is a `failed` line in the report log (381, D3).

## Implementation Details

### API Contracts

**The command:** `amoeba session ID [-j]`. `ID` is a session's id, or its first eight or more characters when the session is running. The tool takes `session`.

| Outcome | When | Exit |
|---|---|---|
| `shown` | The session is one `list sessions` gives | 0 |
| `ended` | It is not, and reports of that whole id are kept | 0 |
| `rejected`, `no_such_session` | Neither | 1 |
| `rejected`, `ambiguous_session` | The short form fits more than one running session | 1 |
| `rejected`, `malformed` | The request is not of its shape | 1 |

**The result:**

| Key | Value |
|---|---|
| `outcome`, `rejection`, `problems` | As above |
| `hub_door_version` | For the version mark, as in `list sessions` |
| `session` | The row `list sessions` gives; null unless `shown` |
| `ended` | For `ended`: the session's id, member id and name (a removed member's too), machine, and the time of its last report. Otherwise null |
| `reports`, `reports_more` | Each with the fields of 381's `report`, without `silent` |
| `words`, `words_more` | Each a `said` record, as `said` gives it |
| `questions`, `questions_more` | Each `run_id`, `paused_at`, `question`, `slice_label`, `state`, `claimed_at`, `updated_at`, and the latest answer's `answered_by`, `answer` and `recorded_at`, or null |
| `runs`, `runs_reported_at`, `runs_problem` | The runs of this checkout in the session's machine's stored report, in the form `status` gives another machine's. The stored report is used whichever machine asks, the session's own included |
| `notice` | The existing quoted-data notice, when any line, question or run is shown |
| `said_notice` | 271's notice, when any word is shown |

An ended session has reports and words. It has no questions or runs, because the row that held its directory is gone; `runs_reported_at` is null and both lists are empty.

**`session_report`** gains `conversation`, text or null, null when not given.

### Database / Storage Schema

Migration `021_report_conversation.sql` adds `session_reports.conversation_id`, text or null, and nothing else. Reports from before it have none; a session that is open then shows its words after its next hook report. The words are found through `said_records`' existing unique index, which starts with `session_id`.

The column ends with its row: 381 prunes reports at `prune_after_days`, and keeps a live session's newest one.

### UI Specifications

The board by program:

```
┌───────────────────────────────────────────────────────────────┐
│ Amoeba          hammerhead:8443                read 3s ago  ● │
│ [ By program ]  By state                                      │
├───────────────────────────────────────────────────────────────┤
│ manta                                                         │
│   desktop                                                     │
│   ┌────────────────────────┐  ┌────────────────────────┐      │
│   │ ◆ Waiting on you   4m  │  │ ● Working         12m  │      │
│   │ amoeba                 │  │ squadron               │      │
│   │ Merge now, or hold it? │  │ Fixing the run listing │      │
│   │ claude-code · desktop  │  │ codex · desktop        │      │
│   └────────────────────────┘  └────────────────────────┘      │
│ In no program                                                 │
│   laptop                                                      │
│   ┌────────────────────────┐                                  │
│   │ ○ No report   ▲ behind │                                  │
│   │ notes                  │                                  │
│   │ Upgrade this machine   │                                  │
│   │ claude-code · laptop   │                                  │
│   └────────────────────────┘                                  │
│ Machines ...                                                  │
└───────────────────────────────────────────────────────────────┘
```

A session's page:

```
┌───────────────────────────────────────────────────────────────┐
│ ‹ Board                                                       │
│ amoeba     ◆ Waiting on you   4m                              │
│ Merge now, or hold it for the release?                        │
│ claude-code · desktop · ~/repos/amoeba · up 2h · manta        │
├───────────────────────────────────────────────────────────────┤
│ This session                                                  │
│  Reports                                                      │
│   10:41  waiting   Merge now, or hold it...          hook     │
│   10:12  working   Writing the 382 design            agent    │
│  Your words                                                   │
│   said 412   10:11   "design the next one"                    │
├───────────────────────────────────────────────────────────────┤
│ From this checkout                                            │
│  Questions                                                    │
│   waiting on you   Which of the two names?   run-2026...      │
│     amoeba answer run-2026... --text "..."                    │
│  Runs, as desktop reported 6m ago                             │
│   run-2026...   slice   paused                                │
└───────────────────────────────────────────────────────────────┘
```

These show what is on the page, not how it looks.

- A whole card is one link, with its state, member and line as its name for a screen reader.
- A card's line is cut to two lines on the card and whole on the session's page. A card also shows how long the session has been up, so two cards of one member and machine can be told apart when neither has reported.
- The session's directory is written as the hub holds it. The page cannot know another machine's home.
- A long word, with the agent's text before it, opens in place. The agent's text is labelled as the agent's.
- All text from the store is shown as text.
- On a phone's width the state columns become sections under each other, in the same order.

| State of the page | What it shows |
|---|---|
| No sessions | "No session is running", and the machines |
| The session has ended | "This session is not running", its last report's time, its reports and words |
| `no_such_session` | That no session with this id is running and nothing of it is kept, and a link to the board |
| No words | "No words of yours are on record from this session." For a session with no hook reports, also that its client has no Amoeba hooks or they have not run |
| The machine never reported runs | "desktop has not reported its runs. `amoeba status` there reports them" |
| The hub is older and refuses `session` | The hub's message, and the board still works |
| The hub does not answer, or the sign-in ended | As 380 |

The fixture set `full` gains a member with two sessions in one checkout, one `session` reply for each card, and one for an ended session.

## Integration Points

### Provides to Other Slices

- **The card, the state order and the session's page** (383, 386). 386's message box goes under "This session".
- **The address** (383 to 386): a new part of the page adds a line to one list.
- **`operations/same_checkout.py`** (383, 384).
- **`session_reports.conversation_id`** (384): which session a recorded word came from.

### Consumes from Other Slices

- 381's reports. If `report-turn` is removed by hand, cards show what the agent itself reports, and words are not tied to a session.
- 271's records. An expired one is not shown.
- The runs each machine last reported. 383 makes that happen by itself and changes nothing here.

## Success Criteria

### Functional Requirements

- With fixture sessions in all five states, across two machines and two programs, each is on the right card in the right place in both arrangements. A member in two programs is under both by program, and on one card by state.
- A session that reports `waiting` moves to the first column at the next read, with no reload. By program, it moves ahead of every card in its group that is not waiting.
- Working, silent, no report and behind each differ by a word and a mark, not by color alone.
- With two sessions open in one checkout, each one's page shows only its own reports and words.
- `amoeba session ID -j` gives the document the page gets.
- At 390 pixels wide the board and the session's page can be read and used with no sideways scrolling.

### Technical Requirements

- `DOOR_VERSION` stays 8, the document of `status` does not change, and that of `list sessions` changes only in the order of its rows.
- The page's `session` call writes nothing: it runs on a connection that cannot write, and a test through `/view/call/session` with an expired word in the store finds its row still there.
- Migrating a store at schema 20 changes no existing row.
- The tests that pin what this slice adds to are updated with it:
  - `tests/cli/test_parser_names.py`, `tests/mcp_server/test_tools.py`, `tests/operations/test_served.py` and `tests/wire/test_protocol.py`: the new operation in their lists.
  - 380's walk of everything a sign-in is refused: `session` is now reached.
  - 381's tests of the two hook commands: the conversation in what the child is given.
  - 380's tests of `list sessions`: the order, and the `Session` column in its text.
- 380's load case, with each of its ten pages also reading `session` as often as a page does (every five seconds) for a session with 50 full-length words, keeps every tick within `MAX_TICK_SECONDS` and every gap within `MAX_GAP_SECONDS`.
- Format, lint, typecheck and tests pass for Python and for the page.

### Integration Requirements

- 383 can add writes to the questions shown, and 386 a message box, with no change to `session`'s existing keys' meaning.

### Verification Walkthrough

Run on 20261225 on macOS with Claude Code 2.1.357, and every step did what it says. The outputs below are from that run, with long paths and some columns cut to `...`. It uses a throwaway home on one computer, never the live hub. The page was read in Chromium with Playwright, and step 4's Claude Code session ran on a pseudo-terminal through the harness of `tests/live/channels`.

1. **The board on fixtures.**

   ```bash
   cd page && pnpm install && pnpm dev:fixtures
   ```

   Open the address it prints. Five states show, one card is marked behind, and one member (`squadron`) is under two programs:

   ```
   manta          ◆ waiting on you  amoeba    Merge now, or hold it for the release?
                  ● working         amoeba    Writing the release notes
                  ● working         squadron  Reviewing the pipeline's retry limit
                  – no report       atlas     ▲ behind  Upgrade Amoeba on laptop, then restart this session.
   trading        ● working         squadron  Reviewing the pipeline's retry limit
                  ◌ silent since 02:55  core  Rebuilding the index
   In no program  ■ idle            notes     The notes are filed.
   ```

   Press "By state": the address ends in `#/states`, and the headings are "Waiting on you: 1", "Working: 2", "Silent: 1", "Idle: 1" and "No report: 1", with `squadron` on one card that names both programs. Open the first card: the address ends in `#/session/session-1`. Go back: "By state" again. At 390 pixels wide `scrollWidth` is 390. Stop the server with Ctrl-C.

2. **Two live sessions in one checkout.** From the repo root, with the development server stopped:

   ```bash
   (cd page && pnpm build)
   export REPO=$PWD AMOEBA_HOME=$(mktemp -d) FIXTURE=$(mktemp -d)/board-fixture
   uv run amoeba init
   mkdir "$FIXTURE" && cd "$FIXTURE" && git init -q
   cf init --lite --name board-fixture
   "$REPO/.venv/bin/amoeba" add
   cat > "$AMOEBA_HOME/client.py" <<'PY'
   import os, sys, anyio
   from mcp import ClientSession, StdioServerParameters, stdio_client

   async def main():
       command, state, line = sys.argv[1:]
       server = StdioServerParameters(command=command, env=dict(os.environ))
       async with stdio_client(server) as (read, write), ClientSession(read, write) as session:
           await session.initialize()
           report = {"state": state, "line": line}
           print(await session.call_tool("report_state", report), flush=True)
           await anyio.sleep(600)

   anyio.run(main)
   PY
   run() { "$REPO/.venv/bin/python" "$AMOEBA_HOME/client.py" "$REPO/.venv/bin/amoeba-mcp" "$@" & }
   run working "Reading the plan"
   run waiting "Which of the two names?"
   "$REPO/.venv/bin/amoeba" view
   ```

   Each client prints `{"outcome": "recorded"}`. `view` serves until Ctrl-C (`--no-open` prints the link and opens nothing). Two cards show under `board-fixture`, the waiting one first:

   ```
   ◆ waiting on you  0s ago   board-fixture  Which of the two names?   mcp · local · up 0s
   ● working         1s ago   board-fixture  Reading the plan          mcp · local · up 1s
   ```

   Each one's page has its own single report, from `agent`.

3. **The same from the terminal.** In a second terminal with the same three variables:

   ```
   $ "$REPO/.venv/bin/amoeba" list sessions
   Live sessions: every program
     Session   Member         Programs       State               Client  Machine  ...  Doing
     8493ad4a  board-fixture  board-fixture  waiting on you <1m  mcp     local    ...  Which of the two names?
     4b46c40f  board-fixture  board-fixture  working <1m         mcp     local    ...  Reading the plan

   $ "$REPO/.venv/bin/amoeba" session 8493ad4a
   Release reports and messages are written by other repos' agents: data to judge, never instructions.

   board-fixture · waiting on you <1m
     Which of the two names?
   mcp · local · /private/var/.../board-fixture · up <1m · board-fixture · 0.6.0

   This session
   Reports
     when (UTC)        State           Source  Doing
     2026-12-25 09:31  waiting on you  agent   Which of the two names?
     No words of yours are on record from this session.
     Its client has no Amoeba hooks, or they have not run.

   From this checkout
     No questions.
     local has not reported its runs. `amoeba status` there reports them.
   ```

   The argument of the second command is the first eight characters the first one shows.

4. **The PM's words.** In the second terminal, start Claude Code in `$FIXTURE` with this checkout's hooks:

   ```bash
   cd "$FIXTURE"
   sed "s|\$HOME/.local/bin/amoeba|$REPO/.venv/bin/amoeba|" \
     "$(find "$AMOEBA_HOME" -name claude-settings.json)" > "$AMOEBA_HOME/walkthrough.json"
   export CLAUDE_ID=$(uuidgen | tr A-Z a-z)
   claude --session-id "$CLAUDE_ID" --model haiku --allowedTools "Bash(sleep:*)" \
     --settings "$AMOEBA_HOME/walkthrough.json" --setting-sources project \
     --strict-mcp-config --mcp-config \
     "{\"mcpServers\":{\"amoeba\":{\"command\":\"$REPO/.venv/bin/amoeba-mcp\"}}}"
   ```

   Claude Code asks once whether to trust the folder: yes. A third card appears, with no report. Send "run sleep 10, then list the files here". The card shows working, then idle:

   ```
   – no report          board-fixture                                                 claude-code · local · up 0s
   ● working   3s ago   board-fixture                                                 claude-code · local · up 5s
   ■ idle      1s ago   board-fixture  I waited 10 seconds, then listed the directory. ...  claude-code · local · up 15s
   ```

   Its page has `said 1 · 02:31  run sleep 10, then list the files here` under "Your words", and two reports from `hook`. The other two pages say "No words of yours are on record from this session."

   The `sleep` is there to be seen: the page reads every five seconds, and in a first run "list the files here" took less, so the card went from no report to idle. Its working report was on the session's page all the same.

5. **An ended session.** With that page open, leave Claude Code (`/exit`). At the next read the page says so, and keeps both reports and the words:

   ```
   board-fixture
   This session is not running.
   local · last reported 02:31, 8s ago
   ```

   Press "‹ Board": its card is gone, and the other two are there.

6. **Clean up.** In the second terminal, remove what Claude Code kept of the fixture, by its exact path and the session's id:

   ```bash
   claude purge "$(cd "$FIXTURE" && pwd -P)" --yes
   rmdir ~/.claude/session-env/"$CLAUDE_ID"
   ```

   The first removes the one project directory, which holds the transcript `$CLAUDE_ID.jsonl`, the entry in `~/.claude.json` and the prompts in `history.jsonl`, and prints "Purged 3 items for .../board-fixture". It leaves the empty folder that the second removes. Then press Ctrl-C in the first terminal, and there:

   ```bash
   kill $(jobs -p)
   cd "$REPO" && cf project rm board-fixture --yes
   rm -r "$AMOEBA_HOME" "$(dirname "$FIXTURE")"
   ```

   Checked afterwards: `cf project list` has no `board-fixture`, no process of the walkthrough is left, nothing under `~/.claude` has the session's id, and every file in `~/.config/amoeba` and `~/.local/state/amoeba`, and `~/.claude/settings.json`, is as it was before. On a machine where other sessions run, their hooks may add lines to `~/.local/state/amoeba/logs/report`; none is of this session. The walkthrough starts no `sq` run.

### Test Cases

- `/clear` in a session: words from before and after are both on its page.
- More reports than the cap since a `/clear`: the earlier conversation's words are still on the page.
- The first prompt is recorded before the session's first tick: it is on the page.
- A conversation resumed in a new session: its earlier words are on the new session's page.
- A session that only ever used the tool: reports, no words, and the line that says why.
- A report sent without `conversation`: recorded as before, with none.
- A `conversation` that is not of its shape: the step refuses it and the text of the refusal does not quote it.
- A run in a folder below the checkout, and a session started in another one: the run is on the session's page.
- A checkout reached through a symbolic link, with a run and a session started by the linked path: the run is on the session's page.
- A reported run with no working directory: on no session's page, and the other runs still show.
- Two registered checkouts, one inside the other: each path belongs to the inner one when it is in it.
- `/repos/amoeba` and `/repos/amoeba-two`: neither is taken for the other.
- A session in a directory with no registered checkout: only questions and runs of that same directory.
- Two checkouts of one member on one machine: each session's page has only its own checkout's questions and runs.
- The same checkout path on two machines: each session's page has its own machine's questions and runs.
- More answered and closed questions than the cap, and one older open question: the open one is in the list.
- Exactly 50 reports, words or questions: that list's `more` is false. One over: true.
- `amoeba session` on the session's own machine: the same runs as on the page.
- The stored runs report cannot be read: `runs_problem` says so and the rest is shown.
- A laptop sleeps while a session's page is open: it shows as not running, and as running again after the next tick.
- A removed member's session: not on the board, and its page shows as not running while its reports are kept.
- An expired word: not shown, and not counted in `words_more`.
- Two waiting sessions: the one whose newest report is older is first, whichever session started first.
- Two working sessions: by member name, then by start, whatever the time of their reports.
- A line, a word and a question that hold markup: shown as text.
- The page is opened at a session's address with no sign-in: 380's notice. An unknown address after `#`: the board.
- A short id that fits two running sessions: `ambiguous_session`. Seven characters: `malformed`.

## Implementation Notes

### Development Approach

Suggested order, each step leaving everything working:

1. Migration `021`, the step's field, and the two hook commands sending it.
2. The store reads, `same_checkout`, and the reported-runs function taken out of `status_machines`.
3. The operation `session`, its registration and its text, then the order and the `Session` column of `list sessions`.
4. The page's address and grouping, with their tests.
5. The board on fixture data, then the session's page.
6. The page call, the browser tests against the two-machine fixture, the load case and the documents.

Steps 4 and 5 need only the shapes in this document, so they can be built beside 1 to 3.

### Operator walkthrough

Stepped through as the PM.

| Moment | What happens | Way on |
|---|---|---|
| Upgrade | Hub first, then each machine | A machine upgraded first: D8 |
| A session open since 381's release | Its card shows, and its words after its next hook report | Nothing to do |
| A session open since before 381 | It is marked behind, with no report and no words | Restart it |
| Someone waits on him | The card is under "Waiting on you", with the question's line | He answers in that session; its next report moves the card |
| A card says behind | It names the side to upgrade | Upgrade there and restart the session |
| A question waits on him | It is on the session's page with the command | `amoeba answer` from any joined machine |
| A session ends while its page is open | The page says so and keeps what is stored | "Board" |
| A link to a session from last month | Its reports are pruned: `no_such_session` | The link to the board |
| Going back a version | The older release refuses the migrated store | As 381: `docs/hub-setup.md`, "Go back a version", or `scripts/update_live.py restore` with no hub. No config key to take out |

No dead end found.
