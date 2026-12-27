---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 64
  url: https://github.com/ecorkran/amoeba/pull/64
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/64
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: c2d25544ddc1729d0da5af111181ae5161759c16
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/scripts/run_tests.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/tests/test_ci_gates_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/pyproject.toml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/.github/workflows/ci.yml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/tests/load/page_readers.py"
searches:
  - "list_files .github/**/* in ."
  - "grep run_tests|uv run pytest|NEEDS_YOU_PERIOD|pytest -n|every second in ."
  - "grep run_tests|uv run pytest in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/.claude/skills/release/SKILL.md"
  - "list_files tests/**/test_*.py in ."
  - "grep ^from (tests\\.|hub\\.|cli\\.|load\\.|\\.)|^from test_|^import test_|from [a-z_]+\\.test_[a-z_]+ import|from test_[a-z_]+ import in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/tests"
  - "list_files tests/**/conftest.py in ."
  - "grep \"uv\", \"build\"|uv build|\"build\"|hub\" / \"page\"|hub/page|PAGE_DIRECTORY|docker in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/tests"
  - "grep fewest_reads|NEEDS_YOU_PERIOD_SECONDS in ."
  - "list_files tests/{hub,cli,load}/**/test_*/** in ."
  - "grep run_tests in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/tests"
  - "grep run_tests[^\\n]{0,80} in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-64-a6944b2a/.claude/skills/release/SKILL.md"
turns: 17
promptTokens: 209761
cachedTokens: 148120
cacheWriteTokens: 61633
completionTokens: 8403
durationSeconds: 55.4
costUsd: 0.347374
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: note
    category: error-handling-observability
    summary: "An empty group runs the whole suite"
    location: "scripts/run_tests.py:67-68"
  - id: F002
    severity: note
    category: correctness
    summary: "`all` reports a false failure with selective pytest options"
    location: "scripts/run_tests.py:91-98"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "`suite()` and the group names differ slightly from what they suggest"
    location: "scripts/run_tests.py:40-52"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "`repeat` keeps a `period` argument that no longer varies"
    location: "tests/load/page_readers.py:220-239"
  - id: F005
    severity: pass
    category: correctness
    summary: "Load readers poll at the page's rate, and the floors follow"
    location: "tests/load/page_readers.py:195-205"
  - id: F006
    severity: pass
    category: test-debt
    summary: "CI still runs every test and gates publishing on it"
    location: "tests/test_ci_gates_load.py:49-85"
---

# Review: code — PR #64

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 7 findings | $0.3474 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | scripts/run_tests.py:91-110 | The runner's pass/fail and dispatch logic is untested |

## Findings

### [NOTE] An empty group runs the whole suite

If `files_of(group)` returns `[]`, for example after the last `tests/cli/test_r*.py` file is renamed, pytest gets no paths. It then falls back to `testpaths` and runs everything, including `load`. Under `all`, that happens beside the other groups.

The assertion at `tests/test_ci_gates_load.py:67` would turn this into a failure, so it cannot pass CI unnoticed. Raising an error in `command_of` would report the cause directly, in line with the project's rule against silent fallbacks.

Reviewer: sonnet-high

### [NOTE] `all` reports a false failure with selective pytest options

The usage line allows `all [pytest options]`. With `-k`, `-m` or `--lf`, a group may select no tests, and pytest then exits with code 5. `_run_quietly` prints `FAILED (5)` for that group, and `run_all` returns 1 even if every selected test passed.

Reviewer: sonnet-high

### [NOTE] `suite()` and the group names differ slightly from what they suggest

- **File pattern:** `suite()` globs only `test_*.py`. pytest's default `python_files` also collects `*_test.py`, so such a file would run under a bare `pytest` but be in no group. This contradicts "a new file or folder is always run". The test at `tests/test_ci_gates_load.py:70-76` would catch it.
- **Subfolders:** `PurePath.match` does not let `*` cross `/`. Files in `tests/cli/render/` therefore go to `rest`, not `cli-rest` (`scripts/run_tests.py:34`). They still run, but the group name suggests otherwise.

Reviewer: sonnet-high

### [NOTE] `repeat` keeps a `period` argument that no longer varies

Both calls now pass `READ_PERIOD_SECONDS`. `repeat` could use the constant directly, as `fewest_reads` now does.

Reviewer: sonnet-high

### [PASS] Load readers poll at the page's rate, and the floors follow

`NEEDS_YOU_PERIOD_SECONDS` is fully removed. The `needs_you` floor at `tests/load/session_load.py:225` correctly passes `1` as `reads_per_cycle`. The docstrings in `page_readers.py` and `test_door_load.py` match the new rate, and no latency bound changed.

Reviewer: sonnet-high

### [PASS] CI still runs every test and gates publishing on it

The matrix in `.github/workflows/ci.yml:49` lists the same seven groups as `GROUPS`. `publish` needs `check`, `tests` and `page` (`.github/workflows/ci.yml:134`). The tests check that the groups don't overlap, that together they cover the files on disk, and that `load` holds only the load tier.

Reviewer: sonnet-high

### Run Digest

- Response length: 2964 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 17
- Tokens — prompt / cached / cache write / completion / reasoning: 209761 / 148120 / 61633 / 8403 / not computed
- Duration: 55.4 s
- Cost: $0.35
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
