---
docType: review
layer: project
reviewType: code
slice: one-switch
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/266-slice.one-switch.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 91b6015fd61d903ab8f4bff1e9fc025a4723fbc1
reviewedBlob: 13ac0c21525888fc3653fa0d7334f941bf505e5f
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/operations/store_steps.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/store/set_aside.py"
  - "src/amoeba/hub/backups.py"
  - "src/amoeba/operations/adopt_local.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/operations/local_store.py"
  - "src/amoeba/wiring_pause.py"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/cli/commands.py"
  - "tests/mcp_server/test_tick.py"
  - "tests/test_old_command_names_gone.py"
  - "tests/store/test_relocate.py"
searches:
  - "grep backup_store|copy_store|verify_copy|compare_stores|summarize_store in /Users/manta/source/repos/manta/amoeba"
  - "grep legacy_home|prepare_home|prepare_state_home|state_move|way_of|WAY_DOOR|WAY_LOCAL|handle_pause_locally|local_served_edges|scratch_roots|legacy-move|moved state from in /Users/manta/source/repos/manta/amoeba"
  - "grep clock in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/deps.py"
  - "grep isinstance\\([^)]*(Steps|DoorSteps|LocalSteps)|client_file_path\\(\\)\\.(exists|is_file)|client_file\\.(exists|is_file)\\(\\)|client_path\\.exists\\(\\) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\b(state_move|state_move_store|state_move_dirs|state_move_types|prepare_state_home|prepare_home|legacy_home|way_of|WAY_DOOR|WAY_LOCAL|handle_pause_locally|local_served_edges|scratch_roots|count_rows|select_all_rows|copy_store|verify_copy|MoveHooks|MoveStep|legacy_state_home)\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^(CLI_CONTRACT|MCP_DOC|STORE_CONTRACT|CONFIG_CONTRACT|DOCS?)\\b.*= in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep A machine with no hub|0\\.3\\.8 in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep handle_pause_in\\(|calls_log_dir|append_call\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep os\\.path\\.(exists|isfile|isdir)|\\bexists\\(\\s*(layout\\.|client_file|client_path)|stat\\(\\) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep PACKAGE_NAME|^version = |^name = |0\\.3\\.8|UPGRADE_COMMAND *[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep def run\\[Request|class \\w+\\((?:.*)Steps\\b|way = |def work_waiting in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\\"door\\\"|\\\"local\\\"|'door'|'local' in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep log_failed_call\\(|except .*OPERATIONAL_ERRORS|except .*StoreError in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def client_file_path|def pinned_cert_path|CLIENT_FILE_NAME\\)|client_file=|def state_layout|def count_rows in /Users/manta/source/repos/manta/amoeba"
  - "grep f['\"]{1,3}\\s*(SELECT|UPDATE|DELETE|INSERT) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \\b(state_move|state_move_store|state_move_dirs|state_move_types|prepare_state_home|prepare_home|legacy_home|way_of|WAY_DOOR|WAY_LOCAL|handle_pause_locally|local_served_edges|scratch_roots|copy_store|verify_copy|compare_stores|summarize_store|MoveHooks|MoveStep|MOVE_LOCK_NAME|move_store|move_director\u2026 in /Users/manta/source/repos/manta/amoeba"
