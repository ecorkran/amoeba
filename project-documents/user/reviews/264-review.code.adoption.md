---
docType: review
layer: project
reviewType: code
slice: adoption
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/264-slice.adoption.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 9428b4ce89219c5149ac0bc0c22513830f5f241f
reviewedBlob: fee509a3a357108a883c8b56513231e18e61ec29
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/wiring.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/wiring_results.py"
  - "src/amoeba/operations/errors.py"
  - "src/amoeba/hub/start.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/cli/hub_commands.py"
  - "docs/cli-contract.md"
  - "src/amoeba/hub/upload.py"
  - "src/amoeba/store/relocate.py"
  - "src/amoeba/store/set_aside.py"
searches:
  - "grep write_closed_mark\\(|create_app\\(|handle_call\\(|StateLayout\\(|_open_read_only|_BAD_TOKEN|_declared_length|_header\\(|_token_hash\\(|_certificate_error|_address_hint|_peer\\(|_response\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep adopt|hub empty|closed mark|closed_mark in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep OPERATION_ERRORS|^from|^import|class .*Error in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep class StatusResult|problems|class StandingView|standing: in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep run_stand_in|stand_in|except in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/main.py"
  - "grep class StatusResult|class StandingView|^    problems:|^    standing: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def open_hub_store|def _open_store|\\.write\\(\\)|migrate\\(|def __init__|def open|_refuse_if_closed\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep def open_local_store|def write\\(|def read\\(|def call_scope|_refuse_if_closed\\(|def _open|def __init__|migrate\\(|BEGIN_IMMEDIATE|def close in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep between|def join|remove_client_files|write_client_file|except|raise|def _ in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/join.py"
  - "grep def _writes|def is_session_call|def keep|def _operation_reply|kept|keep_result|keep\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep ^type Reply|^Reply\\b|^Reply =|class Transaction|def __init__\\(|class HubRefusedError|self\\.code|^from dataclasses|^import dataclasses|def parse_reply|def parse_door_version in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep amoeba adopt|amoeba hub empty|--yes|hub_not_empty|schema_differs|copy_damaged|already_joined|no_store|store_closed|handed_over|loading|adoption|closed_mark\\.reason|written|replaced|back on its own store in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep Door|class Door in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/names.py"
  - "grep DEFAULT_RETRY|retry_seconds|retry_pause_seconds|READ_SECONDS|CONNECT_SECONDS|class DoorTimes|read_seconds|connect_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/times.py"
  - "list_files **/anyio/_core/_eventloop.py in /Users/manta/source/repos/manta/amoeba"
  - "grep DEFAULT_CAPACITY|total_tokens.*40|40 in /Users/manta/source/repos/manta/amoeba/.venv/lib/python3.13/site-packages/anyio/_backends/_asyncio.py"
  - "grep RefusalCode\\.[A-Z_]+\\s*:|case RefusalCode|assert_never\\(|RefusalCode\\.HUB_FAULT\\s*:|match .*code in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SIDECAR_SUFFIXES|SIDE_FILE_SUFFIXES|missing_ok=True|\\.unlink\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _backup_source|CONFIG_FILE_NAME|config_path|hub_file|def _backup_source in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep OperationName\\.LIST|StatusResult in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep async def _with_flag|async def _receive|def _write\\(|def _create|def _stopped|async def _copy_body|def _as_call|def _write_config|def adopt_begin|def delete_upload|def delete_adoption_copy|def _discard|def clear_loading_mark|def _clear_mark|except \\(OSError, http\\.client\\.HTTPException\\)|return None\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class UserConfig|^    [a-z_]+: .*=|^    [a-z_]+: (str|int|float|bool|list|tuple|dict|Path|Annotated) in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep state_layout|open_store|list_standing|StoreError|CONFIG_FILE_NAME|AmoebaHomeError in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep class Refuser|def refuse|def for_exception|logger\\.|log\\.|def _log in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/call_refusals.py"
  - "grep to_thread\\.run_sync\\(handle|to_thread\\.run_sync\\(self\\._take_flag|never touches a file or a store in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
