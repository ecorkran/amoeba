---
docType: slice-design
slice: needs-you
project: amoeba
parent: user/architecture/380-slices.hub-view.md
dependencies:
- 380
- 381
- 382
interfaces:
- 384
- 385
- 386
dateCreated: 20261217
dateUpdated: 20261225
status: complete
turns: 64
promptTokens: 4326178
cachedTokens: 3914727
cacheWriteTokens: 411421
completionTokens: 48358
durationSeconds: 462.9
costUsd: 9.300577
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 9.300576800000002
    completionTokens: 48358
---

# Slice Design: needs-you

## Overview

One list holds everything that waits on the PM: questions no rule settled, sessions that stopped to ask him something, answers whose handing back to their run was refused, and paused runs nobody has dealt with. The page, `amoeba needs-you` and `amoeba status` all show it, from one definition.

On the page he answers or dismisses a question where he reads it. These are the page's first writes.

For the list to be true, each machine now reports its Squadron runs by itself. Today it does so only when someone runs `status` there.

## Value

User value. The PM sees everything stuck on him in one place, a phone included, without running a command on each machine to find it, as long as that machine is in use (D6). He answers and dismisses questions there. A paused run with no question is cleared on its machine, with the command the list gives.

## Technical Scope

Included:

- The operation `needs_you`: `amoeba needs-you`, the MCP tool `needs_you`, and a page call.
- `status` showing the same entries in place of three of its text sections.
- Writes from the page: `answer` and `dismiss`, made by the owner with no machine.
- The machine report: the hub says when it is due, one claimant per interval reads the runs and sends them, and the hub closes the questions the report shows are over.
- The config key `machine_report_seconds`, the internal command `amoeba report-machine`, and migration `022`.
- The page's "Needs you" part, and the answer form on a session's page.
- Door version 9.
- The contracts: `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`, `docs/config-contract.md`, `docs/hub-setup.md`, `docs/squadron-hook.md`.

Excluded:

- **Judging a `BLOCKED` pause.** That is issue 55, read again on 20261217 and still open. Here such a run is listed with its text and its command.
- **Writing to a session, and undelivered messages** (386). A waiting session is answered in its own window until then.
- **Rules files in the machine report** (385).
- **Failed runs.** They are not waiting on an answer. `status` lists them as today.

## Dependencies

### Prerequisites

- 380: the page, the sign-in, `PAGE_CALLS`, the own-page check, reads as the owner.
- 381: `session_reports`, and which sessions are live.
- 382: the page's address, the session's page and run directories that arrive resolved.
- 262 and 263: `claim_work`, the work flag in each reply, `machine_runs`, and the close sweep's judging.
- The numbers here follow on from theirs: schema 22 needs `019` (380), `020` (381) and `021` (382), and door 9 needs 381's 8.
- No new package, in Python or in the page.

### Interfaces Required

- `classify_pause`: the one function that says what a paused run is.
- `question_judge.judge_in`, and the fates `question_sweep_scope.py` works out for it: the one way to close a question whose run has left its pause.
- `run_gather`: what `status` reads of a machine's runs.

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Schema | `store/schema/022_page_answers_and_reports.sql`, `store/migrations.py` | `answers.via` accepts `page`; the report's claim; `EXPECTED_SCHEMA_VERSION` 22 |
| Operation | `operations/needs_you.py`, `needs_you_models.py` | The request, the result and the one read |
| Runs to entries | `operations/needs_you_runs.py` | A stored report to the runs that need a person (D2) |
| Store reads | `store/questions.py`, `store/session_reports.py` and their SQL | Every waiting question; every question whose latest answer was refused; the waiting live sessions |
| Commands shown | `operations/shown_commands.py` | The builders now in `cli/render/commands.py` that entries need, moved so the operation can give the text |
| Status | `operations/status.py`, `status_models.py`, `status_machine_models.py`, `status_machines.py` | The new keys (D3); storing a machine's runs clears its report claim (D6) |
| Text | `cli/render/needs_you.py`, used by `cli/render/waiting.py` | The entries as text, for both commands |
| Owner as a writer | `store/store.py` | `Transaction.owner_for(table)` (D5) |
| Page calls | `operations/page_calls.py`, `hub/view_calls.py`, `cli/view_local.py` | Reads and writes in one list; a write's scope (D4) |
| Door | `store/vocabulary.py`, `operations/served.py`, `wire/times.py`, `wire/protocol.py` | `Door.PAGE`, and the doors a machine may send (D5); version 9; `not_waiting` (D4) |
| Report due and claim | `operations/steps/work.py`, `steps/models_work.py`, `store/machine_runs.py` | One more kind of machine work (D6) |
| Report step | `operations/steps/report_machine.py`, `steps/models_report_machine.py`, `operations/question_sweep_scope.py` | `machine_report`: store it, then close what is over (D7) |
| Report command | `cli/report_machine_command.py`, `operations/work_start.py` | Started detached; gathers and sends |
| Gather | `operations/run_gather.py`, `operations/runs_document.py`, `upstream/squadron/run_list.py`, `run_file.py` | The runs without a caller's directory; why each run stopped (D2) |
| Registration | `operations/steps/models.py`, `operations/steps/dispatch.py`, `operations/names.py`, `served.py`, `served_runners.py`, `served_types.py`, `wire/protocol.py`, `mcp/tools.py`, `cli/parser.py`, `cli/main.py`, `cli/wake_command.py`, `cli/render/dispatch.py` | As for every served read, step and internal command |
| Page | `page/src/needs-you/`, `page/src/answer/` | The list; the two forms, used here and on a session's page |

