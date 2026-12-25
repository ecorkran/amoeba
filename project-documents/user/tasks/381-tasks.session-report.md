---
docType: tasks
slice: session-report
project: amoeba
lld: user/slices/381-slice.session-report.md
dependencies:
- 380
projectState: Slices 260 to 271 merged to main. Slice 380 (browser door) is designed
  and broken into tasks but not built; this slice starts after it is merged. On main
  today the store is at schema 18 and `DOOR_VERSION` is 7; after 380 the store is
  at 19, the door version is still 7, there are 21 steps and 25 tables.
dateCreated: 20261220
dateUpdated: 20261224
status: complete
turns: 33
promptTokens: 2812785
cachedTokens: 2687380
cacheWriteTokens: 125345
completionTokens: 31404
durationSeconds: 272.2
costUsd: 2.168883
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 2.1688833999999995
    completionTokens: 31404
---

# Tasks: session-report (slice 381)

## Context Summary

- Working on slice 381: each live session reports `working`, `waiting` or `idle` with one line. Agents report with the MCP tool `report_state`; in Claude Code, Amoeba's hooks report at each turn's start and end, around a question dialog and at a permission prompt. `status`, `list sessions` and 380's page show the state and its age.
- **Precondition.** Slice 380 is merged to `main` (its migration `019`, `list sessions`, `page/`, fixtures and browser tests). Check with `git log main --oneline | grep -i "complete slice 380"` and `ls src/amoeba/store/schema/019_*`. If 380 is not merged, write `BLOCKED: slice 380 is not merged` here and stop.
- The design (D1 to D10, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough, Operator walkthrough) is the reference; tasks point at it and do not repeat it.
- Branch `381-slice.session-report` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slices: 382 (the board), 383 (what needs the PM), 384 (the activity list), which read this record.

Code facts checked on 20261220 against `main` and the 380 task file. Source paths are under `src/amoeba/`.

- Every name in the design's Interfaces Required exists: `steps_for` (`wiring_door.py`), `TICK_TIMES` (`wire/times.py`), `hands_off` (`operations/stand_in.py`), `append_day_line` and `recent_lines` (`cli/day_log.py`), `PresenceState` with `session_id`, `member_id`, `off_reason` and the `resolved` event set at the first tick's end, and `ToolPresence` with `state` and `clock` only (`mcp/presence.py`).
- `closing_message`, `judge` and `run_stand_in` are in `cli/stand_in_command.py`. `run_stand_in()` takes no parameters today; `tests/cli/test_stand_in_command.py` calls it bare. `CHILD_ENV_VAR` is `AMOEBA_STAND_IN_CHILD` (`operations/stand_in.py`).
- `cli/record_said_command.py` is the model for `report-turn`: `register_record_said` (`listed=False`, `cli_only=RECORD_SAID_COMMAND`), dispatched in `cli/main.py`, named in `CLI_ONLY_COMMANDS` (`cli/wake_command.py`); `run_record_said(..., spawner=start_child, ...)`; `_reason` (operational error text, else class name); `start_child` (`operations/processes.py`) refuses a log file that already exists, so each child gets a fresh pair of log paths.
- `cli/claude_hooks.py` (182 lines): `WANTED_ENTRIES` maps an event to one entry; `RETIRED_EVENTS = ("PreToolUse",)`; `_AMOEBA_COMMAND` matches `stand-in`, `record-said` and `amoeba-start-gate`; `wanted_commands`, `_changed` and `stale_events` read one entry per event.
- `cli/commands.py` has `warn_stale_hooks` and `warn_unrecorded_said`, both called by `status` after it prints.
- `SESSION_CALLS = frozenset({SESSION_TICK.name, SESSION_END.name})` (`hub/call_sessions.py`); `write_behind_session` is in `operations/steps/session.py`. `SessionTickRequest` is built in `mcp/tick.py` `_request` and in `tests/load/door_load_support.py`, `tests/hub/test_session_calls.py`, `test_sessions_versions.py`, `test_door_steps.py`, `test_sessions_clock.py` and `tests/mcp_server/test_server_main.py`.
- `sessions` holds `machine_id`; `_SESSION_COLUMNS` and `UPSERT_SESSION` are in `store/sql_sessions.py`; `Session` (`store/models.py`) ends with `door_version`. `LIVE_SESSION` is the one live rule.
- `read_member_sessions` and `_entry` are in `operations/status_sessions.py` (380 renames `_entry` to `session_entry`, shared by `list_sessions`). `SessionEntry` is in `operations/status_models.py`; `status` sets `notice=QUOTED_DATA_NOTICE` through `_shows_others_text` (`operations/status.py`).
- `message_sweep.sweep` and `sweep_due` (`store/message_sweep.py`) prune notes and wakes; the sweep runs in `operations/message_sweep.py`, `steps/begin.py` and four writing operations.
- `tests/mcp_server/test_stdio_smoke.py` and `tests/live/mcp/test_mcp_walkthrough_live.py` assert the published tools equal `OperationName`. `ToolPresence(...)` is built in `mcp/server.py`, `tests/load/test_presence_load.py`, `tests/mcp_server/presence_rig.py` and `test_presence_serving.py`.
- `tests/wire/test_protocol.py` pins the step count (19 on main, 21 after 380); `tests/wire/test_times.py` the door version. `tests/store/schema_17.py` exists; 380 adds `schema_18.py`.
- No captured hook input or `ps` output exists in `tests/`. Claude Code on this Mac is 2.1.351 (the design read 2.1.325). The hub host (`ssh 192.168.1.70`) is Linux.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed type, signature or field, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. The tests named in the design's Technical Requirements are examples, not the whole list.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.
- **SQL** composes from module constants only; values bind with `?`.
- **No line in a log or a command line.** No log file, stderr line or process argument holds a report's line or the user's words (D3).
- **Processes.** A test that starts a process uses `contained_popen` (`tests/process_containment.py`) and ends it, pass or fail. Live tests remove the sessions, project folders, homes and Claude Code project directories they made. A Claude Code project directory is removed only when it is the one folder found to hold the session's `<session_id>.jsonl` (as `tests/live/said/harness.py` looks it up by id) or the one named from the session's working directory; nothing under `~/.claude/projects` is removed by a name pattern.
- New files stay under 300 lines and functions around 50.

