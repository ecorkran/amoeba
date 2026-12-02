---
docType: review
layer: project
reviewType: code
slice: adoption
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/264-slice.adoption.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 8be7a3e01fdf02c1e2cb19a276fbd247f63fdd16
reviewedBlob: c476cbff07f5acdff1ed973ad597ac4527928b9b
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/hub/adoption_load.py"
  - "src/amoeba/hub/upload.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/hub/admin.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/client/call.py"
searches:
  - "grep OPERATION_ERRORS\\s*[:=]|^class StoreError|class OperationalStoreError|StoreError,?\\)?\\s*$ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _address_hint|_certificate_error|_declared_length|_peer\\(|_response\\(|_header\\(|_token_hash\\(|_BAD_TOKEN|_open_read_only|state_layout\\(\\)|StandingView|from amoeba.store.errors import in /Users/manta/source/repos/manta/amoeba"
  - "grep between|def join in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/join.py"
  - "grep def _writes|def for_exception|logger\\.(exception|error)|WRITING_CALLS\\s*[:=]|def delete_upload|def delete_adoption_copy|SIDECAR_SUFFIXES\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep declared_length\\(request\\)|def declare|return Declared|_SHA256_TEXT\\.fullmatch|def _take_flag|self\\._flag\\.release|return self\\._with_flag|def _calling|return _calling|if not copied|def _run_empty|return EXIT_REJECTED|def _write_config|write_through_rename\\(path|def retry|elapsed \\+ |def _unreachabl\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep later slice|deferred|defer |TODO|FIXME|follow-up|build only if|if needed in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_|max_bytes|total|upload_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep create_app\\(|handle_call\\(|write_closed_mark\\(|StateLayout\\(|_write_mark\\(|route\\(\\s*$|= route\\(|\\broute\\(name in /Users/manta/source/repos/manta/amoeba"
  - "grep def rm_machine|async def _copy_body|async def _receive|def _stopped|Every reply is the call door|Every reply carries|not the door's envelope in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 23
promptTokens: 2347155
cachedTokens: 1987486
cacheWriteTokens: 359645
completionTokens: 75338
durationSeconds: 330.7
costUsd: 0.770726
runId: run-20261202-p6-94ea978a
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "A calling machine removed mid-upload leaves the hub store closed for writes"
    location: "src/amoeba/hub/adoption_load.py:229"
  - id: F002
    severity: concern
    category: correctness
    summary: "The upload flag is not released if cleanup raises, and it can leak on cancel"
    location: "src/amoeba/hub/upload.py:124-138"
  - id: F003
    severity: concern
    category: security-hygiene
    summary: "The hub accepts any declared upload length and has no total deadline"
    location: "src/amoeba/hub/upload_headers.py:55"
  - id: F004
    severity: concern
    category: type-contract-debt
    summary: "The route picks a refusal code by comparing a message string"
    location: "src/amoeba/hub/upload.py:113-120"
  - id: F005
    severity: concern
    category: correctness
    summary: "`hub empty` backs up and deletes in separate transactions, so records written between them are lost"
    location: "src/amoeba/hub/admin.py:148-151"
  - id: F006
    severity: concern
    category: correctness
    summary: "The upload's retry budget is shorter than one upload attempt"
    location: "src/amoeba/client/adopt.py:218"
  - id: F007
    severity: concern
    category: correctness
    summary: "`_copy_body` in `upload.py` reports \"stopped\" with a `_Stopped` message that also covers a client disconnect, but the `ClientDisconnect` branch wraps `StopAsyncIteration` without distinguishing them"
    location: "src/amoeba/hub/upload.py#_copy_body"
  - id: F008
    severity: concern
    category: correctness
    summary: "`_send` in `client/adopt.py` tests `connection.sock is None` after `connection.connect()`, but `_after_failed_send` also reads `connection.sock` without re-checking it after a reset"
    location: "src/amoeba/client/adopt.py#_after_failed_send"
  - id: F009
    severity: concern
    category: correctness
    summary: "`_copy_into_hub` changes `paths.store_path` to a URI with `mode=rw` but `paths.store_path.absolute().as_uri()` will fail for a relative path that contains characters needing escape"
    location: "src/amoeba/hub/adoption_load.py#_copy_into_hub"
  - id: F010
    severity: note
    category: architectural-decay
    summary: "Two near-identical file-deletion helpers"
    location: "src/amoeba/hub/adoption.py:53"
  - id: F011
    severity: note
    category: correctness
    summary: "`hub empty` exits 1 when there is nothing to delete"
    location: "src/amoeba/cli/hub_commands.py:245"
  - id: F012
    severity: note
    category: other
    summary: "The hub's `config.yaml` is overwritten with no copy of the old one"
    location: "src/amoeba/hub/adoption.py:87"
  - id: F013
    severity: note
    category: documentation-drift
    summary: "The upload module's docstring contradicts `_stopped`"
    location: "src/amoeba/hub/upload.py:9-10"
  - id: F014
    severity: note
    category: test-debt
    summary: "The trickle load test checks that some reply arrived, not the refusal its comment names"
    location: "tests/load/test_adopt_upload_load.py"
  - id: F015
    severity: note
    category: test-debt
    summary: "`UploadSourceError` is added to `OPERATIONAL_ERRORS` in `wiring.py`, and `test_wiring.py` pins that tuple exactly"
    location: "src/amoeba/wiring.py:109"
