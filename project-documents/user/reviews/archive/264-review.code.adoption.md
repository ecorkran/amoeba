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
reviewedSha: c531ab465499859878ecd57df9025c9ecaf8be9e
reviewedBlob: dc759d0d3471cf8021b761b7b5a5072b61bb9267
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/store/relocate.py"
  - "src/amoeba/hub/upload.py"
  - "src/amoeba/hub/start.py"
  - "src/amoeba/client/call.py"
  - "docs/store-contract.md"
  - "src/amoeba/store/store.py"
searches:
  - "grep _open_read_only|_certificate_error|_address_hint|_declared_length|_token_hash\\(|_header\\(|_BAD_TOKEN|_peer\\(|_response\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep create_app\\(|handle_call\\(|write_closed_mark\\(|StateLayout\\(|\\binvoke\\(|\\bcall_result\\(|\\broute\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep state_layout|open_store|StoreError|list_standing|AmoebaHomeError|is_rejected|StatusResult|StandingView in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep OPERATION_ERRORS\\s*[:=]|OPERATION_ERRORS: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def call\\(|^def result_of_reply|^def _attempt|MACHINE_PLACEHOLDER\\s*[:=]|WRITING_CALLS|UNKNOWN_ADVICE\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/call.py"
  - "grep take_backup|def backup|^from|^import|def refuse\\b|def for_exception|class CallRefused|def __init__ in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/admin.py"
  - "grep def refuse|def for_exception|class Refuser in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/call_refusals.py"
  - "grep class CallRefused in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep load_config|needs_config|NEEDS_CONFIG|def _writes|ADOPT_BEGIN|adopt in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep def _needs_config|def _writes|_needs_config\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep amoeba adopt|hub empty|hub_not_empty|copy_damaged|closed_mark|adoption in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep CLI_CONTRACT\\s*=|STORE_CONTRACT\\s*= in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep SIDECAR_SUFFIXES|def _delete_store|def delete_upload|def delete_adoption_copy in /Users/manta/source/repos/manta/amoeba/src"
  - "grep EXIT_ERROR\\s*[:=]|EXIT_REJECTED\\s*[:=]|EXIT_FAILED\\s*[:=]|EXIT_OK\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/exit_codes.py"
  - "grep EXPECTED_SCHEMA_VERSION|== 14|== 15 in /Users/manta/source/repos/manta/amoeba/tests/store"
  - "grep ^from|^import|class AdoptConfig|class AdoptBeginDocument|model_config|class RefusalCode in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "grep class StandingView|class StatusResult|def is_rejected|problems in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class StandingView|def is_rejected|standing: |problems:  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep any machine|any token|token holder|trust|config.yaml in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/264-slice.adoption.md"
  - "grep \\.upload\\b|handed\\.|HandOver\\(|upload=result|def hand_over|def delete_adoption_copy|def _attempt|def upload\\(|def _discard|def delete_upload|def _begin_loading|write_closed_mark\\(|mark\\[1\\] or|def _refuse_if_closed|def _calling|LOADING\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def read\\(|def write\\(|def call_scope|def act_as|_connect|connect\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep def _hub_counts|def _upload_files|def copy\\(|def laptop_copy|def hub_counts|seed_every_table\\(store\\)|backup_store\\(laptop|DELETE FROM adoption|done\\.append|handed, config = done\\[0\\]|def between|def adopt\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep done\\.append|handed, config = done\\[0\\]|def between|def adopt\\(|counts=handed\\.counts in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_adopt.py"
  - "grep select|extend-select|PLR|ignore|\\[tool\\.ruff|\\[tool\\.pyright|typeCheckingMode in /Users/manta/source/repos/manta/amoeba"
  - "grep def load\\(|def _prepare\\(|def _prepare_upload\\(|def call_result\\(|def _operation_reply\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep hub empty|nothing to delete|EXIT_REJECTED|exit 1 in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep ^PRIVATE_FILE_MODE|^BUSY_TIMEOUT_SECONDS|^def read_client_address|^def set_aside_stores|^def read_config_text|^def optional_integer|^def optional_text|^LOCAL_MACHINE_NAME|^def open_state_store|^SELECT_OWNER_IDS|^def machine_name|^BEGIN_IMMEDIATE|^COMMIT|^def pinned_context|^def user_config_from_text\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep RefusalCode\\.[A-Z_]+\\s*:|case RefusalCode\\.|in RefusalCode\\b|for code in RefusalCode|set\\(RefusalCode\\)|len\\(RefusalCode\\) in /Users/manta/source/repos/manta/amoeba/src"
