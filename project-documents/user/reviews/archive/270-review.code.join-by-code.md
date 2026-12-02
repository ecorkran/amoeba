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
reviewedSha: b804caa56304f95d0cf05470b675c77435cc6c2f
reviewedBlob: fe988c5e5c02f8559b480e076130f99e5bfabbe2
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/client/adopt.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/hub/join_exchange.py"
  - "src/amoeba/client/join.py"
  - "scripts/hub_setup.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/hub/admin.py"
  - "src/amoeba/hub/hub_config.py"
searches:
  - "grep invite_machine|SET_TOKEN_HASH|INSERT_MACHINE\\b|join_line|JoinLine|parse_join_line|format_join_line|normalize_fingerprint|_CALL_ORDER in /Users/manta/source/repos/manta/amoeba"
  - "grep result_of_reply\\(|certificate_error\\(|_refusal\\(|_version_mismatch\\(|create_app\\(|admin\\.machines\\(|header_of\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep hub_logs_kept|join <line>|join line|<line>|join_line in /Users/manta/source/repos/manta/amoeba"
  - "grep invite_machine|SET_TOKEN_HASH|INSERT_MACHINE\\b|join_line|JoinLine|parse_join_line|format_join_line|normalize_fingerprint|_CALL_ORDER|line_for\\(|join_line in /Users/manta/source/repos/manta/amoeba"
  - "grep hub_logs_kept|join <line>|join line|<line>|eight keys|8 keys|join_line in /Users/manta/source/repos/manta/amoeba"
  - "grep invite_minutes|hub\\.yaml|write_hub_yaml in /Users/manta/source/repos/manta/amoeba"
  - "grep def encode_timestamp|def optional_timestamp|def decode_timestamp|def _now|def now_utc|fromisoformat|tzinfo in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep The names of the two machines|How long a join code waits|FIRST: Final|SECOND: Final|join lines|join line in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep clear_invite|CLEAR_INVITE|spend_invite|SPEND_INVITE|set_invite\\(|SET_INVITE in /Users/manta/source/repos/manta/amoeba/src"
  - "grep _REJECTED_BY_THE_HUB|JOIN_REFUSED in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MachineRow\\(|HubMachine\\(|Invited\\(|MachineInvite\\(|JoinResult\\(|JoinRequest\\(|HubConfig\\(|refusal_line\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep fingerprint|a line|the line|line from|join line|<token>|token, in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep invite_key|invite_expires_at|invite_wrong_tries|schema 16|schema 15|Schema 15|version 15 in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep ^def send|^def _attempt|^def call\\(|while True:|def _optional_bytes|is not a BLOB|def read_invite|def optional_text in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 25
promptTokens: 4037554
cachedTokens: 3673698
cacheWriteTokens: 363818
completionTokens: 123534
durationSeconds: 536.8
costUsd: 0.987418
runId: run-20261202-p6-df527dba
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "Expired join-code keys are never erased"
    location: "src/amoeba/hub/join_exchange.py:126"
  - id: F002
    severity: concern
    category: security-hygiene
    summary: "The no-code path is faster than the waiting-code path, against the timing claim in the code"
    location: "src/amoeba/hub/join_exchange.py:59"
  - id: F003
    severity: concern
    category: correctness
    summary: "Annotation names may be unimported (unverified)"
    location: "src/amoeba/hub/hub_config.py#HubConfig"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "The Content-Length refusal is written twice in `app.py`"
    location: "src/amoeba/hub/app.py:100"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "The BLOB check for the invite key is written twice"
    location: "src/amoeba/store/adoption.py:197"
  - id: F006
    severity: note
    category: documentation-drift
    summary: "Two docstrings still describe the removed join line"
    location: "tests/hub/join_support.py:1"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "A comment in `tests/hub_fixture.py` sits on the wrong constant"
    location: "tests/hub_fixture.py:57"
  - id: F008
    severity: note
    category: documentation-drift
    summary: "Test fixture comment is now attached to the wrong constant"
    location: "tests/hub_fixture.py"
  - id: F009
    severity: note
    category: test-debt
    summary: "Key count may not match the test's KEYS constant (unverified)"
    location: "tests/hub/test_hub_config.py"
  - id: F010
    severity: note
    category: documentation-drift
    summary: "Parameter count in a SQL comment is off by one"
    location: "src/amoeba/store/adoption.py"
---

# Review: code — slice 270

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.6761 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.3113 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/amoeba/client/adopt.py:223 | `client/adopt.py` keeps a second copy of the retry loop that `call.send` now owns |
| haiku | architectural-decay | CONCERN | tests/hub/test_adopt.py | Imports likely left unused after test edits (test_adopt.py) |
| haiku | architectural-decay | CONCERN | tests/hub/test_rm_machine_work.py | Imports likely left unused after test edits (test_rm_machine_work.py) |
| haiku | test-debt | CONCERN | tests/hub/test_join.py\#test_a_wrong_code_is_refused_and_five_wrong_tries_spend_the_right_one | Test name says the right code is spent, but the test asserts it is cleared |

