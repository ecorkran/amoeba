---
docType: review
layer: project
reviewType: code
slice: what-amoeba-knows
projectRules: [general.md, python.md, sql.md, testing.md]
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
reviewedSha: 136b5cf6f39cbca15ed53b805ecc2e36e2590bbd
reviewedBlob: a5d525c7bcfb0294cec71638c897d7c0731830a0
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/upstream/context_forge/cli_call.py"
  - "src/amoeba/upstream/context_forge/target_read.py"
  - "tests/operations/test_rules_gather_problems.py"
  - "src/amoeba/operations/rules_gather.py"
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/operations/rules_document.py"
  - "src/amoeba/upstream/bounded_text.py"
searches:
  - "grep run_cf|reads_as_option|read_target|OSError|ValueError in /Users/manta/source/repos/manta/amoeba/src"
  - "grep run_cf\\b|reads_as_option|read_target|CfCallFailed\\(|_NEVER_IN_A_BRANCH in /Users/manta/source/repos/manta/amoeba/src"
  - "grep cli_call|run_cf|context_forge in /Users/manta/source/repos/manta/amoeba/tests/upstream"
  - "grep ValueError|OSError|NUL|UnicodeEncodeError|surrogate|UTF-8 in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep read_target|integration_branch|NUL|x00|\\\\0 in /Users/manta/source/repos/manta/amoeba/tests/upstream/context_forge"
turns: 14
promptTokens: 187929
cachedTokens: 127590
cacheWriteTokens: 60331
completionTokens: 6567
durationSeconds: 47.3
costUsd: 0.321259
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
    summary: "Arguments no command can take now come back as an answer"
    location: "src/amoeba/upstream/context_forge/cli_call.py:65-68"
  - id: F003
    severity: pass
    category: correctness
    summary: "Unusable branch values are refused at the read"
    location: "src/amoeba/upstream/context_forge/target_read.py:130-135"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "Docstring claims more than the branch check does"
    location: "src/amoeba/upstream/context_forge/target_read.py:122-123"
  - id: F005
    severity: note
    category: error-handling-observability
    summary: "A surrogate argument would stay in the failure detail"
    location: "src/amoeba/upstream/context_forge/cli_call.py:68"
---

# Review: code — slice 385

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 4, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.3213 |

## Earlier findings

Round diff: 1d91a6c101a4dafa6c9198c1312073cc028f5b4d..136b5cf6f39cbca15ed53b805ecc2e36e2590bbd.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/operations/rules_gather.py:98-121 | An undecodable name or bad value in one checkout stops the whole machine's rules report | open | judge | claimed addressed over untouched src/amoeba/operations/rules_gather.py:98-121 |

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

### [PASS] Arguments no command can take now come back as an answer

`run_cf` now catches `ValueError` along with `OSError`, and a comment explains why. The `UnicodeDecodeError` clause comes first, so it keeps its own message even though it is a `ValueError` subclass.

The `ValueError` that `git_read` and `_refuse_option` raise for programming errors happens before `run_cf` is called (`src/amoeba/upstream/git_read.py:135-139`), so the wider catch does not hide it.

The NUL-import case in `tests/operations/test_rules_gather_problems.py:125` covers this path. `tests/upstream/context_forge/test_cli_call.py` was not part of this change.

Reviewer: sonnet-high

### [PASS] Unusable branch values are refused at the read

`read_target` returns a `ReadFailure` for control characters and lone surrogates. The message uses `{value!r}`, so the failure text stays encodable.

The new parametrized test checks both branch cases and confirms that the other checkout is still read.

Reviewer: sonnet-high

### [NOTE] Docstring claims more than the branch check does

The docstring says a value "that no branch name can hold" is a failure. The check covers only control characters and surrogates (line 48), plus option-like values.

Git also forbids spaces, `~`, `^`, `:` and `..` in branch names, and these still pass. Some, such as `main~1`, would resolve to a commit rather than fail. The comment at lines 46-47 is accurate, so the docstring could say "a control character or lone surrogate" instead.

Reviewer: sonnet-high

### [NOTE] A surrogate argument would stay in the failure detail

`shown` joins the raw argv. If a lone surrogate reached `run_cf`, the returned `detail` would contain it, and `cut_to_bound` would then raise `UnicodeEncodeError` on `text.encode("utf-8")`.

I found no repository-driven way for this to happen in the rules read. The branch is now refused earlier, and file text and names are decoded strictly. I did not check whether a hand-written rules entry in the config could carry one.

Reviewer: sonnet-high

### Run Digest

- Response length: 2320 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 14
- Tokens — prompt / cached / cache write / completion / reasoning: 187929 / 127590 / 60331 / 6567 / not computed
- Duration: 47.3 s
- Cost: $0.32
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
