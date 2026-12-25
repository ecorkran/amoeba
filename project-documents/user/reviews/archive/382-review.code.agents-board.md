---
docType: review
layer: project
reviewType: code
slice: agents-board
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/382-slice.agents-board.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: f69e4e21e646563c8c85598bc64d11b2e63c1d3b
reviewedBlob: e8d8d54b0b50b2a12b3ccf33943b9a6661e7486c
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "tests/test_page_vocabulary.py"
  - "page/src/session/answer-command.ts"
  - "page/src/data/constants.ts"
  - "src/amoeba/cli/report_turn_command.py"
  - "page/src/session/answer-command.cases.json"
  - "page/src/session/ThisCheckout.tsx"
  - "page/tsconfig.json"
  - "page/vite.config.ts"
  - "page/package.json"
  - "src/amoeba/cli/stand_in_report.py"
searches:
  - "list_files page/src/session/answer-command* in ."
  - "grep shellQuoted|answerCommand in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep def answer_command|QUESTION_WORDS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "list_files page/{tsconfig*.json,vite.config.*,vitest.config.*,package.json,eslint.config.*} in ."
  - "grep class (SessionOutcome|SessionRejection|QuestionState|AnsweredBy)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep report-turn|NO_CONVERSATION|log_unrecorded in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class SessionReportOutcome in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/models_report.py"
  - "grep page/|pytest|vitest|paths in /Users/manta/source/repos/manta/amoeba/.github/workflows"
  - "grep from \"[^\"]+\\.json\" in /Users/manta/source/repos/manta/amoeba/page"
  - "grep resolveJsonModule: \\{ in /Users/manta/source/repos/manta/amoeba/page/node_modules/.pnpm/typescript@6.0.3/node_modules/typescript/lib/typescript.js"
  - "grep NOT_MEMBER|SUPERSEDED|SessionReportOutcome\\. in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 22
promptTokens: 383018
cachedTokens: 337776
cacheWriteTokens: 45228
completionTokens: 6114
durationSeconds: 38.4
costUsd: 0.277415
runId: run-20261225-p6-5ef27c36
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "The page copies hub vocabulary and the answer command with nothing comparing them"
    location: "page/src/data/constants.ts:44-68"
  - id: F002
    severity: pass
    category: test-debt
    summary: "The page-to-hub comparison tests match the real sources"
    location: "tests/test_page_vocabulary.py:28-69"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "The `report-turn` docstring says every unrecorded report is logged"
    location: "src/amoeba/cli/report_turn_command.py:11-13"
---

# Review: code — slice 382

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 2, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.2774 |

## Earlier findings

Round diff: d6f750a88f7512e1c6a9a2e9d59ad229a2583de6..f69e4e21e646563c8c85598bc64d11b2e63c1d3b.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | page/src/data/constants.ts:44-68 | The page copies hub vocabulary and the answer command with nothing comparing them | open | judge | claimed addressed over untouched page/src/data/constants.ts:44-68 |

## Findings

### [CONCERN] The page copies hub vocabulary and the answer command with nothing comparing them
carried-from: 0

The slice adds a parity test for `BoardState` only (`test_the_page_has_the_boards_states_in_the_hubs_order`). These other copies have none:

- `SessionOutcome`, `NO_SUCH_SESSION`, `QuestionState` and `AnsweredBy` in `constants.ts`.
- `QUESTION_WORDS` in `page/src/session/ThisCheckout.tsx:11`, a copy of the one in `cli/render/session.py`.
- `page/src/session/answer-command.ts`, a second implementation of `answer_command` and `shlex.quote`. Its test compares against hand-written strings, not against Python's output.

They match today. If Python gains a `QuestionState`, the page's `z.enum` rejects the whole session page as "not what this page expects". If the `answer` command's flags change, the page shows a command that does not work.

Extend the parity test to these enums. Check the answer command against cases produced by Python, or send the command string in `SessionQuestion`.

Reviewer: sonnet-high

### [PASS] The page-to-hub comparison tests match the real sources

- **Extraction patterns:** they match the current declarations in `page/src/data/constants.ts` and `page/src/session/ThisCheckout.tsx`. A missing object or `NO_SUCH_SESSION` fails an assertion rather than passing on an empty result.
- **Answer-command cases:** `answer-command.cases.json` is checked against `answer_command` in Python and `answerCommand` in TypeScript. The cases cover safe characters, spaces and `;`, an embedded quote, an empty string, non-ASCII text and a trailing newline.
- **Moved assertions:** the quoting assertions removed from `session-body.test.tsx` are covered by those cases. `shellQuoted` has no other importer, so dropping its export is safe.
- **JSON import:** TypeScript 6.0.3 enables `resolveJsonModule` by default under the `bundler` resolution that `page/tsconfig.json` uses.

Reviewer: sonnet-high

### [NOTE] The `report-turn` docstring says every unrecorded report is logged

The revised text says "A report that was not recorded is one line in `<logs>/report/<day>.jsonl`". `SessionReportOutcome` also has `SUPERSEDED` (`operations/steps/report.py:36`) and `NOT_MEMBER` (`report.py:76`). Neither is recorded, and `_run_child` writes no line for either; it logs only `NO_SESSION` and failures (`report_turn_command.py:246-255`).

Naming those two cases would make the sentence accurate, for example: "A report that failed or found no session is one line…".

Reviewer: sonnet-high

### Run Digest

- Response length: 1772 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 22
- Tokens — prompt / cached / cache write / completion / reasoning: 383018 / 337776 / 45228 / 6114 / not computed
- Duration: 38.4 s
- Cost: $0.28
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