turns: 46
promptTokens: 5654231
cachedTokens: 5222280
cacheWriteTokens: 431903
completionTokens: 133294
durationSeconds: 573.5
costUsd: 1.153829
runId: run-20261202-p6-94ea978a
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: type-contract-debt
    summary: "The hub's `loaded` reply is not checked before the laptop closes its store"
    location: "src/amoeba/operations/adopt_local.py:198"
  - id: F002
    severity: concern
    category: type-contract-debt
    summary: "A null `closed_mark.reason` is silently read as `handed_over`"
    location: "src/amoeba/store/store.py:266"
  - id: F003
    severity: concern
    category: consistency-rot
    summary: "`closed_mark.hub_address` holds a store path for `loading` marks, which contradicts the contract"
    location: "src/amoeba/hub/adoption_load.py:91"
  - id: F004
    severity: concern
    category: error-handling-observability
    summary: "`gather_standing` calls `invoke` without catching `StepReplyError`-free paths consistently, and its `isinstance` fallthrough raises `TypeError` on a hook path"
    location: "src/amoeba/cli/stand_in_command.py#gather_standing"
  - id: F005
    severity: concern
    category: type-contract-debt
    summary: "Inconsistent comparison of `closed_mark` reason fallback"
    location: "src/amoeba/store/store.py#_refuse_if_closed"
  - id: F006
    severity: concern
    category: error-handling-observability
    summary: "`_load` in `hub/upload.py` catches `Exception` and re-wraps without logging"
    location: "src/amoeba/hub/upload.py:_load"
  - id: F007
    severity: concern
    category: correctness
    summary: "Unused `_read_reply` return path on a stopped upload in `after_failed_send`"
    location: "src/amoeba/client/adopt.py:after_failed_send"
  - id: F008
    severity: note
    category: architectural-decay
    summary: "The client's upload attempt repeats the connection setup of `call._attempt`"
    location: "src/amoeba/client/adopt.py:126"
  - id: F009
    severity: note
    category: performance-resource
    summary: "The upload route parses its headers on the event loop"
    location: "src/amoeba/hub/upload.py#UploadHandler._serve"
  - id: F010
    severity: note
    category: security-hygiene
    summary: "Any invited machine's token can replace an empty hub's config and store"
    location: "src/amoeba/hub/adoption.py:102"
  - id: F011
    severity: note
    category: other
    summary: "`hub empty` on an already-empty hub exits 1"
    location: "src/amoeba/cli/hub_commands.py:239-245"
  - id: F012
    severity: note
    category: architectural-decay
    summary: "Test helpers are duplicated across the adoption test modules"
    location: "tests/hub/test_adoption_load.py:59"
  - id: F013
    severity: note
    category: test-debt
    summary: "Some test assertions are weaker than their names say"
    location: "tests/hub/test_adopt_cut_off.py#test_a_hub_too_slow_for_the_time_allowed_stops_adopt_and_marks_nothing"
  - id: F014
    severity: note
    category: consistency-rot
    summary: "A second `LOCAL_MACHINE_NAME = \"local\"` exists outside this diff"
    location: "src/amoeba/wiring_presence.py:95"
  - id: F015
    severity: note
    category: consistency-rot
    summary: "`AdoptRejectCode` values are sourced from `RefusalCode` enum members"
    location: "src/amoeba/operations/adopt_local.py#AdoptRejectCode"
  - id: F016
    severity: note
    category: test-debt
    summary: "Test `test_a_hub_with_no_config_gets_the_laptops_then_says_same_then_replaced` asserts on file modification time"
    location: "tests/hub/test_adopt_begin.py#test_a_hub_with_no_config_gets_the_laptops_then_says_same_then_replaced"
---

# Review: code — slice 264

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.9580 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.1958 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/amoeba/hub/adoption.py:53 | The "delete a store and its side files" loop is written three times, two of them new |
| haiku | architectural-decay | CONCERN | src/amoeba/hub/upload.py:_STOPPED_STATUS and src/amoeba/client/adopt.py:_unreachable | Hard-coded magic constants duplicated across hub and client |

## Findings

### [CONCERN] The hub's `loaded` reply is not checked before the laptop closes its store

