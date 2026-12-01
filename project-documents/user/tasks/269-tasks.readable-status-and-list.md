---
docType: tasks
slice: readable-status-and-list
project: amoeba
lld: user/slices/269-slice.readable-status-and-list.md
dependencies:
- 263
projectState: amoeba 0.2.14. `status` and bare `list` share one renderer (`cli/render/waiting.py`)
  and print indented line blocks; bare `list` is the `status` operation (`ListResult`
  wraps `StatusResult`) and makes the same seven sequential `cf`/`sq` calls (about
  3.1 s). Help is argparse's default layout. `DOOR_VERSION` is 4. 267 has no design
  and has not merged.
dateCreated: 20261130
dateUpdated: 20261130
status: complete
turns: 78
promptTokens: 9024145
cachedTokens: 8841547
cacheWriteTokens: 182452
completionTokens: 47428
durationSeconds: 536.7
costUsd: 4.177393
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 4.177392799999999
    completionTokens: 47428
---

# Tasks: readable-status-and-list (slice 269)

## Context Summary

- Working on slice 269: `status` and `list` print aligned tables like `cf list slices`; section titles say what they cover; the **Behind the hub** section becomes a Version column and one line; bare `list` becomes the members view (`DefaultListView`) and `status --all` takes over what `list --all` expanded; `status`'s `cf`/`sq` calls run on a thread pool; every parser prints `cf --help`'s layout. Closes `ecorkran/amoeba#44` and `ecorkran/amoeba#40`.
- The design (D1–D8, UI Specifications, Test Cases, Verification Walkthrough) is the reference; tasks point at it and do not repeat it.
- Dependencies: 263 (complete). 267 has not merged, so the members table shows one program per member in its Program column (design, Technical Scope).
- The architecture amendment named in the design's Technical Scope is already committed (`260-arch.the-hub.md` lines 40, 55 and 210); no task here.
- Branch `269-slice.readable-status-and-list` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Update this file through the `task-checker` agent. Do not merge or push.
- Next planned slice: 264 (Adoption), per `user/architecture/260-slices.the-hub.md`.

Code facts checked on 20261130 (the tasks rely on them):

- `operations/list_view.py` (264 lines): `ListResult` (`status`, `settled`, `from_document`, `document`); `_default_view` calls `status()`; `needs_here(document)` is true for no subject. `operations/served_runners.py` `gather_list` returns `Gather(here=CALLER, runs=True)` for the default view.
- `ListResult` is read in `operations/served.py` (`SERVED[LIST].result_type`, `_list_result`, `result_document`), `operations/served_types.py` (`ServedResult` union), `wiring_results.py` (`OperationResult`, `result_document`, `is_rejected`), `wiring_gather.py` (`finish_client_part`, `pruned_list`), `cli/render/dispatch.py`. Tests: `tests/operations/status_placed.py` (imports `pruned_list`, `needs_here`), `test_list_view.py`, `test_served.py`, `test_list_standing.py`, `test_status_calls.py`, `test_status_names.py`, `test_wake_status.py`, `test_status_sessions.py`, `tests/test_wiring.py`, `tests/hub/test_door_client.py`.
- `wiring_steps.after_operation` skips the prune for `status` and for `list` when `list_view.needs_here(document)`; `tests/test_after_step.py` pins `(LIST, {}, False)`. The prune walks (and calls `open_runs`) when its marker `.last-prune` (`prune.PRUNE_MARKER_NAME`) is missing or old.
- `wiring_gather.gather_values`: `gather_caller` (one `cf get`), then `steps.run(OPEN_RUNS, ...)`, then `run_gather.gather_machine_runs` (sequential `list_runs()`, then one `project_of` per distinct directory through `_Lookups`, sharing `RUNS_GATHER_SECONDS = 60.0` from when `_Lookups` is built). `tests/operations/test_status_open_runs.py` parametrizes over `STATUS` and `LIST`. `tests/test_message_timing.py` pins `STATUS` and `LIST` to the same runs-view worst case.
- `cli/render/waiting.py` (346 lines) holds Here, Waiting, Paused, Unplaced (`expand=settled is not None`), Problems, Closed, Other runs and Settled, and flattens `result.programs` into a member list before the sections see it; `list_command()` (in `cli/render/commands.py`) is the pointer under a failed lookup, under the no-record count (`show_all`), and after a cut question (`as_json`, printing `--json`).
- `cli/render/machines.py` holds `runs_on_other_machines_section` and `behind_the_hub_section`; `MachineEntry.calling` marks the calling machine; `SessionEntry.behind` is true for any door version other than the hub's; `status_machines.is_ahead_of_hub` tells ahead from behind; `wire/protocol.py` defines `UPGRADE_COMMAND` and `AHEAD_OF_THE_HUB`.
- `client/call.py`: `call()` raises `_version_mismatch` whenever the reply header differs from `DOOR_VERSION`, before it reads the reply, so `_refusal`'s `door_version` branch runs only when the versions are equal. Both say "Upgrade this client".
- Parsers: `cli/parser.py` (`build_parser`, `_command`, `_json_parent`), `registration_arguments.py` (`add`, `rm` with alias `remove`, `list`, whose help says "what needs you (default)"), `registration_messages.py`, `hub_commands.py` (`hub` and its five actions), `join_command.py`, `init_command.py`, and the internal `wake_command.py`, `resume_command.py`, `stand_in_command.py`. `tests/test_contract_docs.py` `_option_flags` walks `build_parser()._actions`.
- Texts naming bare `list`: `wire/protocol.py` `UNKNOWN_ADVICE` for `send`, `reply`, `cancel`, `answer`; `mcp/server.py` instructions ("What needs the PM, or what is registered: `list` (or `status`)"); `mcp/tools.py` `list` description. Docstrings: `store/machine_runs.py`, `operations/message_sweep.py`, `wire/protocol.py` (`WRITING_CALLS` comment).
- Python ≥ 3.12. `uv run pytest` ignores `tests/live`; `uv run pytest tests/live/...` runs a live file (pre-authorized).

