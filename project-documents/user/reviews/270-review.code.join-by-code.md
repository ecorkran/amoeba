---
docType: review
layer: project
reviewType: code
slice: join-by-code
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/270-slice.join-by-code.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 93686cb9a6ccc1bbec5bb20c64e0968f43c584c3
reviewedBlob: fe988c5e5c02f8559b480e076130f99e5bfabbe2
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/hub/join_exchange.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/client/exchange.py"
  - "src/amoeba/wire/address.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/wiring_adopt.py"
  - "src/amoeba/client/adopt.py"
  - "tests/wire/test_address.py"
  - "docs/hub-setup.md"
  - "tests/hub/test_admin.py"
searches:
  - "grep RESULT_TOKEN_KEY|RESULT_HUB_PROOF_KEY|join_line|parse_join_line|normalize_fingerprint|invite_machine|INSERT_MACHINE|SET_TOKEN_HASH|TOKEN_BYTES|JoinError in /Users/manta/source/repos/manta/amoeba"
  - "grep RESULT_TOKEN_KEY|RESULT_HUB_PROOF_KEY|join_line|parse_join_line|normalize_fingerprint|invite_machine|INSERT_MACHINE|SET_TOKEN_HASH|admin\\.TOKEN_BYTES|wire\\.join_line|JoinError in /Users/manta/source/repos/manta/amoeba/src"
  - "grep join_line|normalize_fingerprint|invite_machine|join line|<line>|SET_TOKEN_HASH in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep join line|<line>|join_line|invite_machine in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^from datetime import|^from collections.abc import|StrictFloat|^import secrets|def integer|def optional_timestamp|def encode_timestamp in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep create_app\\(|MachineRow\\(|refusal_line\\(|for_exception\\(|pinned_context\\(|split_address\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep join line|<line>|join <line>|--set-aside-local in /Users/manta/source/repos/manta/amoeba"
  - "grep def invite|def wait_for_serving|def run\\(|stdout|print\\( in /Users/manta/source/repos/manta/amoeba/scripts/hub_setup.py"
  - "grep invite_minutes|hub invite|nothing else changes in /Users/manta/source/repos/manta/amoeba"
  - "grep _CALL_ORDER|RENAME_LOCAL_MACHINE|INSERT_HUB_MACHINE|HubMachine\\(|\\.values\\b|def _now|MACHINE_PLACEHOLDER|result_of_reply\\(|certificate_error\\(|_attempt\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep def _now|timezone|UTC in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_commands.py"
  - "grep pattern: str \\| None|regex pattern that the string must match|fullmatch|is_match in /Users/manta/source/repos/manta/amoeba"
  - "grep StringConstraints\\(|pattern=|re\\.compile\\(|is_machine_name in /Users/manta/source/repos/manta/amoeba/src"
  - "grep encode_timestamp|machine_for_token|insert_question|BETA_TOKEN|hash_token in /Users/manta/source/repos/manta/amoeba"
  - "grep machine_for_token|hash_token in /Users/manta/source/repos/manta/amoeba/tests/hub/test_join.py"
turns: 33
promptTokens: 2877947
cachedTokens: 2482216
cacheWriteTokens: 395703
completionTokens: 123956
durationSeconds: 529.5
costUsd: 0.96001
runId: run-20261202-p6-df527dba
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Hex fields accept strings that are not 64 hex characters"
    location: "src/amoeba/wire/join_code.py:47-48"
  - id: F002
    severity: concern
    category: correctness
    summary: "An unclosed IPv6 bracket is accepted as an address"
    location: "src/amoeba/wire/address.py:51-60"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "`join` re-raises after a catch-all without logging"
    location: "src/amoeba/client/join.py:112-115"
  - id: F004
    severity: concern
    category: consistency-rot
    summary: "Comment says the client reads keys it does not read"
    location: "src/amoeba/hub/join_exchange.py:70-72"
  - id: F005
    severity: concern
    category: error-handling-observability
    summary: "Blanket `except Exception` re-raises without ERROR-level logging"
    location: "src/amoeba/client/join.py#join"
  - id: F006
    severity: concern
    category: type-contract-debt
    summary: "Unanchored hex pattern lets malformed proofs and results through and escapes as an uncaught ValueError"
    location: "src/amoeba/wire/join_code.py"
  - id: F007
    severity: concern
    category: correctness
    summary: "`StrictFloat` is used in the new field, and the shown imports do not add it (unverified)"
    location: "src/amoeba/hub/hub_config.py#HubConfig"
  - id: F008
    severity: note
    category: security-hygiene
    summary: "The \"learns nothing\" claim is stronger than the code"
    location: "src/amoeba/hub/join_exchange.py:200-209"
  - id: F009
    severity: note
    category: documentation-drift
    summary: "The `hub_setup` docstring promises more than a re-run delivers"
    location: "scripts/hub_setup.py:14-15"
  - id: F010
    severity: note
    category: other
    summary: "The \"not both\" error also fires when neither option is given"
    location: "src/amoeba/cli/join_command.py#run_join"
  - id: F011
    severity: note
    category: documentation-drift
    summary: "The `join_input` docstring says all usage errors come before the wiring"
    location: "src/amoeba/cli/join_input.py:1-5"
  - id: F012
    severity: note
    category: test-debt
    summary: "One test reads a value through `getattr` to avoid a type check"
    location: "tests/hub/test_join.py#test_a_client_joined_before_the_upgrade_is_still_served"
  - id: F013
    severity: pass
    category: correctness
    summary: "Adoption row copy binds match their placeholders"
    location: "src/amoeba/hub/adoption_load.py:126-137"
  - id: F014
    severity: pass
    category: security-hygiene
    summary: "Refusal log lines carry no code or proof"
    location: "src/amoeba/hub/hub_log.py:39"
  - id: F015
    severity: pass
    category: security-hygiene
    summary: "Wrong-proof count is bounded and clears the code"
    location: "src/amoeba/hub/join_exchange.py:134-138"
  - id: F016
    severity: note
    category: correctness
    summary: "`handle_join` docstring says it never raises, but one branch raises"
    location: "src/amoeba/hub/join_exchange.py#handle_join"
  - id: F017
    severity: note
    category: correctness
    summary: "`Callable` is used in the new `join` signature with no shown import (unverified)"
    location: "src/amoeba/wiring_door.py#join"