`client/adopt.py` `upload()` returns the hub's result document, and `hand_over` stores it as `HandOver.upload` at line 198. Nothing reads that field. `wiring_adopt.py` line 142 unpacks `done[0]` and uses only the laptop's own counts (line 146). The closed mark is written at line 191 on any `done` envelope. The code never checks `outcome == "loaded"` or that the counts match what was sent. A misbehaving hub that answers `ready`, or any other document, would leave the laptop's store closed while the hub may hold nothing. No test covers a non-`loaded` reply. Validate the reply at the trust boundary (a typed model keyed on `ADOPT_OUTCOME_KEY` and `ADOPT_COUNTS_KEY`) and fail before the mark is written.

Reviewer: haiku-xhigh

### [CONCERN] A null `closed_mark.reason` is silently read as `handed_over`

`ClosedMarkReason(mark[1] or ClosedMarkReason.HANDED_OVER)` maps NULL to a value. The project rule against silent fallbacks applies here. `src/amoeba/store/schema/015_adoption.sql` adds the column with no backfill, so every pre-015 mark stays NULL. The design (D6) documents this choice, so it is deliberate, but the guarantee can be enforced in the schema instead. Backfill the column (in 015 if it has not run on any store, otherwise in a new migration), then read `reason` strictly. `tests/store/test_closed_mark.py::test_a_mark_with_no_reason_reads_as_handed_over` pins the fallback and would change with it.

Reviewer: haiku-xhigh

### [CONCERN] `closed_mark.hub_address` holds a store path for `loading` marks, which contradicts the contract

`_begin_loading` writes `str(paths.store_path)` into `hub_address`. `docs/store-contract.md:445` defines that column as "The hub's `host:port` the store went to." Nothing reads the value for a loading mark (`_refuse_if_closed` uses it only in the handed-over branch), so behaviour is correct. But one column now holds two meanings, and the contract describes only one. Either document the placeholder in the column table or use a value the column's definition allows.

Reviewer: haiku-xhigh

### [CONCERN] `gather_standing` calls `invoke` without catching `StepReplyError`-free paths consistently, and its `isinstance` fallthrough raises `TypeError` on a hook path

The new `gather_standing` ends with `raise TypeError(f"list standing gave a {type(result).__name__}")`. The stand-in is a hook that must not wait or crash, and `judge` does not catch `TypeError`. Any future `OperationResult` variant that is neither `StandingView` nor a rejected `StatusResult` will propagate out of the hook as an uncaught exception instead of the "(the standing answers could not be read: …)" line the function is documented to return. The docstring promises "or a line saying why none could be read", so this contradicts the contract. Either return a placeholder line and log at ERROR, or narrow the type check so the fallthrough is unreachable by design.

Reviewer: haiku

### [CONCERN] Inconsistent comparison of `closed_mark` reason fallback

`reason = ClosedMarkReason(mark[1] or ClosedMarkReason.HANDED_OVER)` uses a null-to-default fallback. The project's core principle forbids silent fallback values. The migration comment justifies it for pre-015 rows, but the same fallback is applied to any row with a null reason, including a row written by a future bug. The `CHECK (reason IS NULL OR reason IN (...))` constraint admits nulls, so the fallback is reachable for new writes too. Consider making the column `NOT NULL` for new rows or failing explicitly on null for post-015 stores.

Reviewer: haiku

### [CONCERN] `_load` in `hub/upload.py` catches `Exception` and re-wraps without logging

The `except Exception as error:` branch returns `self._reply(refuser.for_exception(error, machine))`. The rule requires a top-level boundary handler, and this is one, but `UploadHandler.__call__` already has the same boundary, so this inner catch is a second boundary for the same request. The `refuser.for_exception` path is responsible for logging, but the hunk does not show it logging at ERROR with `logger.exception`. Verify that `for_exception` logs with the traceback; if not, add it here.

Reviewer: haiku

### [CONCERN] Unused `_read_reply` return path on a stopped upload in `after_failed_send`

`after_failed_send` sets `connection.sock.settimeout(door_times.read_seconds)` but `_read_reply` is called even when the send failed because the socket is in an unknown state. The `except (OSError, http.client.HTTPException)` only catches on the read; if `connection.sock` became `None` between the check and the call, `connection.getresponse()` may raise `AttributeError` rather than an `OSError`, which is not caught. Guard the `getresponse` call on `connection.sock is not None` as well.

Reviewer: haiku

### [NOTE] The client's upload attempt repeats the connection setup of `call._attempt`

