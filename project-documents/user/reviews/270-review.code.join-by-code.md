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
reviewedSha: d7f5be4da998336900b5fae7b915ec1c0e5048ba
reviewedBlob: 0bb7915440f051a649e3d4bcc31c6e88b06705b6
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "scripts/hub_setup.py"
  - "src/amoeba/client/adopt.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/store/row_values.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/wire/address.py"
  - "docs/hub-setup.md"
  - "src/amoeba/hub/calls.py"
  - "tests/hub/test_join_exchange.py"
searches:
  - "grep join_line|parse_join_line|JoinLine|format_join_line|normalize_fingerprint|invite_machine|_CALL_ORDER|SET_TOKEN_HASH|INSERT_MACHINE\\b|line_for\\(|join line|<line>|join_line in /Users/manta/source/repos/manta/amoeba"
  - "grep MachineRow\\(|HubMachine\\(|Invited\\(|result_of_reply\\(|certificate_error\\(|_refusal\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep join line|<line>|join_line|invite_minutes|--set-aside-local|amoeba join in /Users/manta/source/repos/manta/amoeba"
  - "grep OPERATIONAL_ERRORS|StrictFloat|token_hash TEXT|token_hash\\s+TEXT|CREATE TABLE machines|class JoinError in /Users/manta/source/repos/manta/amoeba/src"
  - "grep token_hash in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep MACHINE_PLACEHOLDER|class MachineRow|def declared_length|def _machine_name in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def two_machine_hub|def rejoin|def join_words|class ClientHome|def address in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def test_a_machine_with_no_code_is_refused_without_a_lock|elapsed < 1.0|def test_a_join_body_over_the_limit|def test_the_hub_never_stretches|def test_a_wrong_code_is_refused_and_five|def test_a_reply_lost_after_the_hub_committed in /Users/manta/source/repos/manta/amoeba/tests/hub/test_join_exchange.py"
  - "grep def handle_join|def _decide|def _spend|def _plain_read|CALL_ORDER|def test_a_hello in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep read_hub_machines|HubMachine\\b|adoption_load|keep_machines|hub_machines in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SELECT_MACHINES\\b|list_machines\\( in /Users/manta/source/repos/manta/amoeba/src"
turns: 26
promptTokens: 3035719
cachedTokens: 2661069
cacheWriteTokens: 374622
completionTokens: 127232
durationSeconds: 548.4
costUsd: 0.958926
runId: run-20261202-p6-df527dba
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`join --address` accepts an unbracketed IPv6 host that `join` refuses"
    location: "src/amoeba/wire/address.py:30"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "A failure after the code is spent can skip the \"code was used\" note"
    location: "src/amoeba/client/join.py:94"
  - id: F003
    severity: concern
    category: security-hygiene
    summary: "The runbook says a live join code can be sent in a message"
    location: "docs/hub-setup.md:82"
  - id: F004
    severity: note
    category: error-handling-observability
    summary: "Running `hub_setup.py` on a pre-270 `hub.yaml` waits three minutes before reporting"
    location: "scripts/hub_setup.py:123"
  - id: F005
    severity: note
    category: type-contract-debt
    summary: "`invite_minutes` accepts `inf` and unbounded values"
    location: "src/amoeba/hub/hub_config.py:62"
  - id: F006
    severity: note
    category: correctness
    summary: "The `hello` probe names `<machine>` although `join` already knows the name"
    location: "src/amoeba/client/join.py:98"
  - id: F007
    severity: pass
    category: security-hygiene
    summary: "Join codes are never stored or logged in clear"
    location: "src/amoeba/hub/admin.py#invite"
  - id: F008
    severity: pass
    category: correctness
    summary: "SQL expiry comparison orders correctly as text"
    location: "src/amoeba/store/row_values.py:118"
---

# Review: code — slice 270

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.6605 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.2984 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/amoeba/client/adopt.py:223 | The upload keeps a second copy of the retry loop that `call.send` now owns |
| haiku-xhigh | test-debt | CONCERN | tests/hub/test_join_exchange.py:228 | The lock test's 1 s bound includes a scrypt run |
| haiku | test-debt | CONCERN | tests/hub/test_join.py\#test_a_rejoin_replaces_the_token | Rejoin test asserts against a stale BETA_TOKEN fixture, so half its check is vacuous |
| haiku | architectural-decay | CONCERN | tests/hub/test_rm_machine_work.py | Imports left behind by the token-to-code change may be unused |
| haiku | other | CONCERN | src/amoeba/hub/calls.py\#CALL_ORDER | Renamed `_CALL_ORDER` to `CALL_ORDER`; leftover references would fail at import |

## Findings