---

## 1. Captured input and the schema-19 fixture (effort 2)

- [x] **1.1 Hook input** (`tests/fixtures/hooks/`)
  - Note: captured from 2.1.357. Its trust screen and its manual-mode footer are new, so `tests/live/channels/harness.py` learned both. Sessions now start in auto mode, which asks for no permission, so the permission prompt was captured in a second session with `--permission-mode default`. The captures match D5.
  - [x] In a throwaway `AMOEBA_HOME` and checkout, write a settings file whose hooks on `UserPromptSubmit`, `PreToolUse` and `PostToolUse` (matcher `AskUserQuestion`), `Notification` (no matcher), `Stop` and `StopFailure` each run a script that copies stdin to a new file. Drive an interactive session with the pseudo-terminal harness of `tests/live/channels` (`--settings` that file, `--setting-sources project`): one prompt, one question dialog answered, one Bash command that needs permission left open more than ten seconds, then a dialog left open more than ten seconds
  - [x] Keep one file per event and notification type: `user_prompt_submit.json`, `pre_tool_use_ask.json`, `post_tool_use_ask.json`, `notification_permission_prompt.json`, `notification_dialog.json` (the notification for an open dialog, D5), `notification_idle_prompt.json` (or another type that is not `permission_prompt`), `stop.json`. Replace paths under the real home with `/home/user/...`. Write the Claude Code version in `tests/fixtures/hooks/README.md`
  - [x] `StopFailure` cannot be provoked on demand: build `stop_failure.json` from the shape in Claude Code's hooks documentation (context7 or the documentation page), and say so in the README
  - [x] If a capture differs from what D5 says (the question's path, the notification types), follow the capture and update D5
  - [x] Remove the throwaway home and checkout, and the one `~/.claude/projects/` folder of the captured session, found by its session id as the rule above says
    - Verified: `cf project list` holds no fixture project, and `~/.claude/projects` no folder of a capture checkout
- [x] **1.2 `ps` output** (`tests/fixtures/ps/`)
  - Note: the fixtures keep the chain and a few system processes; the rest of each machine's process list is left out, because the repo is public. Linux prints `bash` for a login shell, not `-bash`; the README says so and `-bash` is covered by a unit test.
  - [x] macOS: from a Bash tool call inside a Claude Code session, run `ps -axo pid=,ppid=,comm=` through `/bin/sh -c` under `uv run --no-project`, so the chain holds `sh`, `uv`, `-zsh` or `zsh`, and `claude`. Save the output and the pid the walk starts from (the `ps` process's parent)
  - [x] Linux: the same on the hub host over `ssh 192.168.1.70` (read only), where the chain is `sshd`, `-bash`, `uv`, `sh`. No Claude Code runs there, so `sshd` is the nearest process that is not a starter and stands in for the client: the test expects its pid. Note in `tests/fixtures/ps/README.md` which names each chain holds and which pid is expected. Without ssh access to that host, write `BLOCKED: no access to the hub host for the Linux ps capture` under this task and stop
  - [x] A third fixture, edited from the macOS one: a `claude` whose shell started a second `claude` (D2, "Only the nearest")
- [x] **1.3 `tests/store/schema_19.py`**, modeled on 380's `schema_18.py`: migrate with the list cut at 19, then insert by plain SQL one program, a member with a membership, two live sessions on two machines, one `said_records` row and one `view_codes` row
  - [x] Success: a short test in a new `tests/store/test_schema_19_fixture.py` asserts the stamp is 19 and `PRAGMA foreign_key_check` is empty

## 2. The table, its store functions and its pruning (D9, Database / Storage Schema; effort 3)

- [x] **2.1 Vocabulary** (`store/vocabulary.py`): `SessionState` (`working`, `waiting`, `idle`) and `ReportSource` (`agent`, `hook`), each a `StrEnum`
- [x] **2.2 Migration `020_session_reports.sql`** (`store/schema/`)
  - [x] `ls src/amoeba/store/schema`: the last file is `019_*`. If `020` is taken, use the next number everywhere the design names it, and update the design
  - [x] The table as the design's, with `CHECK`s listing every value of `SessionState` and `ReportSource`, `owner_id` referencing `owners`, a trigger `session_reports_owner_required` as `said_records_owner_required` is, and the indexes (`session_id`, `report_id`) and (`reported_at`). No foreign key to `sessions` (D9). `ALTER TABLE sessions ADD COLUMN client_process INTEGER`. Only adds. `EXPECTED_SCHEMA_VERSION` 20
  - [x] A test reads each `CHECK`'s values from the schema and compares them with the enums, so the two cannot drift
- [x] **2.3 Table lists** (`store/adoption.py`): `session_reports` as `TableKind.HUB_EMPTIED` in `STORE_TABLES` and in `COPY_RUNTIME_TABLES`. Pins: 26 tables in `tests/store/test_store_tables.py` and `tests/test_contract_docs.py`, the emptied set, the `TABLES` set of `tests/store/test_schema.py`, the column lists of `tests/store/test_schema_holds_no_mirrored_state.py`
- [x] **2.4 `store/sql_session_reports.py` and `store/session_reports.py`**
  - [x] `add_report(transaction, ...)`: one row, owner from `transaction.acting("session_reports")`, the hub's time, `member_id` from the session's row and `machine` the acting machine's name (D9)
  - [x] `newest_reports(transaction, session_ids) -> dict[str, SessionReport]`: the newest row of each given session, by the (`session_id`, `report_id`) index. `highest_hook_order(transaction, session_id) -> int | None`
  - [x] `prune_reports(transaction, cutoff)` and `reports_due(transaction, cutoff) -> bool`: rows older than `cutoff`, except a session's newest row while that session still has a row in `sessions`. Both start from the `reported_at` index (D9)
  - [x] `SessionReport` frozen dataclass in `store/models.py`
- [x] **2.5 Pruning** (`store/message_sweep.py`): `sweep` calls `prune_reports`; `sweep_due` is true also when `reports_due`. The module docstring names the reports
- [x] **2.6 Tests**
  - Note: `sessions.member_id` references `members`, a record, so a hub cannot hold a session and no records; the adoption test has reports alone. `test_migration_017.py` and `test_migration_019.py` allow for the new table and column.
  - [x] `test_migration_020.py`: the schema-19 store opens at 20 with every other row unchanged (compare a dump of each table), `session_reports` empty, `client_process` null on both sessions, `foreign_key_check` empty; an insert with no `owner_id`, a bad `state` and a bad `source` are refused
  - [x] `tests/hub/test_schema_19_start.py`, modeled on 380's `test_schema_18_start.py`: a hub on a schema-19 store starts, with a backup for 19 under `pre-migration/`
  - [x] `tests/store/test_session_reports.py`: newest per session; a live session whose only report is older than `prune_after_days` keeps it, and once its `sessions` row is gone the sweep deletes it (Test Case); an old row of a session with a newer row is deleted; `sweep_due` is true when only reports are due; a row read back holds the session's member and its machine's name, and still does after the session's row is gone
  - [x] `tests/store/seed_all.py` seeds one report. `tests/hub/test_hub_empty.py`: `hub empty` clears it. `tests/hub/test_adopt.py`: a hub with sessions and their reports but no records accepts an adoption, and a laptop's reports are not carried over (Test Case)
  - [x] `amoeba hub rm` of a machine: its sessions go, its reports stay until pruned (Test Case)
  - [x] `docs/store-contract.md`: the table, each column under "Why each column exists", `sessions.client_process`, `020` in the migration list and 20 as the highest; `test_contract_docs.py` passes
  - [x] Success: checks pass
    - Verified: on the finished branch the whole suite passes (7,652 tests), with `ruff` and `pyright` clean

**Commit**: `feat: add the session_reports table`

## 3. The client process and the tick (D2, D10; effort 3)

- [x] **3.1 `operations/client_process.py`**
  - [x] `STARTER_PROGRAMS` (`sh`, `bash`, `dash`, `zsh`, `fish`, `uv`) and `PS_TIMEOUT_SECONDS` (2) as named constants
  - [x] `parse_ps(text) -> dict[int, tuple[int, str]]`: pid to parent and name; a `comm` path keeps its last part, a leading `-` is dropped; lines that do not parse are skipped
  - [x] `nearest_client(table, start_pid) -> int | None`: from `start_pid`'s parent upward, the first process whose name is not in `STARTER_PROGRAMS`; `None` when the walk leaves the table or reaches pid 1
  - [x] `find_client_process(runner=subprocess.run) -> int | ClientProcessMissing`: one `ps -axo pid=,ppid=,comm=` with the timeout, starting from `os.getpid()`; a failure, a timeout or no client is a `ClientProcessMissing` with its reason
- [x] **3.2 Tests** (`tests/operations/test_client_process.py`): each fixture of 1.2 finds the expected pid (Test Case); the nested-`claude` fixture finds the inner one; `-zsh` and `/bin/zsh` are skipped; a runner that times out, exits non-zero or prints nothing gives a reason, never an exception
  - Close-out: `-bash` was named as covered and was not; added to the skipped starters

- [x] **3.3 The tick carries it**
  - [x] `PresenceState` gains `client_process: int | None`. `serve` (`mcp/server.py`) calls `find_client_process` once before the first tick, with the `ps` runner from a new `PresenceDeps` field `ps_runner`, appended last with the default `subprocess.run` so existing constructions do not change, and a fake in tests; on a miss it logs one warning with the reason and keeps `None`
    - Decided: the call is in `run_presence` (`mcp/presence_task.py`), in a worker thread before the tick loop starts, not in `serve`, so a slow `ps` never holds up the client's handshake. The design's Component Structure says so.
    - The request's number is bounded to a positive 32-bit process id, so the store never meets one it cannot hold.
  - [x] `SessionTickRequest` gains `client_process: int | None`. In `mcp/tick.py`, `Baseline` gains `client_process`, copied from the state on the event loop with the other fields, and `_request` sends `baseline.client_process`; the worker thread never reads `PresenceState`. The other builders, and the tick documents built as dicts, change mechanically
  - [x] `Session` gains `client_process: int | None = None` as its last field. `_SESSION_COLUMNS`, `UPSERT_SESSION` and `_session` carry it. `operations/steps/session.py` stores the request's value, and its `_due` gains a `client_process` parameter (the request's) and is also true when it differs from `row.client_process`, so a changed value is stored by the next tick, not the next heartbeat; `write_behind_session` stores none (D10)
- [x] **3.4 Tests**: a tick stores the client process, and a later tick within `session_heartbeat_seconds` with another value replaces it; `write_behind_session` clears it; a server whose `ps` fails still ticks with `None` and logs one warning (`tests/mcp_server/`)
  - [x] Success: checks pass
    - Verified: on the finished branch the whole suite passes (7,652 tests), with `ruff` and `pyright` clean

**Commit**: `feat: send each session's client process with its tick`

## 4. The step `session_report` (D1, D4, D5; effort 4)

- [x] **4.1 `operations/steps/models_report.py`**
  - [x] `REPORT_LINE_MAX_CHARS` (200) and `clean_line(text) -> str | None`: white space runs to one space, unprintable characters dropped, cut to 200 with `…`, empty to `None` (D1). The hook and the step both call it
  - [x] `SessionReportRequest`: `session_id: str | None`, `client_process: int | None` (a validator: exactly one is set), `state` (`SessionState`), `line`, `hook_order: int | None`, `here: HereCaller | HereNotAProject | None`. `hide_input_in_errors=True`, as `SaidRecordRequest`. `line` is cleaned by a validator
    - Decided: the validator also requires `hook_order` and `here` with a client process and refuses them with a session id, so a report is always whole.
  - [x] `SessionReportOutcome` (D1's four words; `ReportOutcome` is taken by release reports); reply `outcome`
  - [x] `SESSION_REPORT = Step("session_report", ..., writes=True, keeps_result=False, needs_config=True)`: it reads `session_stale_seconds` for `LIVE_SESSION`
- [x] **4.2 `operations/steps/report.py`**
  - [x] Find the session among the acting machine's live rows: by `session_id`, or by `client_process` with the newest `started_at` when two match (D2). With none: a hook's report resolves `here` as `session_tick` resolves its own, `not_member` when the checkout is no member's, otherwise `no_session`; a tool's report is `no_session`
  - [x] A hook's report is `superseded` when its `hook_order` is not above `highest_hook_order` of the session (D4), or when it is `waiting` with no line and the session's newest report is `waiting` (D5). Otherwise `add_report` with source `hook`, or `agent` for a session id, and `recorded`
  - [x] Registered in `STEP_MODELS` (`operations/steps/models.py`), `STEP_FUNCTIONS` (`operations/steps/dispatch.py`), `STEP_CALLS` (`wire/protocol.py`) and `SESSION_CALLS` (`hub/call_sessions.py`); not in `WRITING_STEPS`. Pins: 22 steps in `tests/wire/test_protocol.py`; a document for it in `_step_documents()` of `tests/load/test_door_steps_load.py`, held to its bound
- [x] **4.3 Tests** (`tests/operations/test_report_step.py`, `tests/hub/test_report_door.py` on the two-machine fixture)
  - [x] `clean_line`: markup, line breaks and 5,000 characters give one line of 200 ending in `…` (Test Case); blank gives `None`
  - [x] By session id and by client process; two sessions in one checkout with different client processes: each report changes its own only (Test Case); the same client process on two machines: each goes to its own machine's session (Test Case); a session id of another machine: `no_session` (Test Case)
  - [x] Two live rows with one client process: the newer `started_at` gets it (Test Case: the client restarts its server)
  - [x] A hook report in a non-member checkout: `not_member`. A hook report whose `here` is not a member but whose client process matches a live session: `recorded` (Test Case: the agent changed directory)
  - [x] `hook_order` lower than the session's highest: `superseded` (Test Case: the dialog's late "waiting" child); a tool report with no `hook_order` is always added
  - [x] A hook `waiting` with no line after a `waiting` with a question: `superseded`, the question stays (Test Case); after a `working`: `recorded`
  - [x] Through the door: `session_report` refreshes the machine's row as a session call does (`SESSION_CALLS`)
  - [x] Success: checks pass
    - Verified: on the finished branch the whole suite passes (7,652 tests), with `ruff` and `pyright` clean

**Commit**: `feat: add the session_report step`

## 5. The config key, the view, `status` and the door version (D8, D10, API Contracts; effort 3)

- [x] **5.1 `session_silent_seconds`**: `config/user_config.py`, a required whole number from 60 to 604800 (named constants); `config/starter_config.yaml` 3600. `docs/config-contract.md` (Keys row and Example). `tests/user_configs.py`, `TOP_LEVEL_KEYS` in `tests/config/test_user_config.py`, and the config of `tests/mcp_server/presence_rig.py`
  - `presence_rig.py` builds its config from `user_config()`, so it needed no change.
- [x] **5.2 `operations/session_report_view.py`**: `ReportView` (`state`, `line`, `reported_at`, `source`, `silent`) and `report_view(report, now, silent_seconds) -> ReportView`; `silent` only for `working` older than the limit (D8)
- [x] **5.3 `status`**
  - [x] `SessionEntry` gains `report: ReportView | None`. `read_member_sessions` reads `newest_reports` in its one read transaction and takes the silent limit; `status.py` passes `config.session_silent_seconds`. 380's `list_sessions` gets it through the shared `session_entry`
  - [x] `notice=QUOTED_DATA_NOTICE` also when any session shown has a line (API Contracts)
  - [x] `tests/test_json_unchanged_269.py`: the expected document gains `report: null` on each session; the captured files are not edited
  - [x] `cli/render/sessions.py`: `State` after the member's cells and `Doing` before `Directory`, as the API Contracts table; `Doing` cut to 40 characters with `…`, or `—`. The module docstring's "they set no notice" sentence goes. 380's `list sessions` renderer shares the cells
    - Decided: ages use `how_long`, as every other age in `status` does (`<1m`, `2h 5m`); the design's sample states are changed to match. `report` is a required field, so `page/fixtures/full.json` gains `report: null` now; 11.2 gives it the five states.
- [x] **5.4 `DOOR_VERSION` 8** (`wire/times.py`). Pins: `tests/wire/test_times.py`; any test pinning 7
- [x] **5.5 Tests**
  - [x] Each of the five states in text and `-j` (`tests/cli/render/test_status_sessions.py`); a `working` report past the limit is `silent`, a `waiting` of the same age stays `waiting` (Test Case); a line holding markup is printed as text
  - [x] `list sessions` in text and `-j` (`tests/cli/test_list_cli.py`, `tests/operations/test_list_sessions.py`): each row carries `report` with the same value `status` gives, the State and Doing columns, and `report: null` for a session that never reported
  - [x] A session that sleeps past `session_stale_seconds` and ticks again is listed with its last report (Test Case)
    - Close-out: only `status` was tested; `tests/operations/test_list_sessions.py` now covers `list sessions` too
  - [x] 59, 604801, `"3600"` and 1.5 are refused naming the key; `status` with the key missing names it; `amoeba init` on a machine with no hub and `amoeba hub init` add it, beside the `said_keep_days` tests; `scripts/update_live.py`'s `add_missing_keys` adds it (Test Case)
  - [x] `docs/cli-contract.md`: the `report` key and the two columns in `status` and `list sessions`; `test_contract_docs.py` names each field and the key
  - [x] Success: checks pass
    - Verified: on the finished branch the whole suite passes (7,652 tests), with `ruff` and `pyright` clean

**Commit**: `feat: show each session's report in status and list sessions`

## 6. The tool `report_state` (D7; effort 3)

- [x] **6.1 `mcp/session_tools.py`**
  - [x] `REPORT_STATE_TOOL`, its request model (`state`: `working` or `waiting`; `line`: required, not blank) and its published tool definition
  - [x] The call, with the results of D7's table: wait on `state.resolved` for at most `FIRST_TICK_WAIT_SECONDS` (10), held as a `ToolPresence` field so a test can set it short; read `session_id` and `member_id` on the event loop. With no member, the `no_session` reason is `off_reason`, else `last_error`, else `NO_TICK_YET_REASON` (a named constant saying the session's first tick has not finished), never null
  - [x] Otherwise a worker thread opens its own steps from the server's step source with `state.identity`, which is what selects `TICK_TIMES` (`wiring.py`: no identity means `DoorTimes()`, which retries for 30 seconds). `DoorSteps.run` sends the session headers only for `SESSION_STEP_NAMES` (263 D6, `wiring_steps.py`), so `session_report` goes without them, and a refused one writes no session row. It runs `SESSION_REPORT` with the session id and closes the steps
    - Decided: when the member is known but the step finds no live row (after a sleep), the reason is `last_error`, else `NO_LIVE_ROW_REASON`. The error for a hub that does not answer is `ReportNotSent`, raised by the tool with the original error's name in its text and the words to carry on.
  - [x] `ToolPresence` gains the server's step source (required); `mcp/server.py` and the three tests that build one change mechanically
