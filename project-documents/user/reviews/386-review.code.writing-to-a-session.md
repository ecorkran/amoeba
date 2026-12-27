---
docType: review
layer: project
reviewType: code
slice: writing-to-a-session
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/386-slice.writing-to-a-session.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: c700c13c7d0ec9e180821f0f2a88d17f7d8d22a0
reviewedBlob: 34ca5e11ffe91d66b95c7a12e51c5aae424dce0d
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "page/src/message/MessageForm.tsx"
  - "page/src/message/message-drafts.tsx"
  - "page/src/data/message-writes.ts"
  - "src/amoeba/operations/write_to_session.py"
  - "src/amoeba/operations/user_message_models.py"
  - "page/src/message/write.test.tsx"
searches:
  - "grep WriteToSessionRejection|def write_to_session|MALFORMED|rejection in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep sendMessage|SendOutcome|failureWords|writeToSessionResultSchema|messageRejectedBody|unansweredAfter|mayBeStored|unanswered in /Users/manta/source/repos/manta/amoeba/page"
  - "grep WriteToSessionRejection|def write_to_session|def _write_to_session|message_key|client_key in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep WriteFailure|async function write\\b|export async function write|not_taken|signed_out in /Users/manta/source/repos/manta/amoeba/page/src/data/writes.ts"
  - "grep MALFORMED|test_the_page_has_the_values_it_tells_apart|def _constants|CONSTANTS in /Users/manta/source/repos/manta/amoeba/tests/test_page_vocabulary.py"
turns: 12
promptTokens: 205736
cachedTokens: 167368
cacheWriteTokens: 38360
completionTokens: 5682
durationSeconds: 40.2
costUsd: 0.228814
runId: run-20261227-p6-bec8f23d
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Refusing the second unanswered text also clears the warning about the first"
    location: "page/src/message/message-drafts.tsx:98-110"
  - id: F002
    severity: note
    category: type-contract-debt
    summary: "Any rejection code other than `malformed` counts as \"the hub checked the key\""
    location: "page/src/data/message-writes.ts:37"
---

# Review: code — slice 386

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 2, closed 2

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.2288 |

## Earlier findings

Round diff: 41f70ecee7309143d02b34d42a8fb1d74798e075..c700c13c7d0ec9e180821f0f2a88d17f7d8d22a0.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | page/src/message/MessageForm.tsx:95 | Send stays enabled after the hub has said it does not hold the message | closed | judge | — |
| F002 | CONCERN | page/src/message/MessageForm.tsx:43 | A refused repeat says "nothing was written" when the first press may have written it | closed | judge | — |

## Findings

### [CONCERN] Refusing the second unanswered text also clears the warning about the first

`MessageDraft.unanswered` holds only one key. The `unknown` branch (`message-drafts.tsx:101`) overwrites it, and the `not_stored` branch (`message-drafts.tsx:105`) then sets it to `null`. Clearing it assumes no other press is unanswered.

1. Send text A. The reply is lost, so `unanswered = A`. The hub may have stored A.
2. Change the text to B and press Send. The reply is lost again, so `unanswered = B` and A is forgotten.
3. The session ends and you press Send again. The hub answers `no_such_session`, so `unanswered = null`.

The box then says only "The hub did not take it, and nothing was written". The "An earlier press of Send got no answer" line is gone, although A may have been sent. The hub's answer covers key B only.

To fix this, keep every unanswered key, for example as a `readonly string[]`:
- `unknown` adds the key.
- `not_stored` removes only that key.
- `sent` clears the list, as it does now.
- `mayBeStored` checks whether the current key is in the list.
- `earlier` in `MessageForm.tsx:44` checks that the list is not empty.

Add a test for the sequence above to `write.test.tsx`. The new tests cover only one unanswered press at a time.

Reviewer: sonnet-high

### [NOTE] Any rejection code other than `malformed` counts as "the hub checked the key"

`write-schemas.ts:54` accepts any string as `rejection`, and everything except `malformed` becomes `not_stored`. This matches `write_to_session.py:60-79` today. If the hub later adds another rejection before the key lookup, the page would clear `unanswered` wrongly. `tests/test_page_vocabulary.py` would not catch this, because it pins only the value of `MALFORMED`.

Reviewer: sonnet-high

### Run Digest

- Response length: 2050 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 12
- Tokens — prompt / cached / cache write / completion / reasoning: 205736 / 167368 / 38360 / 5682 / not computed
- Duration: 40.2 s
- Cost: $0.23
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
