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
reviewedSha: d6f750a88f7512e1c6a9a2e9d59ad229a2583de6
reviewedBlob: e8d8d54b0b50b2a12b3ccf33943b9a6661e7486c
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "page/src/session/use-page.ts"
  - "page/src/session/page-state.ts"
  - "page/src/data/use-reads.ts"
  - "page/src/App.tsx"
  - "src/amoeba/operations/session_view.py"
  - "src/amoeba/operations/session_work.py"
  - "src/amoeba/cli/report_turn_command.py"
  - "src/amoeba/operations/pause_eligibility.py"
  - "src/amoeba/operations/status_runs.py"
  - "src/amoeba/operations/handle_pause.py"
  - "src/amoeba/operations/here.py"
  - "project-documents/user/slices/382-slice.agents-board.md"
  - "src/amoeba/mcp/tools.py"
  - "page/src/panels/Header.tsx"
  - "page/src/session/take-code.ts"
  - "src/amoeba/store/sql_session_reports.py"
  - "page/src/look/ListRow.tsx"
searches:
  - "grep is_entry_id|SAID_TEXT_MAX_CHARS|SAID_QUESTION_MAX_CHARS|_ENTRY_ID in /Users/manta/source/repos/manta/amoeba/src"
  - "grep session_report|SessionReport\\b|conversation in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep working_directory in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\.resolve\\(\\)|checkout= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep list_sessions|session_rows|SessionsView\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep DELETE FROM questions|DELETE FROM answers|INDEX .* ON (said_records|questions|answers|session_reports) in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep constants\\.ts|session-schemas|page/src in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep directory=|SessionIdentity\\(|session_directory|Path\\.cwd\\(\\)|os\\.getcwd in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep path=|def insert_checkout|resolve in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/add.py"
  - "grep takes_directory|DIRECTORY_ARGUMENT|\"directory\"|Path\\(.*directory in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep checkout=request\\.checkout|checkout=str\\(target\\.checkout\\)|^\\s+checkout: |_resolved|is_session_directory in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files project-documents/user/**/*382* in ."
  - "grep checkouts|insert_checkout\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep _directory_from|prepare_arguments|directory=directory in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/server.py"
  - "grep resolve|path=|insert_checkout in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/naming.py"
  - "grep directory\\.resolve|\\.resolve\\(\\)|symlink in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge"
  - "grep class HandlePauseCall|def start_handle_pause|cwd=call|call\\.directory|\\.directory,\\s*$ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep path=|checkout_path|detail\\.path|project_path in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge"
  - "grep project_path in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep is_relative_to|Path\\.cwd|mcp/presence|str\\(Path\\.cwd\\(\\)\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/record_said_command.py"
  - "grep def answer_command|def version_mark|def advice_lines in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep conversation|upgrade.*first|hub first|schema 21|0\\.\\d+\\.\\d+.*report in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep def seed_answers|def session_member|def load_session_id|def seed_session_members|directory=|/work/|checkout in /Users/manta/source/repos/manta/amoeba/tests/load/door_load_support.py"
  - "grep DELETE_\\w*QUESTION|FROM questions WHERE.*updated|DELETE FROM \\{?\\w*questions in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep resolve|def _directory|state\\.directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/presence_task.py"
  - "grep directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/set_up_plan.py"
  - "grep door_version|z\\. in /Users/manta/source/repos/manta/amoeba/page/src/data/schemas.ts"
  - "grep oldest .?started_at|oldest first|oldest `started_at`|SessionsPanel|group-sessions|groupSessions|No sessions\\.|SessionReport\\.tsx in /Users/manta/source/repos/manta/amoeba"
  - "grep ANSWER_PLACEHOLDER: |ANSWER_PLACEHOLDER = in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def table\\(|def wrapped|def prose_line|control|def command_line in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep oldest .?started|oldest first|SessionsPanel|groupSessions|group-sessions|SessionReport\\.tsx in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep oldest .?started|oldest first|SessionsPanel|groupSessions|group-sessions|SessionReport\\.tsx in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep amoeba session|list sessions in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep SessionsPanel|groupSessions|group-sessions|SessionReport\\b.*tsx|SessionReport\\} in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep path=here\\.|path=.*\\.path\\b|\\bpath=(gathered|caller|source|named)\\S* in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
