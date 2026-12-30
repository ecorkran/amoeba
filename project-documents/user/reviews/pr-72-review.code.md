---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 72
  url: https://github.com/ecorkran/amoeba/pull/72
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/72
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: d2d586c4c3ca39855da52dfa9fc3ceb6a3321fab
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/check_input.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/replay/check_then.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/stand_in_check.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/check_reply.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/grants.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/docs/cli-contract.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/tests/operations/test_check_input.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/pm_requests.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/cli/record_said_command.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/stand_in_decide.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/steps/case_grants.py"
searches:
  - "grep words_left_out|\\.cut\\b|cut=|text_cut|TypedWords|typed_words|_within_bound|SAID_TEXT_MAX_CHARS|WORDS_MAX_CHARS|MESSAGE_MAX_CHARS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58"
  - "grep words_left_out|\\.words\\b|TypedWords|typed_words|check_input\\b|bounded_input|shown_then|\\.records\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src"
  - "grep 4,000|4000|SAID_TEXT_MAX_CHARS|words left out|left out|is cut|cut message|stand-in-check|words_left_out in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58"
  - "grep 4,000|cut message|counts? as words? left out|words left out|left out, and|whole message|text_cut|stand-in-check in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/docs/cli-contract.md"
  - "grep 4,000|20,000|cut message|counts? as words? left out|left out|whole message|MESSAGE_MAX in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/project-documents/user"
  - "grep His words|cut|left out|4,000 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "grep check_prompt|ARG_MAX|input=|stdin|argv in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations"
  - "grep WORDS_LEFT_OUT|Facts\\(|said=\\{ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src"
  - "grep left out|cut|middle in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/check_instructions.md"
  - "grep def typed\\(|def record\\(|def shown\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/tests/operations/check_support.py"
  - "grep def said_quote|def decision_quotes in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/stand_in_quotes.py"
  - "grep MESSAGE_MAX_CHARS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src"
  - "grep Missing\\.NO_SOURCE: |Missing\\.NO_SOURCE: in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/src/amoeba/operations/grants.py"
  - "grep text_cut|SAID_TEXT_MAX_CHARS|past the record|MESSAGE_MAX_CHARS|words_left_out=True in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-72-0ec81f58/tests"
turns: 27
promptTokens: 550726
cachedTokens: 468749
cacheWriteTokens: 81959
completionTokens: 12379
durationSeconds: 81.8
costUsd: 0.500064
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Approval past the 4,000-character mark is refused with a wrong reason"
    location: "src/amoeba/operations/check_input.py:154"
  - id: F002
    severity: note
    category: other
    summary: "A message over 20,000 characters still blocks every grant for the session"
    location: "src/amoeba/operations/check_input.py:162-167"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "Two constants are named `MESSAGE_MAX_CHARS`"
    location: "src/amoeba/operations/check_input.py:22"
  - id: F004
    severity: note
    category: test-debt
    summary: "The new cut is tested only for unrecorded messages"
    location: "tests/operations/test_check_input.py:70-76"
---

# Review: code — PR #72

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.5001 |

## Findings

### [CONCERN] Approval past the 4,000-character mark is refused with a wrong reason

For a cut record, the check now sees the whole transcript text (line 154). `check_reply._Shown.holding` therefore accepts words copied from past character 4,000 as a `said N` source (`src/amoeba/operations/check_reply.py:53-65`, `:73-79`).

The hub then compares those words with the cut `record.text` (`case_grants.py:113`, `grants.py:265-271`) and returns `Missing.NO_SOURCE`. The user reads "nothing that was shown says so" (`grants.py:125`). That is false: the words were shown, but they are past what the record keeps.

This is likely with the case the PR targets, a pasted log followed by "now push the fix". The user's approval is then at the end of the message. They are told nothing says so, with no hint that repeating it in a short message would work. Before this change, the same session reported that not everything could be checked.

Refusing the grant is correct. The reason should say the words are past the 4,000 characters a record keeps, for example through a separate `Missing` value that applies when the record was cut.

No test I found covers this path. The new test at `tests/operations/test_check_input.py:58` checks what is shown, not that words past the record's end grant nothing. A test through the hub's confirmation would cover both the refusal and its reason.

Reviewer: sonnet-high

### [NOTE] A message over 20,000 characters still blocks every grant for the session

A longer message is shown as its start and end with `cut=True`. That sets `words_left_out`, so no guarded action has a grant for the rest of the session. This happens even when all the messages together would fit within 60,000 characters.

The slice design (line 149) and `docs/cli-contract.md:689` document this, so it is a deliberate trade-off. The PR body does not mention it and says the check "is now shown all of it". A large pasted log can exceed 20,000 characters and show the same symptom the PR describes. Cutting a long message only when the total does not fit would narrow this.

Reviewer: sonnet-high

### [NOTE] Two constants are named `MESSAGE_MAX_CHARS`

`src/amoeba/operations/stand_in.py:54` already defines `MESSAGE_MAX_CHARS = 12_000` for the agent's closing message. The new one is 20,000 and bounds one of the user's messages. Importing the wrong one would silently apply the wrong bound. A name such as `TYPED_MESSAGE_MAX_CHARS` would keep them apart.

Reviewer: sonnet-high

### [NOTE] The new cut is tested only for unrecorded messages

`test_a_very_long_message_shows_its_ends_and_hides_no_earlier_one` covers only a message with no record. Nothing covers a recorded message over 20,000 characters, where `typed_words` should use the shortened transcript text and mark it cut. Nothing tests the boundary at exactly `MESSAGE_MAX_CHARS` either. Parametrizing on `recorded`, as the test above it does, would cover the first gap.

Reviewer: sonnet-high

### Run Digest

- Response length: 3250 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 27
- Tokens — prompt / cached / cache write / completion / reasoning: 550726 / 468749 / 81959 / 12379 / not computed
- Duration: 81.8 s
- Cost: $0.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