`client/adopt.py::_attempt` and `client/call.py::_attempt` (line 138) both split the address, build an `HTTPSConnection` with the pinned context, connect, and close in `finally`. The streaming send differs, so the whole function should not be shared. The connect-and-close shell could be one helper in `call.py`.

Reviewer: haiku-xhigh

### [NOTE] The upload route parses its headers on the event loop

`_serve` calls `declare(request)` directly inside an `async def`. `hub/upload_headers.py#declare` runs `TypeAdapter.validate_json` on the counts header there. The project rule requires sync work in async functions to be bounded at under 1 ms. In practice the input is small, but the bound comes only from whatever header size the server accepts, which this code neither states nor enforces. Bound the header length explicitly, or run `declare` in a worker thread.

Reviewer: haiku-xhigh

### [NOTE] Any invited machine's token can replace an empty hub's config and store

`adopt_begin` and `POST /adopt/store` are authorized by the bearer token alone. On a hub with no records, any machine that was invited, not only the operator, can overwrite `config.yaml` (outcome `replaced`, with no copy of the old text kept) and then load its own store in place of the hub's. Each upload may also write up to 1 GiB to the hub's state disk. The design accepts this trust model, so treat it as a point to confirm, not a defect.

Reviewer: haiku-xhigh

### [NOTE] `hub empty` on an already-empty hub exits 1

Without `--yes`, `_run_empty` prints "the hub holds no records; nothing to delete" and returns `EXIT_REJECTED`. The CLI contract defines exit 1 as "the operation refused the request", which does not describe this case. Exit 0 would fit, or the contract should say so. No test pins the empty-hub exit code.

Reviewer: haiku-xhigh

### [NOTE] Test helpers are duplicated across the adoption test modules

The `copy` fixture repeats `tests/hub/upload_support.py::laptop_copy` (line 62), and `test_a_store_path_with_characters_a_uri_escapes_is_loaded` (around line 345) repeats it a second time. `_hub_counts` is redefined in `tests/client/test_adopt_client.py:51`, `tests/hub/test_adopt_upload.py:61`, `tests/hub/test_adopt_upload_limits.py:20` and `tests/hub/test_adoption_load.py:96`, although `tests/hub/adopt_support.py:37` already has `hub_counts`. `_upload_files` is duplicated in `test_adopt_upload.py:66` and `test_adopt_upload_limits.py:25`.

Reviewer: haiku-xhigh

### [NOTE] Some test assertions are weaker than their names say

`assert hub_counts(slow_hub) == dict.fromkeys(hub_counts(slow_hub), 0)` calls the helper twice and compares the result to itself with zeros. It is a check that every count is zero, but it reads as a comparison. `tests/hub/test_adopt_refused.py#test_a_hub_on_another_schema_is_schema_differs` has the same pattern. The upload tests already use `non_empty(...) == {}`, which is clearer. In `tests/hub/test_adopt_upload_limits.py#test_the_flag_is_released_when_deleting_the_upload_raises`, `isinstance(first, (DoneReply, RefusedReply))` accepts any refusal for the first upload. The second upload still catches a leaked flag, so the test is useful, but the first assertion checks less than its comment says.

Reviewer: haiku-xhigh

### [NOTE] A second `LOCAL_MACHINE_NAME = "local"` exists outside this diff

`store/machines.py:31` defines the same value, and the adoption rename (`RENAME_LOCAL_MACHINE`) matches on the `store.machines` one. The project rule is to define a comparison value once. This is pre-existing and not part of the diff, so I am noting it rather than blaming the branch.

Reviewer: haiku-xhigh

### [NOTE] `AdoptRejectCode` values are sourced from `RefusalCode` enum members

Two members (`HUB_NOT_EMPTY`, `SCHEMA_DIFFERS`) reuse `RefusalCode` values by reference. This works, but it means the laptop's rejection vocabulary silently changes if the wire enum changes. This is an informational point about coupling, not a defect.

Reviewer: haiku

### [NOTE] Test `test_a_hub_with_no_config_gets_the_laptops_then_says_same_then_replaced` asserts on file modification time

Comparing `st_mtime_ns` before and after a `SAME` write is sensitive to filesystem timestamp granularity. It can pass vacuously on filesystems with coarse mtime. Prefer asserting the write was not attempted through a spy, or compare inode and content.

Reviewer: haiku

### Run Digest

- Response length: 10147 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 46
- Tokens — prompt / cached / cache write / completion / reasoning: 5654231 / 5222280 / 431903 / 133294 / not computed
- Duration: 573.5 s
- Cost: $1.15
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