## Rule for existing tests

- Mechanical updates (a changed type or signature, a moved or deleted name, a pinned set, count or text) are made in the task that makes the change.
- A test changes what it asserts only where a named design decision reverses the behavior it pins; the implementer notes each such test under the task. Known examples: tests that read requests, questions, sessions or runs from bare `list` (D5: they call `status` instead), `tests/operations/test_status_open_runs.py`'s `LIST` case (D5: bare `list` asks no `open_runs`), `tests/test_after_step.py`'s `(LIST, {}, False)` (D5), `tests/test_message_timing.py`'s `LIST == STATUS` assertion (D5), the `Behind the hub` assertions in `tests/cli/render/test_machines.py` and `tests/hub/test_sessions_versions.py` (D4), the upgrade-command assertions for a client ahead of the hub in `tests/hub/test_access.py:119` and `tests/hub/test_call.py:141` (D6), and `tests/cli/test_wake_run_cli.py::test_the_command_is_listed_in_help_as_internal` (D8).
- Small conflicts follow the repo's "Small conflicts never stop implementation" rule: smallest change that keeps the design's intent, update the design text, note it under the task.

Each implementation task ends with `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests passing. Source files stay near 300 lines and functions near 50.

---

## Tasks

- [x] **Task 1: Capture today's `-j` documents (test infrastructure)** (effort 3)
  - [x] Before any source change, add a deterministic fixture builder `tests/readable_baseline.py`: a store with two programs (one with two members, one with one), a concept, a dependency pair, two standing answers (one withdrawn), an open request and a rejected call, one live session per program, one other machine with a reported run list, all written with fixed ids and a fixed clock, and sessions and machines at `DOOR_VERSION`. Runs come from an in-process listing and `FakeCf` (`tests/operations/status_support.py`), not subprocesses.
  - [x] A capture script or function that runs, in process through `wiring_gather.place_served` with fixed-clock deps, `status`, `list members`, `list programs`, `list programs --all`, `list dependencies`, `list standing`, `list standing --all`, and the rejected `list --program nope`, and writes each result's `result_document` as the CLI prints it (`json.dumps(..., indent=JSON_INDENT, ensure_ascii=False)` plus newline) to `tests/fixtures/before_269/<name>.json`. Capture once now; commit the files.
  - [x] `tests/test_json_unchanged_269.py`: rebuilds each document and asserts it equals the captured text, with one substitution made by field path on the parsed captured document, never by text replacement: `hub_door_version` and each session's and machine's `door_version` that hold the captured door version (4) take the current `DOOR_VERSION`; the result is printed the same way and compared. The design names only `hub_door_version`; sessions written at `DOOR_VERSION` carry the same value, so update the design's Technical Requirements line to name all three fields and note it here.
  - [x] Success: the new test passes on the unchanged code; two runs of the capture produce identical files.
  - Note: updated the design's Technical Requirements line to name `hub_door_version` and each session's and machine's `door_version`.

**Commit**: `test: capture the -j documents of status and list before slice 269`

- [x] **Task 2: The door-version refusal names the side to upgrade (D6)** (effort 1)
  - [x] In `client/call.py`, `_version_mismatch` reads the hub's door version from the reply header: a client below it is told "Upgrade this client: `<UPGRADE_COMMAND>`"; a client above it is told the hub is the one to upgrade (name the hub's address). A missing or non-integer header gets a text that says the hub sent no usable door version and names neither side. Texts are module constants.
  - [x] `_refusal`: remove its `door_version` branch. It runs only when the reply header equals this client's version, where no side is behind, so the hub's own message is shown as for any other refusal code.
  - [x] Tests: a client below the hub (set the hub's version with `create_app(door_version=...)`) is told to upgrade this client with the command; a client above (the existing `call_module.DOOR_VERSION` patch in `tests/hub/test_access.py` and `tests/hub/test_call.py`) is told to upgrade the hub, and their upgrade-command assertions (`test_access.py:119`, `test_call.py:141`) are reversed by D6 (note them); a missing header names neither.
  - Note: reversed by D6: the upgrade-command assertions in `tests/hub/test_access.py` and `test_a_client_ahead_of_the_hub_is_told_to_upgrade_the_hub` (was `..._gets_both_versions_and_the_upgrade`) in `tests/hub/test_call.py` now assert the hub-upgrade text and no command.

**Commit**: `fix: name the side to upgrade when door versions differ`

- [x] **Task 3: The table renderer (D1)** (effort 3)
  - [x] Create `cli/render/table.py`, pure (no I/O): `table(headers, rows, paint, wrap_last=False) -> list[str]`. A cell is text and an optional `Tone`. Layout per D1: two-space indent, two spaces between columns, header row, a rule of `─` as wide as each column, no trailing spaces; widths from the plain text with `len()`, tone applied after padding.
  - [x] Define once here: the marks `✓`, `○`, `—` (the empty-cell value), the prose minimum (20), and `short_path(path, home)` (a path under `home` starts with `~`; others unchanged). Reuse `text.COLUMNS` (100) and `text.ELLIPSIS`.
  - [x] Prose: at most one prose column, always last, never with a path column. Its width is `COLUMNS` minus the other columns and gaps, at least the minimum; cut with `…` (`text.cut`), or with `wrap_last` wrapped to that width with continuation lines indented to the column's start. A path column is last and never cut. The function also reports whether it cut a cell (return a small result value, or a second function), so a caller can add the `-j` line.
  - [x] `cli/render/style.py`: add tones `TABLE_HEADER` (bold, `1`) and `RULE` (dim, `2`); section-title tones unchanged. Update `tests/cli/render/test_style.py` if it pins the tone set.
  - [x] Keep functions under ~50 lines (width, cut and wrap in helpers).
  - Note: `table` also takes `prose_last` (the last column is prose to cut; without it a long path could not be told from prose) and returns `Table(lines, was_cut)`; design D1 and its component row updated.
- [x] **Task 3 tests: `tests/cli/render/test_table.py`**
  - [x] Header, rule widths and two-space gaps match a hand-written expected block; no line has trailing spaces.
  - [x] An empty cell prints `—`.
  - [x] A path under the home directory starts with `~`; the same text passed as another machine's (no shortening) is whole.
  - [x] A subject longer than its column ends in `…`, every line is at most 100 columns, and the cut is reported.
  - [x] A 300-character text with `wrap_last` is printed whole on wrapped lines starting at its column.
  - [x] With `Painter(enabled=True)`, removing the ANSI escapes gives exactly the `PLAIN` output.

**Commit**: `feat: add the table renderer and the header and rule tones`

- [x] **Task 4: The four subject views as tables (D2, D3)** (effort 3)
  - [x] In `cli/render/registry.py`, rewrite `render_programs`, `render_members`, `render_dependencies`, `render_standing_view` to a title line then `table(...)`, columns per D2. Headers, titles and under-table lines are module constants. Update the module docstring (it says "no table").
  - [x] Titles (D3): `Programs: `, `Members: `, `Dependencies: `, `Standing answers: ` followed by `program <id>` when `--program` was given and `every program` when not; standing takes no `--program`, so always `every program`. The renderer takes the `--program` value as an argument, never reads a title back. An empty view prints its `No ...` line alone, as today.
  - [x] Members (D2 Members): Member, Program, Rules (`default`, the named entries, or `none`), Machines (every machine with a checkout), Path (`MemberRow.path`, through `short_path`; `—` when none). Under the table, as applies: `Default rules: <entries>` from the `default` rows' `rules_paths`; one rename line per member named by its id (`amoeba add --project <id> --name NAME`, as today); always `Ids, origins, wake commands and every checkout: amoeba list members -j`. Make the members table a function the bare-`list` renderer reuses (Task 6).
  - [x] Programs: Program, Members (names, `, `-joined; `—` for none), Concept (`member (path)`, last; `—` for none). Dependencies: Provider, Consumer, Consumed (names, id when no name).
  - [x] Standing: #, Reach, Given, Withdrawn (only with `--all`), Text (`wrap_last`). The withdraw reason has no column in D2: when any row is withdrawn, one line under the table, `Withdraw reasons: amoeba list standing --all -j`. Update the design's D2 to say so and note it here.
  - [x] `render_result` (`cli/render/dispatch.py`) gains the home directory and the `--program` value; `cli/commands.run_invoked` passes `arguments` to `_text_of`, which passes `Path.home()` and `arguments.program` (when the command has it). Update the other `render_result` callers mechanically.
  - [x] If `registry.py` passes ~300 lines, move the members table to `cli/render/members.py`.
  - Note: design D2 now says a withdrawn row adds the line `Withdraw reasons: amoeba list standing --all -j`; reversed by D2: the wake-command text assertions in `tests/cli/test_add_wake_command_cli.py` (the command is in `-j` only) and `test_a_withdrawn_row_without_a_reason_is_an_error` (removed: the text prints no reason).
- [x] **Task 4 tests**
  - [x] Update `tests/cli/render/test_registry.py` and `tests/cli/test_list_cli.py` (programs and members text) to the tables (mechanical).
  - [x] Each view: title with and without `--program`; empty view prints `No ...` only.
  - [x] Every member on named rules: no `Default rules:` line. A member named by its id: the rename command under the table. A member with no checkout here: `—` in Path.
  - [x] A joined client: a `MembersView` read back from a door reply document (`result_from_document`) with `config_default` rows prints `Default rules:` with the reply's `rules_paths`.
  - [x] Standing with `--all`: Withdrawn column present and the reasons line printed; without `--all`: neither.
  - [x] `tests/test_json_unchanged_269.py` still passes.

**Commit**: `feat: print the list subject views as tables`

- [x] **Task 5: Bare `list` as the members view: operation and readers (D5)** (effort 4)
  - [x] `operations/list_view.py`: add `DefaultListView` (`outcome` typed as `Literal[StatusOutcome.LISTED]`, `here: HereEntry`, `programs: tuple[str, ...]`, `members: tuple[MemberRow, ...]`, `settled: tuple[SettledEntry, ...] | None = None`) with a `document()` method: `model_dump(mode="json")` with the `settled` key removed when it is `None`, and nothing else removed (`here.member` and `here.program` stay, null for a non-member directory, as in `status`). Delete `ListResult`; `ListOutcome` becomes `DefaultListView | StatusResult | ProgramsView | MembersView | DependenciesView | StandingView`, and `_rejected` returns a rejected `StatusResult`.
  - [x] `_default_view`: `resolve_scope(store, here, request.program)` (a `ScopeRejected` becomes the rejected `StatusResult`, as `status` builds it); `here_entry(store, here)`; `members_view(store, config, program=None)` rows kept when `row.program` is in scope; `settled` with `all`, today's code and today's `--program`-only filter. No `status()` call, no sweep, no run report. Drop the `runs` and `door_version` parameters of `list_view` if nothing else needs them, and update `run_list`.
  - [x] `served_runners.gather_list`: the default view gathers `Gather(here=HereKind.CALLER, runs=False)`; `needs_here` keeps its meaning. `served.py`: `SERVED[LIST].result_type` becomes `DefaultListView`; `_list_result` reads a document whose `outcome` is `rejected` as `StatusResult`, else by the request's subject with `DefaultListView` for none. In `served.result_document` and `wiring_results.result_document`, the `ListResult` branch becomes a `DefaultListView` branch returning `result.document()`. `served_types.ServedResult` and `wiring_results.OperationResult` swap `ListResult` for `DefaultListView`; `is_rejected` loses its `ListResult` case.
  - [x] `wiring_gather.py`: delete `pruned_list` and its branch in `finish_client_part` (docstring: prune after `status` only). `wiring_steps.after_operation`: prune for everything but `status`; delete the `list_view` import and update the docstring.
  - [x] `wire/times.py`: `DOOR_VERSION` 4 → 5. Update `tests/wire/test_times.py` and every test pinning 4 mechanically.
  - [x] `tests/test_message_timing.py`: `LIST`'s worst case becomes `CF_GET_TIMEOUT_SECONDS + AFTER_STEP_BOUND_SECONDS` (one `cf get`, no listing, no lookups); the `LIST == STATUS` assertion is reversed by D5 (note it).
  - [x] Update `tests/operations/status_placed.py`: `list_view` gathers only `here` for the default view and no longer prunes.
  - Note: `after_operation` lost its unused `document` argument. Reversed by D5: the `LIST == STATUS` timing assertion; the `LIST` case of `test_status_open_runs.py`; `(LIST, {}, False)` in `test_after_step.py`; the list-equals-status tests in `test_list_view.py`, `test_status_calls.py`, `test_status_names.py`, `test_status_sessions.py`, `test_wake_status.py` and `test_status_machines.py` (bare `list` now stores no run report); `test_list_view.py`'s aged-note prune (bare `list` sweeps nothing); `test_request_state_exits.py` records the expiry through `status`.
- [x] **Task 5 tests**
  - [x] `tests/operations/test_list_view.py`: bare `list` returns `DefaultListView`; from a member checkout its `programs` is that program and its `members` that program's members; from a non-project directory, every program, empty ones included in `programs`; `--program nope` returns the rejected `StatusResult` (the baseline test pins its bytes); `all` adds `settled` holding every program's questions in a member checkout, and with `--program` only that program's.
  - [x] A program with no members beside one with members: `programs` holds both.
  - [x] The bare-`list` document without `all` has the keys `here`, `members`, `outcome`, `programs` and no `settled`; with `all`, also `settled`; a non-member directory's `here` keeps `member` and `program` as null.
  - [x] With the prune marker written just now (prune not due), bare `list` makes no `open_runs` step; it never calls `sq` (a fake `list_runs` that fails the test if called).
  - [x] `tests/test_after_step.py`: `(LIST, {}, True)`; a bare `list` with a prune due (no marker) prunes in the after-step, which makes the `open_runs` step.
  - [x] `tests/operations/test_served.py`: a bare-`list` document round-trips through `result_from_document`; a rejected subject-`list` document reads as `StatusResult`.
  - [x] `tests/hub/test_door_client.py`: in the existing test, `status` runs first and writes the prune marker, so the later bare `list` has no prune due and the door-call count drops from 4 to 3; keep that order and say so in a comment. A joined client and hub, both at door 5, run `status`, `list` and `list --all` through the door.
  - [x] Remove `LIST` from `test_status_open_runs.py`'s parametrize (D5) and note it.

- [x] **Task 6: Bare `list` text and Settled (D2, D3, D5)** (effort 2)
  - [x] `render_result` gains a `DefaultListView` case: the Here line (reuse `waiting._here_line`; move it to a shared spot if needed), a blank line, `Members: program <id>` or `Members: every program` from `programs` (D3: one id names it, several are `every program`), then the members table of Task 4. With no members in scope (a store with no programs, or only empty ones), the Here line then `No members.` alone, as `list members` prints it.
  - [x] With `settled`, a `Settled: ` section titled from the `--program` argument: table When, Member, Ended, Question (cut), and `amoeba list --all -j` under it when a question was cut. Move `_settled`, `_settled_entry` and `ENDED_TEXT` out of `waiting.py` into the list renderer.
  - Note: the bare-`list` renderer is `cli/render/listing.py` and the shared `Here` line `cli/render/here.py`; added to the design's component table.
- [x] **Task 6 tests**
  - [x] `amoeba list` in a member checkout prints the Here line and `Members: program <id>`; from a non-project directory, `Members: every program`; in a store with one program from a non-project directory, the title names that program; a program with no members beside one with members, from a non-project directory: `Members: every program`.
  - [x] A store with no programs: the Here line and `No members.`, exit 0.
  - [x] `list --all` prints the Settled table; a cut question adds the `-j` line.

- [x] **Task 7: `status --all` and the pointers under status sections (D2, D6)** (effort 2)
  - [x] CLI: `status` gets `--all` ("also show each unplaced run and the other runs"); it is a render option only: `_document_for(STATUS)` never puts it in the document, and the MCP tool does not gain it. `render_result` takes it (through `_text_of`, from `arguments.all`) and passes `expand` to `render_waiting`, which drops its `settled` parameter and prints **Other runs** when `expand` is set.
  - [x] `cli/render/commands.py`: replace `list_command` with `status_command(as_json=False, show_all=False)` and a `list_command(subject=None, as_json=False)` for the members pointer, each printing `-j`. In `waiting.py`: the failed-lookup line runs `amoeba status`, the no-record count line `amoeba status --all`, the cut-question line `amoeba status -j`.
  - Note: `render_result` took `show_all` already in Task 4 (standing); the CLI passes `Path.home()` through `config.home.user_home()`, the one module allowed to ask for it.
- [x] **Task 7 tests**
  - [x] `status --all -j` equals `status -j`; `status --all` prints Other runs and each unplaced run; plain `status` prints the count line with `amoeba status --all`, and a failed lookup with `amoeba status`.

- [x] **Task 8: Tests that read status views from bare `list` (D5)** (effort 2)
  - [x] Tests that read requests, questions, sessions or runs from bare `list` call `status` instead; note each. Known: `tests/cli/test_requests_scenario.py`, `tests/mcp_server/test_requests_scenario.py`, `tests/hub/sessions_support.py`, `tests/hub/test_sessions_faults.py`, `tests/hub/test_hub_mcp_smoke.py`, `tests/hub/test_chain.py`, `tests/cli/test_list_cli.py` (default view and `--all`), and the live helpers and tests `tests/live/channels/world.py` (`sessions_of`), `tests/live/pause/test_status_walkthrough_live.py`, `tests/live/pause/test_hook_live.py`, `tests/live/mcp/test_mcp_walkthrough_live.py` (`list` tool equals `status`), `tests/live/waking/`, `tests/live/messaging/`, `tests/live/notes/`, `tests/live/hold/`. Find the rest with `grep -rn '"list"' tests` and MCP `list` calls with no `subject`.
  - [x] Run the live files changed here (`uv run pytest tests/live/<file>`, pre-authorized); all pass.
  - [x] The full suite and `tests/test_json_unchanged_269.py` pass.
  - Note: reads moved from bare `list` to `status` in the CLI and MCP request scenarios, `sessions_support.py`, `test_hub_mcp_smoke.py`, `test_chain.py`, `test_members_door.py` and the live helpers; `test_waking_live.py`'s hand-written session row lacked the required `client_version` and `door_version` (it failed for that, from before this slice) and now gives both; `test_hold_split_live.py` failed once when the model did not repeat the marked question and passed on a rerun.

**Commit**: `feat: make bare list the members view and move its run views to status --all`

- [x] **Task 9: Texts and docstrings that named bare `list` (D5, D6)** (effort 2)
  - [x] `wire/protocol.py` `UNKNOWN_ADVICE`: `send`, `reply`, `cancel` say `amoeba inbox` or `amoeba status`; `answer` says `amoeba status`. `mcp/server.py` instructions: what needs the PM is `status`; what is registered is `list`. `mcp/tools.py` `list` description: no `subject` lists the members in scope (with `all`, what settled); remove "the same result as `status`".
  - [x] `cli/registration_arguments.py` `register_list`: the command help says it lists the members in scope (default) or what is registered; the `SUBJECT` help ends `(default: the members in scope)`; the `--all` help names settled questions, programs with no members and withdrawn standing answers.
  - [x] Docstrings: `store/machine_runs.py`, `operations/message_sweep.py`, `wire/protocol.py`'s `WRITING_CALLS` comment, `run_gather.py`, and each touched module whose docstring says bare `list` shows status sections.
  - Note: the `--wake-command` help and the `rm --checkout` help also named `list` where the text view no longer shows the value; they now say `status` / `list members -j`.
- [x] **Task 9 tests**
  - [x] Each `UNKNOWN_ADVICE` text, the MCP texts and `amoeba list --help` no longer describe bare `list` as what needs the PM (update their pins).

**Commit**: `feat: point every text that named bare list at status`

- [x] **Task 10: Status titles and per-program rows (D3)** (effort 2)
  - [x] `render_waiting` stops flattening `result.programs` to bare members: the sections receive each member with its `ProgramStatus.program`, so the tables built in Tasks 11, 13 and 14 can show a Program column.
  - [x] The scope text is computed once from `result.programs`: `program <id>` for one entry, `every program` for several. These section titles end with `: ` and it: Waiting on you, Paused not handled, Closed by this check, Requests, Rejected calls, Live sessions, Waking, Other runs. Fixed titles: `Unplaced runs: this machine`, `Runs on other machines: every program`. Problems keeps its title. Titles are constants plus the scope text.
  - [x] Tests (`tests/cli/render/test_waiting.py`): one program → each listed title ends `program <id>`; two programs in scope → `every program`; the Here line stays first.
  - Note: the sections take a `StatusScope` (new `cli/render/scope.py`: members each with their program, the scope text, whether a Program column is needed).

- [x] **Task 11: Live sessions table, Version column and the behind line (D2, D4)** (effort 3)
  - [x] `cli/render/sessions.py`: Live sessions as a table: Member, Program (only when `result.programs` has more than one entry), Client, Machine, Up, Last beat, Push, Version, Directory. Push is `✓ confirmed` (OK tone) or `○ unconfirmed`. Version: client version, plus ` behind` or ` ahead` in the attention tone when the door version differs (`is_ahead_of_hub`). Directory through `short_path` only when the session's machine is the calling machine (`MachineEntry.calling` in `result.machines`); otherwise whole. Ages as today (`how_long`, from the printing machine's clock). `sessions_section` takes the home directory.
  - [x] Delete `behind_the_hub_section`, `BEHIND_THE_HUB` and its notes from `machines.py`, and update its docstring. Add one function there that returns the under-table lines of D4, one each as needed: when a session row is behind, `Behind the hub's door <n>. Upgrade, then restart the sessions marked: <UPGRADE_COMMAND>`; when only machine rows are behind, `Behind the hub's door <n>. Upgrade the machines marked: <UPGRADE_COMMAND>`; when any row is ahead, `A version marked ahead means the hub is the one to upgrade.` They go under the last table with a marked row (sessions, or other machines when it has one). Update the design's D4 with the machine-only line and note it here.
  - [x] Tests: update `tests/cli/render/test_status_sessions.py`, `test_machines.py`, `tests/hub/test_sessions_versions.py` (D4: no **Behind the hub** heading; note each). A session behind: `<version> behind` and the session upgrade line. A session ahead: `ahead` and the hub-upgrade line, and no upgrade-command line when none is behind. A session on another machine: Directory whole. Sessions of two programs in scope: a Program column and the title says every program.
  - Note: design D4 now gives the machine-only line. `render_waiting` takes the home directory; `machines.py` holds `VersionMark`, `version_cell` and `upgrade_lines`, which the sessions table uses.
  - Note: reversed by D4: the **Behind the hub** section assertions in `tests/cli/render/test_machines.py` and `tests/hub/test_sessions_versions.py`, and the session-line assertions in `tests/cli/render/test_status_sessions.py` (now table rows).

- [x] **Task 12: Runs on other machines table (D2, D4)** (effort 2)
  - [x] `runs_on_other_machines_section`: table Machine, Version, Reported, Run, Pipeline, Status, Directory (whole). One row per run; a machine with no runs gets one row with `—` in the run cells and `never` under Reported when it has not reported. A machine whose runs do not validate gets its row and one line under the table with the problem. Version as in Task 11, so a behind machine with no session still shows.
  - [x] Tests: a machine with nothing reported (`never`, `—`); an unreadable report (row and problem line); a behind machine with no session (Version marked, the machine upgrade line under this table, no session line).
  - Note: the unreadable-report line under the table is `<machine>: runs unreadable: <problem>`, whole; reversed by D2: the heading and run-line assertions in `tests/cli/render/test_machines.py` (now table rows).

**Commit**: `feat: show sessions and other machines as tables with a version column`

- [x] **Task 13: Requests and Rejected calls tables (D2)** (effort 2)
  - [x] `cli/render/messages.py` `message_sections`: Requests table Member, (Program), Id, With (`to X`/`from X`), State, Age, Waiting on (child ids or `—`), Subject (cut). Rejected calls table Member, (Program), When, Operation, Code, Detail (cut), five per member as today; under it, `<n> more in amoeba status -j` when any were held back. A table that cut a cell is followed by `Cut text is whole in: amoeba status -j` (one constant). Program appears when `result.programs` has more than one entry.
  - [x] Tests: update `tests/cli/render/test_status_requests.py` mechanically; a long subject ends in `…`, the line is ≤ 100 columns and the `-j` line follows; six rejected calls show five and the more line.
  - Note: reversed by D2: the request and rejected-call line assertions in `tests/cli/render/test_status_requests.py` (now table rows; only Subject and Detail are cut, so child ids in Waiting on are whole). `TIME_FORMAT` moved to `cli/render/text.py`.

- [x] **Task 14: `status --all` tables (D2)** (effort 2)
  - [x] Plain `status` keeps Unplaced runs as lines (count line, and a failed lookup's own lines with `amoeba status`). With `expand`: Unplaced runs table Run, Status, Reason, Detail (cut, followed by the Task 13 `-j` line when cut); Other runs table Member, (Program), Run, Pipeline, Status, Pause.
  - [x] Waiting on you, Paused not handled, Problems, Closed by this check and Waking stay as they are. A section with no rows is left out.
  - [x] If `waiting.py` is still over ~300 lines, move Unplaced and Other runs to `cli/render/runs.py`. `waiting.py` must end shorter than 346 lines.
  - [x] Tests: `status --all` with each unplaced reason; Other runs under two programs has the Program column; a member with no requests, sessions or runs gives no empty Requests, Live sessions or Other runs section; plain output at a terminal with escapes removed equals the piped output (whole `status` text).
  - [x] `tests/test_json_unchanged_269.py` passes.
  - Note: under the `--all` Unplaced table, one line per kind of row says how it leaves (the table has no column for it); design D2 and its component table updated.
  - Note: reversed by D2: the `--all` unplaced-run and Other runs line assertions in `tests/cli/render/test_waiting.py` and `tests/cli/test_list_cli.py` (now table rows).

**Commit**: `feat: print the requests, rejected calls and status --all views as tables`

- [x] **Task 15: The concurrent gather (D7)** (effort 4)
  - [x] In `operations/run_gather.py` add `GATHER_WORKERS: Final = 8` and one function the placement calls for an operation that needs both `here` and `runs` (status), taking the directory, `Deps`, a callable that makes the `open_runs` step, and the worker count. On one `ThreadPoolExecutor`, in D7's order:
    1. [x] Submit `project_of` for the working directory and `deps.list_runs`.
    2. [x] Wait for the `cf get`; turn it into `here` as `gather_caller` does (a failure raises `ContextForgeError`; factor the shared conversion out of `operations/here.py`, do not copy it).
    3. [x] Call the `open_runs` callable on the main thread (the store connection stays on its thread).
    4. [x] Wait for the listing; a `RunListProblem` gives today's listing-problem document.
    5. [x] Build the distinct run directories on the main thread, leave out the working directory (reuse its `project_of` outcome), submit one lookup each; `RUNS_GATHER_SECONDS` starts at this submit, and a lookup that would start after it is spent is recorded failed with today's text.
  - [x] When the main thread raises, shut the pool down with `cancel_futures=True` and wait. `gather_runs` takes the worker count as an argument; `gather_machine_runs` passes `GATHER_WORKERS`. If `run_gather.py` passes ~300 lines, move `_Lookups` to `operations/run_lookups.py`.
  - [x] `wiring_gather.gather_values` uses it when `needed.runs`; operations that need only `here` are unchanged. Update `tests/operations/status_placed.py` to call the same function. The hub still imports none of this (`tests/test_import_boundaries.py`).
  - [x] `tests/test_message_timing.py`: `STATUS`'s worst case becomes `max(CF_GET_TIMEOUT_SECONDS, RUN_POLL_TIMEOUT_SECONDS) + RUNS_GATHER_SECONDS + CF_GET_TIMEOUT_SECONDS + AFTER_STEP_BOUND_SECONDS`, since the working-directory lookup and the listing now overlap (mechanical).
  - [x] Make test fakes for `cf_run` and `list_runs` safe across threads (`FakeCf.calls` appends are; a fake asserting call order asserts the set instead).
  - Note: the one function the placement calls is `gather_machine_runs(directory, deps, open_runs)`; it passes `GATHER_WORKERS` to `gather_runs`, which takes the worker count. The lookups and `RUNS_GATHER_SECONDS` moved to `operations/run_lookups.py`, added to the client-part modules in `tests/test_import_boundaries.py` and to the design's component table.
  - Note: reversed by D7: `test_no_store_transaction_is_open_while_sq_is_asked` now writes from its own store connection, since the listing runs on a gather thread.
- [x] **Task 15 tests: `tests/operations/test_run_gather.py` and a new `test_gather_concurrent.py`**
  - [x] Concurrency without wall-clock: the working directory's fake `cf` waits on an `Event` that the fake listing sets (with a timeout that fails the test), so a sequential gather fails.
  - [x] The working directory is also a run's directory: one `cf get` for it. Two runs in one directory: one `cf get`.
  - [x] One run directory's lookup fails and another's times out (`CfAnswer.FAILS`, `CfAnswer.TIMES_OUT`) while the others answer: each failure is recorded with today's text and the other directories are projects.
  - [x] The working-directory `cf get` fails while `sq` runs: `ContextForgeError`, no `open_runs` call, no run-directory lookup.
  - [x] `open_runs` refused while `sq` runs: the refusal raises once `sq` ends, no run-directory lookup. The `sq` listing fails: the listing problem, no run-directory lookup.
  - [x] Nine distinct directories with eight workers: all nine looked up. With one worker, a lookup due after `RUNS_GATHER_SECONDS` is recorded failed with today's text (move the existing budget test to one worker).
  - [x] `test_status_open_runs.py` (STATUS) still asks `open_runs` once, after the working-directory lookup. `tests/test_json_unchanged_269.py` passes.

**Commit**: `feat: run status's cf and sq calls at the same time`