turns: 41
promptTokens: 5953034
cachedTokens: 5529371
cacheWriteTokens: 423613
completionTokens: 164305
durationSeconds: 710.6
costUsd: 1.240069
runId: run-20261202-p6-94ea978a
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "A populated hub receives the whole upload before refusing it"
    location: "src/amoeba/hub/upload.py:177"
  - id: F002
    severity: concern
    category: security-hygiene
    summary: "`adopt_begin` replaces the hub's `config.yaml` before the load and keeps no copy"
    location: "src/amoeba/hub/adoption.py:133"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "Swallowed `OSError`/`HTTPException` in the upload client have no inline reason"
    location: "src/amoeba/client/adopt.py:236"
  - id: F004
    severity: concern
    category: correctness
    summary: "`AmoebaHomeError` is caught in `gather_standing` but no import for it appears in the diff"
    location: "src/amoeba/cli/stand_in_command.py#gather_standing"
  - id: F005
    severity: concern
    category: error-handling-observability
    summary: "Local store errors are no longer caught by the standing read"
    location: "src/amoeba/cli/stand_in_command.py#gather_standing"
  - id: F006
    severity: concern
    category: correctness
    summary: "`hub empty` without `--yes` on a hub with no records exits as rejected"
    location: "src/amoeba/cli/hub_commands.py#_run_empty"
  - id: F007
    severity: concern
    category: consistency-rot
    summary: "Schema-11 table tuple gains `adoption`, which the comment says belongs only to schemas 11 and 12"
    location: "tests/store/schema_11.py:117"
  - id: F008
    severity: concern
    category: error-handling-observability
    summary: "Swallowed transport exceptions in the upload retry loop have no justification comment"
    location: "src/amoeba/client/adopt.py#upload"
  - id: F009
    severity: note
    category: correctness
    summary: "`hub empty` exits 1 on an empty hub when no flag is given"
    location: "src/amoeba/cli/hub_commands.py:245"
  - id: F010
    severity: note
    category: documentation-drift
    summary: "The upload module's docstring overstates the thread rule"
    location: "src/amoeba/hub/upload.py:8"
  - id: F011
    severity: note
    category: other
    summary: "`declare` builds a fake `CallRequest` to reuse the token parser"
    location: "src/amoeba/hub/upload_headers.py:88"
  - id: F012
    severity: pass
    category: error-handling-observability
    summary: "The stand-in's standing read still catches store errors"
    location: "src/amoeba/cli/stand_in_command.py:166"
  - id: F013
    severity: pass
    category: correctness
    summary: "A hub restarted after a crash mid-load can start"
    location: "src/amoeba/hub/start.py:256"
  - id: F014
    severity: pass
    category: correctness
    summary: "`adopt` always has the hand-over result when `join` returns"
    location: "src/amoeba/wiring_adopt.py#adopt"
  - id: F015
    severity: note
    category: documentation-drift
    summary: "Test name does not match what it asserts"
    location: "tests/test_contract_docs.py#test_the_cli_contract_names_adopt_hub_empty_their_codes_and_leaves_new_line"
---

# Review: code — slice 264

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.9426 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.2975 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/amoeba/hub/upload.py:133 | The upload's flag wait parks shared worker threads for up to 120 s |
| haiku-xhigh | architectural-decay | CONCERN | src/amoeba/hub/adoption.py:53 | Three copies of "delete a file and its side files", and two near-identical mark clears |
| haiku | test-debt | CONCERN | tests/hub/test_adoption_load.py\#test_a_calling_machine_removed_during_the_upload_leaves_no_loading_mark | Test name says the machine is removed during the upload, but the test removes it before the load |

## Findings

### [CONCERN] A populated hub receives the whole upload before refusing it

