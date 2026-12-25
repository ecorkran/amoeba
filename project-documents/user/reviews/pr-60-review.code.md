---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 60
  url: https://github.com/ecorkran/amoeba/pull/60
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/60
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: df2586e1b7be9b8edd601529e8db6f144bf27dc7
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src/amoeba/operations/steps/report.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src/amoeba/store/session_reports.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src/amoeba/cli/turn_events.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/tests/operations/test_report_step.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src/amoeba/cli/stand_in_command.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src/amoeba/cli/stand_in_report.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src/amoeba/mcp/server.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src/amoeba/mcp/session_tools.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/project-documents/user/slices/381-slice.session-report.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/docs/cli-contract.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/docs/mcp-server.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/docs/store-contract.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src/amoeba/cli/report_turn_command.py"
searches:
  - "grep _superseded|SUPERSEDED|newest_reports|highest_hook_order|ReportSource|SessionState\\. in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src"
  - "grep report_state|session_report|hook_order in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/src"
  - "grep idle|superseded|D5 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/project-documents/user"
  - "grep waiting|supersede|idle in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/project-documents/user/slices/381-slice.session-report.md"
  - "grep turn end|turn's end|hook's .?idle|Stop hook in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23"
  - "grep agent_report|report_state in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/tests"
  - "grep waiting|supersede|session_report in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/docs"
  - "grep session_report|report-turn|newest (row|report) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23/docs"
  - "grep UserPromptSubmit.{0,200}(channel|background|task-notification)|(channel|background|task-notification).{0,200}UserPromptSubmit in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-60-37066d23"
turns: 24
promptTokens: 559985
cachedTokens: 493385
cacheWriteTokens: 66582
completionTokens: 12053
durationSeconds: 79.2
costUsd: 0.437669
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "A turn-end `idle` no longer replaces the agent's `waiting`"
    location: "src/amoeba/operations/steps/report.py:91-96"
  - id: F002
    severity: note
    category: correctness
    summary: "A dropped `idle` does not count toward the hook order"
    location: "src/amoeba/operations/steps/report.py:94-95"
  - id: F003
    severity: note
    category: correctness
    summary: "The protection ends once the hook's own `waiting` replaces the agent's"
    location: "src/amoeba/operations/steps/report.py:95"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "The public contracts do not mention the new rule"
    location: "src/amoeba/operations/steps/report.py:94-95"
---

# Review: code — PR #60

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.4377 |

## Findings

### [PASS] A turn-end `idle` no longer replaces the agent's `waiting`

- **Behavior:** the rewritten `_superseded` behaves as before for `working` and `waiting` reports. The only new drop is a hook's `idle` when the newest report is the agent's own `waiting`.
- **Agent reports:** they never reach this check, because `from_hook` guards it at line 35.
- **Tests:** the two new tests cover both sides of the source condition. They also check that the next `working` clears the `waiting` and that a later `idle` is then recorded. I traced both against the code.
- **Design:** the slice 381 state table and D5 match the code.

Reviewer: sonnet-high

### [NOTE] A dropped `idle` does not count toward the hook order

A dropped report writes no row, so `highest_hook_order` does not move past it. A hook report that started before the dropped `idle` but arrives after it is now recorded. Before this change, the recorded `idle` would have rejected it.

The most plausible route is the retry in `src/amoeba/cli/report_turn_command.py:269-273`, on a session's first turn:

1. The `UserPromptSubmit` child gets `no_session` and waits 1, 2, 4 or 8 seconds.
2. During a wait, the agent reports `waiting` and the turn ends, so the `idle` is dropped.
3. The child retries. No hook report is stored, so its older `working` is accepted and replaces the agent's `waiting`.

This needs a very short first turn and unlucky timing, so it does not hold up the change. Closing it would need the dropped report's order to be stored, which goes against "only `recorded` writes" in D1.

Reviewer: sonnet-high

### [NOTE] The protection ends once the hook's own `waiting` replaces the agent's

If the closing message does read as a hand-over, the `Stop` hook's `waiting` becomes the newest report, with source `hook`. A later `idle` then replaces it.

That only matters if another turn ends with no `working` report in between, for example one woken by a channel event or a background task. I did not verify whether Claude Code fires `UserPromptSubmit` for those turns. D5 states that a hook's `waiting` still ends at the turn's end, so the code matches the design.

Reviewer: sonnet-high

### [NOTE] The public contracts do not mention the new rule

- **`docs/cli-contract.md:552-558`:** this says `StopFailure` and `Stop` report `idle`, but not that the hub drops that `idle` after an agent's `waiting`. A reader of `list sessions` could not tell from it why a finished turn still shows `waiting`.
- **`docs/store-contract.md:828`:** "A repeated or late hook report writes nothing" leaves out this case. It already left out the `waiting` with no line.

One sentence in each would cover it.

Reviewer: sonnet-high

### Run Digest

- Response length: 2975 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 24
- Tokens — prompt / cached / cache write / completion / reasoning: 559985 / 493385 / 66582 / 12053 / not computed
- Duration: 79.2 s
- Cost: $0.44
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
