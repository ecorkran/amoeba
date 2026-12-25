---
docType: review
layer: project
reviewType: code
slice: session-report
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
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
reviewedSha: 5d04f279b3c814e2ccc4650f104973467dd828e9
reviewedBlob: 975b169d925fd815839444f74e93d108ac522a9b
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/mcp/session_tools.py"
  - "src/amoeba/operations/list_sessions.py"
  - "src/amoeba/mcp/tools.py"
  - "project-documents/user/slices/381-slice.session-report.md"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/mcp/tick.py"
searches:
  - "list_files project-documents/user/**/*381* in ."
  - "grep QUOTED_DATA_NOTICE|SessionsView in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"report\"|session_silent_seconds in /Users/manta/source/repos/manta/amoeba"
  - "grep \"session_id\"|\"report\" in /Users/manta/source/repos/manta/amoeba/page/fixtures"
  - "grep def session_step_source in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep def transcript_newest_first|def last_agent_words in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pm_requests.py"
  - "grep resolved|def note_reply|member_id =|state\\.identity|off_reason =|last_error = in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep def clean_line|def validation_problems in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def |^class |^@|report|silent in /Users/manta/source/repos/manta/amoeba/page/src/look/Age.tsx"
  - "grep session_report|report_state|report-turn|session_silent_seconds in /Users/manta/source/repos/manta/amoeba"
  - "grep def turn_end|return SessionState\\.|def _superseded|request\\.state is not SessionState|def _given_report|return json\\.loads|given\\[|given\\.pop|\"client_process\": report\\.client in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 20
promptTokens: 1396309
cachedTokens: 1144001
cacheWriteTokens: 252296
completionTokens: 20460
durationSeconds: 132.1
costUsd: 1.407726
runId: run-20261224-p6-7892d745
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The `Stop` hook overwrites the agent's own `waiting` report"
    location: "src/amoeba/cli/turn_events.py:101"
  - id: F002
    severity: note
    category: type-contract-debt
    summary: "The report passed to the child has no typed model"
    location: "src/amoeba/cli/report_turn_command.py:245-251"
  - id: F003
    severity: pass
    category: security-hygiene
    summary: "The report's line is kept off command lines and out of logs"
    location: "src/amoeba/cli/report_turn_command.py:189-225"
---

# Review: code — slice 381

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $1.4077 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | performance-resource | CONCERN | src/amoeba/mcp/session_tools.py:107 | `report_state` cleans an unbounded line on the event loop |

## Findings

### [CONCERN] The `Stop` hook overwrites the agent's own `waiting` report

The server instructions tell the agent to report `waiting`, with what it needs, before ending a turn that hands something to the user. In Claude Code, the stand-in then reports the turn's end a few seconds later, and that report replaces the agent's:

- **No pattern match:** if the closing message doesn't match `HANDOFF_PATTERN` (`src/amoeba/operations/stand_in.py:36`), `turn_end` returns `idle`. For example, "Paste the token into `.env` and tell me when that's done." has no `?` and no listed phrase.
- **Recorded anyway:** `_superseded` (`src/amoeba/operations/steps/report.py:78-94`) only drops older hook reports and line-less `waiting` reports. An `idle` hook report therefore always replaces an agent's `waiting`.
- **Result:** the list shows `idle` for a session that is waiting on the user, which is the case this slice exists to show.
- **When the pattern does match:** the agent's "what I need" line is still replaced by the last matching line of the closing message.

The same lack of ranking between sources allows a narrower race. A delayed `UserPromptSubmit` child, for instance one retrying after `no_session`, can land after the agent's `working` report and clear its line.

The code follows D5's table, so a fix needs a design update too. One option: a `Stop` report of `idle` does not replace an agent's `waiting` made since the turn's last prompt. Add a test for that sequence.

Reviewer: sonnet-high

### [NOTE] The report passed to the child has no typed model

`_given_report` is declared to return `dict[str, Any]`, but it returns whatever `json.loads` produces from the environment variable. The five keys are written as string literals at lines 210-218 and read back the same way at lines 234 and 262-265.

`SessionReportRequest` validates most of the values later, and a bad payload is logged, so nothing fails silently. A small Pydantic model used by both sides would follow the rule for environment input and define the keys once.

Reviewer: sonnet-high

### [PASS] The report's line is kept off command lines and out of logs

- **Passing it on:** the line reaches the child through an environment variable, not `argv`, and the parent removes the variable after spawning.
- **Cleaning:** `clean_line` strips control characters, so a line cannot inject terminal escapes into `status`.
- **Errors:** both request models set `hide_input_in_errors`, and unexpected errors are logged by class name only.
- **Display:** `status` sets the quoted-data notice when any session shown has a line, and the page renders the line as text.

Reviewer: sonnet-high

### Run Digest

- Response length: 3183 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 20
- Tokens — prompt / cached / cache write / completion / reasoning: 1396309 / 1144001 / 252296 / 20460 / not computed
- Duration: 132.1 s
- Cost: $1.41
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