## Findings

### [CONCERN] Expired join-code keys are never erased

`_decide` clears a waiting code only when a join attempt reaches it after its end time (line 129) or at the fifth wrong try (line 138). `admin.machines` hides an ended code but writes nothing (`src/amoeba/hub/admin.py:106-118`). So a code that expires and is never tried again keeps its scrypt key in `machines.invite_key` indefinitely.

The key also leaves the hub's own store. `read_hub_machines` reads the three invite columns (`src/amoeba/store/adoption.py:206-214`), and `INSERT_HUB_MACHINE` carries them into the adopted copy, so they reach backups and adoption loads too. `docs/store-contract.md:409` documents this behavior. An ended key cannot be used to join, but anyone who reads the store can test guesses against it offline, and the code has only 40 bits.

The design says the key lasts until the next invite or exchange, which means a person has to act. Clearing ended keys in a write the hub already makes (for example, at start-up) would remove that dependency.

Reviewer: haiku-xhigh

### [CONCERN] The no-code path is faster than the waiting-code path, against the timing claim in the code

The comment on `FIXED_COMPARISON_KEY` (lines 59-60) says the reply "takes the same time whether the machine exists or not". The module docstring (lines 11-14) says the reply does not show whether the machine exists.

That holds for the no-code and unknown-machine paths, which both do one HMAC and return from a plain read (lines 203-210). A machine with a waiting code takes `CALL_ORDER` and a write transaction (lines 211-212), and a bad proof commits a counted wrong try (lines 133-141). An unauthenticated caller can therefore tell from latency whether a code is waiting for a given name. The signal is small, and the caller can end the window by sending five bad proofs, so this is not a practical break. The comment still makes a claim the code does not meet. Either give the no-code path comparable work, or state in the comment that a waiting code shows in timing.

Reviewer: haiku-xhigh

### [CONCERN] Annotation names may be unimported (unverified)

`invite_minutes: Annotated[StrictInt | StrictFloat, ...]` uses `StrictFloat`, but the diff shows no change to the import block. If `StrictFloat` is not already imported, the module raises `NameError` at import and the hub does not start. Similarly, `src/amoeba/wiring_door.py#join` annotates `read_code: Callable[[], str]`, and the diff adds no `Callable` import there. Confirm both imports exist.

Reviewer: haiku

### [NOTE] The Content-Length refusal is written twice in `app.py`

`join_exchange` (lines 100-108) repeats the length check and refusal construction of `call` (lines 81-89). Only the message differs. A helper that takes the message would remove the copy.

Reviewer: haiku-xhigh

### [NOTE] The BLOB check for the invite key is written twice

`_optional_bytes` (`adoption.py:197-200`) and `read_invite` (`machine_invites.py:67-68`) both check that `invite_key` is `None` or `bytes` and raise `StoreError`. `store/row_values.py` already holds `optional_text` and `optional_integer`, so an `optional_blob` helper there would give both readers one definition.

Reviewer: haiku-xhigh

### [NOTE] Two docstrings still describe the removed join line

The module docstring says "join lines". `tests/hub/test_adopt.py:4` says "the name its join line gives it". The line format is gone, as `CHANGELOG.md:25` records. Both should be reworded.

Reviewer: haiku-xhigh

### [NOTE] A comment in `tests/hub_fixture.py` sits on the wrong constant

Lines 57-58 put "The names of the two machines and the home each is joined from." directly above `INVITE_MINUTES` (line 59). The comment now describes the wrong constant, and `FIRST` and `SECOND` (lines 60-61) have lost theirs. Move the new comment and constant above the names' comment.

Reviewer: haiku-xhigh

### [NOTE] Test fixture comment is now attached to the wrong constant

The comment "The names of the two machines and the home each is joined from." now sits directly above the new `INVITE_MINUTES` comment and constant, so `FIRST` and `SECOND` lose their doc comment. Move the new comment and constant below `SECOND`.

Reviewer: haiku

### [NOTE] Key count may not match the test's KEYS constant (unverified)

The config test now expects nine keys, and `test_the_example_loads_as_a_valid_config` asserts `set(_example()) == set(KEYS)`. `KEYS` is not shown changing in this diff. If it is a literal list, it still has eight entries, and that test fails. Check whether `KEYS` is derived from the model or is a literal that needs `invite_minutes` added.

Reviewer: haiku

### [NOTE] Parameter count in a SQL comment is off by one

The comment above `INSERT_HUB_MACHINE` says "name, owner, then the same nine values as above." The nine values above include the name. After name and owner, the list is eight values: token hash, created at, last called at, client version, door version, invite key, invite expiry and wrong tries. Reword it to say "eight values".

Reviewer: haiku

### Run Digest

- Response length: 6164 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 25
- Tokens — prompt / cached / cache write / completion / reasoning: 4037554 / 3673698 / 363818 / 123534 / not computed
- Duration: 536.8 s
- Cost: $0.99
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
