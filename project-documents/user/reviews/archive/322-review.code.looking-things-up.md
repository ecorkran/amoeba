---
docType: review
layer: project
reviewType: code
slice: looking-things-up
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/322-slice.looking-things-up.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: e55593851de01fa809110211ef7d03c35554737c
reviewedTree: 4e02b9a617557bc27d6925d252a64a55384ccfef
reviewedBlob: 6521984fd5bf50697266218140f51b7d2cfd3c5f
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/look_ups/readable.py"
  - "src/amoeba/look_ups/files.py"
  - "src/amoeba/look_ups/server.py"
  - "src/amoeba/operations/claude_call.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/operations/stand_in_reply.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/look_ups/history.py"
  - "src/amoeba/look_ups/refs.py"
  - "src/amoeba/look_ups/models.py"
  - "src/amoeba/look_ups/programs.py"
  - "src/amoeba/look_ups/table.py"
  - "src/amoeba/operations/stand_in_prompt.py"
  - "src/amoeba/operations/stand_in_instructions.md"
  - "src/amoeba/look_ups/branches.py"
  - "src/amoeba/look_ups/github.py"
  - "src/amoeba/look_ups/answers.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "project-documents/user/slices/322-slice.looking-things-up.md"
  - "src/amoeba/look_ups/registry.py"
searches:
  - "grep look.?up|already_done|already done|UNKNOWN|standing answer in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_instructions.md"
  - "grep def reads_as_option|def run_cf in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge/cli_call.py"
  - "grep BasisKind|_BASIS_WORDS|\\.kind ===|basis in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _LOOKING_PART|NO_TOOLS|--tools|_server_config|seconds_left|model_seconds in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files project-documents/user/**/322* in ."
  - "grep ^## |^### |filter|clean|id_rsa|SECRET|secret|AMOEBA_LOOK_UPS|environment variable|git_commit|E2BIG|page shows|The page|already_done.*check|known look-up in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/322-slice.looking-things-up.md"
  - "grep def git_root in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/here.py"
  - "grep MAX_BODY|BODY_MAX|max_body|REQUEST_MAX_BYTES|MAX_REQUEST|client_max_size|MAX_.*_BYTES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep STANDING.*(MAX|LIMIT)|(MAX|LIMIT).*STANDING|def standing_reaching|class .*Standing.*Request in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 384-review|look_ups|look_up in /Users/manta/source/repos/manta/amoeba/page"
  - "grep look_up in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/page"
  - "grep class StandingAnswerRow|class StandingRequest|NonBlankText\\s*=|MAX_ACTIVE|standing.*limit in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep fact|verdict in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/review_file.py"
  - "grep _FILES_NAMED|_NAMES: Final|_NEWEST: Final|removeprefix\\(\"origin/\"\\)|\\[: [A-Z_]+MAX_CHARS - 1\\] \\+ \"\u2026\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/look_ups"
  - "grep _STANDING_MAX_CHARS|AMOEBA_LOOK_UPS|SOURCES_VARIABLE|E2BIG|Argument list in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep git_commit|branch or tag|_GitCommit in /Users/manta/source/repos/manta/amoeba/tests/look_ups"
  - "grep anyio|mcp|pydantic in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep ^import anyio|^from anyio in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ThreadPoolExecutor|read_slice_list\\(|read_task_counts\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/look_ups"
  - "grep look_ups|LookUp in /Users/manta/source/repos/manta/amoeba/tests/load"
turns: 42
promptTokens: 3348676
cachedTokens: 2944832
cacheWriteTokens: 403826
completionTokens: 23449
durationSeconds: 162.3
costUsd: 2.273101
runId: run-20261228-p456-2fab848d
squadronVersion: 0.26.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`git_commit` tells the judge it accepts a branch or tag, then refuses them"
    location: "src/amoeba/look_ups/table.py:74"
  - id: F002
    severity: concern
    category: correctness
    summary: "Left-out standing answers can overflow the environment variable and fail every judgement"
    location: "src/amoeba/cli/stand_in_look_ups.py:50-53"
  - id: F003
    severity: concern
    category: security-hygiene
    summary: "Unvalidated file text can reach a look-up's `fact`, which is given to the agent"
    location: "src/amoeba/look_ups/registry.py:90"
  - id: F004
    severity: note
    category: performance-resource
    summary: "Multi-step look-ups can lose partial answers to the 10-second limit"
    location: "src/amoeba/look_ups/registry.py:93-94"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "`git status` can still start programs named in the repo's configuration"
    location: "src/amoeba/look_ups/programs.py:23-34"
  - id: F006
    severity: note
    category: architectural-decay
    summary: "Constants and truncation logic are repeated across the look-up modules"
    location: "src/amoeba/look_ups/history.py:41-45"
