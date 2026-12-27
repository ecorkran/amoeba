---
docType: review
layer: project
reviewType: code
slice: activity
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/384-slice.activity.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: e847b0ae178d3990e126a6b7af9e79f488a5fc9e
reviewedBlob: 279b0464027f68978efd69b18aa4dbeec0d67b6f
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/store/activity.py"
  - "src/amoeba/store/sql_activity_sources.py"
  - "src/amoeba/operations/activity.py"
  - "src/amoeba/operations/page_calls.py"
  - "src/amoeba/hub/view_calls.py"
  - "src/amoeba/operations/activity_models.py"
  - "src/amoeba/store/activity_position.py"
  - "src/amoeba/cli/render/text.py"
  - "CHANGELOG.md"
  - "project-documents/user/slices/384-slice.activity.md"
  - "page/src/session/use-page.ts"
  - "tests/load/test_door_load.py"
  - "page/node_modules/.pnpm/@tanstack+query-core@5.108.9/node_modules/@tanstack/query-core/src/infiniteQueryBehavior.ts"
  - "tests/wire/test_protocol.py"
searches:
  - "grep run_page_write|run_page_call|page_call\\(|\\.writes\\b|QUESTION_WRITES in /Users/manta/source/repos/manta/amoeba/src"
  - "grep mark_read|MARK_READ|MarkRead in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep While you were away in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/page"
  - "grep def parse_since in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/since.py"
  - "grep checkouts in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep name .*UNIQUE|UNIQUE.*name|CREATE TABLE machines in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep computed_field|list\\[|set\\[|Field\\(alias|serialization_alias|field_serializer|model_serializer|exclude=True in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep printable|\\\\x1b|control char|isprintable in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep SAID_NOTICE: Final|QUOTED_DATA_NOTICE: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep wake.*detail|detail=f|finish_wake\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {CHANGELOG.md,README.md,docs/**/*.md,project-documents/user/reference/*.md,project-documents/user/slices/384*.md,project-documents/user/tasks/384*.md} in ."
  - "grep activity|list programs|mark_read|schema.*(22|23)|SERVED|served in /Users/manta/source/repos/manta/amoeba"
  - "grep activity|while you were away|refetch|older|unread in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/384-slice.activity.md"
  - "grep refetch(Interval|OnReconnect|OnWindowFocus|OnMount)?\\b|new QueryClient|defaultOptions in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep class (ProgramRow|ProgramsView)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep class (SaidRecordView|AttachedSaid|AttachedRecord)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/said_models.py"
  - "grep saidRecordSchema =  in /Users/manta/source/repos/manta/amoeba/page/src/data/session-schemas.ts"
  - "grep class (RequestView|NoteView|DecisionsRecord|StandingRow|ReleaseReport|SessionReportLine|AnswererBasis|PmBasis|CitedRecord|ResumeView)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep activity|refetch|reads both|onMarked|read again in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/384-tasks.activity.md"
  - "grep Mark |lists? again|Newest|\\*\\*11\\.|\\*\\*12\\. in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/384-tasks.activity.md"
  - "grep activity|SERVED_OPERATIONS in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "grep def one_line|def prose_line|splitlines|printable in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/said.py"
  - "grep remainingPages|oldPages\\.length|fetchPage\\( in /Users/manta/source/repos/manta/amoeba/page/node_modules/@tanstack/query-core/src/infiniteQueryBehavior.ts"
  - "list_files page/node_modules/{@tanstack/query-core,.pnpm/@tanstack+query-core*/node_modules/@tanstack/query-core}/src/infiniteQueryBehavior.ts in ."
  - "grep class CitedPassage in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"date\" in /Users/manta/source/repos/manta/amoeba/page/fixtures/full.json"
  - "grep date=|\\bdate:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering"
  - "grep timezone|tzinfo|astimezone|fromisoformat in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/passages.py"
  - "grep marking takes the part away|reads both|listReads\\(hub\\)\\)\\.toHaveLength\\(listed \\+ 1\\) in /Users/manta/source/repos/manta/amoeba/page/src/activity/unread.test.tsx"
  - "grep member_of|member_id|def programs_of in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/memberships.py"
  - "grep strftime|datetime\\('now'|CURRENT_TIMESTAMP in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep def encode_timestamp in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/row_values.py"
  - "grep isprintable|unicodedata|control char|\\\\x1b|\\\\x00-\\\\x1f in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep test_protocol in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/384-tasks.activity.md"
  - "grep Read once when either|refetchInterval: \\(\\{ state \\}\\) => \\(state\\.status in /Users/manta/source/repos/manta/amoeba/page/src/data/use-activity-reads.ts"