### [CONCERN] `join --address` accepts an unbracketed IPv6 host that `join` refuses

`split_address` splits on the last colon, so `::1` parses as host `:` port `1`, and `::1:8443` parses as host `::1` port `8443`. Neither is refused, because the new bracket check only rejects unbalanced brackets. `with_default_port` refuses the unbracketed form, and its docstring says why. But `change_address` (src/amoeba/client/join.py:132) calls `split_address` directly, so `amoeba join --address ::1` passes validation and saves `::1` to the client file. The same text is refused as `amoeba join ::1`. The `split_address` docstring says it is the one parser every address passes through, so two callers now disagree. `BAD_ADDRESSES` in tests/wire/test_address.py has no unbracketed IPv6 case. Fix: refuse any host containing a colon unless it is bracketed, inside `split_address`, and add `::1` and `::1:8443` to `BAD_ADDRESSES`.

Reviewer: haiku-xhigh

### [CONCERN] A failure after the code is spent can skip the "code was used" note

`exchange()` spends the code on the hub. Line 94 then reads the saved certificate with `cert_path.read_bytes()` before the `try` that attaches the code-used note. An `OSError` there (an unreadable certificate from an earlier join) propagates with no note, although the docstring promises one for any failure after the exchange. Nothing local changes in that case, so the harm is a misleading message rather than corrupted state. Fix: move the read inside the `try` and track whether it succeeded, so `_restore_certificate` never unlinks a certificate it did not read.

Reviewer: haiku-xhigh

### [CONCERN] The runbook says a live join code can be sent in a message

The runbook says the code "is not a credential once used ... so the code can be said aloud or sent in a message." It is a credential until used. For up to `invite_minutes` (10 in the example), anyone holding the code can join as that machine name. The sentence gives the reason for "once used" and draws the conclusion for "before use". The same paragraph suggests `--code`, which leaves the code in shell history and in the process list on a shared machine. Fix: say to treat the code as a password until it is used, and to type it at the `code:` prompt rather than pass `--code`.

Reviewer: haiku-xhigh

### [NOTE] Running `hub_setup.py` on a pre-270 `hub.yaml` waits three minutes before reporting

`wait_for_serving` polls for `SERVE_WAIT_SECONDS` (180 s) before it prints the log tail. The runbook asks the operator to add `invite_minutes` first, but a rerun after `git pull` without that edit gives a three-minute wait before the `HubConfigError` appears. A check that `hub.yaml` contains `invite_minutes` before `docker compose up` would enforce the documented step. This does not block the change.

Reviewer: haiku-xhigh

### [NOTE] `invite_minutes` accepts `inf` and unbounded values

`StrictFloat` allows infinity, and `gt=0` passes it, so `invite_minutes: .inf` loads. `invite` then fails in `timedelta(minutes=...)` or in `now + ...` with an OverflowError traceback, not a config error. A very large finite value fails the same way. Fix: reject non-finite values, and bound the value so `now + timedelta` stays in datetime range, or check it in `admin.invite` with a message that names the key.

Reviewer: haiku-xhigh

### [NOTE] The `hello` probe names `<machine>` although `join` already knows the name

`join` builds the probe with `MACHINE_PLACEHOLDER`, which exists for the hub-side case where a machine has not yet been told its name. `join` already has the name in `machine`. So a `hello` refusal, such as `bad_token` after a re-invite between the exchange and the hello, reads "run `amoeba hub invite <machine>`" with the literal placeholder. Fix: pass `machine` into the probe. Impact is low.

Reviewer: haiku-xhigh

### [PASS] Join codes are never stored or logged in clear

`invite` derives the key from the code and stores only the key through `set_invite`. The code is printed once and not persisted. Refusal log lines carry the machine name, code name and cause, never the code or the proofs (src/amoeba/hub/call_refusals.py:52, src/amoeba/hub/hub_log.py). `test_the_code_is_stored_nowhere_and_the_machine_has_no_token` and `test_the_code_and_the_proof_never_reach_the_log` pin both properties.

Reviewer: haiku-xhigh

### [PASS] SQL expiry comparison orders correctly as text

`encode_timestamp` writes UTC `isoformat()`. Fields are zero-padded, and where two stamps share a second, `+` (no microseconds) sorts before `.` (microseconds), which is the right order. So `invite_expires_at <= ?` in `CLEAR_EXPIRED_INVITES` agrees with the Python-side `now >= expires_at` in `_decide` at the boundary.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 5950 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 26
- Tokens — prompt / cached / cache write / completion / reasoning: 3035719 / 2661069 / 374622 / 127232 / not computed
- Duration: 548.4 s
- Cost: $0.96
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