---

# Review: code — slice 322

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 7 findings | $2.2731 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/amoeba/look_ups/server.py\#LookUpsServer | No load test for the look-ups server |

## Findings

### [CONCERN] `git_commit` tells the judge it accepts a branch or tag, then refuses them

The argument is described to the model as "A commit's hash, or a branch or tag." `git_commit` (`src/amoeba/look_ups/history.py:114-119`) accepts only 4 to 64 hexadecimal digits and raises `NotValid` for anything else. `tests/look_ups/test_history.py` asserts that `main` and `HEAD` are refused, so the description is the wrong side.

A judge that follows the schema gets `NOT LOOKED UP`. That uses one of its 20 look-ups and some of its time and cost budget. Change the description to ask for a hash only.

Reviewer: sonnet-high

### [CONCERN] Left-out standing answers can overflow the environment variable and fail every judgement

Each answer is cut to 2,500 characters, but the number of answers has no bound here. All of them are serialized into the single variable `AMOEBA_LOOK_UPS` (`src/amoeba/operations/claude_call.py:147`).

Linux limits one environment string to 128 KiB, which is about 52 left-out answers at full length, or fewer with non-ASCII text. macOS has a larger total limit. Past the limit, `subprocess.run` raises `OSError` (argument list too long). `call_claude` turns that into "the model call failed", so every hand-off goes unjudged until standing answers are revoked.

The comment at lines 18-20 names the Linux limit, but the code bounds only each answer. Bound the total and say how many were left off, or pass the sources another way. No test covers many long answers. I inferred the failure from the OS limit and did not reproduce it.

Reviewer: sonnet-high

### [CONCERN] Unvalidated file text can reach a look-up's `fact`, which is given to the agent

A package name comes from `pyproject.toml` or `package.json` on the main branch. If it fails the registry's name pattern, `read_package` returns a `RegistryFailure`, and this line puts the raw name into the result line. When at least one other package was answered, line 103 joins all the lines into `fact`.

`look_up_quote` then sends that fact to the agent as Amoeba's own statement. A "name" such as a sentence of instructions would get through, cut only at 200 characters. This breaks the stated rule that a fact holds no text others wrote (`models.py:150-151`, design D2). Leave the name out of the fact when it is not a valid package name.

A related path is `src/amoeba/look_ups/runs.py:136`. A review's `verdict` and `review_type` are accepted as any string (`upstream/squadron/review_file.py:37-38`) and joined into the fact. I did not check whether `sq` itself restricts them.

Reviewer: sonnet-high

### [NOTE] Multi-step look-ups can lose partial answers to the 10-second limit

Each program or request may take 8 seconds and a whole look-up 10, so only one slow step fits. D5 says an answer about several things can still give the others. That does not hold in these places:
- `registry.py:93`: more than 10 packages need a second wave.
- `runs.py:115`: up to 12 reviews run in three waves.
- `plan.py:57` and `plan.py:75`: two reads run in sequence, so a hanging task read can discard the slice list that D2 says is still given.

In each case the judge gets a bare `UNKNOWN`. This needs slow or hanging tools, so it fails safe.

Reviewer: sonnet-high

### [NOTE] `git status` can still start programs named in the repo's configuration

The comment says git "writes nothing, starts no program that the repo names". The environment turns off `fsmonitor`, lazy fetch and optional locks. It does not turn off `filter.<name>.clean` or `.process`, which `git status` can run when it re-reads a changed file; git-lfs also writes under `.git/lfs` when it does. `ls-remote` likewise honors settings such as `core.sshCommand`.

This needs local configuration, which a clone does not carry and the judge cannot write. Narrow the comment. `test_no_program_of_the_repos_configuration_runs` does not cover filters.

Reviewer: sonnet-high

### [NOTE] Constants and truncation logic are repeated across the look-up modules

- `_FILES_NAMED = 40` is defined in both `history.py:43` and `branches.py:24`. The comment on the `history.py` copy mentions uncommitted files, which that module does not handle.
- `_NAMES = 5` is defined in `history.py`, `branches.py`, `github.py` and `registry.py`.
- The "cut to N and add …" code appears in `models.py:98`, `answers.py:67` and `record.py`.

`words.py` is a natural home for the shared ones.

Reviewer: sonnet-high

### Run Digest

- Response length: 4937 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 42
- Tokens — prompt / cached / cache write / completion / reasoning: 3348676 / 2944832 / 403826 / 23449 / not computed
- Duration: 162.3 s
- Cost: $2.27
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
