---
docType: review
layer: project
reviewType: code
slice: needs-you-by-question
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/324-slice.needs-you-by-question.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: a3584d064d8dc875f48360d3a51c8e33e6092f04
reviewedTree: 9a6dd30d90d09ae3999bd2f311d19070477c4b67
reviewedBlob: 4cda5605b5fdd39f2e9d5c0932612bd7ae125efb
reviewedBlobCurrent: true
revision_number: 2
runId: run-20261231-p456-3b21308a
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "An earlier answered, dismissed or aged case can hide a later wait"
    location: "src/amoeba/operations/needs_you_cases.py:237-240"
---

# Review: code — slice 324

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 0, closed 0

No reviewer was called: the round changed no reviewable file.



## Earlier findings

Round diff: b5ee6d1bf13a4dd1b152a36068838119e5d48dcd..a3584d064d8dc875f48360d3a51c8e33e6092f04.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/operations/needs_you_cases.py:237-240 | An earlier answered, dismissed or aged case can hide a later wait | open | byte_identical | the round changed no reviewable file |

## Findings

### [CONCERN] An earlier answered, dismissed or aged case can hide a later wait
carried-from: 0

`_part_of_session` returns `None` when any case of the conversation was dealt with after the session's last report that was not `waiting` (`SELECT_LAST_WORKED`, `src/amoeba/store/sql_case_list.py:49-52`). It does this even if the session has started a new wait since that case closed.

The hooks report `working` only on `UserPromptSubmit` and after a question dialog (`src/amoeba/cli/turn_events.py:65-67`). A turn started by the pushed answer itself may report no `working` at all. I did not verify whether Claude Code fires `UserPromptSubmit` for a turn woken by a channel event; `pr-60-review.code.md:128` records the same open question.

If it does not fire, after case A is answered and the session is told:

- **Nothing asked:** the next turn's case B has `needs: nothing`. B is not listed, and A hides the session. D3 says such a session stays listed.
- **Settled but reply lost:** B is `settled`, and A hides the session. D2 says it stays listed.
- **Question dialog:** the new `waiting` report does not undo the hiding.
- **Permission prompt:** `_superseded` (`src/amoeba/operations/steps/report.py:93-97`) drops the line-less `waiting`, because the newest report is already `waiting`. The session is blocked on the user and appears nowhere in the list.

A possible fix is to let an ended case hide only the wait it closed. `_session_entries` already holds `report.reported_at`, so require the case to have closed at or after it. That does not cover the permission prompt, which needs its own handling, for example by not superseding it once a case has closed since the last `waiting`.

`tests/operations/test_needs_you_case_sessions.py` covers a second wait only with a `working` report in between. Add one without it for each of the situations above, and check the channel-turn hook behaviour in the live tier.

Reviewer: sonnet-high

### Run Digest

- Response length: 61 chars
- Response is newline-free: yes
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: not computed
- Tokens — prompt / cached / cache write / completion / reasoning: not computed / not computed / not computed / not computed / not computed
- Duration: not computed
- Cost: not reported
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