- [x] **Task 16: Help in `cf`'s layout (D8)** (effort 3)
  - [x] Create `cli/help_format.py`: one `argparse.HelpFormatter` subclass and one helper that makes every parser (top-level, each command, `hub`'s actions) with that formatter and with `-h, --help` added last. Usage lines: the top level prints `Usage: amoeba [options] [command]` (the design's mock, as `cf --help` does); `amoeba hub` prints `Usage: amoeba hub [options] [command]`; every other command prints `Usage: amoeba <command> [options] ...` with its own arguments. Update D8's first sentence to name the top-level form and note it here. Then a blank line, the description, `Arguments:` when there are positionals, `Options:`, and `Commands:` for `amoeba` and `amoeba hub` with aligned names and wrapped help continuing in the description column; no `{add,rm,...}` list; `rm` listed as `rm`.
  - [x] Route every `add_parser` call in `cli/` (`parser.py`, `registration_arguments.py`, `registration_messages.py`, `hub_commands.py`, `join_command.py`, `init_command.py`, `wake_command.py`, `resume_command.py`, `stand_in_command.py`) and the top-level `ArgumentParser` through the helper. `wake-run`, `resume-run` and `stand-in` are left out of `Commands:` and still answer `--help`. `-v, --version` stays on `amoeba` only. `amoeba` with no command still exits 2.
  - [x] Update tests pinning argparse's `usage:` text (`tests/cli/test_read_side_cli.py`, `test_pause_cli.py`, others found by running the suite) mechanically. `test_the_command_is_listed_in_help_as_internal` is reversed by D8: assert `wake-run` is absent from `amoeba --help`; note it. `tests/test_contract_docs.py::_option_flags` must still find every command.
  - Note: the helpers are `top_parser`, `add_command` and `add_commands`; argparse adds `-h, --help` when it makes a parser, so the formatter moves it to the end of Options. D8's first sentence and its helper wording, and the component table, were updated in the design.
  - Note: `reply`'s `action` is shown by name, and its help names the three values, so no `{...}` list is printed anywhere (design D8 updated); its error message is unchanged.
  - Note: reversed by D8: `test_the_command_is_listed_in_help_as_internal` is now `test_the_internal_command_is_left_out_of_help`.