---

# Review: code — slice 270

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.6593 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.3007 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/amoeba/client/adopt.py:213-250 | The retry loop is written twice |
| haiku | test-debt | CONCERN | tests/hub/test_hub_config.py\#test_there_are_nine_keys | `test_there_are_nine_keys` may disagree with the `KEYS` list it counts (unverified) |

## Findings

### [CONCERN] Hex fields accept strings that are not 64 hex characters

`HexText` is `StringConstraints(pattern=[0-9a-f]{64})` with no `^`/`$` anchors. Pydantic applies `pattern` as a search, so a 65-character nonce or proof, or one with a prefix or suffix, passes validation. `bytes.fromhex` then raises `ValueError` inside `handle_join`'s `try` (src/amoeba/hub/join_exchange.py:208-211). The caller gets `hub_fault` and the hub writes an ERROR traceback where it should give `malformed_call`. On the client, `exchange` calls `bytes.fromhex(result.hub_proof)` (src/amoeba/client/exchange.py:113) with no guard, so a bad hub reply surfaces as a bare `ValueError`. The repo's own hex checks use `fullmatch` (src/amoeba/hub/upload_headers.py:71). `test_a_bad_request_is_refused` in tests/wire/test_join_code.py has no over-length or prefixed case. Anchor the pattern or use `fullmatch`, and add those cases.

Reviewer: haiku-xhigh

### [CONCERN] An unclosed IPv6 bracket is accepted as an address

`split_address` (lines 30-38) strips brackets only when both ends are present, so `[::1` parses as host `[:` and port 1. `with_default_port` only rejects bare multi-colon text that does not start with `[`, so `[::1` and `[::1:8443` pass through unchanged. `hub_address` (src/amoeba/client/join.py:41-53) relies on both and promises that its result "must be an address". `test_an_ipv6_host_without_brackets_is_refused` covers only `::1` and `::1:8443`. The bad host then reaches the network and fails later with a generic unreachable error. The `split_address` gap predates this diff, but the new typed-address path depends on it.

Reviewer: haiku-xhigh

### [CONCERN] `join` re-raises after a catch-all without logging

`except Exception` adds the code-used note and re-raises. The Exception Handling rule requires a re-raise to follow a `logger.exception` at ERROR, and this handler logs nothing. Adding the note is the right design, so keep it and add the log, or narrow the `except` to the exception types that can come after the exchange. Ruff's BLE rule passes because the handler re-raises, so the linter will not catch this.

Reviewer: haiku-xhigh

### [CONCERN] Comment says the client reads keys it does not read

`RESULT_TOKEN_KEY` and `RESULT_HUB_PROOF_KEY` are commented "read by client/exchange.py". The client does not read them. It reads the `token` and `hub_proof` fields of `JoinResult` (src/amoeba/wire/join_code.py), which are literal names. The wire keys are defined twice, and the comment is wrong. Define them once in `wire/join_code.py` and use that definition on both sides.

Reviewer: haiku-xhigh

### [CONCERN] Blanket `except Exception` re-raises without ERROR-level logging

The new outer handler in `join` catches `Exception`, attaches a note with `error.add_note(code_used_sentence(machine))`, and re-raises. Project rules require every try/except to either log at ERROR with `logger.exception` before re-raising, catch a specific exception with a justifying comment, or be a process-boundary handler. This handler does none of those. Adding a note is not logging. The `except Exception` is also broader than the code it protects: the exchange's own errors are already typed, so the handler only needs to cover the post-exchange steps. Log at ERROR with `logger.exception` before re-raising, or narrow the handler.

Reviewer: haiku

### [CONCERN] Unanchored hex pattern lets malformed proofs and results through and escapes as an uncaught ValueError