turns: 55
promptTokens: 3020535
cachedTokens: 2758504
cacheWriteTokens: 262005
completionTokens: 22199
durationSeconds: 144.5
costUsd: 1.614658
runId: run-20261225-p6-5ef27c36
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "The page copies hub vocabulary and the answer command with nothing comparing them"
    location: "page/src/data/constants.ts:44-68"
  - id: F002
    severity: note
    category: correctness
    summary: "Registered checkout paths are not resolved by Amoeba"
    location: "src/amoeba/operations/same_checkout.py:14-23"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "A `no_conversation` log line is also written for reports that were not recorded"
    location: "src/amoeba/cli/report_turn_command.py:245-250"
  - id: F004
    severity: pass
    category: security-hygiene
    summary: "Stored text and new queries are handled safely"
    location: "src/amoeba/store/sql_said.py:37-44"
---

# Review: code — slice 382

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 7 findings | $1.6147 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | performance-resource | CONCERN | page/src/data/use-reads.ts:64-68 | Visited session pages stay cached for the life of the tab |
| sonnet-high | performance-resource | CONCERN | src/amoeba/operations/session_work.py:49-59 | The session read loads every question the member ever had, then queries each answer |
| sonnet-high | test-debt | CONCERN | tests/load/page_readers.py:53-95 | The load case's "heaviest page" never exercises questions or runs |

## Findings

### [CONCERN] The page copies hub vocabulary and the answer command with nothing comparing them

The slice adds a parity test for `BoardState` only (`test_the_page_has_the_boards_states_in_the_hubs_order`). These other copies have none:

- `SessionOutcome`, `NO_SUCH_SESSION`, `QuestionState` and `AnsweredBy` in `constants.ts`.
- `QUESTION_WORDS` in `page/src/session/ThisCheckout.tsx:11`, a copy of the one in `cli/render/session.py`.
- `page/src/session/answer-command.ts`, a second implementation of `answer_command` and `shlex.quote`. Its test compares against hand-written strings, not against Python's output.

They match today. If Python gains a `QuestionState`, the page's `z.enum` rejects the whole session page as "not what this page expects". If the `answer` command's flags change, the page shows a command that does not work.

Extend the parity test to these enums. Check the answer command against cases produced by Python, or send the command string in `SessionQuestion`.

Reviewer: sonnet-high

### [NOTE] Registered checkout paths are not resolved by Amoeba

The module docstring says every path was resolved on its own machine before it was sent, and design D3 says checkouts "already do". The registered path is in fact `project.project_path` from `cf`, passed through unchanged (`operations/here.py:142`, stored at `operations/set_up_plan.py:45`).

If `cf` ever records a path through a symbolic link, it prefixes none of the resolved session, question or run paths. A run at the checkout root would then silently drop off the page of a session started in a subfolder. I did not check whether `cf` can record such a path. `test_a_run_and_a_session_started_through_a_link_meet` registers an already resolved path, so it does not cover this.

Reviewer: sonnet-high

### [NOTE] A `no_conversation` log line is also written for reports that were not recorded

When the outcome is `no_session` and no usable conversation id was given, the child writes two lines. The second says `no_conversation`, described as a report that was recorded or sent without its conversation. The module docstring says an unrecorded or conversation-less report "is one line". Either skip the second line when the report was not recorded, or reword the docstring.

Reviewer: sonnet-high

### [PASS] Stored text and new queries are handled safely

The new statements bind all values with `?` and build SQL only from module constants. The session id is checked against a hex pattern before any lookup. The new React components render stored text as text, and markup cases are tested for the board and the session page.

Reviewer: sonnet-high

### Run Digest

- Response length: 3481 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 55
- Tokens — prompt / cached / cache write / completion / reasoning: 3020535 / 2758504 / 262005 / 22199 / not computed
- Duration: 144.5 s
- Cost: $1.61
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