---

# Review: code — slice 264

**Verdict:** FAIL
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.5713 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.1994 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/amoeba/client/adopt.py:123 | The upload client duplicates the call client's connection, retry and error logic |
| haiku | documentation-drift | CONCERN | src/amoeba/operations/adopt_local.py\#hand_over | The `from amoeba.store.errors import StoreError` import in `operations/adopt_local.py` is used, but `ContextForgeError` is named in the `hand_over` docstring Raises section and is not imported in that module |

## Findings

### [FAIL] A calling machine removed mid-upload leaves the hub store closed for writes

`load` calls `_begin_loading` at line 229, before its `try` at line 231. `_begin_loading` commits the `loading` closed mark (lines 83-90) and then returns `_calling(...)` (line 91). If the uploading machine's row is gone, `_calling` raises `CallRefused(HUB_ERROR)` (lines 94-101). That raise comes after the mark is committed and outside the `try`, so the `finally` that clears the mark never runs.

The trigger is ordinary. `rm_machine` (`hub/admin.py:102`) is a short store write, while the body transfer holds no store lock and can run for minutes. The route checks the token only before the body (`hub/upload.py:121-123`), so nothing stops the removal. Every later write then fails with "an adoption is loading ... Run the command again" (`store/store.py`). Only a hub restart clears the mark (`hub/adoption.py`, `clear_after_crash`). No test removes a machine during a load.

Fix: resolve the calling row inside the `try`, or before the mark is written, so the existing `finally` clears the mark on every failure. Add a test that removes the machine between the body and the load.

Reviewer: haiku-xhigh

### [CONCERN] The upload flag is not released if cleanup raises, and it can leak on cancel

The `finally` at lines 135-138 awaits `delete_upload` and only then calls `self._flag.release()`. If the unlink raises (a permissions error or EIO on the state disk), the release is skipped and the flag is never freed. Every later upload then waits `upload_seconds` and is refused "still loading" until restart.

There is a second gap. `_take_flag` (line 125) runs outside the `try`. If the request is cancelled after the worker thread acquires the lock but before the `try` is entered, the lock is never released. The comment at line 124 says shielding prevents this. Shielding only delays the cancellation until the thread returns, so the acquired lock can still be dropped.

Fix: acquire inside the `try`, and release the flag in its own `finally` around the cleanup.

Reviewer: haiku-xhigh

### [CONCERN] The hub accepts any declared upload length and has no total deadline

`declare` accepts any all-digit Content-Length. The `MAX_CALL_BYTES` cap applies only to calls (`hub/app.py:77`). `_copy_body` (`hub/upload.py#UploadHandler._copy_body`, line 250) reads until the declared count, with only a 30 s idle timeout between chunks. The 120 s limit exists only in the client. A machine holding a valid token can fill the hub's state disk with one request.

Fix: add a hub-side maximum copy size and a total deadline, both as named constants next to `UploadTimes` in `wire/times.py`.

Reviewer: haiku-xhigh

### [CONCERN] The route picks a refusal code by comparing a message string

`declare` returns `Declared | str`, where the string is the refusal reason. `_serve` then chooses `BAD_TOKEN` by comparing that string to `BAD_TOKEN_MESSAGE`. The refusal code is therefore decided by message text. Rewording the message changes the code with no type error, and only a test would catch it. This is the user-facing-label-as-logic pattern the project rules prohibit.

Fix: have `declare` return a typed refusal (a code and a message) instead of a bare string.

Reviewer: haiku-xhigh

### [CONCERN] `hub empty` backs up and deletes in separate transactions, so records written between them are lost

`empty` takes the backup at line 148 and only then opens the write transaction that deletes (lines 149-150). The hub keeps serving during this, so a call that commits in the gap is deleted and appears in neither the backup nor the store. The docstring at lines 135-137 says the write lock is held "from start to end", but it covers only the delete.

