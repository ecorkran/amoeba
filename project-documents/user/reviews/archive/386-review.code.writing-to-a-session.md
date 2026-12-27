---
docType: review
layer: project
reviewType: code
slice: writing-to-a-session
projectRules: [general.md, python.md, react.md, testing.md, typescript.md]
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
reviewedSha: 41f70ecee7309143d02b34d42a8fb1d74798e075
reviewedBlob: 34ca5e11ffe91d66b95c7a12e51c5aae424dce0d
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "page/src/message/MessageForm.tsx"
  - "page/src/message/message-drafts.tsx"
  - "page/src/message/ResendForm.tsx"
  - "page/src/message/WriteToSession.tsx"
  - "page/src/message/KeptMessages.tsx"
  - "page/src/message/words.ts"
  - "src/amoeba/operations/write_to_session.py"
  - "page/src/data/writes.ts"
  - "page/src/data/message-writes.ts"
searches:
  - "grep MessageForm|useMessageDrafts|blankDraft|shownQuestion|isKept|held=|unanswered|mayBeStored in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep unknown|WriteFailure in /Users/manta/source/repos/manta/amoeba/page/src/data"
  - "grep write_to_session|def write_to_session|replay|same key|idempot in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def (add|write|store|send)_?\\w*message|client_key|message_key|idempot|by_key in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 14
promptTokens: 190832
cachedTokens: 136978
cacheWriteTokens: 53846
completionTokens: 5812
durationSeconds: 41.7
costUsd: 0.288962
runId: run-20261227-p6-bec8f23d
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Send stays enabled after the hub has said it does not hold the message"
    location: "page/src/message/MessageForm.tsx:95"
  - id: F002
    severity: concern
    category: correctness
    summary: "A refused repeat says \"nothing was written\" when the first press may have written it"
    location: "page/src/message/MessageForm.tsx:43"
---

# Review: code — slice 386

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 2, closed 2

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.2890 |

## Earlier findings

Round diff: f81400543a6a9aa5c42adbf5d7d70fdeeb033045..41f70ecee7309143d02b34d42a8fb1d74798e075.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | page/src/message/MessageForm.tsx:85 | After a lost reply, the page says "press Send again" but Send is disabled | closed | judge | — |
| F002 | CONCERN | src/amoeba/operations/page_calls.py:8 | "No agent can write as the user" is not true for an agent with a shell | closed | judge | — |

## Findings

### [CONCERN] Send stays enabled after the hub has said it does not hold the message

`unanswered` is set on an `unknown` outcome and never cleared by a later refusal. `sendMessage` maps a hub `rejected` result to `not_taken` (`page/src/data/message-writes.ts:28-29`), and `changes` is then `{}`.

One way to reach it:
1. The first press never arrives and comes back `unknown`.
2. The session ends.
3. The user presses Send again. The hub finds no stored key and rejects with `NO_SUCH_SESSION`.

A rejection of this kind comes after the key lookup, so it shows that the message is not stored. `mayBeStored` still returns true, so:
- `heldNow` stays null and the "session has ended" words stay hidden.
- Send stays enabled, although every further press will be refused.

The same applies to a session that falls behind, and to a resend rejected with `NOT_UNDELIVERED`. It also contradicts the field's own description, "whose message the hub may hold" (`page/src/message/message-drafts.tsx:46`).

**Fix:** have `sendMessage` tell a hub rejection apart from a refused call, and set `unanswered: null` on a rejection. Keep it for `busy` and signed-out refusals, and for `MALFORMED`, since none of these reach the key lookup.

No test covers a repeat that is rejected. The new test in `page/src/message/write.test.tsx` only refuses it with `busy`.

Reviewer: sonnet-high

### [CONCERN] A refused repeat says "nothing was written" when the first press may have written it

`PRESS_AGAIN` or `MAY_BE_SENT` is used only for the `unknown` outcome. If the repeat comes back `not_taken` (for example `busy`) or `signed_out`, `failureWords` says "nothing was written" (`page/src/message/words.ts:20,22`). That is true of the second press only. The first may be stored, and `mayBeStored(draft)` is still true at that point.

The user may conclude the message never reached the session, reword it and send it again. The new text gets a new key, so the agent can receive both.

This change lets the repeat be made when the session or entry has gone, and there the held words are hidden too, leaving only that sentence.

**Fix:** when `mayBeStored(draft)` is true and the call was refused without reaching the key lookup, add that the earlier press may still have been sent. The `busy` case in the new test could assert this.

Reviewer: sonnet-high

### Run Digest

- Response length: 2620 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 14
- Tokens — prompt / cached / cache write / completion / reasoning: 190832 / 136978 / 53846 / 5812 / not computed
- Duration: 41.7 s
- Cost: $0.29
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