`_HEX_PATTERN` is `[0-9a-f]{64}` with no `^` or `$`. As I understand pydantic v2, `pattern` is applied as a search, so a 66-character string such as `ab…ab` followed by `zz` still passes `HexText`. In the client, `JoinResult.hub_proof` is then passed to `bytes.fromhex` in `client/exchange.py#exchange`. That call sits outside any try, and `_result_of` only converts `ValidationError`. A hub that returns such a value crashes the client with a raw `ValueError` instead of the `JoinError` the docstring promises. Anchor the pattern (`^[0-9a-f]{64}$`), or validate the hex decode inside `_result_of`. The existing tests pass only because their bad inputs contain no embedded 64-character hex run, so they do not catch this.

Reviewer: haiku

### [CONCERN] `StrictFloat` is used in the new field, and the shown imports do not add it (unverified)

The new `invite_minutes: Annotated[StrictInt | StrictFloat, ...]` uses `StrictFloat`. The shown hunk changes no import line. If `StrictFloat` is not already imported at module level, importing `hub_config` raises `NameError` and the hub fails to start. Confirm the import at the top of the file. The test `test_a_fractional_invite_time_is_allowed` would catch it, but only if the module loads.

Reviewer: haiku

### [NOTE] The "learns nothing" claim is stronger than the code

The docstrings say a caller "learns nothing, not even whether the machine exists". Unknown machines and machines with no code return after one HMAC, with no lock. A machine with a pending code goes through `CALL_ORDER` and a write transaction, which is slower, and `calls.py` notes that `CALL_ORDER` can wait for seconds under load. A caller can therefore tell whether a code is pending for a name. Impact is small: the window is 10 minutes and tries are capped at 5. Correct the docstring, or add a comment at the call site that explains why the return value of `_is_right(FIXED_COMPARISON_KEY, request)` is discarded.

Reviewer: haiku-xhigh

### [NOTE] The `hub_setup` docstring promises more than a re-run delivers

The docstring says a re-run "changes nothing else". For an install whose `hub.yaml` predates this release, the restart fails until `invite_minutes` is added by hand. docs/hub-setup.md:128-135 documents that step, so the runbook is right and the docstring is not. Add a sentence to the docstring.

Reviewer: haiku-xhigh

### [NOTE] The "not both" error also fires when neither option is given

`join` with no arguments gets "join takes the hub's address, or --address <host:port>, not both". "Not both" describes the case where both are given. Reword it for the neither case.

Reviewer: haiku-xhigh

### [NOTE] The `join_input` docstring says all usage errors come before the wiring

A typed code is read by `ask()`, which runs inside the wiring, after the hub-home, address and laptop checks. Nothing is fetched or saved before it, so the intent holds, but "found before the wiring runs" is wrong for the prompt path.

Reviewer: haiku-xhigh

### [NOTE] One test reads a value through `getattr` to avoid a type check

`getattr(listed, "outcome").value` with `noqa: B009` skips the type of `wiring.invoke`'s result. An `isinstance` check would assert the type and read more clearly.

Reviewer: haiku-xhigh

### [PASS] Adoption row copy binds match their placeholders

I counted the slots. `RENAME_LOCAL_MACHINE` has 10 (name, 8 values, then the local name) and `INSERT_HUB_MACHINE` has 10 columns (name, owner, 8 values). `HubMachine.values` has 8 entries. Both match.

Reviewer: haiku-xhigh

### [PASS] Refusal log lines carry no code or proof

`refusal_line` takes only time, peer, code, machine and cause. The join path passes the cause string, never the code, proof or token. `test_the_code_and_the_proof_never_reach_the_log` covers this.

Reviewer: haiku-xhigh

### [PASS] Wrong-proof count is bounded and clears the code

The fifth wrong proof clears the waiting code in the same transaction, which bounds brute force at 5 guesses per invite. The hub never runs scrypt; `derive_key` runs only in `invite` and on the client. `test_the_hub_never_stretches_a_code` covers the second point.

Reviewer: haiku-xhigh

### [NOTE] `handle_join` docstring says it never raises, but one branch raises

The docstring says "Serve one join; never raises." The function ends with `raise AssertionError("a join verdict holds neither a reply nor a cause")`, which sits outside the `try`. The branch is an unreachable invariant, so the behavior is acceptable, but the docstring and the code disagree. Either state the invariant exception in the docstring or make the impossible case return a refusal.

Reviewer: haiku

### [NOTE] `Callable` is used in the new `join` signature with no shown import (unverified)

`join` now takes `read_code: Callable[[], str]`. The shown hunks add no `collections.abc` import to this file, unlike `wiring_adopt.py`, which adds one explicitly. If `Callable` is not already imported, pyright strict fails. With `from __future__ import annotations` the runtime is unaffected, so the impact is on type checking. Confirm the import.

Reviewer: haiku

### Run Digest

- Response length: 9332 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 33
- Tokens — prompt / cached / cache write / completion / reasoning: 2877947 / 2482216 / 395703 / 123956 / not computed
- Duration: 529.5 s
- Cost: $0.96
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