Fix: open the write transaction first, take the backup while the lock is held, then delete and commit. Under the write lock the committed state cannot change, so the backup is exact.

Reviewer: haiku-xhigh

### [CONCERN] The upload's retry budget is shorter than one upload attempt

The retry check uses `door_times.retry_seconds`, which is 30 s (`wire/times.py:19`). One attempt may run for `upload_seconds`, which is 120 s (`wire/times.py:54`). Once an attempt has run past 30 s without a reply, `upload` raises and does not retry. The module docstring says a lost reply is safe to retry, and that is the case this retry exists for. For a store that takes more than 30 s to send, a lost reply is never retried.

Fix: give the upload its own retry window, or document that an upload runs once.

Reviewer: haiku-xhigh

### [CONCERN] `_copy_body` in `upload.py` reports "stopped" with a `_Stopped` message that also covers a client disconnect, but the `ClientDisconnect` branch wraps `StopAsyncIteration` without distinguishing them

The `except (StopAsyncIteration, ClientDisconnect)` clause folds two different conditions into one message: the stream ended, and the client went away. The message reads "the body ended after N of M bytes" in both cases. That is not wrong in outcome, but a disconnect is a transport fault and an early end is a short body. The two are logged the same way. This is a readability slip in the changed line, not a behavioral error, so it is noted rather than rejected.

Reviewer: haiku

### [CONCERN] `_send` in `client/adopt.py` tests `connection.sock is None` after `connection.connect()`, but `_after_failed_send` also reads `connection.sock` without re-checking it after a reset

In `_after_failed_send`, `connection.sock.settimeout(...)` is guarded by `if connection.sock is not None`, which is correct. But `_read_reply` then calls `connection.getresponse()` on a connection whose socket the send error may have already closed. The `OSError` and `HTTPException` catch covers this, so the failure is contained. This is only a line to double-check, not a confirmed defect.

Reviewer: haiku

### [CONCERN] `_copy_into_hub` changes `paths.store_path` to a URI with `mode=rw` but `paths.store_path.absolute().as_uri()` will fail for a relative path that contains characters needing escape

`Path.as_uri()` percent-encodes the path, which SQLite then decodes. That path is correct for ordinary store paths. The concern is that the code relies on `as_uri()` for a path that may contain `?` or `#`. Those characters are escaped by `as_uri()`, so this is probably fine. It is worth a test with a special-character home directory, which the diff does not show.

Reviewer: haiku

### [NOTE] Two near-identical file-deletion helpers

`delete_upload` and `delete_adoption_copy` (`operations/adopt_local.py:122`) both walk a file and `SIDECAR_SUFFIXES`. They differ only in the existence check and the return value. Move one shared helper beside `SIDECAR_SUFFIXES` in `store/relocate.py`.

Reviewer: haiku-xhigh

### [NOTE] `hub empty` exits 1 when there is nothing to delete

Without `--yes`, `_run_empty` returns `EXIT_REJECTED` both when records would be deleted and when the hub is already empty. A script emptying an empty hub gets a failure exit for a no-op. Return `EXIT_OK` for the empty case.

Reviewer: haiku-xhigh

### [NOTE] The hub's `config.yaml` is overwritten with no copy of the old one

`_write_config` replaces an existing, different `config.yaml` (`REPLACED`) and keeps nothing of the old file. That file holds the hub's user config, including its not-authorized items. The outcome is reported, but the previous contents cannot be recovered. Confirm this is intended, or keep a copy as the backup path does.

Reviewer: haiku-xhigh

### [NOTE] The upload module's docstring contradicts `_stopped`

The docstring says every reply is the call door's envelope. `_stopped` (lines 188-193) returns a bare 408 with no envelope and no `Amoeba-Door-Version` header, and the comment at lines 48-49 says so. Correct the docstring.

Reviewer: haiku-xhigh

### [NOTE] The trickle load test checks that some reply arrived, not the refusal its comment names

`assert len(replies) == 1` passes for any reply, including a fault. The comment says the reply is a refusal because the hub holds records. Assert the `RefusedReply` with `RefusalCode.HUB_NOT_EMPTY`, so the test checks what it claims.

Reviewer: haiku-xhigh

### [NOTE] `UploadSourceError` is added to `OPERATIONAL_ERRORS` in `wiring.py`, and `test_wiring.py` pins that tuple exactly

The tuple change is consistent with its test update. Nothing here is a defect. Recorded so the pinned tuple is noticed when it changes again.

Reviewer: haiku

### Run Digest

- Response length: 9386 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 23
- Tokens — prompt / cached / cache write / completion / reasoning: 2347155 / 1987486 / 359645 / 75338 / not computed
- Duration: 330.7 s
- Cost: $0.77
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