### Data Flow

**The read.** In one read transaction it takes the waiting questions, the refused answers, the waiting live sessions and every machine's stored report. To judge the runs it also takes what `status` does: the latest question and answer of each run, the states of the requests held questions wait on, and the claim limits from the config, so the operation needs the config. It returns the entries in order. It asks no machine anything.

**An answer from the page.**

1. The page posts `{"document": {"run_id", "paused_at", "text"}}` to `/view/call/answer`.
2. The hub checks the origin, the cookie and the list of page calls, as for a read. Then, under the call lock and in one write transaction, it records the answer with the sign-in's owner and the door `page`.
3. The reply names the machine the run is on and when it last called.
4. That machine's next tick says it has work. It claims the resume and runs it, as it does today when the PM answers from another machine.

**A machine's report.**

1. A reply to any call from the machine says work is waiting when its report is due.
2. The caller's after-step claims the work. The report is one item, and the hub records the claim.
3. The caller starts `amoeba report-machine <claim id>`, detached, as it starts a resume.
4. The child reads the runs and sends them in the step `machine_report`. The hub stores them and closes the questions they show are over.

### State Management

| State | How it ends |
|---|---|
| A waiting question | An answer, a dismissal, its run leaving that pause, or `amoeba hub rm` of its machine |
| A refused resume | A new answer or `handle-pause`, a dismissal, its run leaving that pause, or `hub rm` |
| A paused run with no record, its run file readable or not | A later report without it, once Squadron has resumed or pruned it; a question recorded for it; or `hub rm` |
| An answer not yet handed back (`waiting_work`, D1) | Its machine's next call, `amoeba dismiss`, or `hub rm` |
| A claim that went stale (`waiting_work`, D1) | The same, or its run leaving that pause |
| A waiting session | Its next report, or its end (381) |
| A report claim | The report arrives, `status` there stores one, or an interval passes |

Nothing in the list is stored as an entry, so nothing needs clearing by hand. The page keeps unsent text and the outcome of its own writes in memory only.

## Technical Decisions

### D1 — `needs_you` is an operation, and the only definition
Status: decided

It takes no arguments and is hub-wide, as each of the page's reads is. `status` calls the same function and filters (D3). Any joined machine may read all of it, as with `session` (382, D2): there is one owner, and `status --program` already gives any machine any program's questions.

Entries are in a fixed order of kind, then oldest first, then by run and pause or by session:

| Kind | When | `since` |
|---|---|---|
| `question` | A question in `waiting_on_pm` | When it was recorded |
| `session` | A live session whose newest report is `waiting` | That report's time |
| `refused_resume` | An `answered` question whose latest answer is `refused` | When it was refused |
| `paused_run` | A paused run from D2 | When Squadron says it paused; on that machine's clock |

The first two come first because a sentence from him clears them.

**What waits for a machine** is not an entry, because he has nothing to decide, but it is shown. An answer not yet handed back and a claim that went stale are work their machine does at its next call. If it is off, they would wait unseen. So each machine in the result has `waiting_work`: what `resume_work` and `dead_claim_work`, the reads behind the work flag, give for it. Beside it stands when the machine last called. After three tries either becomes an entry: the answer is `refused`, the question waits on him as `starts_exhausted`.

The operation cuts nothing. A machine's report has its own size limit, and puts paused runs first (261).

Rejected: a subject of `list`. A subject gives rows of one kind.

### D2 — Which paused runs need a person
Status: decided

Each machine's stored report is judged when it is read, against the questions on record now. So a run whose question has been recorded since the report is not listed twice. The judging is `status`'s own, `_pause_of` in `status_runs.py`, made public and used by both. It takes a stored run with what is on record for it (Data Flow), and gives `run_file_unreadable` for one whose file could not be read before it calls `classify_pause`, which needs the file's facts. The first row that fits decides:

| The paused run | Listed | Command, on its machine |
|---|---|---|
| Another checkpoint (`awaits_human`, `interactive_checkpoint`, `loop_exhausted`, `usage_limit` and any other) | yes, with the kind | `cd <dir> && sq run --resume <run>`, or `sq runs prune <run>` for one he does not want |
| An agent's question with no text | yes | The same two |
| An agent's question recorded for this pause, in any state | no: `question`, `refused_resume` or Amoeba's own work | |
| An agent's question whose run file Amoeba cannot read | yes, with the problem | `cd <dir> && sq run --resume <run>`, or `sq runs prune <run>`. Not `handle-pause`, which needs the file |
| An agent's question in a prompt-only run | no: the agent driving it handles it | |
| An agent's question nothing recorded (`unhandled`) | yes | `cd <dir> && amoeba handle-pause <run>` |