- [x] **6.2 The server** (`mcp/server.py`): `build_server` lists `report_state` after the `TOOLS` rows; `call_tool` checks its name before `_spec_named`, inside the same error handling. `TOOLS`' docstring (`mcp/tools.py`) says `report_state` is the one tool beside it. `INSTRUCTIONS` gains D7's paragraph word for word
- [x] **6.3 Tests** (`tests/mcp_server/test_report_state.py`, on the presence rig)
  - [x] Each row of D7's results table; a call before the first tick waits for it, and gives `no_session` with `NO_TICK_YET_REASON` when no tick ends within the wait (the wait set to a fraction of a second by the test); `idle` and a blank line are `rejected`
  - [x] `test_stdio_smoke.py` and `test_mcp_walkthrough_live.py`: the published tools are `OperationName` and `report_state`, nothing else (D7)
  - [x] `docs/mcp-server.md`: the tool, its results and the instructions' paragraph
  - [x] Success: checks pass
    - Verified: on the finished branch the whole suite passes (7,652 tests), with `ruff` and `pyright` clean

**Commit**: `feat: add the report_state tool`

## 7. `amoeba report-turn` (D2, D3, D5; effort 4)

- [x] **7.1 `cli/report_turn_command.py`, the hook**
  - [x] `REPORT_TURN_COMMAND` (`report-turn`). `register_report_turn` (`listed=False`, `cli_only=REPORT_TURN_COMMAND`, `--send`), called from `cli/parser.py`, dispatched in `cli/main.py`, in `CLI_ONLY_COMMANDS`. With `AMOEBA_STAND_IN_CHILD` set: exit 0, nothing else
  - [x] `hook_order = time.monotonic_ns()` first (D4). Read stdin and map the event to state and line by D5's table, as a table in code. Input that is not JSON, or an event or notification type D5 does not name, reports nothing; a question that is missing or not text gives the state with no line (D5)
  - [x] `find_client_process`; on a miss, a log line `no_session` with the reason and no child
  - [x] `start_report_child(report, cwd, spawner)`: sets `REPORT_ENV_VAR` (`AMOEBA_REPORT_TURN`) in its own environment to the JSON of state, line, client process, `hook_order` and Claude Code's `session_id`, then starts `amoeba report-turn --send` with `start_child`. It passes the line through `clean_line` first, so every line, the stand-in's included, is cleaned and cut before it goes into the variable (D3). The stand-in (section 10) calls the same function
  - [x] Child logs: `<logs>/report/children/<day>/<stem>.stdout.log` and `.stderr.log`. Section 8 bounds them
  - [x] Exit codes and the failure log `<logs>/report/<day>.jsonl` as D3 says, built as `run_record_said`'s are
    - Decided: what the two quiet hooks share (input, log paths, the logged reason, exit codes) is in `cli/hook_support.py`, and `record-said` uses it. D5's table is `cli/turn_events.py`.
    - Decided: input that is not JSON starts nothing and leaves one `failed` line; an event or type D5 does not name leaves none.
    - Decided: the variable is taken out of the hook's environment after the spawn, and the child removes it from its own, so `cf` is never given the line.