`_with_flag` reads the entire body (`_receive`, up to `ADOPT_MAX_BYTES`, 1 GiB, in `src/amoeba/wire/times.py`) into `adoption-upload.sqlite3` and hashes it. Only then does `_load` reach `_begin_loading` (`src/amoeba/hub/adoption_load.py:83-86`), which refuses a hub that holds records. `_serve` (lines 113-127) checks headers, token and size, but not emptiness. Any valid token can therefore make a populated hub write up to 1 GiB to the state disk, and hold the flag, once per request, before the refusal. The comment in `tests/load/test_adopt_upload_load.py` describes this path as expected. The fix is to check `non_empty(record_counts(...))` in the thread step that already reads the token (`_machine`, line 117) and refuse `hub_not_empty` before the flag is taken. Keep the check inside `load` for the race.

Reviewer: haiku-xhigh

### [CONCERN] `adopt_begin` replaces the hub's `config.yaml` before the load and keeps no copy

`_write_config` (lines 87-99) overwrites the hub's `config.yaml` before the upload. That file holds the cost cap (`max_cost_usd`, `src/amoeba/config/user_config.py:79`) and the authorization rules (`authorize_items`, line 120). Three consequences follow:
- The previous file is in no backup. `BackupSource` takes only the store and the certificate and key (`src/amoeba/hub/start.py:164-165`, `src/amoeba/hub/admin.py:171`).
- If the adoption fails afterwards (the copy is rejected, or the reply is lost past the retry time), the replacement stays on the hub while the laptop rolls back. `docs/cli-contract.md:1425` says `replaced` but does not say the old file is gone or that a failed adoption leaves the new one.
- Any invited machine's token can set the hub's cost cap and policy whenever the hub holds no records.

Keep the previous file as a dated copy before replacing it, and document the failure case. Alternatively, write the file only after the load lands.

Reviewer: haiku-xhigh

### [CONCERN] Swallowed `OSError`/`HTTPException` in the upload client have no inline reason

The project rule (`AGENTS.md`, "Exception Handling"; `python.md`) requires a comment at each catch of a specific exception that says why swallowing is correct. The catch at lines 236-237 (`reply, version_header = None, None`, the retry path) and the one at lines 101-102 in `after_failed_send` have no comment. The reason appears only in the docstrings. `call()` (`src/amoeba/client/call.py:238`) has the same gap, from before this diff. Add a one-line comment at each site: a missing reply (timeout, reset, a non-HTTP answer) is what the retry exists for.

Reviewer: haiku-xhigh

### [CONCERN] `AmoebaHomeError` is caught in `gather_standing` but no import for it appears in the diff

The new `except AmoebaHomeError: raise` clause depends on that name being imported. The diff removes the `state_layout` import from the `amoeba.config.home` block and adds none for `AmoebaHomeError`. If the name is not imported elsewhere in the file, the except clause raises `NameError` the first time any exception reaches it. I could not confirm the import from the hunk.

Reviewer: haiku

### [CONCERN] Local store errors are no longer caught by the standing read

The old code caught `StoreError` from the local store and returned a "could not be read" line. The new code catches only `OPERATIONAL_ERRORS`. The hunk shows the tail of that tuple, not all of it. If `StoreError` is not in the tuple, a local store failure now escapes the hook instead of becoming the line the hook is meant to return. The hook's "never raise" intent in the new docstring would then be broken.

Reviewer: haiku

### [CONCERN] `hub empty` without `--yes` on a hub with no records exits as rejected

When the hub holds no records and `--yes` is not given, `_run_empty` prints "nothing to delete" and returns `EXIT_REJECTED` (exit 1). Nothing was refused, so a no-op is reported as a rejection. Scripts that check the exit code would see a failure. The `--yes` path on an empty hub also takes a backup and reports `emptied: true`.

Reviewer: haiku

### [CONCERN] Schema-11 table tuple gains `adoption`, which the comment says belongs only to schemas 11 and 12