turns: 34
promptTokens: 2011736
cachedTokens: 1715075
cacheWriteTokens: 296635
completionTokens: 105440
durationSeconds: 450.8
costUsd: 0.660365
runId: run-20261214-p6-ed802174
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "`steps_for` takes a layout but reads the way from the environment"
    location: "src/amoeba/wiring_door.py:93"
  - id: F002
    severity: concern
    category: correctness
    summary: "The lock-file cleanup can delete a lock an old process still holds"
    location: "src/amoeba/operations/local_store.py:105-115"
  - id: F003
    severity: concern
    category: correctness
    summary: "A pause command decides the way twice, so a client file removed mid-command gives a misleading assertion"
    location: "src/amoeba/wiring_pause.py:85"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "Refusing `handle-pause` writes a calls-log line, which contradicts \"nothing was changed\""
    location: "src/amoeba/operations/local_store.py:80-84"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "`DoorSteps.work_waiting` can only return False in production"
    location: "src/amoeba/wiring_steps.py:123"
  - id: F006
    severity: note
    category: security-hygiene
    summary: "The test helper builds SQL with an f-string from runtime table names"
    location: "tests/store/test_relocate.py:28"
  - id: F007
    severity: note
    category: correctness
    summary: "Removed names may still be imported elsewhere"
    location: "unverified"
  - id: F008
    severity: note
    category: test-debt
    summary: "Route assertions in the one-switch test depend on code paths not shown in the diff"
    location: "tests/hub/test_one_switch.py#test_invoke_goes_the_way_the_machine_is_on_each_call"
---

# Review: code — slice 266

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 6 findings | $0.5075 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.1523 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 3 findings | $0.0006 |

## Findings

### [CONCERN] `steps_for` takes a layout but reads the way from the environment

`steps_for(layout, ...)` decides with `joined()` (lines 56-68), which reads `client_file_path()` and `pinned_cert_path()` from the environment (`config/home.py:198-210`). Its local branch then calls `open_state_store(layout)`, and that refusal reads `layout.client_file` (`operations/local_store.py:59`). In production the two agree, because `state_layout()` reads the same environment. For any other layout they can disagree, and `layout_under` exists to build those: its docstring says a test builds one "under its own directories". `tests/operations/handle_rig.py#handle_locally` passes such a layout to `handle_pause_in`, so the way it runs is set by the environment, not by the layout it was given. Deciding from the layout, for example with `joined_at(layout.client_file, layout.pinned_cert)` and `joined()` as the wrapper for `state_layout()`, would give one fact one source per run.

Reviewer: haiku-xhigh