A dismissed question's run stays paused in Squadron and is not listed, so dismissing clears it for good.

A claim that went stale and an answer not yet handed back are not entries. `status` shows both today under **Paused, not handled**; now they are in `waiting_work` (D1).

**Whose run it is** comes from the checkout on that machine, by `place_runs`' rules. A run in a project that is no member's is left out, as today. A run that cannot be placed is judged by the table above too, so one whose question is on record is not listed twice and dismissing clears it. When it is listed it has no member and one of these commands:

| Why | Command |
|---|---|
| No directory recorded, or the directory is gone | `sq runs prune <run>`, which shows what it would remove; `--yes` removes it |
| `cf` failed for it | `amoeba status`, which looks again |

**Why it stopped.** For a `BLOCKED` pause Squadron's listing gives the reason `checkpoint` and nothing more. The text is in the run file: in `completed_steps`, the step that `checkpoint.step` names, the `error` of its last entry in `action_results` with `awaits_human` true (checked 20261217 in Squadron 0.25.15's source and in a run file of 20261214). The gather already opens that file for each paused run. The new read is optional: a file without the field still gives the facts read today. `OpenRun` gains `stopped_because`, cut to 4 KB by `cut_to_bound`. For `awaits_human` it is that error, or null when the file has none; it is never the listing's `checkpoint`. For any other kind it is the listing's `reason`, which Squadron sends and `run_list.py` ignores today; `ListedRun`'s checkpoint gains it. The field may be absent, so reports stored before this slice still read. A null shows as "stop reason not recorded", unless the file could not be read, when the entry's `problem` says so instead.

### D3 — `status` shows the same entries, for its scope
Status: decided

`status` stores the calling machine's runs first, as today, so its entries include what is paused there now. It gains two keys, and each of its `machines` gains `waiting_work`:

- `needs_you`: the entries of the members in its scope, and every entry with no member. With no `--program` and from outside any member, it is every entry: the page's list.
- `needs_you_elsewhere`: how many entries it left out.

In the text, one section **Needs you** replaces **Waiting on you**, **Paused, not handled** and **Unplaced runs**. `Nothing needs you.` is printed when `needs_you` is empty. When entries were left out, the line after says `2 more in other programs: amoeba needs-you`. Then comes one line for each item of `waiting_work`, naming the run, the machine and when it last called, with the `amoeba dismiss` command that ends the wait.

The keys `waiting_on_pm`, `runs` and `unplaced_runs` stay. They say what state a member's runs are in, and agents read them. **Other runs** (`--all`) shows every run that has no entry.

`status`'s `notice` is also set whenever an entry is shown, because an entry's text was written by an agent.

### D4 — A page write is one transaction under the call lock
Status: decided

Each entry of `PAGE_CALLS` now says whether it writes.

| | A read | A write |
|---|---|---|
| Store | `open_for_reading` | The hub's ordinary opener |
| Lock | none | `CALL_ORDER`, then one `call_scope` |
| Caller | `act_as_owner` | The same |

The order of checks does not change, so a request with another site's `Origin` is refused before anything is read.

**The page must name the pause.** For `answer` and `dismiss`, `PAGE_CALLS` accepts only a document with `paused_at`, and refuses any other as `malformed_call`. Without it both act on the run's latest question, which may have changed since the page read it.

**Only what waits on him.** `answer` and `dismiss` accept a question in any state from a terminal, where `answer` also reopens a closed one. From the page, the handler first reads the question, in the write's own transaction, and goes on only when it is `waiting_on_pm`, or `answered` with a `refused` latest answer. Any other is refused as `not_waiting` (409), a new refusal code that only `/view/` sends, and nothing is written. So a page can write only to what its list shows.

**No kept result.** A machine's client repeats a call that got no reply, so the hub keeps the result. The page never repeats a write by itself. When no reply comes it says the answer may have been recorded, keeps the text, and the next read shows whether the entry is still there. Sent again by hand after it was recorded, it is refused as `not_waiting`.

### D5 — The owner writes an answer through a third door
Status: decided

`Transaction.owner_for(table)` gives the owner of an `ActingMachine` or an `ActingOwner`, and raises for neither. `add_pm_answer` uses it. `Transaction.acting` still raises for an owner, so an insert that needs a machine cannot be made from the page.

`record_answer` asks which machine is acting only to decide whether that machine can resume the run. For an owner there is none, so every answer is `waiting_on_machine`, or `not_delivered` when the machine was removed. `dismiss` inserts nothing and does not change.