The `TABLES` tuple's comment says it lists every table of schemas 11 and 12. The diff adds `"adoption"`, which is a schema-15 table. This is correct only if the count statements run after the store has been migrated. If they run on a raw schema-11 store, the `SELECT COUNT(*)` will fail. I could not confirm which case applies.

Reviewer: haiku

### [CONCERN] Swallowed transport exceptions in the upload retry loop have no justification comment

The loop's `except (OSError, http.client.HTTPException): reply, version_header = None, None` swallows the error with no inline comment. The project rule requires a comment on any specific swallowed exception. The docstring explains retry behavior generally, but this handler needs its own line saying why swallowing is correct here (no reply, so retry).

Reviewer: haiku

### [NOTE] `hub empty` exits 1 on an empty hub when no flag is given

`_run_empty` returns `EXIT_REJECTED` for every unconfirmed run. When the hub holds no records, the message says "nothing to delete", which is not a rejection, and a script reads exit 1 as a refusal. Return `EXIT_OK` when `result.counts` is empty. `tests/hub/test_hub_empty.py` covers only the non-empty case.

Reviewer: haiku-xhigh

### [NOTE] The upload module's docstring overstates the thread rule

The docstring says "the event loop never touches a file or a store". Refusals run on the loop: `_serve` calls `_refuse`, which calls `Refuser.refuse`, which calls `logger.warning` (`src/amoeba/hub/call_refusals.py:47`). That writes the rotating hub log file. The `call` route does the same, so this is an existing pattern. The guide still requires synchronous work in an async function to finish in under 1 ms worst case, and a log rotation does not promise that. Either state the exception in the docstring, or send refusal logging through a thread.

Reviewer: haiku-xhigh

### [NOTE] `declare` builds a fake `CallRequest` to reuse the token parser

`_as_call` builds a `CallRequest` with a made-up name and an empty body only so that `token_hash_of` can read the header. `token_hash_of` and `header_of` in `src/amoeba/hub/calls.py` need only the headers, so they could take the headers mapping directly. This is the kind of shim the "no cheap hacks" rule targets.

Reviewer: haiku-xhigh

### [PASS] The stand-in's standing read still catches store errors

The new `gather_standing` catches only `OPERATIONAL_ERRORS`. I checked that `OPERATION_ERRORS` includes `StoreError` (`src/amoeba/operations/errors.py:56`) and that `OPERATIONAL_ERRORS` spreads it (`src/amoeba/wiring.py:105-114`), so the old `except StoreError` behavior is kept. The `StatusResult` rejection branch is reachable as well, because `list_view.py:127` returns `StatusResult` for rejected lists.

Reviewer: haiku-xhigh

### [PASS] A hub restarted after a crash mid-load can start

`_open_store` opens the store through `Store.__init__`, which migrates on a raw connection (`src/amoeba/store/store.py:157`) rather than through `write()`. So `_refuse_if_closed` does not run there. `clear_after_crash` (line 256) then clears the `loading` mark. `test_a_start_clears_a_loading_mark_and_a_left_over_upload` covers this path; I did not run it.

Reviewer: haiku-xhigh

### [PASS] `adopt` always has the hand-over result when `join` returns

`join()` calls `between()` before it writes the client file (`src/amoeba/client/join.py:79`). Any exception skips the return, so `done[0]` is set whenever `join()` returns normally. The saved certificate is restored on any failure (`join.py:85-89`).

Reviewer: haiku-xhigh

### [NOTE] Test name does not match what it asserts

The name mentions a "new line", but the test checks command names, refusal codes, config outcomes and `BACK_ON_OWN_STORE_LINE` in the CLI contract. The name should describe the full set of checked names, or the test should be split.

Reviewer: haiku

### Run Digest

- Response length: 9109 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 41
- Tokens — prompt / cached / cache write / completion / reasoning: 5953034 / 5529371 / 423613 / 164305 / not computed
- Duration: 710.6 s
- Cost: $1.24
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
