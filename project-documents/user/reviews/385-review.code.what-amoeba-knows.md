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
reviewedSha: 1d91a6c101a4dafa6c9198c1312073cc028f5b4d
reviewedBlob: a5d525c7bcfb0294cec71638c897d7c0731830a0
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/upstream/context_forge/cli_call.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/upstream/context_forge/target_read.py"
  - "page/src/known/group.ts"
  - "page/src/known/known.test.tsx"
searches:
  - "grep StandingRow|standingRowSchema|\\.reach\\b|StandingReach in ."
  - "grep run_cf\\(|git_read\\(|read_target\\(|UnicodeDecodeError|\\.read\\(show_object_args|CfCallFailed|GitReadFailure in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def member_name|def name_of|def member_names|MEMBER_REMOVED_REASON|DELETE FROM (members|memberships|standing) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep standing_row\\(|not UTF-8|standing= in ."
  - "grep standing in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep read_config\\(|integration_branch|CF_KEY_INTEGRATION_BRANCH in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\.concept\\b|concept\\.member in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep UnicodeDecodeError|UTF-8|binary|\\\\xff in /Users/manta/source/repos/manta/amoeba/tests/answering"
  - "grep UTF-8|not text|binary|UnicodeDecodeError in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep Prefer the smaller change in /Users/manta/source/repos/manta/amoeba"
  - "grep standing_answers in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
turns: 19
promptTokens: 356762
cachedTokens: 290226
cacheWriteTokens: 66526
completionTokens: 7225
durationSeconds: 50.3
costUsd: 0.3693
runId: run-20261227-p6-37f75b59
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "An undecodable name or bad value in one checkout stops the whole machine's rules report"
    location: "src/amoeba/operations/rules_gather.py:98-121"
  - id: F002
    severity: pass
    category: error-handling-observability
    summary: "Non-UTF-8 output is now handled in one place"
    location: "src/amoeba/upstream/context_forge/cli_call.py:60-63"
  - id: F003
    severity: pass
    category: correctness
    summary: "An option-like integration branch is refused before it reaches git"
    location: "src/amoeba/upstream/context_forge/target_read.py:124-127"
  - id: F004
    severity: pass
    category: type-contract-debt
    summary: "The page's standing schema matches what the hub sends"
    location: "page/src/data/schemas.ts:50-59"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "The slice 143 design still describes the removed catch"
    location: "project-documents/user/slices/143-slice.source-passages.md:234"
---

# Review: code — slice 385

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 4, closed 1

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.3693 |

## Earlier findings

Round diff: a37f95a3e526fa0a8ae630784104ee94ea0a92ba..1d91a6c101a4dafa6c9198c1312073cc028f5b4d.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/operations/rules_gather.py:98-121 | An undecodable name or bad value in one checkout stops the whole machine's rules report | open | judge | claimed addressed over untouched src/amoeba/operations/rules_gather.py:98-121 |
| F002 | CONCERN | page/src/known/StandingAnswers.tsx:8-17 | The new page code falls back silently to empty strings and ids | closed | judge | — |

## Findings

### [CONCERN] An undecodable name or bad value in one checkout stops the whole machine's rules report
carried-from: 0

`gather_rules` says a checkout that cannot be read holds its reason, but `_read` only handles failures returned as values (`ReadFailure`, `SourcesProblem`). Some failures are raised instead:

- **Decode errors:** `run_cf` decodes output with `text=True` and catches only `TimeoutExpired` and `OSError`. The only `UnicodeDecodeError` handler is around the file `git show` (`src/amoeba/answering/source_reads.py:315-320`). The directory listing (`source_reads.py:137`) and the `cf config get` read have none.
- **Bad branch values:** `resolve_commit_args` raises `ValueError` for a target that starts with `-`.

As far as I know, `git show <commit>:<dir>` prints tree names unquoted. If so, one non-UTF-8 filename in a listed directory, including the repo root, raises out of the loop. This is possible on Linux.

`UnicodeDecodeError` and `ValueError` are not in `OPERATIONAL_ERRORS`, so `_reported` lets them through as a traceback. No checkout on that machine is then reported, and the same happens at every interval. The page keeps showing old data or "Not reported yet" with no reason.

Turn a decode failure into `unreadable(...)` in `GitReads.read`, which also covers the answering path. Add a gather test with two checkouts, one of them failing this way, and assert the other is still listed.

Reviewer: sonnet-high

### [PASS] Non-UTF-8 output is now handled in one place

`run_cf` now turns `UnicodeDecodeError` into `CfCallFailed`, without quoting the output. `git_read` and `read_config` already convert that into their own failure results (`src/amoeba/upstream/git_read.py:144-145`, `src/amoeba/upstream/context_forge/target_read.py:93-94`).

The narrower `try` removed from `read_file` is no longer needed. The failure detail still names the file through `in_context` (`src/amoeba/answering/source_reads.py:315-317`), so the existing binary-file assertion at `tests/answering/test_source_reads.py:287` still has the path to match.

Reviewer: sonnet-high

### [PASS] An option-like integration branch is refused before it reaches git

`read_target` now returns a `ReadFailure` for a value starting with `-`, so it no longer reaches the `ValueError` in `_refuse_option`. Both checks use `reads_as_option`, so the rule is defined once. There is a unit test, and a gather test in which the other checkouts are still reported.

Reviewer: sonnet-high

### [PASS] The page's standing schema matches what the hub sends

The three variants agree with `standing_row` in `src/amoeba/operations/list_registry.py:299-313`. For a member answer, `_name_in` returns a name even for a removed member, or raises, so requiring `member_name` does not reject valid replies. Both consumers, `reachOf` and `Reach`, now switch over all three variants without fallbacks. The new refusal test checks for text that exists in the fixture, so its negative assertion means something.

Reviewer: sonnet-high

### [NOTE] The slice 143 design still describes the removed catch

It says `source_reads` catches `UnicodeDecodeError` around the file read. That catch now lives in `run_cf`. The outcome the design promises, `sources_unreadable` naming the path, is unchanged.

Reviewer: sonnet-high

### Run Digest

- Response length: 2134 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 19
- Tokens — prompt / cached / cache write / completion / reasoning: 356762 / 290226 / 66526 / 7225 / not computed
- Duration: 50.3 s
- Cost: $0.37
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