Also raised by haiku: "`steps_for` decides "joined" from the environment, not from the layout it is given" (src/amoeba/wiring_door.py#steps_for)

`steps_for(layout, ...)` chooses `DoorSteps` or `LocalSteps` by calling `joined()`. `joined()` derives its path from the process environment (`client_file_path()` and `pinned_cert_path()`), so the `layout` argument plays no part in that decision. The same `layout` is then passed to `open_state_store(layout)`, which refuses based on `layout.client_file`. Callers can build a layout that does not match the environment, and the test helper `handle_locally` in `tests/operations/handle_rig.py` does exactly that with `layout_under(home, home, None)`. In that case the steps picked and the refusal read different files. The module and the rules test both describe a single switch (D1), and this makes the switch depend on two sources. Fix: decide from `layout.client_file` and `layout.pinned_cert` (or pass the decision in explicitly), so that `steps_for` and `open_state_store` read the same path.

### [CONCERN] The lock-file cleanup can delete a lock an old process still holds

`_delete_leftover_move_lock` runs on every open (line 132) and unlinks `.state-move.lock` whenever it is an empty regular file. Size is the only test. The 0.3.8 move opens that file with `"a"` and never writes it, so a file that is still locked is also empty. The deleted `state_move.py` says the lock exists so that "two processes never both move directories", and it holds the lock across `move_directories`. If a new-version command unlinks the file during such a move, the next 0.3.8 mover creates a fresh file, takes the lock, and can move the same entries at the same time. `_move_entry` uses fixed `.name.moving` names, so the two movers collide. This needs a machine with legacy directories and two old processes running, so it is unlikely. Either drop the cleanup, since the file is harmless and 0.3.8 is its only writer, or take `LOCK_EX | LOCK_NB` and unlink only while holding it. `test_the_leftover_move_lock_goes_only_when_it_is_empty` does not cover a held lock.

Reviewer: haiku-xhigh

### [CONCERN] A pause command decides the way twice, so a client file removed mid-command gives a misleading assertion

`handle_pause_in` picks its steps once with `steps_for` (line 51). `_door_register` then calls `route(...)` (line 85), and `route` checks `joined()` again (`src/amoeba/wiring_door.py:120`). If `amoeba leave` deletes the client file between those two checks, `route` returns `None`, and lines 86-87 raise `AssertionError("add through the door returns a set-up result")`. The message is wrong, and the user gets a crash rather than an error they can act on. The window is small. `invoke` does not have this problem: its second check, in `open_state_store`, refuses with a correct message. This is the one switch failing inside a single command. Either the register must stop re-deciding, or a `None` here should raise a `ClientFileError` that names the client file.

Reviewer: haiku-xhigh

### [NOTE] Refusing `handle-pause` writes a calls-log line, which contradicts "nothing was changed"

`refuse_old_store` tells the user "nothing was changed". For `handle-pause`, `cli/main.py:143-144` calls `log_failed_call` on any exit-3 error, and `cli/commands.py:259-263` appends a line to the state home's calls log. `tests/cli/test_old_state_cli.py#test_every_command_refuses_an_old_store_and_makes_none` asserts that exception, so its name ("makes none") is also wrong for that command. Either word the message as "no store was changed", or rename the test to say that `handle-pause` logs its refusal.

Reviewer: haiku-xhigh

### [NOTE] `DoorSteps.work_waiting` can only return False in production

`_work_waiting` (lines 246-251) returns `last.work` whenever it is set, and calls `steps.work_waiting()` only when it is not. `DoorSteps.work_waiting` returns `self.last.work is True` (line 126), so once that check has passed, the method returns `False` wherever it is reached. The method exists to meet the new `Steps` protocol. Only the unit test `test_the_door_steps_work_flag_is_the_last_replys_with_no_call` exercises its `True` case. Having `_work_waiting` call `steps.work_waiting()` alone would keep the behaviour and leave one reader of `last.work`.

Reviewer: haiku-xhigh

### [NOTE] The test helper builds SQL with an f-string from runtime table names

`_all_tables` runs `f'SELECT * FROM "{name}"'` on names read from `sqlite_master`. The project rule ("SQL composes from constants only", AGENTS.md) allows an f-string only from module-level constants. This runs on the test's own throwaway database, so the risk is nil. The diff removed `count_rows` and `select_all_rows` from `store/sql.py` for this reason, but this rewritten helper kept the pattern. Other test helpers do the same (e.g. `tests/hub/test_adopt.py:82`), so this is a repo-wide question rather than one for this diff alone.

Reviewer: haiku-xhigh

### [NOTE] Removed names may still be imported elsewhere

The diff removes `wiring_steps.steps_for`, `StateLayout.legacy_home`, `Deps.legacy_home`, `wiring.prepare_home`, `wiring_presence.way_of`, `wiring_pause.handle_pause_locally`, and the `operations.state_move*` modules. The changed files update every importer shown. Any module not in this diff that still uses those names will fail at import time. Run `ruff check` and the full suite, or search `src`, `tests` and `scripts` for these names, before merging.

Reviewer: haiku

### [NOTE] Route assertions in the one-switch test depend on code paths not shown in the diff

The test counts `Way.LOCAL` only when `wiring.place_served` runs, and `Way.DOOR` only when `wiring_door.call` runs, for each `decisions` call. The diff does not show `decisions` routing through either function. Served operations are also reached through `operations.served` and `served_runners`, as the old CLI test shows. If `decisions` takes another path, `went` will be incomplete and the test may fail or pass without checking the switch. Confirm the route for `decisions`, or assert on the way through an observable that every operation passes through.

Reviewer: haiku

### Run Digest

- Response length: 7614 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 34
- Tokens — prompt / cached / cache write / completion / reasoning: 2011736 / 1715075 / 296635 / 105440 / not computed
- Duration: 450.8 s
- Cost: $0.66
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
