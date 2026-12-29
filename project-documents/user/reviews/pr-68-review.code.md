---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 68
  url: https://github.com/ecorkran/amoeba/pull/68
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/68
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: de3c72f2e6167081a69980e71ff018a55ac0be49
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922/src/replay/past_repo.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922/src/replay/git_calls.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922/src/amoeba/operations/here.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922/tests/replay_tool/test_past_repo.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922/src/replay/build.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922/src/replay/commands.py"
searches:
  - "grep GIT_ENTRY|def git_root|not a git repository|class GitFailed|def git\\(|REPO_GONE|repo_then|gitdir in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922"
  - "grep requires-python|pythonVersion|python-version|target-version in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922"
  - "grep build\\(|except .*OSError|except Exception|GitFailed in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-68-cb821922/src/replay"
turns: 11
promptTokens: 234987
cachedTokens: 196313
cacheWriteTokens: 38664
completionTokens: 6396
durationSeconds: 41.7
costUsd: 0.239749
squadronVersion: 0.26.11
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "A filesystem error in the new check is not treated as \"try again\""
    location: "src/replay/past_repo.py:82"
  - id: F002
    severity: note
    category: correctness
    summary: "A damaged `.git` file is now recorded as a removed repo"
    location: "src/replay/past_repo.py:109"
  - id: F003
    severity: note
    category: test-debt
    summary: "No test for a relative `gitdir:` path"
    location: "tests/replay_tool/test_past_repo.py:188-204"
  - id: F004
    severity: pass
    category: correctness
    summary: "Detection no longer depends on git's version"
    location: "src/replay/past_repo.py:80-84"
---

# Review: code — PR #68

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.2397 |

## Findings

### [CONCERN] A filesystem error in the new check is not treated as "try again"

`_has_git_directory` reads the `.git` file (`past_repo.py:108`) and stats `HEAD` (`past_repo.py:110`), and neither call handles `OSError`. This can happen if the `.git` file is unreadable, or if the removed or moved repo's parent directory denies access.

- **Python 3.12 and 3.13:** the `PermissionError` leaves `repo_then` in place of `GitFailed`. `_made` catches only `GitFailed` (`src/replay/build.py:127`), so the whole `build` stops. The top-level handler at `src/replay/commands.py:133` reports it, but the remaining entries are not processed. `label` calls `build` first, so it stops too, and this repeats on every run until the permission is fixed.
- **Python 3.14:** `Path.exists` returns `False` on any `OSError`, and `requires-python = ">=3.12"` allows 3.14. A repo that is there but cannot be reached would be recorded as `REPO_GONE`, and left-out entries are never retried.

Both outcomes go against the PR's statement that any other failure is raised so the entry is tried again.

To fix it, treat only "not there" as gone, and re-raise the original `GitFailed` for any other `OSError`. For example, use `stat(follow_symlinks=False)` on `HEAD`, return `False` only on `FileNotFoundError` or `NotADirectoryError`, and wrap the `.git` read the same way. Add a test where the check itself is denied.

Reviewer: sonnet-high

### [NOTE] A damaged `.git` file is now recorded as a removed repo

`removeprefix` accepts text that has no `gitdir:` prefix. A truncated or garbage `.git` file therefore resolves to a path with no `HEAD`, and the entry is permanently left out as `REPO_GONE`. An empty file resolves to `root` itself. Before this change, git's "invalid gitfile format" error would have raised and been retried. If only a well-formed pointer to a missing git directory should count as gone, raise when the prefix is absent.

Reviewer: sonnet-high

### [NOTE] No test for a relative `gitdir:` path

The new test uses a linked worktree, whose `.git` file normally holds an absolute path. Submodules and relative-path worktrees write relative ones, which depend on the `root /` join at `past_repo.py:109`. If that join regressed, a repo that is there would be recorded as gone after any git failure, and no test shown here would catch it.

Reviewer: sonnet-high

### [PASS] Detection no longer depends on git's version

Checking the filesystem instead of git's message is a sound and small fix. A failure in an ordinary clone with a `.git` directory and `HEAD` still raises, which `test_git_that_fails_or_takes_too_long` covers. The new test checks each wording with the repo present and removed. From reading the old code, both parameter cases would fail without the change.

Reviewer: sonnet-high

### Run Digest

- Response length: 3083 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 11
- Tokens — prompt / cached / cache write / completion / reasoning: 234987 / 196313 / 38664 / 6396 / not computed
- Duration: 41.7 s
- Cost: $0.24
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