`Door` gains `page`, recorded as the answer's `via` and shown by `decisions`. The hub's page handler sets it. `_parse_via`, which accepts any `Door` today, is narrowed to a named set of the doors a machine may send, `cli` and `mcp`, and refuses any other as `malformed_call`. So a record that says `page` came from a sign-in.

### D6 — The report is work the machine claims
Status: decided

It is due when the newer of the machine's last report and its last claim is `machine_report_seconds` old or older, on the hub's clock, or when there is neither. `work_waiting` gains this check: one read by key.

`claim_work` hands it out as one more kind of item, after the others, and sets `machines.report_claim_id` and `report_claimed_at` in the same transaction. Calls run one at a time, so of several sessions one gets it. If the child fails or is killed, the report is due again one interval after the claim. There is no second limit to set.

The step `machine_report` takes the claim id. It stores the report only when that is still the machine's claim, and otherwise answers `superseded`. Storing a report clears the claim id, and `status` storing one does too, so a slow child never replaces newer runs.

`machine_report_seconds` is a whole number from 180 to 86400, required in the `config.yaml` of a hub and of a machine with no hub. The starter has 180. A joined machine needs none: the hub decides when a report is due, and a joined machine's commands do not load their own `config.yaml` (as 381, D8). The lowest value is above the longest a report can take, 176 seconds. That holds because the child's gather differs from `status`'s: it looks up no caller's project, and starts the listing and `open_runs` together. A test works the figure out from the constants. On the PM's laptop the listing took 0.9 seconds and each lookup 0.1 (20261217).

A detached child and not the session's own thread, because that thread is the one that would start a resume, and a slow `cf` would hold an answer back.

**Failures.** When `sq` gives no listing, the child sends the document `status` has for that, which holds only the problem. The hub keeps the last good report and its time, and puts the problem's text in `machines.report_problem`, which the list shows as that machine's `runs_problem`. The next good report clears it. The child's output goes to one fixed pair of files under `<logs>/report-machine/`, removed before each start, because 480 starts a day would otherwise leave thousands of files.

Any command on the machine runs the after-step too, so a machine with no session still reports when someone uses Amoeba there. A joined machine where no session is open and no command runs does not report: nothing of Amoeba's runs there to ask. A run that pauses there with no hook command is listed at that machine's next session or command, and until then the list shows the age of its last report.

### D7 — A report closes what is over
Status: decided

Today only `status` and `handle-pause` close a question whose run has moved on. On the page such a question would wait for ever if nobody ran either on its machine. So the step, after storing a report, judges that machine's open questions as `status` does, for every member. `sweep_scope` opens its own transaction, which a step cannot, so the part of it that gives each question its run's fate becomes a function both call, and the step passes the result to `judge_in`.

It judges only questions last changed before the report was claimed. The runs were read after the claim, so a question recorded while they were being read is never closed by a listing from before its pause. Both times are the hub's.

`status` lists the closures its own call made. A closure made by a report is in `decisions` or in the question's record, as one made by `handle-pause` is. 384 lists both.

### D8 — `amoeba view` on a machine with no hub does that machine's work
Status: decided

With no hub, work is found by a session's tick or a command. If the page is all that is running, an answer given on it would wait, and the runs would never be read again. So while it serves, `amoeba view` runs the after-step every `notify_poll_seconds`, one at a time, in its own thread and on its own store. It is what a session does. On a hub the page does none of this, because the hub has no runs.

What it starts is detached, as after any command. Ctrl-C stops the page and leaves a resumed run going.

### D9 — The door version is 9
Status: decided

`status` gains keys, `claim_work` a kind of item, and `decisions` a door an older client refuses. The hub is upgraded first, with `amoeba hub init`, which adds the config key. Then each machine, and its open sessions are restarted. The operator walkthrough says what happens in between.

## Implementation Details

### API Contracts

**`amoeba needs-you [-j]`**, exit 0, or 1 for a malformed request. The tool takes no arguments and has the same result.

| Key | Value |
|---|---|
| `outcome`, `rejection`, `problems` | `listed`, or `rejected` with `malformed` |
| `notice` | The quoted-data notice, when there is an entry |
| `entries` | Below |
| `machines` | Each machine that can call, by name: `name`, `last_called_at`, `runs_reported_at` (null when never), `runs_problem` (why paused runs may be missing from the list: a stored report that cannot be read, why the last one gave no runs, or how many paused runs a report cut at its size limit left out), `waiting_work` (each with `run_id`, `paused_at`, `member`, `kind`, which is `answer` or `question`, `since`, and `commands`: `amoeba dismiss`, from any joined machine) |

Each entry:

