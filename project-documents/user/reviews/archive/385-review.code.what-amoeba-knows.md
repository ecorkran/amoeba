---
docType: review
layer: project
reviewType: code
slice: what-amoeba-knows
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/385-slice.what-amoeba-knows.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: a37f95a3e526fa0a8ae630784104ee94ea0a92ba
reviewedBlob: a5d525c7bcfb0294cec71638c897d7c0731830a0
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/rules_gather.py"
  - "src/amoeba/cli/report_machine_command.py"
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/upstream/context_forge/target_read.py"
  - "src/amoeba/operations/rules_document.py"
  - "src/amoeba/operations/list_rules.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/upstream/context_forge/cli_call.py"
  - "src/amoeba/answering/import_follow.py"
  - "src/amoeba/answering/rule_entries.py"
  - "src/amoeba/operations/steps/rules.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/cli/render/standing.py"
  - "page/src/activity/other-views.tsx"
  - "src/amoeba/operations/errors.py"
  - "src/amoeba/wiring.py"
searches:
  - "grep def read_committed_sources|def read_target|def run_cf|class ReadFailure|class SourcesProblem|def cut_to_bound|def rules_choice in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep stderr_head|output_head in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OPERATIONAL_ERRORS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep json\\.dumps|model_dump_json|ensure_ascii|MAX_BODY|BODY_LIMIT|BODY_MAX in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep checkout_id\\s+INTEGER|CREATE TABLE checkouts|AUTOINCREMENT in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep json\\.dumps|ensure_ascii in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep PAGE_LIST_SUBJECTS|SUBJECT_KEY|PROGRAM_NOT_ACCEPTED|OPERATION_ERRORS: Final in /Users/manta/source/repos/manta/amoeba"
  - "grep program \\?\\? |member_name|def _reach|reach_text|StandingReach\\.(PROGRAM|MEMBER) in /Users/manta/source/repos/manta/amoeba"
  - "grep reach in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/010_standing_answers.sql"
  - "grep names\\[ in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep UnicodeDecodeError|UnicodeError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep sessions.*rules|not_served|list members|ListSubject|`rules` in /Users/manta/source/repos/manta/amoeba"
  - "grep 1024 \\* 1024|BODY.*(MAX|LIMIT|BYTES)|(MAX|LIMIT).*BODY|RUNS_DOCUMENT_MAX_BYTES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep REPORT_MACHINE_COMMAND in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
turns: 31
promptTokens: 1912375
cachedTokens: 1676778
cacheWriteTokens: 235579
completionTokens: 17593
durationSeconds: 119.5
costUsd: 1.356874
runId: run-20261227-p6-37f75b59
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "An undecodable name or bad value in one checkout stops the whole machine's rules report"
    location: "src/amoeba/operations/rules_gather.py:98-121"
  - id: F002
    severity: concern
    category: type-contract-debt
    summary: "The new page code falls back silently to empty strings and ids"
    location: "page/src/known/StandingAnswers.tsx:8-17"
  - id: F003
    severity: note
    category: correctness
    summary: "The rules size limit is measured in a different encoding from the one sent"
    location: "src/amoeba/operations/rules_document.py:27-28"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "`_list_rejection` restates which subjects take `program`"
    location: "src/amoeba/operations/served.py:310-312"
  - id: F005
    severity: pass
    category: security-hygiene
    summary: "The browser's new reads stay narrow and read-only"
    location: "src/amoeba/operations/page_calls.py:66-78"
  - id: F006
    severity: pass
    category: security-hygiene
    summary: "No file text travels, and reports stay tied to their own machine"
    location: "src/amoeba/operations/rules_document.py:42-82"
---

# Review: code — slice 385

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 6 findings | $1.3569 |

## Findings

### [CONCERN] An undecodable name or bad value in one checkout stops the whole machine's rules report

`gather_rules` says a checkout that cannot be read holds its reason, but `_read` only handles failures returned as values (`ReadFailure`, `SourcesProblem`). Some failures are raised instead:

- **Decode errors:** `run_cf` decodes output with `text=True` and catches only `TimeoutExpired` and `OSError`. The only `UnicodeDecodeError` handler is around the file `git show` (`src/amoeba/answering/source_reads.py:315-320`). The directory listing (`source_reads.py:137`) and the `cf config get` read have none.
- **Bad branch values:** `resolve_commit_args` raises `ValueError` for a target that starts with `-`.

As far as I know, `git show <commit>:<dir>` prints tree names unquoted. If so, one non-UTF-8 filename in a listed directory, including the repo root, raises out of the loop. This is possible on Linux.

`UnicodeDecodeError` and `ValueError` are not in `OPERATIONAL_ERRORS`, so `_reported` lets them through as a traceback. No checkout on that machine is then reported, and the same happens at every interval. The page keeps showing old data or "Not reported yet" with no reason.

Turn a decode failure into `unreadable(...)` in `GitReads.read`, which also covers the answering path. Add a gather test with two checkouts, one of them failing this way, and assert the other is still listed.

Reviewer: sonnet-high

### [CONCERN] The new page code falls back silently to empty strings and ids

The project rules forbid silent fallback values, and these are new ones:

- `page/src/known/StandingAnswers.tsx:13` renders `program ${program ?? ""}`, a bare "program ".
- `page/src/known/StandingAnswers.tsx:15` renders `name ?? member ?? ""`, a blank or a raw id.
- `page/src/known/group.ts:87` renders `names[concept.member] ?? concept.member`, although `ProgramRow.names` is documented to include the concept's member.

The store's `CHECK` constraints (`010_standing_answers.sql:19-21`) guarantee which fields are set for each reach. The hub also raises if a referenced member's name is missing. So `standingRowSchema` can be a discriminated union on `reach`, which removes the first two fallbacks and rejects a bad reply at the boundary. For the concept name, fail explicitly or show an obvious placeholder.

Reviewer: sonnet-high

### [NOTE] The rules size limit is measured in a different encoding from the one sent

`RULES_DOCUMENT_MAX_BYTES` counts compact UTF-8 from `model_dump_json()`. The client sends `json.dumps(...)` with the default ASCII escaping and spaced separators (`src/amoeba/client/call.py:266`). A two-byte character becomes six bytes, so a document within 512 KiB could exceed the 1 MiB `MAX_CALL_BYTES` and be refused every time. This needs thousands of rules files with non-ASCII paths, so it is unlikely in practice.

Reviewer: sonnet-high

### [NOTE] `_list_rejection` restates which subjects take `program`

`takes_program = asked.subject is ListSubject.RULES` repeats what `PROGRAM_NOT_ACCEPTED` in `list_view.py:89` already defines. `asked.subject not in PROGRAM_NOT_ACCEPTED` would keep that rule in one place.

Reviewer: sonnet-high

### [PASS] The browser's new reads stay narrow and read-only

A page may send only the listed subjects, plus `all: true` for `programs` alone. Non-string subjects are refused before the lookup. `members_view` leaves wake commands out for the owner, both on the member and on each checkout (`list_registry.py:237-273`).

Reviewer: sonnet-high

### [PASS] No file text travels, and reports stay tied to their own machine

The document has no field for file text and forbids extra fields. A failed `git` read now quotes stderr only (`upstream/git_read.py:151`). `rules_view` looks up each checkout only in its own machine's report. `checkout_id` is `AUTOINCREMENT`, so a removed checkout's id is not reused.

Reviewer: sonnet-high

### Run Digest

- Response length: 4189 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 31
- Tokens — prompt / cached / cache write / completion / reasoning: 1912375 / 1676778 / 235579 / 17593 / not computed
- Duration: 119.5 s
- Cost: $1.36
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
