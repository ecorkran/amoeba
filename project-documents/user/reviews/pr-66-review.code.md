---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 66
  url: https://github.com/ecorkran/amoeba/pull/66
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/66
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 7a01591c472db97e3cf83cc03a8848e251a9c753
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/tests/load/page_readers.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/tests/load/test_door_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/tests/load/session_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/tests/load/known_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/page/src/data/use-reads.ts"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/page/src/data/use-known-reads.ts"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/page/src/data/use-activity-reads.ts"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/page/src/data/polling.ts"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/src/amoeba/hub/view_routes.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/pyproject.toml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/.github/workflows/ci.yml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/tests/load/door_load_support.py"
searches:
  - "grep page_readers|fewest_reads|reader_bodies|ReaderBodies|PAGE_READERS|READS_PER_CYCLE|read_all|PageReader in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36"
  - "grep useReads|useKnownReads|useActivityReads|useNeedsYou|refetchInterval|POLL|setInterval in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/page"
  - "grep too many|busy with other|PAGE_READ|page_read|view_read|READ_PLACES|Semaphore in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/src"
  - "grep MAX_CALL_SECONDS|SESSION_LOAD_SECONDS|START_SPREAD_SECONDS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/tests/load/door_load_support.py"
  - "grep ^.{89,} in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/tests/load"
  - "grep ruff|line-length|E501|select|ignore|^extend in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36"
  - "grep def worker in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-66-95555f36/tests/load/door_load_support.py"
turns: 20
promptTokens: 390549
cachedTokens: 340736
cacheWriteTokens: 49799
completionTokens: 7240
durationSeconds: 53.0
costUsd: 0.307362
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: note
    category: other
    summary: "`PARTS` is counted by hand, apart from the `on()` calls"
    location: "tests/load/page_readers.py:57"
---

# Review: code — PR #66

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.3074 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | other | FAIL | tests/load/page_readers.py:240 | Docstring line exceeds 88 characters and fails lint |
| sonnet-high | test-debt | CONCERN | tests/load/page_readers.py:289 | The `pages` read floor no longer detects idle session readers |
| sonnet-high | architectural-decay | CONCERN | tests/load/page_readers.py:279-286 | The sign-in lock is now dead code |

## Findings

### [NOTE] `PARTS` is counted by hand, apart from the `on()` calls

`PARTS = 5` has to match the five `on(...)` calls at lines 289-292. If a new part gets an `on()` call without a bump to `PARTS`, `next(readers)` raises, so you would notice. The reverse is silent: the extra codes make readers that never read. An `assert next(readers, None) is None` after building the bodies would catch it.

Reviewer: sonnet-high

### Run Digest

- Response length: 1167 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 390549 / 340736 / 49799 / 7240 / not computed
- Duration: 53.0 s
- Cost: $0.31
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