| Key | Value |
|---|---|
| `kind`, `since` | D1. `since` is null for a run whose listing gave no time |
| `member`, `programs` | `{id, name}` or null; every program it is in |
| `machine` | Its name; `machines` says when it last called and reported |
| `text` | The question, the session's line, or why the run stopped; null when there is none |
| `commands` | What clears it from a terminal, ready to copy; empty for a session, which is answered in its own window |
| `run_on` | The machine the commands must run on; null when any joined machine will do |
| `run` | Null for a session. Otherwise `run_id`, `paused_at`, `directory`, and what applies: `slice_label`, `waiting_reason`, `waiting_detail`, `answer` and `resume_detail` (a refused resume), `pipeline` and `checkpoint_kind` (a paused run), `problem` |
| `session` | For a session: `session_id`, `client`, `directory`, which with `machine` name the window to answer in. The text says `answer it in that session: claude-code on laptop, <directory>`. Otherwise null |

A question's commands are `amoeba answer` and `amoeba dismiss` with its key. A refused resume's is `amoeba handle-pause` in its checkout, on its machine; the page also offers `answer` and `dismiss` for it, which both operations already accept.

**The page's writes** return the operations' own results: `AnswerRecorded`, whose `claim` is always null here, and `DismissResult`.

**Claimed work and the step**

| Name | Shape |
|---|---|
| `ReportMachineItem` | `kind: "report_machine"`, `claim_id` |
| `machine_report` request | `claim_id`, `runs` (the document `status` sends) |
| `machine_report` reply | `stored` or `superseded` |

The step writes, keeps no result (a repeat is `superseded`, which is harmless) and needs the config. So its name is in `STEP_CALLS` and not in `WRITING_STEPS`. The reply is `stored` for a document that holds only a problem too.

### Database / Storage Schema

Migration `022_page_answers_and_reports.sql`:

- **`answers` is rebuilt** to add `page` to the list `via` is checked against. SQLite cannot change a `CHECK` in place, and a second column for one value would split one fact in two. It follows the procedure of `003`, `008` and `013`: every column and its owner trigger are carried over, the trigger made last. It also carries the table's `sqlite_sequence` value over, so an answer number is never given twice, even after `amoeba hub empty`. Tried on a copy of the table's shape, 20261217.
- **`machines`** gains `report_claim_id`, `report_claimed_at` and `report_problem`, text or null. All go with the machine's row.

No table is added, so `STORE_TABLES` does not change. The hub takes its usual backup before migrating, and `scripts/update_live.py` takes one on a machine with no hub.

### UI Specifications

The address `/view/#/needs-you` is added to 382's list. The header links to it. The page still opens on the board. How it looks is the page's own.

- **The two forms** are one piece, used for questions and refused resumes here and for waiting questions on a session's page, where they replace 382's command. After an answer, the page gives its number and the `amoeba retract` command that undoes it.
- **Dismiss** opens a required reason, so it takes two presses.
- **Text being typed** belongs to its run and pause. A new read neither clears it nor moves the focus.
- All text from the store is shown as text. On a phone's width each entry stacks, and a command wraps.

The fixture set `full` gains an entry of every kind and both writes' replies, and the development server on fixtures answers a write with them.

## Integration Points

### Provides to Other Slices

- **Page writes, `owner_for` and `Door.PAGE`** (384, 386): a write is one more entry in `PAGE_CALLS`.
- **The machine report** (385): the same command also sends the rules files, in a step of its own.
- **The list** (386): the undelivered message is one more kind.
- **Closures by a report, and answers by the page** (384): both are in the records it reads.

### Consumes from Other Slices

- 381's reports. An approved permission prompt can leave a session `waiting` until its next report (381, D5), and the entry shows its age.
- Squadron's run file, schema 5. If the field `BLOCKED` text comes from moves, the entry says the stop reason is not recorded, and still gives the command.

## Success Criteria

### Functional Requirements

- An entry of each kind appears from a fixture, names its machine and member, and goes when it is cleared as it says.
- A question answered on the page resumes its run on the fixture machine that holds it. The page names that machine and when it last called, and `decisions` gives the door as `page`.
- A question dismissed on the page is closed with its reason, and its run does not come back as a paused run.
- A run that pauses on a machine with a session open, or `amoeba view` running with no hub, where nobody runs `status`, is listed within `machine_report_seconds` and the time of one report. With five sessions ticking there, the runs are read and sent once.
- A run paused on a `BLOCKED:` line is listed with that line's text and `sq run --resume`.
- `status` from outside any member, `amoeba needs-you` and the page list the same entries.

### Technical Requirements

