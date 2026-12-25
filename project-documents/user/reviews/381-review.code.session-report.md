---
docType: review
layer: project
reviewType: code
slice: session-report
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/381-slice.session-report.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 5259f85ba414deb3f51ca8caf77a32398eec4537
reviewedBlob: 975b169d925fd815839444f74e93d108ac522a9b
reviewedBlobCurrent: true
revision_number: 2
runId: run-20261224-p6-7892d745
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The `Stop` hook overwrites the agent's own `waiting` report"
    location: "src/amoeba/cli/turn_events.py:101"
---

# Review: code — slice 381

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 0, closed 0

No reviewer was called: the round changed no reviewable file.



## Earlier findings

Round diff: d14e40f4406447303a6a460ee0f0d140355bb845..5259f85ba414deb3f51ca8caf77a32398eec4537.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/cli/turn_events.py:101 | The `Stop` hook overwrites the agent's own `waiting` report | open | byte_identical | the round changed no reviewable file |

## Findings

### [CONCERN] The `Stop` hook overwrites the agent's own `waiting` report
carried-from: 0

The server instructions tell the agent to report `waiting`, with what it needs, before ending a turn that hands something to the user. In Claude Code, the stand-in then reports the turn's end a few seconds later, and that report replaces the agent's:

- **No pattern match:** if the closing message doesn't match `HANDOFF_PATTERN` (`src/amoeba/operations/stand_in.py:36`), `turn_end` returns `idle`. For example, "Paste the token into `.env` and tell me when that's done." has no `?` and no listed phrase.
- **Recorded anyway:** `_superseded` (`src/amoeba/operations/steps/report.py:78-94`) only drops older hook reports and line-less `waiting` reports. An `idle` hook report therefore always replaces an agent's `waiting`.
- **Result:** the list shows `idle` for a session that is waiting on the user, which is the case this slice exists to show.
- **When the pattern does match:** the agent's "what I need" line is still replaced by the last matching line of the closing message.

The same lack of ranking between sources allows a narrower race. A delayed `UserPromptSubmit` child, for instance one retrying after `no_session`, can land after the agent's `working` report and clear its line.

The code follows D5's table, so a fix needs a design update too. One option: a `Stop` report of `idle` does not replace an agent's `waiting` made since the turn's last prompt. Add a test for that sequence.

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
