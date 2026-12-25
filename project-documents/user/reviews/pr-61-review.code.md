---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 61
  url: https://github.com/ecorkran/amoeba/pull/61
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/61
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 73671385c8c28cb9f567dc057ff407fbacf6adee
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/src/amoeba/mcp/server.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/scripts/update_live.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/tests/test_import_boundaries.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/tests/update_live_support.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/tests/scripts/test_update_live.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/tests/mcp_server/test_stdio_smoke.py"
searches:
  - "grep OperationName|published_tools|REPORT_STATE_TOOL|report_state in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91"
  - "grep list_tools|def check_status|_status_and_tool_failures|^from|^import|sys\\.path|uv run|PYTHONPATH in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/scripts/update_live.py"
  - "grep ALL_TOOLS|report_state|tools differ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/tests"
  - "grep amoeba\\.mcp|layers|forbidden|independence|importlinter in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/tests"
  - "grep build_server|list_tools|\\.tools in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/tests/mcp_server"
  - "grep REPORT_STATE_TOOL\\b|^REPORT_STATE in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/src/amoeba/mcp"
  - "grep list_tools\\(\\)|OperationName\\) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91"
  - "grep version in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/scripts/update_live.py"
  - "grep def check_checkout in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-61-9148ea91/scripts/update_live.py"
turns: 17
promptTokens: 406083
cachedTokens: 334805
cacheWriteTokens: 71264
completionTokens: 5118
durationSeconds: 33.8
costUsd: 0.371206
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "The expected tool list now comes from the server"
    location: "src/amoeba/mcp/server.py:208-217"
  - id: F002
    severity: pass
    category: test-debt
    summary: "Tests still pin the server's tool list independently"
    location: "tests/update_live_support.py:38"
---

# Review: code — PR #61

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.3712 |

## Findings

### [PASS] The expected tool list now comes from the server

`published_tools()` holds the list construction that was inline in `build_server`: one tool per `TOOLS` row plus `REPORT_STATE_TOOL`. `build_server` calls it at `server.py:227` and still builds the result once, not per request.

`scripts/update_live.py:492` compares the installed server's tool names with this list. Both `update` and `update_joined` use that check through `_status_and_tool_failures`, so both paths are fixed.

The list comes from the checkout's code, while the server being checked is the installed release. `check_checkout` requires the target branch and a clean tree, but not the release commit. A tool added to the target after a release and before the script runs would still cause a rollback. The old `OperationName` comparison had the same limit, so this change doesn't introduce it.

Reviewer: sonnet-high

### [PASS] Tests still pin the server's tool list independently

`ALL_TOOLS` now uses the same function as the script, so the updater tests alone can't detect a wrong `published_tools()`. `tests/mcp_server/test_stdio_smoke.py:71-75` covers that. It builds the expected set from `OperationName` and `REPORT_STATE` and compares it with what a real `amoeba-mcp` process lists. `tests/live/mcp/test_mcp_walkthrough_live.py:171-175` does the same.

The missing-tool cases at `tests/scripts/test_update_live.py:179-199` still check that a real difference fails the read-back and restores the previous version.

Reviewer: sonnet-high

### Run Digest

- Response length: 1805 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 406083 / 334805 / 71264 / 5118 / not computed
- Duration: 33.8 s
- Cost: $0.37
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