- A write with another site's `Origin`, or with none, is refused, and the store is unchanged. So is one with no cookie.
- 380's walk of everything a sign-in is refused passes with `needs_you`, `answer` and `dismiss` added to what it reaches.
- Migrating a store at schema 21 keeps every answer, its number and its references, and the next answer's number is above every number given before.
- 382's load case, with each page also reading `needs_you` as often as a page does (every five seconds; every second overran CI's machines, #59), two machines' reports at the document's size limit, and a report arriving from each every five seconds, far more often than the interval allows, keeps every tick within `MAX_TICK_SECONDS` and every gap within `MAX_GAP_SECONDS`.
- The tests that pin what changes are updated with it:
  - `tests/wire/test_protocol.py` and `tests/wire/test_times.py`: the operation, the step, the refusal code, the door version.
  - `tests/cli/test_parser_names.py`, `tests/mcp_server/test_tools.py` and `tests/operations/test_served.py`: the operation in their lists.
  - `tests/test_contract_docs.py`, `tests/user_configs.py`, `tests/config/test_user_config.py` and `tests/mcp_server/presence_rig.py`: the columns and the config key.
  - `tests/operations/work_support.py`, and through it `test_work_waiting.py` and `test_claim_work.py`; and `tests/hub/test_session_calls.py`: each rig stores a fresh report for its machine and sets `machine_report_seconds` to its highest value, so the report stays not due while a test moves its clock, and the present assertions hold. A due report sets the flag even when every other kind is held off, and has cases of its own.
  - `tests/load/test_door_steps_load.py` and `tests/operations/test_step_machinery.py`: the new step, timed and registered.
  - `tests/cli/render/test_waiting.py` and the other tests of `status`'s text: the **Needs you** section.
  - `tests/test_json_unchanged_269.py`: `_expected` adds the new keys, with the entries the baseline's paused and unplaced runs give, written out in the test. The captured files are not edited.
- Format, lint, typecheck and tests pass for Python and for the page.

### Integration Requirements

- 384 and 386 can add a page write with no change to how a request is checked.
- 385 can add a second step to the report's command, and a second reason for the report to be due, with no change to who claims it or who sends it.

### Verification Walkthrough

Run on 20261225 on one Mac (`sq` 0.26.2), with a throwaway home and never the live hub. The outputs are from that run, with the temporary directories shortened to `$AMOEBA_HOME` and `$FIXTURE`. A Playwright script pressed the buttons of steps 1 to 6; a person can press them. Step 2 makes one cheap model call and step 5 another, because Squadron has no pause without one.

**Before you start:** the list shows every paused run of this computer's own Squadron whose directory is gone, with no member. That run had five old `replay-...` entries beside the demo's. They are real, and `sq runs prune <id>` without `--yes` only previews.

1. **Every kind, on fixtures.**

   ```bash
   cd page && pnpm install && pnpm dev:fixtures
   ```

   Open the address it prints (`http://localhost:5173/view/`) and press "Needs you". Seen, in this order: three questions, a waiting session, a refused answer, two paused runs (one on a `BLOCKED:` line, one whose directory is gone), then three machines with their reports. Answer the first question and press "Send answer". The outcome takes the form's place in the entry:

   ```
   Recorded as answer 43, but it cannot be handed over: the machine the run was on was removed, so the answer cannot be delivered.
   Later questions may be answered from it. To stop that, run on any machine: amoeba retract 43
   ```

   At 390 pixels wide the page's `scrollWidth` is 390. Stop the server with Ctrl-C.

2. **A run nobody handled.** From the repo root:

   ```bash
   (cd page && pnpm build)
   export REPO=$PWD AMOEBA_HOME=$(mktemp -d) FIXTURE=$(mktemp -d)/needs-fixture RUN=needs-you-demo
   uv run amoeba init
   mkdir -p "$FIXTURE/project-documents/user/architecture" && cd "$FIXTURE" && git init -q
   cf init --lite --name needs-fixture
   echo '"pipeline.on_pause_command" = "true"' > .squadron.toml   # no hook here, on resume either
   printf -- '---\ndocType: architecture\n---\n\n# Fixture\n' \
     > project-documents/user/architecture/100-arch.fixture.md
   "$REPO/.venv/bin/amoeba" add
   sq run "$REPO/tests/live/pause/asks_unsettled_question.yaml" 100 -p model=haiku \
     --no-pause-hook --run-id "$RUN"
   "$REPO/.venv/bin/amoeba" view          # --no-open prints the link and opens nothing
   ```

   `init` writes the hooks to `$AMOEBA_HOME/claude-settings.json`, not to the real settings. The run ends with `Agent is waiting for an answer: Should the project's logo use teal or amber?` (the model words it). Press "Needs you" on the page. The run was listed at 16:37:56 for a page opened at 16:35:05, 2 minutes 51 seconds later; it is never much over three minutes:

   ```
   paused run
   needs-fixture
   on local
   3m ago
   Should the project's logo use teal or amber?
   stopped at: agent_question
   pipeline: asks_unsettled_question
   Run on local:
   cd $FIXTURE && amoeba handle-pause needs-you-demo
   ```

   Nobody ran `status`: `amoeba view` claimed the report. (`amoeba add` claimed the first one, before the run paused.)

3. **A question.** In a second terminal with the same four variables, run the command the page shows, with this checkout's `amoeba`:

   ```
   $ cd "$FIXTURE" && "$REPO/.venv/bin/amoeba" handle-pause "$RUN"
   waiting_on_pm: sources_unreadable: `git log -1 --format=%H main` exited 128: fatal: ambiguous argum…
   ```

   The reason is the fixture's: its repo has no commit. The entry is a question, first in the list, at the page's next read.

