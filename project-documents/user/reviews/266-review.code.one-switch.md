---
docType: review
layer: project
reviewType: code
slice: one-switch
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/266-slice.one-switch.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 48ef23572f7331bd2ad4efae32f498641e842e6c
reviewedBlob: d263598f2cf25b178772f6dc1dbee34f1dbff1ee
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/operations/local_store.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/operations/store_steps.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/wiring_pause.py"
  - "src/amoeba/mcp/tick.py"
  - "tests/store/relocate_support.py"
  - "tests/operations/layout_support.py"
  - "docs/cli-contract.md"
  - "docs/mcp-server.md"
  - "docs/store-contract.md"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/operations/naming.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/cli/commands.py"
searches:
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/local_store.py"
  - "grep class StepEdges|door_version|def local_edges|UPGRADE_COMMAND\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep state_move|legacy_home|prepare_home|prepare_state_home|way_of|WAY_DOOR|WAY_LOCAL|handle_pause_locally|scratch_roots|local_served_edges|copy_store|verify_copy|compare_stores|summarize_store|legacy_state_home|MOVE_LOCK|LEGACY_ASIDE|state-move in /Users/manta/source/repos/manta/amoeba"
  - "grep state_move|legacy_home|prepare_home|prepare_state_home|way_of|WAY_DOOR|WAY_LOCAL|handle_pause_locally|scratch_roots|local_served_edges|copy_store|verify_copy|compare_stores|summarize_store|legacy_state_home|MOVE_LOCK|LEGACY_ASIDE|state-move in /Users/manta/source/repos/manta/amoeba"
  - "grep (client_file|client_path|client_file_path\\(\\)|CLIENT_FILE|client)[\\w\\.\\(\\)]*\\.(exists|is_file)\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def (_refuse_admin_on_a_client|hub_container_command|_hub_address|change_address|hub_version|open_hub_store|check_laptop|joined|refuse_local_store_if_joined)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep outcome\\.machine|\\.machine\\b|machine_name\\(\\)|outcome\\.way|TickOutcome\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep except|last_error|raise in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tick.py"
  - "grep SELECT_MAX_ANSWER_SEQ|from amoeba\\.store\\.relocate import|from amoeba\\.store import sql|SIDECAR_SUFFIXES|open_read_only|backup_store|read_schema_version in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def run\\[Request: StepModel, Reply: StepModel\\] in /Users/manta/source/repos/manta/amoeba"
  - "grep PACKAGE_NAME\\s*[:=]|def work_waiting|way\\s*[:=]\\s*Way in /Users/manta/source/repos/manta/amoeba/src"
  - "grep PACKAGE_NAME in /Users/manta/source/repos/manta/amoeba"
  - "grep A machine with no hub|^CLI_CONTRACT|^MCP_DOC|CLI_CONTRACT\\s*[:=]|MCP_DOC\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep (moves? (legacy|the|state|its|old)|moved (on|at|by)|state move|legacy (store|state|home)|prepare|0\\.3\\.8|set aside|~/\\.config/amoeba) in /Users/manta/source/repos/manta/amoeba"
  - "grep legacy-|set-aside-|\\.moving|state-move|the one exception|XDG_STATE_HOME in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep Start-up|start-up|refuses|refuse|old store|before slice 228|pre-228 in /Users/manta/source/repos/manta/amoeba/docs/mcp-server.md"
  - "grep open_state_store|refuse_hub_home|refuse_old_store|ANSWERING_DIR_NAME|\\bPath\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/adopt_local.py"
  - "grep \\bPath\\b|ANSWERING_DIR_NAME|from pathlib in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/run_gather.py"
  - "grep self\\.path\\b|def path\\b|self\\._path\\b|def open\\(cls|def open\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep place_served|def _dispatch|OperationName\\.DECISIONS in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep steps_for\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep ^\\s+[A-Z_]+ = \"[a-z_]+\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/names.py"
  - "grep def cli_name|cli_name in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/names.py"
  - "grep \\b(Door|OperationName|tick_session|SessionTickRequest|HereNotAProject|PresenceDeps|shutil|StateLayout|state_layout|ClientFile|write_client_file|seed_store|example_config_text|LastReply|SessionIdentity|AmoebaScriptMissing|FAST|Iterator|HOME_VARIABLE)\\b in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/test_server_main.py"
  - "grep \\b(Door|OperationName|tick_session|SessionTickRequest|HereNotAProject|PresenceDeps|shutil|StateLayout|state_layout|ClientFile|write_client_file|seed_store|example_config_text|LastReply|SessionIdentity|AmoebaScriptMissing|FAST|Iterator|HOME_VARIABLE|store_path|config_path)\\b in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/test_server_main.py"
  - "grep NoReturn|^from amoeba import|import wiring_steps|wiring_steps in /Users/manta/source/repos/manta/amoeba/tests/test_after_step.py"
  - "grep def set_aside_stores|glob\\(|set-aside|SET_ASIDE|ASIDE_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/set_aside.py"
  - "grep WORK_REPLY_KEY|WORK_PROBLEM_REPLY_KEY in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep with_work\\(|def work_keys_reply|STEP_CALLS|def done_work|_work_keys_for in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep tick|presence|steps_for|open_state_store|session_step_source in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep refuse_local_store_if_joined|ClientFileError|AmoebaHomeError|AFTER_STEP_ERRORS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def name_members|unnamed_members\\(|if not .*unnamed|return$|project_details\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/naming.py"
  - "grep \\bmoved?\\b|the move|state move|legacy|prepare_|before any call is served|every reply in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep handle_pause_in\\(|steps_for\\(layout|session_step_source\\(|open_state_store\\(|check_local_home\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 59
