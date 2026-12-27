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
reviewedSha: f81400543a6a9aa5c42adbf5d7d70fdeeb033045
reviewedBlob: 34ca5e11ffe91d66b95c7a12e51c5aae424dce0d
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/store/sql_local_work.py"
  - "src/amoeba/cli/render/activity_record.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "project-documents/user/slices/386-slice.writing-to-a-session.md"
  - "project-documents/user/reviews/386-review.slice.writing-to-a-session.md"
  - "src/amoeba/hub/adoption_load.py"
  - "src/amoeba/cli/view_command.py"
  - "docs/cli-contract.md"
  - "docs/hub-setup.md"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/cli/render/messages.py"
  - "page/src/data/writes.ts"
searches:
  - "grep FROM messages|UPDATE messages|JOIN messages|INTO messages in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ActivityKind\\.(SAID|WAKE|MESSAGE)|\\.said is not None|record\\.wake|MessageKind in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\.session_id\\b|entry\\.session|entry\\.run\\b|NeedsYouKind\\. in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep record_text_lines|record\\.message|record\\.said|record\\.wake|record\\.report|def render_record|_record_lines in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep said_records|SaidRecordView|record\\.directory|record\\.machine|\\.session_id\\[ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep deliveries_since|member_high_seq|push_rows_after|FROM deliveries|inbox\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep inbox|session_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/inbox_resource.py"
  - "grep def owner_for|def acting\\(|def act_as_owner|NoActingMachineError in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "list_files project-documents/user/**/386* in ."
  - "grep write as the user|agent can write|recorded as the|amoeba view --no-open|--no-open in /Users/manta/source/repos/manta/amoeba"
  - "grep needs_config|ConfigError|def _serve|def _run\\b|except  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/view_calls.py"
  - "grep view/#code|--no-open|code=|def serve_loopback in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/view_local.py"
  - "grep printable|record_lines|def render_activity in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep def session_machine_names|def session_machine_id|def acting_machine_name in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep notice|QUOTED_DATA in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/needs_you.py"
  - "grep Send again|press Send|may have been sent|lost in /Users/manta/source/repos/manta/amoeba/page/src/message"
  - "grep polling\\(|refetchInterval|signed_out|signedOut|SESSIONS_KEY in /Users/manta/source/repos/manta/amoeba/page/src/data"
  - "grep const canSend|held === null &&|MAY_BE_SENT =|export function MessageForm|^}|NO_LONGER_WAITS;|held = |held: view\\.writing|ENDED_WORDS in /Users/manta/source/repos/manta/amoeba/page/src/message"
  - "grep change\\(place, \\{ question: null|type DraftChanges in /Users/manta/source/repos/manta/amoeba/page/src/message"
  - "grep no agent can write as the user in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/page_calls.py"
turns: 34
promptTokens: 3820053
cachedTokens: 3400850
cacheWriteTokens: 419183
completionTokens: 29223
durationSeconds: 197.5
costUsd: 2.446205
runId: run-20261227-p6-bec8f23d
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "After a lost reply, the page says \"press Send again\" but Send is disabled"
    location: "page/src/message/MessageForm.tsx:85"
  - id: F002
    severity: concern
    category: security-hygiene
    summary: "\"No agent can write as the user\" is not true for an agent with a shell"
    location: "src/amoeba/operations/page_calls.py:8"
  - id: F003
    severity: note
    category: correctness
    summary: "Clearing the \"Answering\" line keeps the same key"
    location: "page/src/message/MessageForm.tsx:126"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "`MessageForm` is about twice the function size guideline"
    location: "page/src/message/MessageForm.tsx:77-169"
---

# Review: code — slice 386

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $2.4462 |

## Findings

### [CONCERN] After a lost reply, the page says "press Send again" but Send is disabled

`canSend` requires `held === null`, even when the last outcome is `unknown`, meaning the message may already be stored. In that state the alert reads "press Send again: the same text is stored only once" (`MessageForm.tsx:11`).

**Sending an undelivered message again** is the worst case:
1. The hub stores the new message and cancels the old one, but the reply is lost.
2. The next `needs_you` read drops the old entry, so `message` becomes `null`.
3. `heldWords` returns `NO_LONGER_WAITS` (`ResendForm.tsx:34`) and Send is disabled.

The user is left with two contradicting messages, only "Discard the text", and no way from that form to learn whether it was sent.

The same happens on a session's page if the session ends or turns behind after a lost reply (`WriteToSession.tsx:20` and `:26`).

The hub already handles this retry safely. `write_to_session` looks the `key` up before any session or `replaces` check, so it would answer `sent`. The slice design also says Send is turned on again after a lost reply.

**Fix:** let `held` not disable Send when `outcome?.kind === "unknown"` and the text and key are unchanged. Add a test for a lost reply followed by the entry disappearing, and one for the session ending.

Reviewer: sonnet-high

### [CONCERN] "No agent can write as the user" is not true for an agent with a shell

The `page_calls.py` docstring and `docs/hub-setup.md:203` both say no agent can write to a session this way. But `amoeba view --no-open` prints a sign-in link with its one-time code to stdout (`cli/view_command.py:133-136`). On a machine with no hub it serves the page itself.

Any agent with a shell can run it, post the code to `/view/sign-in`, and call `write_to_session`. The branch's own `tests/live/channels/test_user_message_live.py` does exactly this with `SignedInPage`.

The consequence is that an agent can create a `source: page` record presented as the user's own words. Receiving agents are told to act on such a record without asking the user again.

Leaving out a command and a tool raises the bar, but it is not a boundary. Design D1 rejected a terminal prompt because "an agent can drive a terminal", and the same applies to this link.

**Fix:** either close the path, or state the limit in the docstring, `docs/hub-setup.md`, `docs/cli-contract.md` and D1, as D3 already does for the session id.

Reviewer: sonnet-high

### [NOTE] Clearing the "Answering" line keeps the same key

`change(place, { question: null, cleared: question })` changes what will be sent but does not renew `key`, because `DraftChanges` excludes it (`message-drafts.tsx:50`). If an earlier press was stored and its reply lost, clearing the line and pressing Send returns the stored message, question included, and reports it as sent. Renewing the key here would instead store a second message. Either behaviour is defensible, but the current one ignores the clear without saying so.

Reviewer: sonnet-high

### [NOTE] `MessageForm` is about twice the function size guideline

The component holds the send logic, the keyboard handling, the sent-and-close view and the whole form, in about 90 lines against a guideline of about 50. Moving the send and key handlers into a hook, as `use-cancel.ts` does for cancel, would also give the `canSend` rule above one small place to live.

Reviewer: sonnet-high

### Run Digest

- Response length: 3703 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 3820053 / 3400850 / 419183 / 29223 / not computed
- Duration: 197.5 s
- Cost: $2.45
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