- [x] **Task 16 tests: `tests/cli/test_help_format.py`**
  - [x] Walk the parser tree from `build_parser()`: every parser uses the formatter class and has `-h, --help` as its last option.
  - [x] `amoeba --help`: starts `Usage: amoeba [options] [command]`, then the description, `Options:` with `-v, --version` and `-h, --help` last, `Commands:` with aligned lines and a wrapped line continuing in the description column; no `{`.
  - [x] `amoeba list --help` starts `Usage: amoeba list [options]` and `amoeba hub --help` starts `Usage: amoeba hub [options] [command]`; each has the description, `Options:` (and `Arguments:`/`Commands:` where they apply). `wake-run --help` prints the layout though `amoeba --help` does not list it. `amoeba` alone exits 2.

**Commit**: `feat: print every command's help in cf's layout`

- [x] **Task 17: Documents (Technical Scope)** (effort 2)
  - [x] `docs/cli-contract.md`: the `amoeba list` section (bare `list` is the members view, the `DefaultListView` fields `outcome`, `here`, `programs`, `members`, `settled`, a rejection is `status`'s rejected document); `amoeba status` gains `--all` (render only, not in `-j`); the table layout and colors (header bold, rule dim, `✓` green, `behind`/`ahead` yellow); the `status` section's Live sessions line and **Behind the hub** paragraph (lines 747–775) rewritten for the Version column and the under-table lines (D4); door version 5 and the refusal text; the help layout. Every sentence that says bare `list` shows what needs the PM, sessions, runs, waking or the sweep now says `status` (`grep -n '`list`' docs/cli-contract.md`).
  - [x] `docs/mcp-server.md` (the `list` row, and lines saying `list` shows sessions), `docs/squadron-hook.md` (line 61), `docs/store-contract.md` (the `machine_runs` paragraph, the sweep paragraph, and other lines saying `list` shows sessions or wakes), `docs/config-contract.md` (`session_stale_seconds` and `max_wakes_per_day` say `list`; they now say `status`), `README.md`.
  - [x] `tests/test_contract_docs.py`: add a check that `cli-contract.md` names each `DefaultListView` field in backticks and `status`'s `--all`.
  - [x] Success: `uv run pytest tests/test_contract_docs.py` passes; no doc sends a reader to bare `amoeba list` for requests, questions, sessions, runs or waking.
  - Note: also updated `docs/rules.md`, which described the old `list members` text.

**Commit**: `docs: describe the members list, status --all, tables and help layout`

- [x] **Task 18: Verification walkthrough and final validation** (effort 3)
  - [x] Automate the design's Verification Walkthrough as `tests/cli/test_readable_walkthrough.py` through `run_amoeba` in a fixture home: two programs (two members and one), one live session behind the hub (door version below `DOOR_VERSION`), and a fake `sq` listing runs in three directories. Add a delay setting to `tests/fake_sq.py` (`runs list`) and `tests/cf_stub.py` (`get`) if none exists. This test runs in `uv run pytest`, which CI runs, and step 7 is the slice's latency check.
    1. [x] Step 1: Here line, `Live sessions: program <id>`, header, rule, a row per session, `<version> behind`, the upgrade line, no `Behind the hub`.
    2. [x] Step 2: `status` piped has no `\x1b`.
    3. [x] Step 3: `status --all` prints the unplaced and other runs as tables; `status -j` equals `status --all -j`.
    4. [x] Step 4: `list` in a member checkout and from a non-project directory (`Members: every program`, three rows).
    5. [x] Step 5: `list -j` keys `here`, `members`, `outcome`, `programs`; with `--all` also `settled`.
    6. [x] Step 6: each subject view is a table.
    7. [x] Step 7: with each stub delayed 1 s, `status` takes under 3 s (the design's "about two seconds" plus process start-up; sequential calls take about 7 s), and the `cf` log holds one line per distinct directory. Update the design's step 7 to state the 3 s bound and note it here.
    8. [x] Step 8: `--help` of `amoeba`, `amoeba list`, `amoeba hub` per D8.
  - [x] Operator walkthrough by the implementing agent: run `status`, `status --all`, `list`, `list --all` and each subject in that fixture home and read the output as the person at the terminal; check each dead end in the design's operator-walkthrough list is closed. Record the steps and `Dead ends found: <list or none>` in the design's Implementation Notes.
  - [x] Confirm the checks of Tasks 1–17 passed; `uv run ruff format`, `uv run ruff check`, `uv run pyright` and `uv run pytest` pass; the live files changed in Task 8 pass. Set the design's and this file's `status` to `complete`.
  - Note: `tests/cf_stub.py` answers no `cf get`, so the delay and a call record went into `tests/cf_routing.py`, the stub that does (and `cf_delay_seconds` into `run_amoeba`). The fixture home is `tests/readable_home.py`, which also writes it for a walkthrough by hand. Its three run directories make one call after another about five delays, not seven; the design's step 7 states the 3 s bound.
  - Note (post-merge fix): the 3 s bound left 0.6 s of margin on a fast machine. The test now delays each stub 2 s and bounds `status` at 3.5 delays, and the design's step 7 says so.

**Commit**: `test: add the slice 269 walkthrough and record its results`

---

## Plan checks (done for this breakdown)

- **Leftover states.** The slice adds no stored state. A gather killed partway leaves at most a `cf` or `sq` child, which ends at its own timeout (`CF_GET_TIMEOUT_SECONDS`, the listing's timeout); Ctrl-C reaches it at once. Bare `list` stops the message and question sweeps, which `status` and `handle-pause` still run, and the run report, which `status` alone stores (design, State Management); its prune moves to the after-step (Task 5).
- **Commit markers.** Task 2 is independent of the reply shape. Tasks 5–8 share one marker: the reply shape, `DOOR_VERSION`, its renderer, `status --all` and the tests that read status views from bare `list` must land together, or the suite fails between them. Task 9's texts get their own marker. Each later marker leaves the baseline test passing.