promptTokens: 8108343
cachedTokens: 7766009
cacheWriteTokens: 342248
completionTokens: 116962
durationSeconds: 532.7
costUsd: 1.039762
runId: run-20261214-p6-ed802174
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: note
    category: documentation-drift
    summary: "Comments and docstrings describe behaviour the code no longer has"
    location: "src/amoeba/mcp/server.py:277"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "`PACKAGE_NAME` is defined twice, and the new refusal imports one copy"
    location: "src/amoeba/operations/local_store.py:15"
  - id: F003
    severity: note
    category: test-debt
    summary: "`handle_locally` takes a store it never uses"
    location: "tests/operations/handle_rig.py#handle_locally"
  - id: F004
    severity: note
    category: correctness
    summary: "Removed imports may leave dangling references"
    location: "unverified"
  - id: F005
    severity: note
    category: correctness
    summary: "Scan now includes a `scripts` directory that may not exist"
    location: "tests/test_old_command_names_gone.py"
---

# Review: code — slice 266

**Verdict:** PASS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 4 findings | $0.9014 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.1383 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/amoeba/wiring_door.py:96 | The way is decided in several places, and the local opener re-decides it from a different path source |
| haiku | test-debt | CONCERN | tests/mcp_server/test_tick.py\#test_a_changed_way_takes_a_new_baseline_and_sends_nothing | A "changed way" test can pass without changing the way |

## Findings

### [NOTE] Comments and docstrings describe behaviour the code no longer has

- `mcp/server.py:277-278` says "nothing local is moved or read". Nothing moves any more.
- `wiring_door.py:93-94` lists only `ClientFileError` under `Raises` for `steps_for`. The local branch can also raise `LocalStoreClosedError`, `HubHomeError` and `StoreError` from `open_state_store` (`local_store.py:112-114`).
- `wiring_steps.py:124-125` says "the hub sends the flag with every reply". The hub sets `work` only on done replies (`hub/call_work.py:125-128`, `flagged`), so refusals carry none. `DoorSteps.work_waiting` returns `False` for them, which is the intended behaviour, but the docstring does not say so.

Reviewer: haiku-xhigh

### [NOTE] `PACKAGE_NAME` is defined twice, and the new refusal imports one copy

`config/home.py:41` and `program_version.py:13` both define `PACKAGE_NAME = "amoeba-ai"`. The duplication predates this diff, but the new refusal message adds another reader that picks `program_version`'s copy, while `cli/parser.py:30` and `config/home.py:116` use the other. Keep one definition and import it everywhere.

Reviewer: haiku-xhigh

### [NOTE] `handle_locally` takes a store it never uses

`handle_locally(store, ...)` reads only `store.path` and opens a new connection through `open_state_store`. That opener also runs `act_as_local` and `give_old_rows_the_machine` writes on every call. The race test `test_two_calls_racing_on_a_done_request_claim_once` (`tests/operations/test_pause_held.py`) still races two connections, so its intent survives. But the `own` store it opens is never used, and a helper that accepts a `Store` and ignores it misleads readers. Have it take the path or the layout instead.

Reviewer: haiku-xhigh

### [NOTE] Removed imports may leave dangling references

Several hunks remove imports that may still be used elsewhere in the same file. I could not confirm this from the diff:
- `src/amoeba/wiring_steps.py` drops `UserConfig`, `StepEdges`, `LocalSteps` and `datetime`/`UTC`.
- `tests/hub/test_set_aside.py` drops `JoinError`.
- `src/amoeba/cli/init_command.py` calls `state_layout()` in a new line, but the hunk does not show it imported.
- `src/amoeba/operations/run_gather.py` drops `ANSWERING_DIR_NAME`.

Run ruff (F401/F821) or pyright to confirm.

Reviewer: haiku

### [NOTE] Scan now includes a `scripts` directory that may not exist

`SCANNED` gains `"scripts"`. If the repo has no `scripts/` directory and `_files()` does not skip missing entries, the scan will fail. `_files()` is not in the diff, so I could not check how it handles a missing path.

Reviewer: haiku

### Run Digest

- Response length: 3495 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 59
- Tokens — prompt / cached / cache write / completion / reasoning: 8108343 / 7766009 / 342248 / 116962 / not computed
- Duration: 532.7 s
- Cost: $1.04
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