4. **The same from the terminal.**

   ```
   $ "$REPO/.venv/bin/amoeba" needs-you
   Needs you: every program
     question · needs-fixture · on local · <1m · needs-you-demo
       Should the project's logo use teal or amber?
       reason: sources_unreadable: `git log -1 --format=%H main` exited 128: fatal: ambiguous argument…
       run on any machine:
         amoeba answer needs-you-demo --paused-at 2026-12-25T23:34:52.535623+00:00 --text "<your answer>"
         amoeba dismiss needs-you-demo --paused-at 2026-12-25T23:34:52.535623+00:00 --reason "<why it is closed>"
   ```

   `"$REPO/.venv/bin/amoeba" status` shows the same entries under `Needs you: program needs-fixture`, run from the repo root, which this store does not know.

5. **Answer it on the page.** Type `teal` and press "Send answer". Seen: `Recorded as answer 1. local hands it to the run at its next call.`, then the retract command. Press "Close" and the entry is gone. `"$REPO/.venv/bin/amoeba" decisions -j` has:

   ```
   "answered_by": "pm", "via": "page", "answer": "teal",
   "resume": {"outcome": "resumed", "detail": null, "at": "2026-12-25T23:38:17.829328Z"}
   ```

   The answer was recorded at 23:38:10, so the run had taken it 7 seconds later, through `amoeba view` alone. `sq runs list` can already show `paused` again: the fixture asks its question once more, here at 23:38:18.

6. **Dismiss.** That second pause was listed as a paused run at the next report (16:41:08). Run step 3's command again, press "Dismiss…" on the question, give a reason and press "Dismiss the question". Seen: `Dismissed. The run stays paused in Squadron.` The question is `closed`, `dismissed`, with the reason. The next report (16:44:12) still held the paused run, and the page did not list it again.

7. **Two machines, and what is refused.** In a terminal where `AMOEBA_HOME` is not set:

   ```
   $ cd "$REPO" && uv run pytest tests/browser -k needs_you
   7 passed, 21 deselected
   ```

   On the two-machine fixture it answers on the page a question whose run is on the other machine, sees that machine resume it, lists a `BLOCKED` run from a recorded listing and run file, and is refused a write with another site's `Origin`, and with none.

8. **Clean up.** Press Ctrl-C in the first terminal, then there:

   ```bash
   sq runs prune "$RUN" --yes && sq runs list --all | grep -c "$RUN"   # Removed 1 run(s). then 0
   cd "$REPO" && cf project rm needs-fixture --yes                      # Project 'needs-fixture' removed.
   rm -r "$AMOEBA_HOME" "$(dirname "$FIXTURE")"
   ```

   With no terminal to confirm on, `cf project rm` without `--yes` removes nothing. Afterwards `sq runs list --all` and `cf project list` were as before step 1, no process was left, and the config and the store under `~/.config/amoeba` and `~/.local/state/amoeba` had the same checksums.

### Test Cases

- A question recorded while the machine's runs are being read: the report does not close it.
- A question whose run was resumed by hand in Squadron: closed by the next report, with no `status`.
- A pause whose hook records its question just after the report: listed as a question only.
- A refused resume answered again on the page: the entry goes, and comes back with the new reason if it is refused again.
- A refused resume dismissed on the page: the question closes and the answer is `not_delivered`.
- An answer recorded for a machine that is off: no entry, and in that machine's `waiting_work` until it calls. A claim that went stale there: the same.
- An answer from the page while the run's machine is asleep: recorded, and resumed at its first call.
- The run paused again after the page read it, and no report has closed the old question: the answer goes to the pause the page showed and is `not_delivered`.
- A page answer or dismissal of a dismissed, run-gone, held, claimed or already resumed question: `not_waiting`, nothing written. The same `answer` from a terminal: as today.
- A page answer with no `paused_at`: `malformed_call`, nothing recorded.
- A machine sends `via: page`: `malformed_call`.
- The same question answered in two tabs: the first is recorded, the second is `not_waiting`.
- No reply to a write in 15 seconds: the page says it may have been recorded, keeps the text, and sends nothing again by itself.
- A write refused, or the sign-in ended: the page says why and keeps the text.
- The entry goes while he is typing: the page says it no longer waits, and keeps the text until he closes it.
- A write recorded: its outcome stays on the page until closed, though the entry goes. For a removed machine it says the answer cannot be handed over.
- No entries, and a machine that never reported or whose report cannot be read: the page names that machine.
- The child is killed while reading: the report is due again one interval after the claim.
- `status` stores the runs while a child is reading them: the child's report is `superseded`.
- `sq` is missing or fails: the last report stays with its age, the list names the machine and the problem, and the next good report clears it.
- A run resumed by hand while its answer waits for a machine that is off: that machine's first call records the answer `not_delivered`, and it leaves `waiting_work`.
- A paused agent question whose run file cannot be read, beside other entries: it is listed with the problem, and so are the others.
- A run file captured from a real `awaits_human` pause: the entry's text is that action's error. The same file with the error taken out: "stop reason not recorded".
- A `BLOCKED` run whose run file cannot be read: the problem is shown, not "stop reason not recorded".
- More than five items of work are waiting: the report is handed out by a later claim.
- The machine has never reported: its report is due at its first call.
- A stored report from before this slice: it reads, and its entries show the listing's facts with no reason.
- A stored report that cannot be read: `runs_problem` names it, and the other machines' entries still show.
- The same run directory on two machines: each run is placed by its own machine's checkouts.
- A paused run in a project that is no member's: not listed. One whose directory is gone: listed with no member.
- A prompt-only run paused on its agent's question: not listed.
- A checkpoint kind this Amoeba does not know: listed, with Squadron's word for it.
- A `waiting` session of a removed member: not listed.
- A session in no program: in `needs-you`, and in `status` from outside any member.
- `status` in one program while another has entries: `Nothing needs you.` and the count elsewhere.
- A question, a line and a blocker that hold markup: shown as text. A run directory with a space or a quote: the command is quoted.
- The store is emptied with `hub empty` and then migrated: the next answer's number is still new.
- `machine_report_seconds` is missing: commands that read the config name it. `hub init` and `init` add it.
- `amoeba hub rm` on a machine: its paused runs and questions leave the list.
- No hub, only `amoeba view` running: an answer resumes its run. Ctrl-C ends the command and leaves that run going.