- [x] **7.2 The child** (`--send`)
  - [x] Reads `REPORT_ENV_VAR`, gathers `here` from its working directory with `gather_caller`, and sends `SESSION_REPORT` through `steps_for(..., TICK_TIMES)`, opening the steps for each attempt
  - [x] Retries, stops and log lines per reply as D3 says; the waits are `HOOK_RETRY_SECONDS` (`RETRY_SECONDS` is taken in `wire/times.py`), with an injectable sleep. Every exception is caught
- [x] **7.3 Tests** (`tests/cli/test_report_turn.py`, with a fake spawner and a fake `ps` runner; door tests on the in-process hub)
  - [x] Each fixture of 1.1 gives D5's state and line; `notification_idle_prompt.json` reports nothing (Test Case); a dialog question of 5 MB: the child starts and the line is 200 characters (Test Case); `pre_tool_use_ask.json` with the question removed, and with a number in its place: `waiting` with no line
  - [x] With `AMOEBA_STAND_IN_CHILD` set nothing is started (Test Case: the stand-in's own model session)
  - [x] The spawned argv holds no line; after a hub refusal and after a child whose send raises an unexpected error, no file under `<logs>` holds the line (Test Case)
  - [x] First prompt before the first tick: `no_session`, then `recorded` on a later try (Test Case). Non-member repo: one attempt, no log line (Test Case). A member's repo with no session: `no_session` logged
  - [x] A hub address that accepts connections and never answers: the hook process exits within a second; the child gives up within `TICK_TIMES` (Test Case)
    - The child's test uses shorter times and checks that its default is `TICK_TIMES`, so no test waits them out
  - [x] Hub stopped: the hook exits 0 at once; the child logs `failed`
  - [x] `docs/cli-contract.md`: `report-turn` as internal, its exit codes and its log
  - [x] Success: checks pass
    - Verified: on the finished branch the whole suite passes (7,652 tests), with `ruff` and `pyright` clean

**Commit**: `feat: add the report-turn hook`

## 8. The report log's bounds and the `status` warning (D3; effort 2)

- [x] **8.1 Child logs**: `prune_child_logs(log_name, now)` in `cli/day_log.py` removes day directories under `<logs>/<log_name>/children/` older than `LOG_KEEP_DAYS` (one directory per day, so the listing is short); `report-turn`'s hook calls it for `report` before starting the child, so the files stay bounded. Note this decision under the task and add it to D3. `record-said`'s child logs are not changed here: their pruning is issue #58
  - Decided: `start_report_child` does the pruning, so the stand-in's children are covered too. D3 says so.
- [x] **8.2 Warning** (`cli/commands.py`): one function builds both `status` warnings from a log name, a label and an explanation; `warn_unrecorded_said` and a new `warn_failed_reports` call it. Only `failed` report lines count. `tests/cli/test_record_said_warning.py` passes unchanged
- [x] **8.3 Tests**
  - [x] `prune_child_logs`: day directories older than `LOG_KEEP_DAYS` are removed, newer ones kept
  - [x] Hub stopped: after the child logs `failed`, `status` warns once with the count (Test Case). A member's repo with no session: `no_session` logged, no `status` warning (Test Case)
  - [x] Success: checks pass
    - Verified: on the finished branch the whole suite passes (7,652 tests), with `ruff` and `pyright` clean

**Commit**: `feat: bound the report log and warn of failed reports`

## 9. The installer's several entries per event (D6; effort 2)

- [x] **9.1 `cli/claude_hooks.py`**
  - [x] The changes D6 lists: `WANTED_ENTRIES` to lists, `_entry` with an optional matcher, the `report-turn` entries with `REPORT_TURN_TIMEOUT` and `PERMISSION_PROMPT_MATCHER` as named constants, the three readers, `RETIRED_EVENTS` removed and `_AMOEBA_COMMAND` gaining `report-turn` while still matching `amoeba-start-gate`. The module docstring names the new hooks
    - Decided: the line `amoeba init` prints now reads `stand-in, record-said and report-turn`. `docs/cli-contract.md` (`amoeba init`) and `README.md` name the new hooks.
- [x] **9.2 Tests** (`tests/cli/test_claude_hooks.py`; its one-entry shapes change mechanically)
  - [x] Install writes each event's entries in order; install twice changes nothing; `--remove-hooks` removes every Amoeba entry and keeps another tool's entry on the same events (Success Criterion)
  - [x] A file holding the old start-gate entry on `PreToolUse` beside another tool's: the gate is replaced by `report-turn`, the other stays (Test Case)
    - Close-out: the case with another tool's entry beside it had no test; added
  - [x] `stale_events` names an event missing one of its two entries
  - [x] The `Notification` entry's matcher matches `notification_permission_prompt.json`'s `notification_type` and not `notification_idle_prompt.json`'s (Test Case)
  - [x] Success: checks pass
    - Verified: on the finished branch the whole suite passes (7,652 tests), with `ruff` and `pyright` clean

**Commit**: `feat: install several Amoeba hook entries per event`

## 10. The stand-in reports the turn's end (D5; effort 3)

- [x] **10.1 `operations/stand_in.py`**: `handoff_line(message) -> str | None`, the last line `hands_off`'s pattern matches, beside it
- [x] **10.2 `cli/stand_in_command.py`**
  - [x] `run_stand_in(*, spawner=start_child, ps_runner=subprocess.run)`. `hook_order` is taken before `judge`; the client process is found before `judge`
  - [x] `report_turn_end`: after `judge` returns or raises, and before printing or exiting, it works out the report by D5 (the `Stop` rows and the paragraph on `run_stand_in`) and calls `start_report_child`. It is called outside the stand-in's `try` and its error mapping, and catches every exception itself, logging it to the report log as `report-turn` does, so a report failure never changes the stand-in's output, stderr line or exit code
  - [x] `tests/cli/test_stand_in_command.py` and `tests/cli/test_stand_in_said.py` (its `_stop` helper calls `run_stand_in()` bare) pass a fake spawner and a fake `ps` runner everywhere, so no test starts a report child (Technical Requirement). Any other caller the suite finds does the same
  - Decided: reading the hook's input moved to `cli/stand_in_input.py` and `report_turn_end` is in `cli/stand_in_report.py`, so `stand_in_command.py` stays under 300 lines. D5's `Stop` rows are `turn_end` in `cli/turn_events.py`.
  - Decided: `Judgement` keeps the user's words a decision quotes in a field of their own (`quotes`), so the report's line never holds them (D5: the user's prompt is never in a report). What the stand-in prints and logs is unchanged; `test_stand_in_standing.py` reads `decision` where it read `text`.
- [x] **10.3 Tests** (`tests/cli/test_stand_in_report.py`, and `test_stand_in_report_door.py` on the in-process hub)
  - [x] PM asked for nothing, closing question: `waiting` with the question, and no model call (Test Case)
  - [x] Settled: `working` with the decision's first line; the stand-in sends back after the session reported `waiting`: the session shows `working` (Test Case)
  - [x] `stop_hook_active` with a closing question and no work since the stand-in's decision: `waiting` (Test Case). The model call fails on a closing question: `waiting`, the stderr line and exit code as before (Test Case)
  - [x] A closing message whose last line is 5,000 characters: the child starts and the line is 200 characters
  - [x] A spawner that raises `OSError`, with and without a writable report log: the stand-in's output, stderr and exit code are those of the same turn with a working spawner
  - [x] A prompt's report made while `judge` runs (its `hook_order` later): the stand-in's report is `superseded` and `working` stays (Test Case; in-process hub)
  - [x] Success: checks pass
    - Verified: on the finished branch the whole suite passes (7,652 tests), with `ruff` and `pyright` clean

**Commit**: `feat: report the turn's end from the stand-in`

## 11. The page (UI Specifications; effort 3)

Read first: `ai-project-guide/project-guides/rules/react.md` and `typescript.md`. Commands run in `page/`.

- [x] **11.1** `page/src/data/`: the `list sessions` schema gains `report` (nullable). `page/src/`: each session row shows a `StateMarker` with its word, the line as text and the age from the hub's time; a silent session reads "silent since HH:MM" (the report's time); none reads "no report". Five states, five markers, none told by color alone. Row order unchanged
- [x] **11.2** `page/fixtures/full.json` gains a session in each of the five states; `tests/test_page_fixtures.py` still validates every body into `SessionsView`
- [x] **11.3 Tests**: Vitest, each state's marker and words, a line holding markup shown as text; `tests/browser/test_hub_page.py` shows a session's state after a `session_report` through the door (Success Criterion)
  - [x] Success: Python checks, `pnpm lint typecheck test build` and `uv run pytest tests/browser` pass
    - Verified: `pnpm lint`, `typecheck`, `test` (84 passed) and `build` pass; `uv run pytest tests/browser` 13 passed
  - Decided: a silent row shows the report's age beside "since HH:MM", because a clock time alone does not say which day. The design's UI Specifications name the five marks

**Commit**: `feat: show each session's report on the page`

## 12. Load case and live tests (Technical Requirements, Mitigation; effort 4)

- [x] **12.1** `test_fifty_reporting_sessions_beside_the_sixteen_clients` (`tests/load/test_door_load.py`): 263's fifty sessions, each ticking every 5 s and also sending `session_report` every 5 s. Every tick within `MAX_TICK_SECONDS`, every gap within its tick period plus `MAX_TICK_SECONDS`. CI gates it through the `Tests` step of `.github/workflows/ci.yml`, a bare `uv run pytest` that collects `tests/load` (`addopts` ignores only `tests/live` and `tests/browser`); `tests/test_ci_gates_load.py` pins that step
  - Decided: a second case, not a report every second inside `test_fifty_ticking_sessions_beside_the_sixteen_clients`. That rate passes on this Mac and failed three CI runs of three, measured on scratch branches (since deleted): a runner serves about 45 calls a second in all. 263's case is unchanged; both run through `tests/load/session_load.py`. The design's Technical Requirements give the figures
  - Found: 263's case with no reports already fails about one CI run in four. Filed as issue #59
- [x] **12.2 Headless** (`tests/live/said/`, extended): with the hooks installed in the throwaway settings and `amoeba-mcp` configured, a prompt gives `working`, a turn that ends with a question gives `waiting` with it, one that hands nothing over gives `idle`. A session with hooks but no `amoeba-mcp`: `no_session` in the report log
  - [x] It removes its sessions, homes, checkouts and Context Forge projects, and each session's Claude Code project directory as the cleanup rule says, pass or fail
    - Verified: `~/.claude/projects` (1,326 entries) and `cf project list` (37 lines) were the same before and after the live runs
- [x] **12.3 Interactive** (`tests/live/channels/`, extended): a question dialog shows `waiting` with its question and `working` once answered; a permission prompt left open shows `waiting` with no line; a dialog left open past its notification keeps its question (Test Cases). The agent is asked to run `claude -p` with the same settings and no `amoeba-mcp` from its Bash tool: the outer session's state is unchanged by it (Test Case)
  - [x] It removes its sessions, homes, checkouts and Context Forge projects, and each session's Claude Code project directory as the cleanup rule says, pass or fail
    - Verified: `~/.claude/projects` (1,326 entries) and `cf project list` (37 lines) were the same before and after the live runs
- [x] Success: `uv run pytest tests/load` and `uv run pytest tests/live/said tests/live/channels` pass
  - Verified: `tests/load` and `tests/program` 35 passed; `tests/live/said tests/live/channels` 15 passed in 7:45, with `AMOEBA_LIVE_CHANNEL_MODEL=sonnet`

**Commit**: `test: hold the tick bounds with reports and drive the hooks live`

## 13. The documents (Operator walkthrough; effort 1)

- [x] **13.1** `docs/hub-setup.md`: the upgrade order (hub, then each machine with `amoeba init`, then restart open sessions); in "Go back a version", `amoeba init --remove-hooks` on each machine **before** installing the older release, then `amoeba init` of the older release. If the older release was installed first, every prompt is blocked and the older `amoeba init` cannot remove `report-turn`: reinstall this release, run `amoeba init --remove-hooks`, then install the older one and run its `amoeba init`. `session_silent_seconds` is deleted from `config.yaml` by hand, as `view_sign_in_hours` is, because the older release refuses a key it does not know. `README.md`: `report_state` and the states in a few lines

## 14. Walkthrough and final validation (effort 3)

- [x] **14.1 The design's Verification Walkthrough**, steps 1 to 5
  - [x] Run them as written in a throwaway `AMOEBA_HOME`, never the live hub. Step 3's terminal session runs under the pseudo-terminal harness of `tests/live/channels`, with each table row sent as input and `status` read after it. Step 4's page is read with a short Playwright script. Write `not observed` for any step that could not be done. Put the real outputs in the design
  - [x] When a step fails, still run those that do not depend on it, fix the cause and run it again
  - [x] Step 5 runs whatever happened before it. Confirm that the settings file holds no Amoeba entry, `cf project list` has no `report-fixture`, no process of the walkthrough is left (`ps`), and `~/.config/amoeba`, `~/.local/state/amoeba` and `~/.claude/settings.json` were not changed. The walkthrough starts no `sq` run
    - Verified: the settings file held `{}`, `cf project list` has no `report-fixture`, `ps` shows no process of the walkthrough, `~/.config/amoeba` and `~/.claude/settings.json` have the same checksums as before, and `~/.local/state/amoeba` the same listing
  - Note: every step worked as written but one: `cf project rm` applies nothing without a terminal, so step 5 has `--yes`. Steps 3 and 4 ran in one script, so the page was read while the dialog was open
- [x] **14.2 Final validation**
  - [x] `uv run ruff format --check`, `uv run ruff check`, `uv run pyright`, `uv run pytest` (which includes `tests/load`) and `uv run pytest tests/browser` pass; in `page/`, `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` pass
  - [x] `DOOR_VERSION` is 8. Each Success Criterion and Test Case of the design is covered by a test recorded above; add the test in its file if one is missing
  - Note: none was missing. The suite ran in parts by directory, each in the foreground, 7,652 tests in all. `ruff format --check`, `ruff check`, `pyright`, `pytest tests/browser` (13 passed) and the four `pnpm` commands (84 Vitest tests) pass

**Commit**: `docs: complete slice 381, session reports`