turns: 50
promptTokens: 5661765
cachedTokens: 5315518
cacheWriteTokens: 346211
completionTokens: 33515
durationSeconds: 237.4
costUsd: 2.356972
runId: run-20261227-p6-fcbb5745
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "\"Mark N read\" re-reads every open older page of the full list"
    location: "page/src/activity/ActivityPage.tsx:71"
  - id: F002
    severity: note
    category: security-hygiene
    summary: "Only `activity` escapes control characters in terminal output"
    location: "src/amoeba/cli/render/printable.py:25"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "The menus comment says they are read once, but they are re-read on tab focus"
    location: "page/src/data/use-activity-reads.ts:27"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "The page repeats the hub's rule for a wake's state"
    location: "page/src/activity/other-views.tsx#standingOf"
  - id: F005
    severity: pass
    category: correctness
    summary: "Paging, scan limit and page-write gating hold up on reading"
    location: "src/amoeba/store/activity.py:116-160"
---

# Review: code — slice 384

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $2.3570 |

## Findings

### [CONCERN] "Mark N read" re-reads every open older page of the full list

`onMarked` calls `activity.refetch()` on the "Everything" infinite query. In the installed TanStack Query 5.108.9, a plain refetch of an infinite query fetches every loaded page again (`infiniteQueryBehavior.ts:102-118`).

So if the PM has pressed "Show older" under "Everything" and then marks the answers read:
- All those pages are fetched again, one after another.
- Lines can shift under the reader, and the "Read at" time changes.
- The same list says "It is not read again while older lines are open" (`ActivityPart.tsx`), and design D6 says the same.

The unread list avoids this by calling `newest()`. The test at `page/src/activity/unread.test.tsx:81` ("reads both lists again") only covers the case with no older pages open.

Marking read changes nothing shown in "Everything", because a line carries no read state. To fix it, skip the refetch when `activity.older.open` is true, and add a test for that case. Task 11.2 says "both reads are made again", so update that wording to match.

Reviewer: sonnet-high

### [NOTE] Only `activity` escapes control characters in terminal output

`printable_model` is used only by `render_activity`. A search of `src/amoeba` found no matching escaping in the other renderers, such as `said` (`render/said.py`), which shows stored text too. An escape sequence that `amoeba activity` shows safely can therefore still reach the terminal through those commands. This predates the slice for those commands.

Reviewer: sonnet-high

### [NOTE] The menus comment says they are read once, but they are re-read on tab focus

The comment says "Read once when either is opened, and again only while that fails." The query spreads `polling()`, which sets `staleTime: 0` and `refetchOnWindowFocus: true`. Only the interval is overridden at line 45. So the two `list` calls run again each time the tab is shown, and each time the part is reopened. Either reword the comment or set `refetchOnWindowFocus: false` for this query.

Reviewer: sonnet-high

### [NOTE] The page repeats the hub's rule for a wake's state

`standingOf` re-implements the `running`/`overdue` rule in `operations/activity_lines.py#_wake_state`, including the deadline comparison. `tests/test_page_vocabulary.py` does not tie these words to `LineState`. The same applies to `"active"` and `"withdrawn"` in `StandingRecord`. A change on the hub side could leave a record page disagreeing with its own list line.

Reviewer: sonnet-high

### [PASS] Paging, scan limit and page-write gating hold up on reading

- **Paging:** the floor is always strictly older than the `before` position, so paging makes progress even when a page comes back empty.
- **Duplicate lines:** the `checkouts` join for recorded words cannot duplicate a line, because `(machine_id, cf_project_id)` is unique.
- **Page writes:** `mark_read` runs under the call lock with the origin and cookie checks. `answer` and `dismiss` keep their waiting-question check.

Reviewer: sonnet-high

### Run Digest

- Response length: 3323 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 50
- Tokens — prompt / cached / cache write / completion / reasoning: 5661765 / 5315518 / 346211 / 33515 / not computed
- Duration: 237.4 s
- Cost: $2.36
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