## Risk Assessment

### Technical Risks

- **An answer from the page becomes precedent.** A wrong press is applied to later questions.
- **A report now closes questions with nobody watching.** A wrong closure would hide something from the PM.

### Mitigation Strategies

- The page names the pause in each write, shows the question beside the box, and after each answer gives the command that stops it being precedent.
- The report uses the judging `status` already uses, leaves alone what changed after its claim, and closes a missing run only when its run file is gone too. `answer` from a terminal reopens a closed question.

## Implementation Notes

### Development Approach

Suggested order, each step leaving everything working:

1. Migration `022`, `owner_for`, the third door with `_parse_via` narrowed, and the config key.
2. `stopped_because`, the gather without a caller, then the work item, the command and the step, with the closing.
3. `needs_you`: the reads, D2's table, the commands, the registration and the text.
4. `status` on the same entries, and the door version.
5. Page writes in `PAGE_CALLS`, then the after-step in `amoeba view`.
6. The page: the list, the forms, then the session's page.
7. Browser tests, the load case, a live test on `asks_unsettled_question.yaml`, and the documents.

Step 6 needs only the shapes in this document, so it can be built beside 1 to 5. The live test prunes its runs and removes its project and home.

### Operator walkthrough

Stepped through as the PM.

| Moment | What happens | Way on |
|---|---|---|
| Upgrade | Hub first (`amoeba hub init` adds the key, the start migrates), then each machine, then restart its sessions | A machine upgraded first is told the hub is the one to upgrade |
| Between the hub's upgrade and a machine's | Every call from that machine is refused: ticks, `inbox`, `answer`, resumes. Its sessions show as behind, and its runs as last reported. An answer given on the page for a run there is recorded | Upgrade it and restart its sessions; the answer is then delivered |
| Upgrade, no hub | Until `machine_report_seconds` is in `config.yaml`, commands that read it fail and name it | `amoeba init` adds it |
| A run asks something | It is in the list, with its machine | Answer or dismiss it on the page |
| He answers for a machine that is asleep | Recorded; it stays in the list's `waiting_work` for that machine, with when it last called | It resumes at that machine's first call. If it never returns: `amoeba dismiss`, or `amoeba hub rm` |
| The resume is refused | Back in the list with the reason | Answer again, dismiss, or run the command there |
| A run stopped on `BLOCKED` | Its text and the resume command | Do what it names, then run the command; the next report clears it |
| He ran the command and the entry is still there | The list is as old as that machine's report, which is shown | Wait for the next one, or run `amoeba status` there, which is the way when no session is open on that machine |
| A machine is off | Its runs stay, as last reported, with a growing age | `amoeba hub rm` if it is gone for good |
| An old paused run he does not want | Its entry stays while Squadron lists it | `sq runs prune <run> --yes` there |
| A wrong answer | On record as precedent | `amoeba retract <number>`, which the page shows |
| The reports fail on one machine | Its age grows on the page, with the problem when `sq` gave one | Fix `sq` or `cf` there |
| Going back a version | The older release refuses the migrated store and the new key | On a hub, `docs/hub-setup.md`, "Go back a version": restore the backup and delete `machine_report_seconds`. With no hub, `scripts/update_live.py restore`. Answers given since the backup are lost, as that section says |

One dead end found and closed: a question on a machine where nobody ran `status` would have stayed in the list after its run moved on (D7).
